// Ambient lines the two say to each other while playing. Placeholders for now: the real inside jokes
// and phrases come from Nico later. Each list is picked from at random.

export const pick = (list) => (list && list.length ? list[Math.floor(Math.random() * list.length)] : null);

export const BANTER = {
  // someone lands on the other's head
  landOn: {
    nico: ['Comfy up here.', "Don't move, I'm a hat now.", 'Hi. I live here now.'],
    eileen: ['Finally, the view tall people get.', 'Hold still, ladder.', 'Hello down there!'],
  },
  // Eileen launched off Nico's head
  boost: ['Wheee!', 'Thanks for the lift!', 'Best ladder ever.'],
  // the other one fell (said by the one still standing)
  fell: {
    nico: ['Eileen?! …okay, she respawned. All good.', "That wasn't me. I didn't touch anything this time."],
    eileen: ['Nico. The floor. Remember the floor.', "Did you just… walk off? Of course you did."],
  },
  // you find each other again after splitting up
  reunite: {
    nico: ['There you are!', 'Missed you. That was like a whole minute.', 'Found you!'],
    eileen: ['There you are. Did you break anything?', 'Hi, you.', 'Took you long enough.'],
  },
  // both standing around for a while: [speaker, line]
  idle: [
    ['klopsi', 'Are we… waiting for something? Is there a snack break? I vote snack break.'],
    ['nanami', '…'],
    ['eileen', 'Klopsi, did you really eat the WHOLE reel?'],
    ['nico', 'I could stand here forever. Nice view. And the scenery is okay too.'],
  ],
  // Nico bonks thin air
  bonkMiss: ['Take that, air!', 'Practising.', 'That was on purpose.'],
};
