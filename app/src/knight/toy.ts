import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import type { Move, Settings } from '../api'
import type { KnightRig } from './rig'

type Angles = [number, number, number]
type Pose = Partial<Record<string, Angles>>
interface Clip { d: number; k: [number, Pose][]; cut?: [number, number][]; hit?: number[]; eyes: string; spin?: boolean }


interface Look { steel: string; shine: number; under: string; cloth: string; trim: string; shield: string; plume?: boolean; cape?: boolean; ridges?: boolean; hood?: boolean; skirt?: boolean; blade: number }
const LOOKS: Record<Settings['knight'], Look> = {
  milanese: { steel: '#c3cede', shine: .32, under: '#39435f', cloth: '#d93a35', trim: '#f2b035', shield: '#2b5fc9', plume: true, cape: true, blade: 1 },
  gothic: { steel: '#e3e9f1', shine: .2, under: '#23262f', cloth: '#23262f', trim: '#aab6c6', shield: '#3a4152', ridges: true, blade: 1.25 },
  traveller: { steel: '#8f969c', shine: .62, under: '#5a4632', cloth: '#2a3c6e', trim: '#a8854a', shield: '#6b4a2d', cape: true, hood: true, skirt: true, blade: 1.1 },
  toy: { steel: '#f0b93a', shine: .35, under: '#1f7a56', cloth: '#2e9e6b', trim: '#fff3d0', shield: '#1f7a56', plume: true, blade: .85 },
}

/** The stand-in knight, built from simple shapes. Poses are joint angles, so realistic models can reuse them. */
export function toyKnight(still: boolean, who: Settings['knight']): KnightRig {
  const look = LOOKS[who];
  const scene = new T.Scene();
  scene.add(new T.HemisphereLight('#ffffff', '#6b7390', 1.9));
  const sun = new T.DirectionalLight('#fff1d6', 3); sun.position.set(-3, 7, 8); scene.add(sun);
  const rim = new T.DirectionalLight('#8fc4ff', 2.5); rim.position.set(5, 4, -6); scene.add(rim);
  const cam = new T.PerspectiveCamera(30, 1, .1, 60); cam.position.set(0, 3.2, 13); cam.lookAt(0, 2.5, 0);

  const M = (c: string, metalness = 0, roughness = .5) => new T.MeshStandardMaterial({color: c, metalness, roughness});
  const steel = M(look.steel, .35, look.shine), dark = M(look.under, .3, .45), red = M(look.cloth, 0, .7), gold = M(look.trim, .3, .35), cloak = M(look.hood ? '#6a5846' : look.cloth, 0, .85);
  red.side = cloak.side = T.DoubleSide;
  const glow = new T.MeshBasicMaterial({color: '#7fe9ff'});
  const part = <M extends T.Material>(geo: T.BufferGeometry, mat: M, parent: T.Object3D, x = 0, y = 0, z = 0) => { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); parent.add(m); return m; };
  const box = (w: number, h: number, d: number, r = .1) => new RoundedBoxGeometry(w, h, d, 3, r);
  const joint = (parent: T.Object3D, x: number, y: number, z: number) => { const g = new T.Group(); g.position.set(x, y, z); parent.add(g); return g; };

  const root = joint(scene, 0, 0, 0), body = joint(root, 0, 1.25, 0);
  // legs
  const leg = (x: number) => { const g = joint(root, x, 1.25, 0); part(box(.48, .75, .5), dark, g, 0, -.4, 0); part(box(.56, .45, .8, .14), steel, g, 0, -1.02, .1); return g; };
  const lR = leg(-.36), lL = leg(.36);
  // torso
  part(box(1.35, 1.25, .9, .28), steel, body, 0, .65, 0);
  part(box(1.42, .24, .97, .08), dark, body, 0, .1, 0);
  part(box(.32, .28, .1, .05), gold, body, 0, .1, .48);
  part(box(.5, .72, .1, .05), red, body, 0, .72, .44);
  const capeGeo = new T.PlaneGeometry(1.5, 2, 6, 10); capeGeo.translate(0, -1, 0);
  part(capeGeo, cloak, body, 0, 1.25, -.5).visible = !!look.cape;
  if (look.ridges) for (const x of [-.45, -.225, 0, .225, .45]) { part(box(.07, 1, .1, .03), steel, body, x, .72, .47); part(box(.05, .5, .1, .02), dark, body, x + .11, .72, .42); }
  if (look.hood) part(new T.TorusGeometry(.66, .2, 12, 32), cloak, body, 0, 1.3, 0).rotation.x = Math.PI / 2;
  if (look.skirt) part(new T.CylinderGeometry(.68, .86, .62, 24, 1, true), red, body, 0, -.24, 0);
  const capeBase = capeGeo.attributes.position.array.slice();
  // helmet
  const head = joint(body, 0, 1.35, 0);
  part(new T.SphereGeometry(.86, 36, 24, 0, Math.PI * 2, 0, Math.PI / 2), steel, head, 0, .72, 0);
  part(new T.CylinderGeometry(.86, .74, .72, 36), steel, head, 0, .36, 0);
  part(new T.CylinderGeometry(.885, .87, .36, 36, 1, true, -1.05, 2.1), M('#151b30', 0, .9), head, 0, .56, .01);
  part(box(.12, 1.05, .12, .05), gold, head, 0, .95, .8).rotation.x = -.35;
  for (const y of [.12, .24]) for (const x of [-.3, -.16, .16, .3]) part(new T.SphereGeometry(.035, 8, 8), dark, head, x, y, .74);
  const eyes = [-.29, .29].map(x => part(box(.17, .24, .06, .05), glow, head, x, .56, .85));
  if (look.ridges) part(box(.09, .5, 1.5, .04), steel, head, 0, 1.38, -.12);
  const plume = joint(head, 0, 1.5, -.05); plume.visible = !!look.plume;
  for (let i = 0; i < 6; i++) part(new T.SphereGeometry(.3 - i * .025, 16, 12), red, plume, 0, .12 - i * i * .035, -.05 - i * .24);
  // arms
  const arm = (s: number) => { const a = joint(body, s * .86, 1.02, 0); part(new T.SphereGeometry(.4, 24, 18), steel, a, 0, .03, 0); if (look.ridges) part(new T.ConeGeometry(.24, .5, 4), steel, a, s * .3, .28, 0).rotation.z = -s * .9; part(box(.3, .55, .32), dark, a, 0, -.36, 0);
    const e = joint(a, 0, -.62, 0); part(box(.36, .5, .38), steel, e, 0, -.24, 0); part(new T.SphereGeometry(.23, 18, 14), dark, e, 0, -.56, 0); return [a, e]; };
  const [aR, eR] = arm(-1), [aL, eL] = arm(1);
  const sword = joint(eR, 0, -.58, 0);
  part(box(.13, .13, .55, .05), dark, sword, 0, 0, 0); part(box(.75, .16, .14, .05), gold, sword, 0, 0, .32); part(new T.SphereGeometry(.12, 12, 10), gold, sword, 0, 0, -.32);
  const blade = part(new T.CylinderGeometry(.15, .17, 2, 4), M('#eef5ff', .4, .18), sword, 0, 0, 1.38); blade.rotation.x = Math.PI / 2; blade.scale.z = .4;
  sword.scale.z = look.blade;
  const tipCone = part(new T.ConeGeometry(.15, .35, 4), blade.material, sword, 0, 0, 2.55); tipCone.rotation.x = Math.PI / 2; tipCone.scale.z = .4;
  const s = new T.Shape(); s.moveTo(-.62, .7); s.lineTo(.62, .7); s.lineTo(.62, -.1); s.quadraticCurveTo(.5, -.7, 0, -.98); s.quadraticCurveTo(-.5, -.7, -.62, -.1);
  const shield = joint(eL, .1, -.4, .3); shield.rotation.x = 1.1;
  const face = new T.ExtrudeGeometry(s, {depth: .1, bevelSize: .06, bevelThickness: .05, bevelSegments: 3});
  part(face, gold, shield); const inner = part(face, M(look.shield, .1, .45), shield, 0, 0, .07); inner.scale.set(.84, .84, 1);
  part(box(.14, .75, .06, .03), M('#ffffff'), shield, .1, .05, .26); part(box(.4, .14, .06, .03), M('#ffffff'), shield, -.03, -.3, .26);

  // poses are joint angles; anything a keyframe leaves out returns to rest
  const J: Record<string, T.Object3D> = {aR, eR, aL, eL, body, head, lR, lL};
  const rest: Record<string, Angles> = {aR: [-.35, 0, -.28], eR: [-.95, 0, 0], aL: [-.2, 0, .3], eL: [-.9, 0, 0], body: [0, 0, 0], head: [0, 0, 0], lR: [0, 0, -.05], lL: [0, 0, .05], pos: [0, 0, 0], yaw: [0, 0, 0]};
  const up: Pose = {aR: [-2.9, 0, -.25], eR: [-.45, 0, 0], body: [-.18, .35, 0], lR: [.35, 0, 0], lL: [-.3, 0, 0]};
  const down: Pose = {aR: [-.75, 0, .35], eR: [-.1, 0, 0], body: [.32, -.4, 0], head: [-.2, .3, 0], lR: [.55, 0, 0], lL: [-.6, 0, 0], pos: [0, -.12, .5]};
  const wide: Pose = {aR: [-1.5, -1.25, 0], eR: [-.1, 0, 0], body: [0, -.75, 0], head: [0, .6, 0], lR: [.3, 0, -.1], lL: [-.3, 0, .1]};
  const across: Pose = {aR: [-1.5, 1.0, 0], eR: [-.1, 0, 0], body: [.1, .75, 0], head: [0, -.6, 0], lR: [-.3, 0, -.1], lL: [.3, 0, .1], pos: [0, -.08, .3]};
  const clips: Record<string, Clip> = {
    slash: {d: 1.5, k: [[.35, up], [.5, up], [.64, down], [1, down]], cut: [[.48, .74]], hit: [.58], eyes: 'fierce'},
    combo: {d: 3.1, k: [[.3, wide], [.42, wide], [.58, across], [.75, across], [.95, wide], [1.1, {...up, pos: [0, .1, 0]}], [1.25, up], [1.4, down], [1.6, down], [1.85, wide],
      [2.35, {...wide, yaw: [0, Math.PI * 2, 0], pos: [0, .35, .2]}], [2.7, {...across, yaw: [0, Math.PI * 2, 0]}]], cut: [[.4, .72], [1.24, 1.5], [1.85, 2.5]], hit: [.5, 1.34, 2.3], eyes: 'fierce', spin: true},
    block: {d: 2.6, k: [[.22, {aL: [-.75, 0, -.5], eL: [-.6, 0, -.35], aR: [.5, 0, -.5], eR: [-.7, 0, 0], body: [.15, -.25, 0], head: [.05, .2, 0], lR: [.4, 0, -.1], lL: [-.45, 0, .1], pos: [0, -.14, 0]}],
      [.6, {aL: [-.65, 0, -.5], eL: [-.6, 0, -.35], aR: [.6, 0, -.5], eR: [-.7, 0, 0], body: [-.08, -.25, 0], head: [.05, .2, 0], lR: [.4, 0, -.1], lL: [-.45, 0, .1], pos: [0, -.14, -.35]}],
      [2.1, {aL: [-.75, 0, -.5], eL: [-.6, 0, -.35], aR: [.5, 0, -.5], eR: [-.7, 0, 0], body: [.15, -.25, 0], head: [.05, .2, 0], lR: [.4, 0, -.1], lL: [-.45, 0, .1], pos: [0, -.14, 0]}]], eyes: 'worried'},
    think: {d: 3.4, k: [[.45, {aL: [-1.35, 0, -.55], eL: [-1.45, 0, -.3], aR: [.1, 0, -.2], eR: [-.25, 0, 0], head: [.12, -.25, .2], body: [0, .12, 0]}], [2.9, {aL: [-1.35, 0, -.55], eL: [-1.45, 0, -.3], aR: [.1, 0, -.2], eR: [-.25, 0, 0], head: [.05, .3, -.12], body: [0, -.08, 0]}]], eyes: 'think'},
    point: {d: 2.6, k: [[.35, {aR: [-.5, -1.35, -.9], eR: [.05, 0, 0], body: [0, -.35, 0], head: [0, -.3, .06], lR: [0, 0, -.2]}], [2.1, {aR: [-.55, -1.35, -.95], eR: [.05, 0, 0], body: [0, -.38, 0], head: [0, -.1, .06], lR: [0, 0, -.2]}]], eyes: 'normal'},
    cheer: {d: 2.2, k: [[.2, {pos: [0, -.2, 0], lR: [-.4, 0, 0], lL: [-.4, 0, 0]}], [.5, {aR: [-2.1, 0, -.3], eR: [.4, 0, 0], aL: [-2.6, 0, .5], eL: [-.2, 0, 0], head: [-.22, 0, 0], pos: [0, .95, 0]}], [.8, {aR: [-2.1, 0, -.3], eR: [.4, 0, 0], aL: [-2.6, 0, .5], eL: [-.2, 0, 0], pos: [0, 0, 0]}],
      [1.1, {aR: [-2.1, 0, -.3], eR: [.4, 0, 0], aL: [-2.6, 0, .5], eL: [-.2, 0, 0], head: [-.22, 0, 0], pos: [0, .5, 0]}], [1.7, {aR: [-2.1, 0, -.3], eR: [.4, 0, 0], aL: [-2.4, 0, .5], eL: [-.2, 0, 0]}]], eyes: 'happy'},
  };
  const eyeShape: Record<string, Angles> = {normal: [1, 1, 0], fierce: [1.25, .5, .35], worried: [1, 1.2, -.3], think: [1, .55, 0], happy: [1.4, .3, -.25]};

  // glowing ribbon behind the blade
  const N = 26, trail: number[][] = [], tg = new T.BufferGeometry(), tp = new Float32Array(N * 6), tc = new Float32Array(N * 8), idx: number[] = [];
  for (let i = 0; i < N - 1; i++) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
  tg.setIndex(idx); tg.setAttribute('position', new T.BufferAttribute(tp, 3)); tg.setAttribute('color', new T.BufferAttribute(tc, 4));
  const ribbon = new T.Mesh(tg, new T.MeshBasicMaterial({vertexColors: true, transparent: true, side: T.DoubleSide, depthWrite: false})); ribbon.frustumCulled = false; scene.add(ribbon);

  // the bug he cuts in half
  const label = document.createElement('canvas'); label.width = 256; label.height = 128;
  const x = label.getContext('2d')!; x.fillStyle = '#d93a35'; x.fillRect(0, 0, 256, 128); x.fillStyle = '#fff'; x.font = '900 92px system-ui'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('BUG', 128, 68);
  const halves = [0, 1].map(i => { const t = new T.CanvasTexture(label); t.colorSpace = T.SRGBColorSpace; t.repeat.set(.5, 1); t.offset.x = i * .5; const m = part(new T.BoxGeometry(.6, .7, .7), new T.MeshStandardMaterial({map: t, transparent: true}), scene); m.visible = false; return m; });
  const sparks = Array.from({length: 26}, () => { const m = part(new T.OctahedronGeometry(.07), new T.MeshBasicMaterial({color: '#ffd873'}), scene); m.visible = false; return Object.assign(m, {v: new T.Vector3(), life: 0}); });
  const target = new T.Vector3(-1.1, 1.75, 2.1);
  let bugT = -1, cutT = -1;

  let clip: Clip | null = null, t = 0, hits = 0, total = 0;
  const cur = structuredClone(rest), a = new T.Vector3(), b = new T.Vector3();
  const ease = (u: number) => u * u * (3 - 2 * u);
  function sample(clip: Clip, time: number) {
    const keys: [number, Pose][] = [[0, {}], ...clip.k, [clip.d, clip.spin ? {yaw: [0, Math.PI * 2, 0]} : {}]];
    let i = 1; while (i < keys.length - 1 && time > keys[i][0]) i++;
    const [t0, p0] = keys[i - 1], [t1, p1] = keys[i], u = ease(Math.min(1, Math.max(0, (time - t0) / (t1 - t0))));
    for (const k in rest) { const f = p0[k] || rest[k], g = p1[k] || rest[k]; for (let n = 0; n < 3; n++) cur[k][n] = f[n] + (g[n] - f[n]) * u; }
  }
  function burst() { cutT = 0; for (const m of sparks) { m.visible = true; m.life = .35 + Math.random() * .4; m.position.copy(target); m.v.set((Math.random() - .5) * 9, Math.random() * 6, (Math.random() - .3) * 6); } }

  return {
    scene, cam,
    play(name: Move) { clip = clips[name]; t = 0; hits = 0; trail.length = 0; cutT = -1; bugT = clip.hit && !still ? 0 : -1; },
    update(dt: number) {
      total += dt;
      if (clip) { t += dt; if (t >= clip.d) { clip = null; bugT = -1; for (const k in rest) cur[k] = [...rest[k]]; } else sample(clip, still ? clip.k[clip.k.length - 1][0] : t); }
      for (const k in J) J[k].rotation.set(...cur[k]);
      shield.visible = clip !== clips.think; // it would cover his face
      root.position.set(...cur.pos); root.rotation.y = cur.yaw[1] - .18;
      if (!still) { const br = Math.sin(total * 2.1); body.position.y = 1.25 + br * .025; head.rotation.z += Math.sin(total * .9) * .03; plume.rotation.x = Math.sin(total * 2.6) * .08 + body.rotation.x * .6;
        const p = capeGeo.attributes.position, sway = .12 + Math.abs(cur.body[1]) * .35 + cur.pos[1] * .3; for (let i = 0; i < p.count; i++) { const d = -capeBase[i * 3 + 1] / 2; p.setZ(i, -d * .35 - Math.sin(total * 3 - d * 4 + capeBase[i * 3]) * d * sway); } p.needsUpdate = true; capeGeo.computeVertexNormals(); }
      const [ex, ey, er] = eyeShape[clip?.eyes || 'normal'], blink = !clip && !still && total % 3.7 < .13 ? .1 : 1;
      eyes.forEach((e, i) => { e.scale.set(ex, ey * blink, 1); e.rotation.z = (i ? 1 : -1) * er; });
      scene.updateMatrixWorld(true);
      // trail
      const on = !still && !!clip?.cut?.some(([p, q]) => t > p && t < q);
      if (on) { sword.localToWorld(a.set(0, 0, .9)); sword.localToWorld(b.set(0, 0, 2.7)); trail.unshift([a.x, a.y, a.z, b.x, b.y, b.z]); if (trail.length > N) trail.pop(); } else if (trail.length) trail.length = Math.max(0, trail.length - 2);
      for (let i = 0; i < N; i++) { const s = trail[Math.min(i, trail.length - 1)] || [0, -9, 0, 0, -9, 0]; tp.set(s, i * 6); const al = trail.length ? Math.max(0, 1 - i / trail.length) : 0; tc.set([.35, .75, 1, al * .15, 1, 1, 1, al * .95], i * 8); }
      tg.attributes.position.needsUpdate = tg.attributes.color.needsUpdate = true;
      // bug and sparks
      if (clip?.hit && !still && hits < clip.hit.length && t > clip.hit[hits]) { hits++; burst(); }
      if (bugT >= 0) { bugT += dt; if (cutT >= 0) { cutT += dt; if (cutT > .45 && hits < (clip?.hit?.length ?? 0)) { cutT = -1; bugT = 0; } } }
      halves.forEach((m, i) => { const s = i ? 1 : -1, c = Math.max(0, cutT); m.visible = bugT >= 0 && c < .9; m.position.set(target.x + s * (.3 + c * 2.6), target.y + c * 2 - c * c * 7, target.z); m.rotation.z = -s * c * 5; m.scale.setScalar(Math.min(1, bugT * 8)); m.material.opacity = Math.max(0, 1 - c * 1.1); });
      for (const m of sparks) if (m.visible) { m.life -= dt; m.v.y -= 14 * dt; m.position.addScaledVector(m.v, dt); m.scale.setScalar(Math.max(.01, m.life * 2)); if (m.life <= 0) m.visible = false; }
    },
  };
}
