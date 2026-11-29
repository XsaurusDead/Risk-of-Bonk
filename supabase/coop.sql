-- Risk of Bonk: online CO-OP leaderboard (Supabase / PostgreSQL 15+)
--
-- Run supabase/leaderboard.sql first (this uses its players table and helpers), then paste this
-- whole file into Supabase -> SQL Editor -> "Run". It is safe to run again.
--
-- Same security model as the solo board: row level security on, no policies, the public key can
-- only call the two functions below.
--   submit_coop_run(id, secret, run)   -> the host adds the team's finished run, returns its rank
--   get_coop_leaderboard(size, limit)  -> best run per team, ranked by kills (size 2-4 or all)
-- A team is the set of player names (any order); each team keeps its best run on the board.

create table if not exists public.coop_runs (
  id             bigint generated always as identity primary key,
  submitted_by   uuid not null references public.players (id) on delete cascade,
  team_key       text not null check (char_length(team_key) between 3 and 120),
  team_size      smallint not null check (team_size between 2 and 4),
  players        jsonb not null,
  room_name      text not null default '' check (char_length(room_name) <= 32),
  kills          integer not null check (kills >= 0),
  score          integer not null check (score between 0 and 2000000000),
  stage          smallint not null check (stage between 1 and 10000),
  stages_cleared smallint not null check (stages_cleared between 0 and 10000),
  time_s         integer not null check (time_s between 0 and 864000),
  victory        boolean not null default false,
  created_at     timestamptz not null default now()
);
create index if not exists coop_runs_rank_idx on public.coop_runs (kills desc, score desc, created_at);
create index if not exists coop_runs_team_idx on public.coop_runs (team_key, kills desc, score desc);
create index if not exists coop_runs_player_idx on public.coop_runs (submitted_by, created_at desc);

alter table public.coop_runs enable row level security;
revoke all on public.coop_runs from anon, authenticated;

create or replace function public.submit_coop_run(p_player uuid, p_secret text, p_run json)
returns json language plpgsql volatile security definer set search_path = public, pg_catalog as $$
declare
  v_players jsonb := coalesce((p_run -> 'players')::jsonb, '[]'::jsonb);
  v_size int := jsonb_array_length(v_players);
  v_kills int := (p_run ->> 'kills')::int;
  v_score int := (p_run ->> 'score')::int;
  v_key text;
  v_clean jsonb;
  v_rank bigint;
  v_best boolean;
begin
  perform _lb_check_player(p_player, p_secret);
  if v_size < 2 or v_size > 4 then
    raise exception 'bad_team' using errcode = '22023';
  end if;
  if exists (select 1 from coop_runs where submitted_by = p_player and created_at > now() - interval '15 seconds') then
    raise exception 'rate_limited' using errcode = 'P0001';
  end if;
  -- keep only the fields we show, with sane values
  select jsonb_agg(jsonb_build_object(
           'name', left(btrim(coalesce(e ->> 'name', 'Player')), 16),
           'char', case when (e ->> 'char') ~ '^[a-z0-9_]{1,32}$' then e ->> 'char' else 'vanguard' end,
           'costume', least(greatest(coalesce((e ->> 'costume')::int, 0), 0), 20),
           'level', least(greatest(coalesce((e ->> 'level')::int, 1), 1), 30000)
         ) order by lower(e ->> 'name'))
    into v_clean from jsonb_array_elements(v_players) e;
  select string_agg(lower(x ->> 'name'), '+' order by lower(x ->> 'name')) into v_key from jsonb_array_elements(v_clean) x;
  insert into coop_runs (submitted_by, team_key, team_size, players, room_name, kills, score, stage, stages_cleared, time_s, victory)
  values (
    p_player, left(v_key, 120), v_size, v_clean, left(btrim(coalesce(p_run ->> 'room', '')), 32),
    v_kills, v_score,
    (p_run ->> 'stage')::smallint,
    coalesce((p_run ->> 'stagesCleared')::smallint, 0),
    (p_run ->> 'time')::int,
    coalesce((p_run ->> 'victory')::boolean, false)
  );
  v_best := not exists (
    select 1 from coop_runs where team_key = left(v_key, 120)
      and (kills > v_kills or (kills = v_kills and score > v_score))
  );
  -- rank among every other team's best run of the same size
  select 1 + count(*) into v_rank from (
    select distinct on (team_key) team_key, kills, score from coop_runs
    where team_key <> left(v_key, 120) and team_size = v_size
    order by team_key, kills desc, score desc
  ) b where b.kills > v_kills or (b.kills = v_kills and b.score > v_score);
  return json_build_object('rank', v_rank, 'teamBest', v_best);
end;
$$;

create or replace function public.get_coop_leaderboard(p_size int default null, p_limit int default 100)
returns table (
  rank bigint, team_key text, team_size smallint, players jsonb, room_name text, kills int, score int,
  stage smallint, stages_cleared smallint, time_s int, victory boolean, created_at timestamptz
)
language sql stable security definer set search_path = public, pg_catalog as $$
  select row_number() over (order by b.kills desc, b.score desc, b.created_at), b.*
  from (
    select distinct on (r.team_key)
      r.team_key, r.team_size, r.players, r.room_name, r.kills, r.score, r.stage, r.stages_cleared,
      r.time_s, r.victory, r.created_at
    from coop_runs r
    where p_size is null or r.team_size = p_size
    order by r.team_key, r.kills desc, r.score desc, r.created_at
  ) b
  order by b.kills desc, b.score desc, b.created_at
  limit least(greatest(coalesce(p_limit, 100), 1), 200);
$$;

revoke all on function public.submit_coop_run(uuid, text, json), public.get_coop_leaderboard(int, int) from public;
grant execute on function public.submit_coop_run(uuid, text, json), public.get_coop_leaderboard(int, int) to anon, authenticated;
