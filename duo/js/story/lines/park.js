// Lines for the 'park' chapter — "Thrill Seekers" (a day at Phantasialand; themed lands, nothing copied).
// Ids start with 'park_' (see ../lines.js for the format). Draft details: Nico adds the real ones later.
export const LINES = {
  // ------------------------------------------------------------------ intro (the boulevard)
  park_k_01: { s: 'klopsi', t: 'A theme park! Lights! Music! Screaming! …Why is everyone screaming?', d: 'erst begeistert, dann verunsichert' },
  park_e_01: { s: 'eileen', t: 'Rollercoasters, Klopsi. People pay to scream.', d: 'genießerisch' },
  park_k_02: { s: 'klopsi', t: 'Humans are so strange. I scream for free. Constantly.', d: 'nachdenklich, stolz' },
  park_n_01: { s: 'nico', t: "I wasn't screaming on that one ride. I was… singing. Very loudly. In terror.", d: 'gibt es halb zu' },
  park_e_02: { s: 'eileen', t: 'You sang the whole drop. Every note was "aaaaah".', d: 'lacht' },
  park_na_01: { s: 'nanami', t: 'It was in tune.', d: 'trocken, fast ein Kompliment' },
  park_n_02: { s: 'nico', t: 'Thank you, Nanami.', d: 'gerührt' },
  park_k_03: { s: 'klopsi', t: 'The reel piece is at the very end. On top of the biggest coaster. Of course it is.', d: 'jammernd' },

  // ------------------------------------------------------------------ A: carousel
  park_k_04: { s: 'klopsi', t: "The carousel's stuck! Somebody jammed a brake under it, and the start lever is in the little booth.", d: 'erklärt hektisch' },
  park_e_03: { s: 'eileen', t: "The booth door is tiny. I'll go. You — brake.", d: 'entschieden' },
  park_n_03: { s: 'nico', t: 'Brake. Bonk. I know my job.', d: 'nickt' },
  park_e_04: { s: 'eileen', t: "It's moving! Hop on the horses!", d: 'begeistert' },
  park_n_04: { s: 'nico', t: 'I always pick the pink one. For the record.', d: 'würdevoll' },
  park_k_05: { s: 'klopsi', t: 'The gate lever is on top of the music box in the middle. High up. Very high up. Ladder time.', d: 'zeigt nach oben' },
  park_na_02: { s: 'nanami', t: 'Tall one. Short one. Up.', d: 'knapp' },
  park_k_06: { s: 'klopsi', t: 'Tin soldiers! Wind-up ones! They march wherever they want. Like Nico in a supermarket.', d: 'warnend, frech' },

  // ------------------------------------------------------------------ B: temple garden
  park_e_05: { s: 'eileen', t: "It's so pretty here. Lanterns, cherry blossoms… it's quiet.", d: 'leise, staunend' },
  park_n_05: { s: 'nico', t: 'Quiet until I hit a gong.', d: 'grinst' },
  park_k_07: { s: 'klopsi', t: 'Four gongs, four colours. The scroll at the pagoda says the order. Or it would, if the ink were still there.', d: 'liest, dann enttäuscht' },
  park_na_03: { s: 'nanami', t: 'The ink is there. It is shy.', d: 'ruhig, entscheidender Hinweis' },
  park_e_06: { s: 'eileen', t: 'I can see the numbers! Gold first, then blue, red, jade.', d: 'konzentriert' },
  park_n_06: { s: 'nico', t: 'Wrong one. That was the wrong one. That was a test gong.', d: 'schnell, verlegen' },
  park_k_08: { s: 'klopsi', t: 'The gate is open! But the bridge is broken. Swim? No. Koi! Ride the koi!', d: 'überschlägt sich' },
  park_e_07: { s: 'eileen', t: 'There are lily pads out there… I think. If I squint.', d: 'zeigt aufs Wasser' },

  // ------------------------------------------------------------------ C: the western town + saloon
  park_k_09: { s: 'klopsi', t: 'Yeehaw! I have always wanted to be a cowboy. A cow-hamster. A cowster.', d: 'begeistert, sucht das Wort' },
  park_na_04: { s: 'nanami', t: 'No.', d: 'flach' },
  park_e_08: { s: 'eileen', t: "The mine is boarded up and gated. The gate lever must be in the saloon's back room.", d: 'sachlich' },
  park_k_10: { s: 'klopsi', t: "The back room has a code lock. And the bartender left a note: 'bottles, clock, mirror'.", d: 'liest vor' },
  park_n_07: { s: 'nico', t: 'Six bottles. I counted. I did not drink any. I want that on record.', d: 'stolz' },
  park_e_09: { s: 'eileen', t: "The clock stopped at two. And there's something written on the mirror… in soap.", d: 'nah am Spiegel, aufmerksam' },
  park_n_08: { s: 'nico', t: 'Boards. My favourite. Stand back, this is a professional bonking.', d: 'ernsthaft' },
  park_k_11: { s: 'klopsi', t: 'Outlaw crows! With hats! Who gives a crow a hat?!', d: 'empört' },

  // ------------------------------------------------------------------ D: the mine
  park_k_12: { s: 'klopsi', t: 'A gap! Push the ore crates into it. Both of them. In a line. Like a bridge.', d: 'erklärt' },
  park_e_10: { s: 'eileen', t: "First one in, then push the second one over it. Don't jam them against the wall.", d: 'plant' },
  park_k_13: { s: 'klopsi', t: 'Stuck? Ring the bell, the miners bring new crates. Miners are very helpful. Allegedly.', d: 'beiläufig' },
  park_n_09: { s: 'nico', t: 'Mine carts! Jump in! Keep your arms inside the… everything!', d: 'Action, begeistert' },

  // ------------------------------------------------------------------ E: canyon
  park_e_11: { s: 'eileen', t: "That's the steam vent. If you work the pump, it'll lift me up the mesa.", d: 'überlegt' },
  park_n_10: { s: 'nico', t: "I'll pump. I'm basically a pump. A handsome pump.", d: 'selbstbewusst' },
  park_k_14: { s: 'klopsi', t: 'Tumbleweeds! They roll. That is their whole thing. Do not get rolled.', d: 'warnend' },
  park_e_12: { s: 'eileen', t: "I'm up! There's a lever for the lift. Hold on.", d: 'ruft von oben' },
  park_na_05: { s: 'nanami', t: 'Up there. On the roof. Something shiny.', d: 'ruhig, Hinweis' },
  park_k_15: { s: 'klopsi', t: 'The zipline goes all the way to the creepy house. Of course it does.', d: 'ängstlich' },

  // ------------------------------------------------------------------ F: haunted mansion
  park_e_13: { s: 'eileen', t: 'The haunted one. This was my favourite.', d: 'freudig, leise' },
  park_n_11: { s: 'nico', t: 'You hid behind me the whole time.', d: 'neckend' },
  park_e_14: { s: 'eileen', t: 'No. YOU hid behind ME the whole time.', d: 'stolz, neckend' },
  park_n_12: { s: 'nico', t: 'Tactical positioning. You see things coming. I break the things that come.', d: 'ernsthaft' },
  park_e_15: { s: 'eileen', t: '…that is actually a pretty good team.', d: 'überrascht, weich' },
  park_k_16: { s: 'klopsi', t: "Ghosts! Real ones! I can't see them. Can you see them? Eileen, tell me you can see them!", d: 'panisch' },
  park_e_16: { s: 'eileen', t: "I can see them when I look closely. Nico, stay close to me.", d: 'ruhig, führend' },
  park_k_17: { s: 'klopsi', t: 'Four portraits, four tiles. Step on them in the right order. Wrong order and… they laugh at you.', d: 'unheimlich flüsternd' },
  park_na_06: { s: 'nanami', t: 'Count the candles. Fewest first.', d: 'ruhig, entscheidender Hinweis' },
  park_n_13: { s: 'nico', t: 'That bookcase looks cracked. Suspiciously cracked. Movie-secret-passage cracked.', d: 'misstrauisch, aufgeregt' },
  park_e_17: { s: 'eileen', t: 'A passage! Low. Of course. Wait here, tall one.', d: 'amüsiert' },

  // ------------------------------------------------------------------ G: the coaster
  park_k_18: { s: 'klopsi', t: 'The coaster! The reel piece is right at the top! Grab the car and hold on!', d: 'schreiend' },
  park_k_19: { s: 'klopsi', t: 'The track ends there. There is no more track. Why is there no more track?!', d: 'schreiend, Achterbahn' },
  park_na_07: { s: 'nanami', t: 'Hold on.', d: 'ruhig, als einzige gelassen' },
  park_n_14: { s: 'nico', t: "Together! Don't let go!", d: 'kämpft gegen den Wind' },

  // ------------------------------------------------------------------ outro
  park_k_20: { s: 'klopsi', t: 'Piece number four! And fireworks! Did you order fireworks? I did not order fireworks!', d: 'aufgeregt, verwirrt' },
  park_e_18: { s: 'eileen', t: 'They stayed for the fireworks. Back then. We sat on the curb and you fell asleep on my shoulder.', d: 'leise, erinnernd' },
  park_n_15: { s: 'nico', t: 'I was resting my eyes. Strategically.', d: 'leise, lächelnd' },
  park_e_19: { s: 'eileen', t: 'You snored.', d: 'lachend' },
  park_n_16: { s: 'nico', t: 'Strategically.', d: 'grinst' },
  park_na_08: { s: 'nanami', t: 'Best day.', d: 'leise, ernst gemeint' },
};
