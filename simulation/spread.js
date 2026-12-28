// Spreads people over the free floor of a room when it is not full. Everyone keeps their body size; nobody overlaps, nobody leaves the room.
// avoid(x, y, half width) may give how far a person stands inside a part of the floor to be kept clear.
// people: [x, y, turn in degrees, width, depth, height], metres. Starts from the packed layout and lets each person step away from the closest neighbours.
export function spread(people, L, W, round, rounds = 90, avoid = null) {
  let seed = 7;
  const rnd = () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const n = people.length, P = people.map(p => { const t = p[2] / 57.29578; return { x: p[0], y: p[1], c: Math.cos(t), s: Math.sin(t), a: p[3] / 2, b: p[4] / 2 }; });
  if (n < 2) return people;
  const reach = (p, x, y) => {                                      // how far a body extends in the direction x, y
    const u = Math.abs(x * p.c + y * p.s), v = Math.abs(-x * p.s + y * p.c);
    return round ? Math.hypot(u * p.a, v * p.b) : u * p.a + v * p.b;
  };
  const gap = (p, q, x, y) => {                                     // free distance between two bodies: the widest strip that separates them
    const d = Math.hypot(x, y) || 1e-6;
    let g = d - reach(p, x / d, y / d) - reach(q, x / d, y / d);
    if (g < .6) for (const [i, j] of round ? [[x / p.a ** 2, y / p.a ** 2]] : [[p.c, p.s], [-p.s, p.c], [q.c, q.s], [-q.s, q.c]]) {
      const m = Math.hypot(i, j), e = i / m, f = j / m;
      g = Math.max(g, Math.abs(x * e + y * f) - reach(p, e, f) - reach(q, e, f));
    }
    return g;
  };
  const each = Math.sqrt(L * W / n), size = Math.max(...P.map(p => 2 * Math.max(p.a, p.b))), far = size + Math.max(.5, each), soft = Math.max(.05, .3 * each);
  const nx = Math.max(1, Math.floor(L / far)), ny = Math.max(1, Math.floor(W / far)), cells = Array.from({ length: nx * ny }, () => new Set());
  const col = x => Math.min(nx - 1, Math.max(0, Math.floor(x / L * nx))), row = y => Math.min(ny - 1, Math.max(0, Math.floor(y / W * ny)));
  P.forEach(p => { p.wx = reach(p, 1, 0); p.wy = reach(p, 0, 1); cells[col(p.x) + nx * row(p.y)].add(p); });
  const push = g => g < 0 ? 40 - 400 * g : Math.exp(-g / soft);
  const cost = (p, x, y) => {
    let e = avoid ? 1000 * Math.max(0, avoid(x, y, p.a)) : 0;
    for (const g of [x - p.wx, L - x - p.wx, y - p.wy, W - y - p.wy]) { if (g < -1e-6) return Infinity; e += .5 * Math.exp(-g / (soft * .6)); }
    const c = col(x), r = row(y);
    for (let j = Math.max(0, r - 1); j <= Math.min(ny - 1, r + 1); j++) for (let i = Math.max(0, c - 1); i <= Math.min(nx - 1, c + 1); i++)
      for (const q of cells[i + nx * j]) if (q !== p && Math.abs(q.x - x) < far && Math.abs(q.y - y) < far) e += push(gap(p, q, x - q.x, y - q.y));
    return e;
  };
  for (let k = 0; k < rounds; k++) {
    const step = each * (.9 * (1 - k / rounds) ** 1.5 + .04);
    for (const p of P) {
      const a = rnd() * 6.2832, x = p.x + Math.cos(a) * step * rnd(), y = p.y + Math.sin(a) * step * rnd();
      if (cost(p, x, y) < cost(p, p.x, p.y)) { cells[col(p.x) + nx * row(p.y)].delete(p); p.x = x; p.y = y; cells[col(x) + nx * row(y)].add(p); }
    }
  }
  return people.map((p, i) => [P[i].x, P[i].y, ...p.slice(2)]);
}
