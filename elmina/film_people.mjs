// The people in the holding room of the castle film, as [x, y, turn, width, depth, height] in metres from the room's corner. Called by film.py.
import { readFileSync, writeFileSync } from 'node:fs';
import { spread } from '../simulation/spread.js';
const [out, share, pose, size, ...at] = process.argv.slice(2), [sx, sy, gx, gy, x0, y0] = at.map(Number);
const data = JSON.parse(readFileSync(new URL('../simulation/simulation-site.json', import.meta.url)));
const clear = (x, y, r) => {                                       // the camera's way in and place, and the sweep of the two gate leaves
  const a = x0 + x, b = y0 + y, near = r + .38 - Math.hypot(a - sx, b - sy);
  const gate = Math.min(r + .8 - Math.abs(a - gx), y0 + 1.25 + r - b);
  return Math.max(near, gate);
};
const people = spread(data.people[size][pose].men.slice(0, +share), ...data.rooms[size].men, pose === 'stand', 160, clear);
console.log('in the way', people.filter(p => clear(p[0], p[1], p[3] / 2) > 0).length);
writeFileSync(out, JSON.stringify(people));
