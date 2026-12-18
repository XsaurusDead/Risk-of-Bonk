// Every spoken line of the game, in one place. Each has a fixed id: the voice recording for it is
// duo/voice/<id>.mp3 (see voice/RECORDING.md, generated from this file by tools/recording-script.mjs).
// s = speaker, t = text (English, as shown in the subtitles), d = direction for the recording (German).
//
// Speakers: nico, eileen, klopsi, nanami, both, narrator.
// Chapters 1–3 are DRAFTS until Nico has described the real places.

import { LINES as house } from './lines/house.js';
import { LINES as subway } from './lines/subway.js';
import { LINES as zoo } from './lines/zoo.js';
import { LINES as park } from './lines/park.js';
import { LINES as academy } from './lines/academy.js';
import { LINES as apartment } from './lines/apartment.js';
import { LINES as pc } from './lines/pc.js';
import { LINES as concert } from './lines/concert.js';
import { LINES as graveyard } from './lines/graveyard.js';
import { LINES as snowglobe } from './lines/snowglobe.js';
import { LINES as beach } from './lines/beach.js';
import { LINES as blueprint } from './lines/blueprint.js';

/** Per chapter, in story order (the recording script follows this order). */
export const CHAPTER_LINES = { house, subway, zoo, park, academy, apartment, pc, concert, graveyard, snowglobe, beach, blueprint };

const BASE = {
  // ================================================================== PROLOGUE: The House, Someday
  // Old Nico & Eileen, an evening many years from now. Tutorial, then Klopsi eats the reel.
  pro_n_01: { s: 'nico', t: "Eileen? Eileeen! I found it. It was on top of the fridge. In the box marked 'do not open, Nico'.", d: 'alt, stolz, ruft aus der Küche durch die Wohnung' },
  pro_e_01: { s: 'eileen', t: 'That box was marked for a reason.', d: 'alt, trocken, liebevoll' },
  pro_n_02: { s: 'nico', t: 'The reel! Our reel. Every memory we ever made, on one big spool.', d: 'begeistert, etwas außer Atem' },
  pro_e_02: { s: 'eileen', t: "You've been looking for that for three years.", d: 'amüsiert' },
  pro_n_03: { s: 'nico', t: 'Two. And a half. Okay, three.', d: 'gibt nach' },
  pro_e_03: { s: 'eileen', t: "Then let's watch it. Before you lose it again.", d: 'warm, neckend' },
  pro_k_01: { s: 'klopsi', t: 'Did someone say watch? Is there popcorn? Watching means popcorn. That is the law.', d: 'schnell, aufgeregt, hohe Stimme' },
  pro_e_04: { s: 'eileen', t: "Klopsi, you're not getting popcorn. You're a hamster.", d: 'geduldig' },
  pro_k_02: { s: 'klopsi', t: "I'm a hamster of refined taste. And very old. Don't ask how old. Hamster secret.", d: 'beleidigt-würdevoll' },
  pro_na_01: { s: 'nanami', t: '…older than the house.', d: 'sehr ruhig, tief, trocken' },
  pro_k_03: { s: 'klopsi', t: 'NANAMI.', d: 'empört' },
  // tutorial: the projector
  pro_e_05: { s: 'eileen', t: "The projector's on the top shelf. Nico, can you reach it? Carefully.", d: 'vorsichtig, ahnt Böses' },
  pro_n_04: { s: 'nico', t: "Carefully is my middle name.", d: 'selbstbewusst' },
  pro_k_04: { s: 'klopsi', t: "His middle name is 'Oops'. I've seen the paperwork.", d: 'flüsternd zum Publikum' },
  pro_n_05: { s: 'nico', t: '…oops.', d: 'nachdem das Regal umfällt, kleinlaut' },
  pro_e_06: { s: 'eileen', t: "Sixty years. Sixty years, and you still can't touch a shelf without it falling over.", d: 'lacht, kopfschüttelnd' },
  pro_n_06: { s: 'nico', t: 'But the projector is down now. Efficiently.', d: 'grinsend' },
  // tutorial: the glasses
  pro_e_07: { s: 'eileen', t: 'Now where are my glasses… I had them a second ago.', d: 'sucht, murmelnd' },
  pro_n_07: { s: 'nico', t: "Have you checked your head?", d: 'versucht ernst zu bleiben' },
  pro_e_08: { s: 'eileen', t: "…don't say a word.", d: 'ertappt, trocken' },
  pro_n_08: { s: 'nico', t: "I didn't say anything. I'm just smiling. Loudly.", d: 'grinst hörbar' },
  // the disaster
  pro_k_05: { s: 'klopsi', t: 'Ooh. Shiny. Round. Smells like… memories. And a bit like cheese.', d: 'verträumt, schnüffelnd' },
  pro_e_09: { s: 'eileen', t: 'Klopsi. Klopsi, no. Put the reel down.', d: 'warnend, langsam' },
  pro_k_06: { s: 'klopsi', t: "I'm not eating it. I'm just… storing it. In my cheeks. For safety.", d: 'mit vollen Backen, undeutlich' },
  pro_na_02: { s: 'nanami', t: 'He is eating it.', d: 'völlig ruhig' },
  pro_n_09: { s: 'nico', t: 'Spit it out! Spit it— oh no. Oh no, it is glowing.', d: 'panisch' },
  pro_k_07: { s: 'klopsi', t: 'That is not normal. That is not a normal snack thing.', d: 'sehr hohe Stimme, Panik' },
  pro_e_10: { s: 'eileen', t: 'Nico, take my hand!', d: 'dringend' },
  pro_n_10: { s: 'nico', t: 'Always.', d: 'sofort, ernst, ohne Zögern' },
  // inside the film: young again
  pro_n_11: { s: 'nico', t: 'Eileen…? You okay? You look…', d: 'jung, benommen, staunend' },
  pro_e_11: { s: 'eileen', t: '…young. We look young. Nico, you have all your hair back.', d: 'überrascht, dann lachend' },
  pro_n_12: { s: 'nico', t: 'And you look exactly like the day I— well. Exactly like you.', d: 'verlegen, ehrlich' },
  pro_e_12: { s: 'eileen', t: "Smooth. Where did you get smooth from? You weren't smooth back then.", d: 'geschmeichelt, neckend' },
  pro_k_08: { s: 'klopsi', t: "Okay. Okay okay okay. Nobody panic. Especially not me.", d: 'hyperventiliert leicht' },
  pro_n_13: { s: 'nico', t: 'Klopsi… where are we?', d: 'misstrauisch' },
  pro_k_09: { s: 'klopsi', t: 'Inside the reel. The one I may or may not have… eaten. A little. Mostly.', d: 'schuldbewusst, schnell' },
  pro_na_03: { s: 'nanami', t: '…all of it.', d: 'trocken' },
  pro_e_13: { s: 'eileen', t: 'So how do we get out?', d: 'praktisch, ruhig' },
  pro_k_10: { s: 'klopsi', t: "Easy! The reel broke into pieces. Every piece is one of your memories. Find them, stitch them back together, and boom: home, old, comfy, popcorn.", d: 'optimistisch, viel zu schnell' },
  pro_e_14: { s: 'eileen', t: 'Every memory. That means… all of them. From the very beginning.', d: 'nachdenklich, gerührt' },
  pro_n_14: { s: 'nico', t: 'Then we get to live it all again. Together. Honestly? Worse punishments exist.', d: 'weich, lächelnd' },
  pro_na_04: { s: 'nanami', t: '…go.', d: 'kurz, ungeduldig' },

  // ================================================================== PRACTICE REEL (test chapter)
  rt_k_01: { s: 'klopsi', t: "This one's a practice reel. Try not to die. Or do, you just come back. It's a film.", d: 'locker' },
  rt_k_02: { s: 'klopsi', t: 'Teamwork! I taught you that.', d: 'stolz, obwohl er nichts getan hat' },
  rt_k_03: { s: 'klopsi', t: 'Cracked wall. Nico, you break everything anyway. Hit it!', d: 'anfeuernd' },
  rt_e_01: { s: 'eileen', t: 'That is the first time your clumsiness helped.', d: 'beeindruckt-trocken' },
  rt_k_04: { s: 'klopsi', t: "There's no bridge. …Is there? Eileen, you always notice the stuff Nico walks past. Look closely!", d: 'unsicher, dann begeistert' },
  rt_n_01: { s: 'nico', t: "…I'm exactly fifteen centimetres too cool for this tunnel.", d: 'beleidigt, steckt fest' },
  rt_e_02: { s: 'eileen', t: 'Finally, being short pays off.', d: 'triumphierend' },
  rt_k_05: { s: 'klopsi', t: 'Gate open! Tall people, proceed.', d: 'wie ein Ansager' },
  rt_k_06: { s: 'klopsi', t: "Too high! Eileen, climb on Nico's head and jump. He's basically a ladder with opinions.", d: 'schnell' },
  rt_e_03: { s: 'eileen', t: "Lift's on, Nico. Hop on.", d: 'locker' },
  rt_k_07: { s: 'klopsi', t: 'Ah. My snacks. I may have… dropped a few. Dodge!', d: 'ertappt, dann Warnung' },
  rt_k_08: { s: 'klopsi', t: "That's it! A piece of the reel. It's heavy, you'll need to lift it together.", d: 'aufgeregt' },
  rt_k_09: { s: 'klopsi', t: 'You did it! One piece back. Only… a whole life to go.', d: 'stolz, dann kleinlaut' },
  rt_n_02: { s: 'nico', t: 'A whole life, huh.', d: 'nachdenklich, lächelnd' },
  rt_e_04: { s: 'eileen', t: 'Good thing we have time.', d: 'warm' },
  rt_na_01: { s: 'nanami', t: '…cute.', d: 'widerwillig gerührt' },

  // ================================================================== CHAPTER 1 (DRAFT): Subway
  c1_k_01: { s: 'klopsi', t: 'Ooh, this memory smells AMAZING. Bread! Sauce! Is that… a sandwich the size of a house?', d: 'überwältigt' },
  c1_e_01: { s: 'eileen', t: "I remember this. You took forever to choose. The poor guy behind the counter aged a year.", d: 'lachend, erinnernd' },
  c1_n_01: { s: 'nico', t: 'There are a lot of sauces! It is a big decision! It is basically a life decision.', d: 'verteidigt sich' },
  c1_e_02: { s: 'eileen', t: 'You picked the same one every time after that.', d: 'trocken' },
  c1_n_02: { s: 'nico', t: 'Because I got it right the first time. Like with you.', d: 'charmant, grinsend' },
  c1_e_03: { s: 'eileen', t: '…okay, that one was good. Keep moving.', d: 'versteckt ein Lächeln' },
  c1_k_02: { s: 'klopsi', t: 'Rule one: do not eat the level. Rule two: Klopsi may eat a little of the level.', d: 'schnell, selbstverständlich' },
  c1_na_01: { s: 'nanami', t: 'No.', d: 'flach' },
  c1_n_03: { s: 'nico', t: 'Pickles incoming! Jump!', d: 'Warnruf, Action' },
  c1_e_04: { s: 'eileen', t: "There's a path in the lettuce. Follow my lead.", d: 'konzentriert' },
  c1_k_03: { s: 'klopsi', t: "Piece number two! Delicious. I mean, recovered. Recovered is the word.", d: 'verplappert sich' },

  // ================================================================== CHAPTER 2 (DRAFT): Kölner Zoo
  c2_k_01: { s: 'klopsi', t: "The zoo! My people! …No wait, those are capybaras. Similar energy.", d: 'begeistert, dann korrigierend' },
  c2_n_01: { s: 'nico', t: "Okay, small problem. I may have leaned on a gate. And now everyone is… out.", d: 'kleinlaut' },
  c2_e_01: { s: 'eileen', t: 'Everyone?', d: 'ruhig, gefährlich ruhig' },
  c2_n_02: { s: 'nico', t: 'The penguins are organised. I think they have a plan.', d: 'ehrlich besorgt' },
  c2_e_02: { s: 'eileen', t: 'You remember the sea lions? You waved at them for ten minutes and they never waved back.', d: 'neckend' },
  c2_n_03: { s: 'nico', t: 'One of them nodded. I count that.', d: 'überzeugt' },
  c2_na_01: { s: 'nanami', t: '…the lizards here are well dressed.', d: 'anerkennend, trocken' },
  c2_e_03: { s: 'eileen', t: 'That was a good day. You held my hand the whole way through the elephant house.', d: 'leise, erinnernd' },
  c2_n_04: { s: 'nico', t: "It was dark in there. I was protecting you.", d: 'gespielt heldenhaft' },
  c2_e_04: { s: 'eileen', t: 'You were scared of the elephant.', d: 'lacht' },
  c2_n_05: { s: 'nico', t: 'It looked at me like it knew things!', d: 'empört' },

  // ================================================================== CHAPTER 3 (DRAFT): Phantasialand
  c3_k_01: { s: 'klopsi', t: 'A theme park! Lights! Music! Screaming! …Why is everyone screaming?', d: 'erst begeistert, dann verunsichert' },
  c3_e_01: { s: 'eileen', t: 'Rollercoasters, Klopsi. People pay to scream.', d: 'genießerisch' },
  c3_n_01: { s: 'nico', t: "I wasn't screaming on that one ride. I was… singing. Very loudly. In terror.", d: 'gibt es halb zu' },
  c3_e_02: { s: 'eileen', t: "The haunted one was my favourite. You hid behind me the whole time.", d: 'stolz, neckend' },
  c3_n_02: { s: 'nico', t: 'Tactical positioning. You see things coming. I break the things that come.', d: 'ernsthaft' },
  c3_e_03: { s: 'eileen', t: '…that is actually a pretty good team.', d: 'überrascht, weich' },
  c3_k_02: { s: 'klopsi', t: 'The track ends there. There is no more track. Why is there no more track?!', d: 'schreiend, Achterbahn' },
  c3_na_01: { s: 'nanami', t: 'Hold on.', d: 'ruhig, als einzige gelassen' },

  // ================================================================== BANTER (ambient, random)
  b_land_n_01: { s: 'nico', t: 'Comfy up here.', d: 'zufrieden' },
  b_land_n_02: { s: 'nico', t: "Don't move, I'm a hat now.", d: 'albern' },
  b_land_e_01: { s: 'eileen', t: 'Finally, the view tall people get.', d: 'zufrieden' },
  b_land_e_02: { s: 'eileen', t: 'Hold still, ladder.', d: 'neckend' },
  b_land_e_03: { s: 'eileen', t: 'Hello down there!', d: 'fröhlich' },
  b_boost_01: { s: 'eileen', t: 'Wheee!', d: 'Sprung, Freude' },
  b_boost_02: { s: 'eileen', t: 'Thanks for the lift!', d: 'im Flug' },
  b_boost_03: { s: 'eileen', t: 'Best ladder ever.', d: 'lachend' },
  b_fell_n_01: { s: 'nico', t: "Eileen?! …okay, she's back. All good.", d: 'erschrocken, dann erleichtert' },
  b_fell_n_02: { s: 'nico', t: "That wasn't me. I didn't touch anything this time.", d: 'schnell, unschuldig' },
  b_fell_e_01: { s: 'eileen', t: 'Nico. The floor. Remember the floor.', d: 'resigniert-liebevoll' },
  b_fell_e_02: { s: 'eileen', t: 'Did you just… walk off? Of course you did.', d: 'kopfschüttelnd' },
  b_reunite_n_01: { s: 'nico', t: 'There you are!', d: 'erleichtert, froh' },
  b_reunite_n_02: { s: 'nico', t: 'Missed you. That was like a whole minute.', d: 'gespielt dramatisch' },
  b_reunite_n_03: { s: 'nico', t: 'Found you!', d: 'stolz' },
  b_reunite_e_01: { s: 'eileen', t: 'There you are. Did you break anything?', d: 'neckend' },
  b_reunite_e_02: { s: 'eileen', t: 'Hi, you.', d: 'leise, weich' },
  b_reunite_e_03: { s: 'eileen', t: 'Took you long enough.', d: 'trocken, lächelnd' },
  b_idle_k_01: { s: 'klopsi', t: 'Are we waiting for something? Is there a snack break? I vote snack break.', d: 'ungeduldig' },
  b_idle_na_01: { s: 'nanami', t: '…', d: 'nur ein leises Seufzen' },
  b_idle_e_01: { s: 'eileen', t: 'Klopsi, did you really eat the WHOLE reel?', d: 'ungläubig' },
  b_idle_n_01: { s: 'nico', t: 'I could stand here forever. Nice view. And the scenery is okay too.', d: 'flirtend' },
  b_idle_e_02: { s: 'eileen', t: 'Are you staring at me again?', d: 'ertappt ihn, amüsiert' },
  b_idle_n_02: { s: 'nico', t: 'Maybe. Is that allowed in here?', d: 'unschuldig' },
  b_miss_01: { s: 'nico', t: 'Take that, air!', d: 'übertrieben heldenhaft' },
  b_miss_02: { s: 'nico', t: 'Practising.', d: 'cool' },
  b_miss_03: { s: 'nico', t: 'That was on purpose.', d: 'nicht überzeugend' },
  b_photo_e_01: { s: 'eileen', t: 'Oh, I remember this one.', d: 'gerührt' },
  b_photo_n_01: { s: 'nico', t: "Look at us. We're cute. Disgustingly cute.", d: 'stolz' },
  b_qtefail_k_01: { s: 'klopsi', t: 'Together! On three! …I never said which three.', d: 'hektisch' },
  b_qtewin_n_01: { s: 'nico', t: "Team us.", d: 'zufrieden' },
  b_qtewin_e_01: { s: 'eileen', t: 'We make a good team, you know.', d: 'warm' },
};

export const LINES = Object.assign({}, BASE, ...Object.values(CHAPTER_LINES));

export function line(id) {
  const l = LINES[id];
  if (!l) console.warn('Missing line', id);
  return l || { s: 'narrator', t: `[${id}]` };
}
