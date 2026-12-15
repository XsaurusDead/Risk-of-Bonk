// "Test Reel": a short obstacle course that exercises every core mechanic once, so the online sync,
// controls and abilities can be tried before the real chapters exist. Klopsi narrates.
//
// Layout runs from the spawn (z = 0) towards -z:
//   A  start + twin pressure plates -> gate           (both players needed)
//   B  cracked wall                                    (Nico's Bonk)
//   C  chasm with an invisible bridge                  (Eileen's Notice)
//   D  wall with a low tunnel -> lever -> gate         (only Eileen fits: 1.55 m vs 1.70 m)
//   E  high ledge                                      (Eileen jumps off Nico's head)
//   F  moving platforms + rolling sunflower seeds      (action)
//   G  the film reel fragment                          (quick-time event together)
import * as THREE from 'three';
import { PALETTE } from '../level.js';

export const chapter = {
  id: 'test',
  title: 'Test Reel',
  subtitle: 'Everything Klopsi broke, in one place',
  sky: { top: 0x2a1f4a, bottom: 0xe7a6b8, fog: 0xc89ab8, sun: 0xffe2c4 },
};

export function build(L, G) {
  const C = PALETTE;
  L.spawns.nico.set(-1.2, 0, 2);
  L.spawns.eileen.set(1.2, 0, 2);
  L.killY = -14;

  // ------------------------------------------------------------------ A: start + twin plates
  L.block([-9, -2, -14], [9, 0, 8], { color: C.ground });
  L.checkpoint('start', [0, 0, 2]);
  L.plate('left', [-4, 0, -8], { label: 'Stand here' });
  L.plate('right', [4, 0, -8], { label: 'Stand here' });
  // wall with a gate
  L.block([-9, 0, -14], [-1.6, 4, -13], { color: C.stone });
  L.block([1.6, 0, -14], [9, 4, -13], { color: C.stone });
  L.block([-1.6, 3, -14], [1.6, 4, -13], { color: C.stone });
  L.door('gate1', [-1.6, 0, -13.9], [1.6, 3, -13.1], () => L.plates[0].pressed && L.plates[1].pressed);

  G.onStart(async () => {
    await G.cutscene('cut:intro', [
      { move: { actor: 'klopsi', to: [0, 0, 3.8], dur: 0 } },
      { face: { actor: 'klopsi', target: [0, 8], dur: 0 } },
      { face: { actor: 'nico', target: [0, 4], dur: 0 } },
      { face: { actor: 'eileen', target: [0, 4], dur: 0 } },
      { cam: { pos: [0.6, 1.6, 6.5], look: [0, 1.1, 1.5], dur: 0 } },
      { fade: 'in', dur: 0.8 },
      {
        parallel: [
          { cam: { pos: [-0.4, 1.4, 5.2], look: [0, 1.0, 1.8], dur: 14, ease: 'sine' } },
          {
            steps: [
              { say: ['klopsi', "Okay. Okay okay okay. Nobody panic. Especially not me."] },
              { say: ['nico', 'Klopsi… where are we?'] },
              { say: ['klopsi', "Inside the film reel. The one I may or may not have… eaten. A little. Mostly."] },
              { say: ['nanami', '…all of it.'] },
              { say: ['eileen', 'So how do we get out?'] },
              { say: ['klopsi', "Easy! We find the pieces and stick them back together. This one's a practice reel. Try not to die. Or do, you just come back. It's a film."] },
            ],
          },
        ],
      },
    ]);
    G.hint('Both plates must be pressed at the same time to open the gate.');
  });
  L.onFlag('door:gate1', (net) => G.bark('klopsi', 'Teamwork! I taught you that.'));

  // ------------------------------------------------------------------ B: cracked wall
  L.block([-9, -2, -30], [9, 0, -14], { color: C.ground });
  L.block([-9, 0, -30], [-3, 3.5, -14], { color: C.stone }); // corridor walls
  L.block([3, 0, -30], [9, 3.5, -14], { color: C.stone });
  L.breakable('wall1', [-3, 0, -22.5], [3, 3.5, -21.5]);
  L.trigger([-3, 0, -21], [3, 4, -16], 'any', () => {
    if (!L.has('brk:wall1')) G.bark('klopsi', "Cracked wall. Nico — you break everything anyway. Hit it! (Bonk)");
  });
  L.onFlag('brk:wall1', () => G.bark('eileen', 'That is the first time your clumsiness helped.'));
  // a crate with a photo inside: only a Bonk gets it out
  L.breakable('crate1', [1.3, 0, -27.4], [2.9, 1.3, -25.8], { color: C.wood });
  L.collectible('photo1', [2.1, 0.6, -26.6], 'Practice photo #1', { requires: 'brk:crate1' });

  // ------------------------------------------------------------------ C: invisible bridge
  // ground ends at z = -30; the far side starts at z = -40
  L.hidden('bridge1', [-1.1, -0.4, -40], [1.1, 0, -30]);
  L.hidden('side1', [5, 0.6, -37], [7, 1, -34], { range: 13 }); // an off-path secret
  L.collectible('photo2', [6, 1.6, -35.5], 'Practice photo #2');
  L.trigger([-6, -1, -30], [6, 4, -27], 'any', () => {
    if (!L.has('cp:bridge')) G.bark('klopsi', "There's no bridge. …Is there? Eileen, you always notice the stuff Nico walks past. Hold Notice!");
  });

  // ------------------------------------------------------------------ D: low tunnel
  L.block([-9, -2, -60], [9, 0, -40], { color: C.ground });
  L.checkpoint('bridge', [0, 0, -42]);
  L.block([-9, 0, -49], [-1.6, 4.5, -47], { color: C.stone });
  L.block([1.6, 0, -49], [4, 4.5, -47], { color: C.stone });
  L.block([5.4, 0, -49], [9, 4.5, -47], { color: C.stone });
  L.block([4, 1.62, -49], [5.4, 4.5, -47], { color: C.stone }); // tunnel roof at 1.62 m: Eileen (1.55) fits, Nico (1.70) doesn't
  L.block([-1.6, 3.2, -49], [1.6, 4.5, -47], { color: C.stone });
  L.door('gate2', [-1.6, 0, -48.6], [1.6, 3.2, -47.4], () => L.has('lever:tunnel'));
  L.lever('tunnel', [6.8, 0, -51.5], { label: 'Pull' });
  L.trigger([3, 0, -47], [6.5, 2, -44], 'nico', () => G.bark('nico', "…I'm exactly fifteen centimetres too cool for this tunnel."), { once: false });
  L.trigger([3, 0, -47], [6.5, 2, -44], 'eileen', () => G.bark('eileen', 'Finally, being short pays off.'));
  L.onFlag('lever:tunnel', () => G.bark('klopsi', 'Gate open! Tall people, proceed.'));

  // ------------------------------------------------------------------ E: high ledge
  // the ledge top is at 4.4 m: too high for a double jump, easy from Nico's head
  L.block([-9, 0, -60], [9, 4.4, -58], { color: C.stone });
  L.block([-9, 0, -66], [-3, 4.4, -60], { color: C.stone });
  L.block([3, 0, -66], [9, 4.4, -60], { color: C.stone });
  L.collectible('photo3', [-6, 5.1, -62.5], 'Practice photo #3');
  L.lever('stairs', [7, 4.4, -61], { label: 'Start the lift' });
  // a lift for Nico that only runs once Eileen pulled the lever up there
  const lift = L.block([-1.2, -0.3, -57.9], [1.2, 0, -55.5], { color: C.door });
  let liftY = 0;
  G.onUpdate((dt, t) => {
    if (!L.has('lever:stairs')) return;
    // up and down between the floor and the ledge every few seconds, on the shared clock
    const u = (t % 7) / 7;
    const target = u < 0.15 ? 0 : u < 0.45 ? ((u - 0.15) / 0.3) * 4.4 : u < 0.65 ? 4.4 : u < 0.95 ? 4.4 - ((u - 0.65) / 0.3) * 4.4 : 0;
    liftY = target;
    lift.box.moveTo(0, liftY - 0.15, -56.7);
    lift.mesh.position.set(0, liftY - 0.15, -56.7);
  });
  L.trigger([-9, 0, -58], [9, 3, -52], 'any', () => {
    if (!L.has('lever:stairs')) G.bark('klopsi', "Too high! Eileen — climb on Nico's head and jump. He's basically a ladder with opinions.");
  });
  L.onFlag('lever:stairs', () => G.bark('eileen', "Lift's on, Nico. Hop on."));
  L.block([-3, 4.0, -66], [3, 4.4, -60], { color: C.stone }); // the ledge's walkway

  // ------------------------------------------------------------------ F: moving platforms + seeds
  L.checkpoint('ledge', [0, 4.4, -64]);
  L.moving([-1.4, 4.0, -70.4], [1.4, 4.4, -67.6], [[0, 4.2, -69], [0, 4.2, -77]], 6, { color: C.wood });
  L.moving([-1.4, 4.0, -70.4], [1.4, 4.4, -67.6], [[-4, 4.2, -81], [4, 4.2, -81]], 5, { color: C.wood, phase: 1.3 });
  L.block([-4, 0, -100], [4, 4.4, -84], { color: C.ground });
  L.checkpoint('seeds', [0, 4.4, -86]);
  // giant sunflower seeds roll across the path; they come in a fixed rhythm on the shared clock
  const seedGeo = new THREE.CapsuleGeometry(0.45, 0.7, 4, 10);
  const seedMat = new THREE.MeshToonMaterial({ color: 0x2b2522 });
  const stripe = new THREE.MeshToonMaterial({ color: 0xe8e0d0 });
  for (let i = 0; i < 3; i++) {
    const m = new THREE.Mesh(seedGeo, seedMat);
    m.castShadow = true;
    for (const s of [-1, 1]) {
      const st = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.9, 0.5), stripe);
      st.position.x = s * 0.18;
      m.add(st);
    }
    m.rotation.x = Math.PI / 2;
    const z = -88 - i * 3.6;
    const box = { min: new THREE.Vector3(), max: new THREE.Vector3() };
    L.hazard(m, (t) => {
      const u = ((t * 0.32 + i * 0.37) % 1) * 2 - 1; // -1..1 across the path
      const x = u * 6;
      m.position.set(x, 4.4 + 0.45, z);
      m.rotation.y = 0;
      m.rotation.z = -x * 1.5;
      box.min.set(x - 0.45, 4.4, z - 0.6);
      box.max.set(x + 0.45, 5.3, z + 0.6);
      return box;
    });
  }
  L.trigger([-4, 4, -88], [4, 7, -86], 'any', () => G.bark('klopsi', 'Ah. My snacks. I may have… dropped a few. Dodge!'));

  // ------------------------------------------------------------------ G: the reel fragment + QTE
  L.block([-7, 0, -112], [7, 4.4, -100], { color: C.ground });
  L.checkpoint('end', [0, 4.4, -102]);
  const reel = new THREE.Group();
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 1.4, 0.25, 32), new THREE.MeshToonMaterial({ color: 0x3b3b46, emissive: 0x1a1030 }));
  disc.rotation.x = Math.PI / 2;
  reel.add(disc);
  for (let i = 0; i < 6; i++) {
    const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.27, 14), new THREE.MeshBasicMaterial({ color: 0x15121c }));
    const a = (i / 6) * Math.PI * 2;
    hole.position.set(Math.cos(a) * 0.8, 0, Math.sin(a) * 0.8);
    disc.add(hole);
  }
  reel.position.set(0, 4.4 + 0.5, -107);
  reel.rotation.x = -1.2;
  L.deco(reel);
  L.block([-1.5, 4.4, -108], [1.5, 5.0, -106], { invisible: true });
  G.onUpdate((dt, t) => {
    if (L.has('reel:test')) reel.rotation.z += dt * 2;
  });

  L.trigger([-4, 4, -106], [4, 7, -103.5], 'both', () => {
    if (L.has('reel:test')) return;
    G.startQTE('qte:lift', { type: 'mash', action: 'interact', label: 'Lift together!', duration: 5, target: 14 }, async () => {
      L.setFlag('reel:test');
    });
  }, { once: false });
  L.trigger([-6, 4, -104], [6, 7, -100], 'any', () => G.bark('klopsi', "That's it! A piece of the reel. It's heavy — you'll need to lift it together."));

  L.onFlag('reel:test', async () => {
    reel.position.y = 4.4 + 1.6;
    reel.rotation.x = 0;
    await G.cutscene('cut:outro', [
      {
        parallel: [
          { cam: { orbit: 'reel', radius: 6, height: 1.8, angleFrom: 0, angleTo: 1.4, dur: 12 } },
          {
            steps: [
              { say: ['klopsi', 'You did it! One piece back. Only… a whole life to go.'] },
              { say: ['nico', 'A whole life, huh.'] },
              { say: ['eileen', 'Good thing we have time.'] },
              { say: ['nanami', '…cute.'] },
            ],
          },
        ],
      },
    ], { reel });
    G.chapterComplete();
  });
}
