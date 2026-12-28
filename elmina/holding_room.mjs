// The people of the simulation in the larger room of the castle model, for the 3D view and the film. Run: node elmina/holding_room.mjs
// Starts from the simulation's own layouts at the middle room size and keeps the two gates and the camera's way in clear.
// As in simulation/settle_rooms.py, bodies are rigid and push each other apart. Sizes, postures and numbers stay the same.
// Writes web/room.json: [x, y, turn, width, depth, height, posture], from the corner of the room.
import { readFileSync, writeFileSync } from 'node:fs';
const data = JSON.parse(readFileSync(new URL('../simulation/simulation-site.json', import.meta.url)));
const [L, W] = data.rooms.middle.men, X0 = 14.75;
const CLEAR = [[20.2 - .74, 20.2 + .74, .74], [32.6 - .74, 32.6 + .74, .74], [32.33, 33.17, 2.1]].map(([a, b, d]) => [a - X0, b - X0, d]);
const pieces = (p, wide) => {                                      // outline pieces on the floor, each with a circle round it
  const c = Math.cos(p.t), s = Math.sin(p.t), w = p.w + wide, h = p.d + wide;
  return data.packed_outlines[p.pose].map(q => ring(q.map(([u, v]) => [p.x + u * w * c - v * h * s, p.y + u * w * s + v * h * c])));
};
const ring = q => {
  let x = 0, y = 0; for (const a of q) { x += a[0]; y += a[1]; } x /= q.length; y /= q.length;
  return { q, x, y, r: Math.max(...q.map(a => Math.hypot(a[0] - x, a[1] - y))) };
};
function overlap(A, B) {                                           // depth and direction from A to B, or the free distance as a negative depth
  const far = Math.hypot(A.x - B.x, A.y - B.y) - A.r - B.r;
  if (far > .15) return [-far, 0, 0];
  let best = [1e9, 0, 0];
  for (const P of [A.q, B.q]) for (let i = 0; i < P.length; i++) {
    const [a, b] = P[i], [c, d] = P[(i + 1) % P.length], m = Math.hypot(c - a, d - b);
    if (m < 1e-9) continue;
    let nx = (d - b) / m, ny = (a - c) / m;
    if (nx * (B.x - A.x) + ny * (B.y - A.y) < 0) { nx = -nx; ny = -ny; }
    let hi = -1e9, lo = 1e9;
    for (const [x, y] of A.q) hi = Math.max(hi, x * nx + y * ny);
    for (const [x, y] of B.q) lo = Math.min(lo, x * nx + y * ny);
    if (hi - lo < best[0]) best = [hi - lo, nx, ny];
  }
  return best;
}
const deepest = (P, Q) => { let b = [-1e9]; for (const A of P) for (const B of Q) { const e = overlap(A, B); if (e[0] > b[0]) b = [...e, A]; } return b; };
const size = p => Math.hypot(p.w, p.d) / 2;
function gaps(all, stay) {
  const P = all.map(p => pieces(p, 0)); let near = 1e9, wall = 1e9, gate = 1e9;
  all.forEach((p, i) => {
    for (const { q } of P[i]) for (const [x, y] of q) wall = Math.min(wall, x, y, L - x, W - y);
    gate = Math.min(gate, -deepest(P[i], stay)[0]);
    for (let j = i + 1; j < all.length; j++) if (Math.hypot(p.x - all[j].x, p.y - all[j].y) < size(p) + size(all[j]) + .1) near = Math.min(near, -deepest(P[i], P[j])[0]);
  });
  return { near, wall, gate };
}
const zones = f => CLEAR.map(([a, b, d]) => ring([[a, -1], [b, -1], [b, d * f], [a, d * f]]));
function settle(rows) {
  const all = rows.map(([x, y, t, w, d, h, pose]) => ({ x, y, t: t / 57.29578, w, d, h, pose, x0: x, y0: y })), n = all.length;
  for (const wide of [.04, .03, .022, .016]) {                     // the widest gap that everyone can have
    let round = 0, worst = 1;
    for (; round < 6000; round++) {
      const stay = zones(Math.min(1, round / 1500)), P = all.map(p => pieces(p, wide)), F = all.map(() => [0, 0, 0]);
      worst = 0;
      const push = (i, d, nx, ny, A, sign) => {                    // away from the contact, with a little turning
        const p = all[i], k = A.q.reduce((m, a) => { const v = sign * (a[0] * nx + a[1] * ny); return v > m[0] ? [v, a] : m; }, [-1e9])[1];
        F[i][0] -= sign * d * nx; F[i][1] -= sign * d * ny;
        F[i][2] -= sign * d * ((k[0] - p.x) * ny - (k[1] - p.y) * nx) / size(p) ** 2;
        worst = Math.max(worst, d);
      };
      for (let i = 0; i < n; i++) {
        for (let j = i + 1; j < n; j++) {
          const p = all[i], q = all[j];
          if (Math.hypot(p.x - q.x, p.y - q.y) > size(p) + size(q) + wide) continue;
          const [d, nx, ny, A] = deepest(P[i], P[j]);
          if (d <= 0) continue;
          const B = P[j].reduce((m, b) => { const e = overlap(A, b)[0]; return e > m[0] ? [e, b] : m; }, [-1e9])[1];
          push(i, d / 2, nx, ny, A, 1); push(j, d / 2, nx, ny, B, -1);
        }
        const [d, nx, ny, A] = deepest(P[i], stay);
        if (d > 0) push(i, d, nx, ny, A, 1);
        let l = 0, r = 0, b = 0, t = 0;
        for (const { q } of P[i]) for (const [x, y] of q) { l = Math.max(l, .008 - x); r = Math.max(r, x - L + .008); b = Math.max(b, .008 - y); t = Math.max(t, y - W + .008); }
        F[i][0] += l - r; F[i][1] += b - t; worst = Math.max(worst, l, r, b, t);
      }
      all.forEach((p, i) => { p.x += F[i][0]; p.y += F[i][1]; p.t += F[i][2]; });
      if (round > 1500 && worst < .003) break;
    }
    const g = gaps(all, zones(1)), moved = all.map(p => Math.hypot(p.x - p.x0, p.y - p.y0)), ok = g.near > .005 && g.wall > .002 && g.gate > -.002;
    console.log(ok ? 'clear' : 'NOT clear', n, 'people, wanted gap', wide, 'rounds', round, 'smallest gap', g.near.toFixed(3), 'wall', g.wall.toFixed(3), 'gate', g.gate.toFixed(3), 'moved over 5 cm', moved.filter(m => m > .05).length, 'at most', Math.max(...moved).toFixed(2));
    if (ok) return all.map(p => [+p.x.toFixed(3), +p.y.toFixed(3), +(((p.t * 57.29578) % 360 + 360) % 360).toFixed(1), p.w, p.d, p.h, p.pose]);
  }
  throw Error('no clear layout for ' + n);
}
const out = { note: 'Larger room, 25.6 by 4.7 m, from its corner at x 14.75, y 22.7 of the castle model. Made by elmina/holding_room.mjs from simulation/simulation-site.json.', people: {} };
for (const n of [400, 300, 500]) { out.people[n] = settle(data.spread.middle[n].people.men); writeFileSync(new URL('../web/room.json', import.meta.url), JSON.stringify(out)); }
