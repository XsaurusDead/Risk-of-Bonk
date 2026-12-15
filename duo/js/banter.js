// Ambient lines the two say to each other while playing, as line ids (texts and recordings in
// story/lines.js). Placeholders until the real inside jokes arrive.

export const pick = (list) => (list && list.length ? list[Math.floor(Math.random() * list.length)] : null);

export const BANTER = {
  // someone lands on the other's head
  landOn: { nico: ['b_land_n_01', 'b_land_n_02'], eileen: ['b_land_e_01', 'b_land_e_02', 'b_land_e_03'] },
  // Eileen launched off Nico's head
  boost: ['b_boost_01', 'b_boost_02', 'b_boost_03'],
  // the other one fell (said by the one still standing)
  fell: { nico: ['b_fell_n_01', 'b_fell_n_02'], eileen: ['b_fell_e_01', 'b_fell_e_02'] },
  // you find each other again after splitting up
  reunite: { nico: ['b_reunite_n_01', 'b_reunite_n_02', 'b_reunite_n_03'], eileen: ['b_reunite_e_01', 'b_reunite_e_02', 'b_reunite_e_03'] },
  // both standing around for a while (a little exchange: every id in the list is said in order)
  idle: [['b_idle_k_01', 'b_idle_na_01'], ['b_idle_e_01'], ['b_idle_n_01', 'b_idle_e_02', 'b_idle_n_02']],
  // Nico bonks thin air
  bonkMiss: ['b_miss_01', 'b_miss_02', 'b_miss_03'],
  photo: ['b_photo_e_01', 'b_photo_n_01'],
  qteFail: ['b_qtefail_k_01'],
  qteWin: ['b_qtewin_n_01', 'b_qtewin_e_01'],
};
