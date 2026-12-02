-- Risk of Bonk: online RANKED 1v1 (Supabase / PostgreSQL 15+)
--
-- Run supabase/leaderboard.sql first (this uses its players table and helpers), then paste this
-- whole file into Supabase -> SQL Editor -> "Run". It is safe to run again.
--
-- Same security model as the other boards: row level security on, no policies; the public key can
-- only call the functions below. Elo and trophies are computed HERE from the stored ratings, never
-- taken from the browser.
--   ranked_start(id, secret, match, opponent)  -> both players register the match when it begins
--   ranked_report(id, secret, match, result)   -> each player reports how it ended
--   get_ranked_match(match)                    -> the outcome (Elo / trophy changes) once settled
--   get_ranked_profile(player)                 -> rating, trophies, record and place of one player
--   get_ranked_leaderboard(limit)              -> top players by Elo
--
-- Settling: a match counts as soon as both reports agree (one won, the other lost). If only one
-- player reports (the other left / closed the game), that report counts 4 minutes after the match
-- started for both. Contradicting reports (both claim the win) void the match.
--
-- Rating: everyone starts at 0 (Bronze). A win is +100, a loss -100 (never below 0). The ranks are
-- 1000 points each: Bronze 0, Silver 1000, Gold 2000, Platinum 3000, Diamond 4000, Champion 5000,
-- Ultimate Bonker 6000+. Trophies (the reward, they never go down): a win gives 25 (+10 for a 2-0,
-- +2 per win in a row up to +10); a loss that took a round gives 5.
--
-- Re-running this file over the first version is fine: it switches to the new rules (players without a
-- match yet move to 0; ratings of players who already played are kept).

create table if not exists public.ranked_players (
  player_id  uuid primary key references public.players (id) on delete cascade,
  elo        integer not null default 0,
  peak_elo   integer not null default 0,
  trophies   integer not null default 0,
  wins       integer not null default 0,
  losses     integer not null default 0,
  games_won  integer not null default 0,
  games_lost integer not null default 0,
  streak     integer not null default 0,
  updated_at timestamptz not null default now()
);
alter table public.ranked_players alter column elo set default 0;
alter table public.ranked_players alter column peak_elo set default 0;
update public.ranked_players set elo = 0, peak_elo = 0 where wins + losses = 0 and elo <> 0;
create index if not exists ranked_players_elo_idx on public.ranked_players (elo desc, trophies desc);

create table if not exists public.ranked_matches (
  match_id   text primary key check (match_id ~ '^[A-Za-z0-9-]{8,64}$'),
  player_a   uuid not null references public.players (id) on delete cascade,
  player_b   uuid not null references public.players (id) on delete cascade,
  started_a  timestamptz,
  started_b  timestamptz,
  report_a   jsonb,
  report_b   jsonb,
  status     text not null default 'open' check (status in ('open', 'done', 'void')),
  winner     uuid,
  elo_a      integer, elo_b integer,
  delta_a    integer, delta_b integer,
  trophies_a integer, trophies_b integer,
  created_at timestamptz not null default now(),
  settled_at timestamptz,
  check (player_a <> player_b)
);
create index if not exists ranked_matches_open_idx on public.ranked_matches (status, created_at);
create index if not exists ranked_matches_a_idx on public.ranked_matches (player_a, created_at desc);
create index if not exists ranked_matches_b_idx on public.ranked_matches (player_b, created_at desc);

alter table public.ranked_players enable row level security;
alter table public.ranked_matches enable row level security;
revoke all on public.ranked_players, public.ranked_matches from anon, authenticated;

-- ------------------------------------------------------------------ helpers
create or replace function public._ranked_row(p_player uuid)
returns public.ranked_players language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare r ranked_players;
begin
  insert into ranked_players (player_id) values (p_player) on conflict (player_id) do nothing;
  select * into r from ranked_players where player_id = p_player for update;
  return r;
end;
$$;

-- apply one finished match: Elo + trophies for both players
create or replace function public._ranked_apply(p_match text, p_winner uuid, p_sweep boolean, p_loser_games integer)
returns void language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare
  m ranked_matches;
  ra ranked_players; rb ranked_players;
  wa boolean; ka numeric; kb numeric; ea numeric; da integer; db integer; ta integer; tb integer; mult numeric;
begin
  select * into m from ranked_matches where match_id = p_match for update;
  if m.status <> 'open' then return; end if;
  ra := _ranked_row(m.player_a);
  rb := _ranked_row(m.player_b);
  wa := p_winner = m.player_a;
  -- +100 for the winner, -100 for the loser (a rating never drops below 0)
  if wa then da := 100; db := -least(100, rb.elo); else da := -least(100, ra.elo); db := 100; end if;
  -- trophies: the winner's reward (+ sweep and streak bonus); a loser who took a game gets a little
  if wa then
    ta := 25 + (case when p_sweep then 10 else 0 end) + least(greatest(ra.streak, 0), 5) * 2;
    tb := case when p_loser_games > 0 then 5 else 0 end;
  else
    tb := 25 + (case when p_sweep then 10 else 0 end) + least(greatest(rb.streak, 0), 5) * 2;
    ta := case when p_loser_games > 0 then 5 else 0 end;
  end if;
  update ranked_players set
    elo = greatest(0, elo + da), peak_elo = greatest(peak_elo, elo + da), trophies = trophies + ta,
    wins = wins + (case when wa then 1 else 0 end), losses = losses + (case when wa then 0 else 1 end),
    games_won = games_won + (case when wa then 2 else p_loser_games end),
    games_lost = games_lost + (case when wa then p_loser_games else 2 end),
    streak = case when wa then greatest(streak, 0) + 1 else least(streak, 0) - 1 end, updated_at = now()
  where player_id = m.player_a;
  update ranked_players set
    elo = greatest(0, elo + db), peak_elo = greatest(peak_elo, elo + db), trophies = trophies + tb,
    wins = wins + (case when wa then 0 else 1 end), losses = losses + (case when wa then 1 else 0 end),
    games_won = games_won + (case when wa then p_loser_games else 2 end),
    games_lost = games_lost + (case when wa then 2 else p_loser_games end),
    streak = case when wa then least(streak, 0) - 1 else greatest(streak, 0) + 1 end, updated_at = now()
  where player_id = m.player_b;
  update ranked_matches set status = 'done', winner = p_winner, elo_a = ra.elo, elo_b = rb.elo, delta_a = da, delta_b = db,
    trophies_a = ta, trophies_b = tb, settled_at = now()
  where match_id = p_match;
end;
$$;

-- settle a match from its reports (both agree -> now; one report -> after 4 minutes; conflict -> void)
create or replace function public._ranked_settle(p_match text)
returns void language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare
  m ranked_matches; win_a boolean; win_b boolean; ga integer; gb integer;
begin
  select * into m from ranked_matches where match_id = p_match for update;
  if not found or m.status <> 'open' or m.started_a is null or m.started_b is null then return; end if;
  win_a := (m.report_a ->> 'won')::boolean;
  win_b := (m.report_b ->> 'won')::boolean;
  if m.report_a is not null and m.report_b is not null then
    if win_a = win_b then
      update ranked_matches set status = 'void', settled_at = now() where match_id = p_match;
      return;
    end if;
    if win_a then gb := least(1, greatest(0, coalesce((m.report_b ->> 'games_won')::int, 0)));
    else ga := least(1, greatest(0, coalesce((m.report_a ->> 'games_won')::int, 0))); end if;
    perform _ranked_apply(p_match, case when win_a then m.player_a else m.player_b end, coalesce(ga, gb) = 0, coalesce(ga, gb));
  elsif greatest(m.started_a, m.started_b) < now() - interval '4 minutes' then
    if m.report_a is not null then
      perform _ranked_apply(p_match, case when win_a then m.player_a else m.player_b end, false,
        least(1, greatest(0, coalesce((m.report_a ->> case when win_a then 'games_lost' else 'games_won' end)::int, 0))));
    elsif m.report_b is not null then
      perform _ranked_apply(p_match, case when win_b then m.player_b else m.player_a end, false,
        least(1, greatest(0, coalesce((m.report_b ->> case when win_b then 'games_lost' else 'games_won' end)::int, 0))));
    end if;
  end if;
end;
$$;

-- settle everything that has waited long enough (called by the other functions, cheap)
create or replace function public._ranked_settle_stale()
returns void language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare r record;
begin
  for r in select match_id from ranked_matches where status = 'open' and created_at < now() - interval '4 minutes' limit 50 loop
    perform _ranked_settle(r.match_id);
  end loop;
  -- matches nobody reported for a day are dropped
  update ranked_matches set status = 'void', settled_at = now() where status = 'open' and created_at < now() - interval '1 day';
end;
$$;

-- ------------------------------------------------------------------ API
create or replace function public.ranked_start(p_player uuid, p_secret text, p_match text, p_opponent uuid)
returns json language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare a uuid; b uuid; r ranked_players;
begin
  perform _lb_check_player(p_player, p_secret);
  if p_opponent is null or p_opponent = p_player or not exists (select 1 from players where id = p_opponent) then
    raise exception 'bad_opponent' using errcode = '22023';
  end if;
  if (select count(*) from ranked_matches where (player_a = p_player or player_b = p_player) and created_at > now() - interval '1 hour') >= 40 then
    raise exception 'rate_limited' using errcode = 'P0001';
  end if;
  a := least(p_player, p_opponent);
  b := greatest(p_player, p_opponent);
  insert into ranked_matches (match_id, player_a, player_b) values (p_match, a, b) on conflict (match_id) do nothing;
  update ranked_matches set
    started_a = case when p_player = player_a then coalesce(started_a, now()) else started_a end,
    started_b = case when p_player = player_b then coalesce(started_b, now()) else started_b end
  where match_id = p_match and player_a = a and player_b = b and status = 'open';
  if not found then raise exception 'bad_match' using errcode = '22023'; end if;
  r := _ranked_row(p_player);
  return json_build_object('elo', r.elo, 'trophies', r.trophies);
end;
$$;

create or replace function public.ranked_report(p_player uuid, p_secret text, p_match text, p_result json)
returns json language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare rep jsonb;
begin
  perform _lb_check_player(p_player, p_secret);
  rep := jsonb_build_object(
    'won', coalesce((p_result ->> 'won')::boolean, false),
    'games_won', least(2, greatest(0, coalesce((p_result ->> 'games_won')::int, 0))),
    'games_lost', least(2, greatest(0, coalesce((p_result ->> 'games_lost')::int, 0))),
    'forfeit', coalesce((p_result ->> 'forfeit')::boolean, false),
    'kills', least(100000000, greatest(0, coalesce((p_result ->> 'kills')::int, 0))));
  update ranked_matches set
    report_a = case when player_a = p_player then coalesce(report_a, rep) else report_a end,
    report_b = case when player_b = p_player then coalesce(report_b, rep) else report_b end
  where match_id = p_match and (player_a = p_player or player_b = p_player);
  if not found then raise exception 'bad_match' using errcode = '22023'; end if;
  perform _ranked_settle(p_match);
  perform _ranked_settle_stale();
  return get_ranked_match(p_match);
end;
$$;

create or replace function public.get_ranked_match(p_match text)
returns json language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare m ranked_matches;
begin
  perform _ranked_settle(p_match);
  select * into m from ranked_matches where match_id = p_match;
  if not found then return null; end if;
  return json_build_object('status', m.status, 'winner', m.winner, 'player_a', m.player_a, 'player_b', m.player_b,
    'elo_a', m.elo_a, 'elo_b', m.elo_b, 'delta_a', m.delta_a, 'delta_b', m.delta_b, 'trophies_a', m.trophies_a, 'trophies_b', m.trophies_b);
end;
$$;

create or replace function public.get_ranked_profile(p_player uuid)
returns json language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare r ranked_players; place bigint;
begin
  perform _ranked_settle_stale();
  select * into r from ranked_players where player_id = p_player;
  if not found then
    return json_build_object('elo', 0, 'peak_elo', 0, 'trophies', 0, 'wins', 0, 'losses', 0, 'games_won', 0, 'games_lost', 0, 'streak', 0, 'place', null);
  end if;
  select 1 + count(*) into place from ranked_players where (wins + losses) > 0 and (elo > r.elo or (elo = r.elo and trophies > r.trophies));
  return json_build_object('elo', r.elo, 'peak_elo', r.peak_elo, 'trophies', r.trophies, 'wins', r.wins, 'losses', r.losses,
    'games_won', r.games_won, 'games_lost', r.games_lost, 'streak', r.streak, 'place', case when r.wins + r.losses > 0 then place end);
end;
$$;

create or replace function public.get_ranked_leaderboard(p_limit int default 100)
returns table (rank bigint, player_id uuid, name text, elo int, peak_elo int, trophies int, wins int, losses int, streak int)
language sql stable security definer set search_path = public, pg_catalog as $$
  select row_number() over (order by r.elo desc, r.trophies desc, r.updated_at), r.player_id, p.name, r.elo, r.peak_elo, r.trophies, r.wins, r.losses, r.streak
  from ranked_players r join players p on p.id = r.player_id
  where r.wins + r.losses > 0
  order by r.elo desc, r.trophies desc, r.updated_at
  limit least(greatest(coalesce(p_limit, 100), 1), 200);
$$;

revoke all on function public.ranked_start(uuid, text, text, uuid), public.ranked_report(uuid, text, text, json),
  public.get_ranked_match(text), public.get_ranked_profile(uuid), public.get_ranked_leaderboard(int) from public;
grant execute on function public.ranked_start(uuid, text, text, uuid), public.ranked_report(uuid, text, text, json),
  public.get_ranked_match(text), public.get_ranked_profile(uuid), public.get_ranked_leaderboard(int) to anon, authenticated;
