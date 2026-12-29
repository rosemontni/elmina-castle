// Stone courses under the paint, for the browser. Same pattern as model/stonework.py: change both together.
// Heights are in model units; the shader turns their slope into the surface normal, so real light finds the joints.
export const SCULPTURE = { course: .47, length: 1.25, shift: .13, wobble: .010, width: .0055, depth: .0024, ridge: .0022, block: 0, lumps: .0011, keep: .57, upright: .15, dark: .35, wear: 0 };
export const CASTLE = { course: .078, length: .17, shift: 0, wobble: .005, width: .0048, depth: .0034, ridge: 0, block: .0022, lumps: .0022, keep: .36, upright: 1, dark: .35, wear: 1 };

const f = x => Number(x).toFixed(5);
const glsl = p => `
varying vec3 vStone;
float sH(vec2 q){ return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }
float sH3(vec3 q){ return fract(sin(dot(q, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float sN(vec3 q){ vec3 i = floor(q), t = fract(q); t = t * t * (3. - 2. * t);
  return mix(mix(mix(sH3(i), sH3(i + vec3(1,0,0)), t.x), mix(sH3(i + vec3(0,1,0)), sH3(i + vec3(1,1,0)), t.x), t.y),
             mix(mix(sH3(i + vec3(0,0,1)), sH3(i + vec3(1,0,1)), t.x), mix(sH3(i + vec3(0,1,1)), sH3(i + vec3(1,1,1)), t.x), t.y), t.z); }
float sF(vec3 q){ return sN(q) * .6 + sN(q * 2.1 + 3.7) * .28 + sN(q * 4.3 + 9.1) * .12; }
vec2 stone(vec3 w, vec3 n, float px){                       // x: height, y: open joint
  float unit = ${f(p.course / .47)};
  float along = abs(n.x) > abs(n.z) ? w.z : w.x;
  float z = w.y + ${f(p.shift)} + (sF(w * 3. / unit) - .5) * ${f(p.wobble * 4)};
  float u = along + (sF(w * 4. / unit + 5.) - .5) * ${f(p.wobble * 3)};
  float r = floor(z / ${f(p.course)});
  float dz = (.5 - abs(fract(z / ${f(p.course)}) - .5)) * ${f(p.course)};
  float x = u / ${f(p.length)} + r * .5 + sH(vec2(r, 0.)) * .45;
  float du = (.5 - abs(fract(x) - .5)) * ${f(p.length)} + step(${f(p.upright)}, sH(vec2(r + 7.3, floor(x + .5))));
  float d = min(dz, du), width = max(${f(p.width)}, px * .8);
  float shown = clamp((sF(w * 2.6 / unit + 11.) - ${f(p.keep)}) * 9., .12, 1.) * step(abs(n.y), .6);
  float crack = smoothstep(0., 1., 1. - d / width) * shown * ${f(p.width)} / width;
  float h = -crack * ${f(p.depth)} * width / ${f(p.width)};
  h += max(0., 1. - abs(d - width * 2.2) / (width * 1.8)) * step(.60, sN(w * 6.)) * step(abs(n.y), .6) * ${f(p.ridge)};
  h += sH(vec2(r, floor(x) + .37)) * ${f(p.block)} * step(abs(n.y), .6);
  h += sF(w * 3.4 / unit) * ${f(p.lumps * 3)} + sN(w * vec3(15., 45., 15.) / unit) * ${f(p.lumps * .35)} * clamp(1. - px * 20. / unit, 0., 1.);
  return vec2(h, crack);
}`;

export function addStone(material, p) {
  material.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vStone;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvStone = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + glsl(p))
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 dx = dFdx(vStone), dy = dFdy(vStone), flat3 = normalize(cross(dx, dy));
  float px = max(length(dx), length(dy)), e = max(${f(p.width * .35)}, px * .7);
  vec3 t = normalize(abs(flat3.y) > .9 ? cross(flat3, vec3(1,0,0)) : cross(flat3, vec3(0,1,0))), b = cross(flat3, t);
  vec2 a = stone(vStone, flat3, px);
  float gt = (stone(vStone + t * e, flat3, px).x - a.x) / e, gb = (stone(vStone + b * e, flat3, px).x - a.x) / e;
  vec3 g = (t * gt + b * gb) * clamp(1.4 - px * ${f(1.2 / p.course)}, 0., 1.);
  normal = normalize(normal - (viewMatrix * vec4(g, 0.)).xyz);
  diffuseColor.rgb *= 1. - a.y * ${f(p.dark)};
  ${p.wear ? `float worn = smoothstep(.60, .70, sF(vStone * 2.3 + 20.)) * step(abs(flat3.y), .6);
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.34, .29, .23) * (.8 + .4 * sN(vStone * 40.)) * (1. - a.y * .5), worn * .75);` : ''}
}`);
  };
  material.customProgramCacheKey = () => 'stone' + p.course;
  return material;
}

// Real stone floors of the castle. Same sizes and tones as GROUND in elmina/finishes.py: change both together.
export const GROUND = {
  FLAGS: { size: [.40, .62], joint: .030, tones: [[.105, .098, .088], [.25, .225, .185]], fill: [.27, .24, .195], spread: .68 },
  SETTS: { size: [.24, .30], joint: .026, tones: [[.15, .13, .105], [.29, .255, .205]], fill: [.30, .25, .185], spread: .70 },
  CELL: { size: [.30, .36], joint: .034, tones: [[.055, .046, .038], [.135, .115, .094]], fill: [.36, .32, .255], spread: .14 },
  PEBBLES: { size: [.07, .11], joint: .012, tones: [[.045, .040, .026], [.17, .145, .075]], fill: [.05, .045, .035], spread: .45 },
  SCREED: null };
const v3 = c => `vec3(${c.map(f).join(',')})`;
export function addGround(material, p) {
  const pattern = p ? `
vec3 cellOf(vec2 q, out float edge){                        // nearest stone, and the distance to its edge
  vec2 n = floor(q), t = fract(q), near, own; float best = 9.; edge = 9.;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(i, j), o = vec2(sH(n + g), sH(n + g + 57.3)) * .82 + .09 + g - t;
    float d = dot(o, o); if (d < best) { best = d; near = o; own = g; } }
  for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { vec2 g = own + vec2(i, j), o = vec2(sH(n + g), sH(n + g + 57.3)) * .82 + .09 + g - t;
    if (dot(near - o, near - o) > 1e-5) edge = min(edge, dot(.5 * (near + o), normalize(o - near))); }
  vec2 id = n + own; return vec3(sH(id + 3.1), sH(id + 11.7), sH(id + 23.9)); }
vec4 ground(vec3 w, float px, out vec3 color){              // w in metres; x: height in metres, y: stone or joint
  vec3 at = vec3(w.x, -w.z, 0.);
  vec2 bend = vec2(sF(at * .8), sF(at * .8 + 31.)) * .5 + vec2(sF(at * 2.6 + 7.), sF(at * 2.6 + 19.)) * vec2(${f((p.size[0]) * .8)}, ${f((p.size[1]) * .8)}) + vec2(sF(at * 9. + 3.), sF(at * 9. + 13.)) * .10;
  float edge; vec3 r = cellOf((at.xy + bend) / vec2(${f(p.size[0])}, ${f(p.size[1])}), edge);
  float sand = smoothstep(.42, .68, sF(at * .9 + 41.)), away = edge * ${f(Math.sqrt(p.size[0] * p.size[1]))};
  float wide = ${f(p.joint * .5)} + max(sand + ${f(p.spread - .5)}, 0.) * (.3 + r.y) * ${f(Math.sqrt(p.size[0] * p.size[1]) * .34)};
  float s = smoothstep(wide, wide + max(${f(p.joint > .02 ? .035 : .012)}, px), away);
  vec3 stoneTone = mix(${v3(p.tones[0])}, ${v3(p.tones[1])}, clamp(r.x * .62 + (sF(at * 5.) - .3) * .95, 0., 1.));
  stoneTone = mix(stoneTone, vec3(.22, .13, .085), step(.86, r.z) * .35);
  color = mix(${v3(p.fill)} * mix(.62, 1., sN(at * 14.)), stoneTone, s);
  color = mix(color, vec3(.062, .062, .050), smoothstep(.46, .72, sF(at * .55 + 5.)) * .55);
  return vec4(s * (${f(p.joint > .02 ? .014 : .008)} + r.y * .012 + sN(at * 7.) * .012) + sN(at * 60.) * .0022 * clamp(1.5 - px * 60., 0., 1.), s, 0., 0.); }` : `
vec4 ground(vec3 w, float px, out vec3 color){
  vec3 at = vec3(w.x, -w.z, 0.);
  color = mix(vec3(.10, .095, .083), vec3(.31, .29, .255), smoothstep(.3, .7, sF(at * .5) * .6 + sF(at * 2.1) * .4));
  return vec4(sN(at * 10.) * .002, 1., 0., 0.); }`;
  material.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vStone;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvStone = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + glsl(CASTLE) + pattern)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 w = vStone * 7., c, no; float px = max(length(dFdx(w)), length(dFdy(w))), e = max(.006, px * .7);
  if (abs(normalize(cross(dFdx(w), dFdy(w))).y) > .9) {
    float a = ground(w, px, c).x, gx = (ground(w + vec3(e, 0., 0.), px, no).x - a) / e, gz = (ground(w + vec3(0., 0., e), px, no).x - a) / e;
    vec3 g = vec3(gx, 0., gz) * clamp(1.4 - px * 9., 0., 1.);
    normal = normalize(normal - (viewMatrix * vec4(g, 0.)).xyz);
    diffuseColor.rgb = c; } }`);
  };
  material.customProgramCacheKey = () => 'ground' + (p ? p.size[0] : 0);
  return material;
}

// Roof paint of the sculpture: dull, thick and lumpy, red shifting to orange clay. Same idea as clay() in model/materials.py.
export function addClay(material) {
  material.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vStone;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvStone = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + glsl(SCULPTURE) + `
float lump(vec3 w, float px){ return sF(w * 14.) * .0075 + sN(w * 60.) * .0016 * clamp(1.6 - px * 90., 0., 1.); }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 dx = dFdx(vStone), dy = dFdy(vStone), flat3 = normalize(cross(dx, dy));
  float px = max(length(dx), length(dy)), e = max(.004, px * .7), a = lump(vStone, px);
  vec3 t = normalize(abs(flat3.y) > .9 ? cross(flat3, vec3(1,0,0)) : cross(flat3, vec3(0,1,0))), b = cross(flat3, t);
  vec3 g = t * (lump(vStone + t * e, px) - a) / e + b * (lump(vStone + b * e, px) - a) / e;
  normal = normalize(normal - (viewMatrix * vec4(g, 0.)).xyz);
  diffuseColor.rgb *= mix(vec3(.66, .62, .66), vec3(.90, .92, .86), smoothstep(.38, .66, sF(vStone * 4.)));
}`);
  };
  material.customProgramCacheKey = () => 'clay';
  return material;
}

// Sand, grass and water round the castle, after land() and water() in elmina/render.py. Seen from afar, so colour only.
const noise = `
varying vec3 vPlace; varying float vDepth;
float lH(vec3 q){ return fract(sin(dot(q, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float lN(vec3 q){ vec3 i = floor(q), t = fract(q); t = t * t * (3. - 2. * t);
  return mix(mix(mix(lH(i), lH(i + vec3(1,0,0)), t.x), mix(lH(i + vec3(0,1,0)), lH(i + vec3(1,1,0)), t.x), t.y),
             mix(mix(lH(i + vec3(0,0,1)), lH(i + vec3(1,0,1)), t.x), mix(lH(i + vec3(0,1,1)), lH(i + vec3(1,1,1)), t.x), t.y), t.z); }
float lF(vec3 q){ return lN(q) * .52 + lN(q * 2.03 + 3.7) * .27 + lN(q * 4.1 + 9.1) * .14 + lN(q * 8.3 + 1.3) * .07; }`;
export const wear = { value: .92 };                                      // 0 for the bare castle: the paths belong to the furnishings
export function addLand(material, sea, water, worn) {                     // sea: level in model units
  material.onBeforeCompile = s => {
    if (!water) { s.uniforms.worn = { value: worn }; s.uniforms.wear = wear; }
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPlace; varying float vDepth;' + (water ? '\nattribute float depth;' : ''))
      .replace('#include <project_vertex>', `#include <project_vertex>\nvPlace = (modelMatrix * vec4(transformed, 1.)).xyz; vDepth = ${water ? 'depth' : '0.'};`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + noise + (water ? '' : 'uniform sampler2D worn; uniform float wear;\n')).replace('#include <color_fragment>', water ? `
{ float d = clamp(vDepth / 5., 0., 1.), fine = 1. - smoothstep(30., 90., length(vPlace - cameraPosition));
  vec3 c = d < .35 ? mix(vec3(.20, .24, .16), vec3(.045, .15, .145), d / .35) : mix(vec3(.045, .15, .145), vec3(.012, .060, .085), (d - .35) / .65);
  float open = clamp(smoothstep(7.9, 11.1, vPlace.x) + smoothstep(8.9, 12.6, -vPlace.z), 0., 1.);
  float foam = clamp(1.25 * (1. - d / .6), 0., 1.25) * open * lF(vPlace * vec3(5., 1., 5.));
  float slant = 1. - abs(normalize(cameraPosition - vPlace).y);
  c = mix(c, vec3(.42, .52, .60), pow(slant, 5.) * .75) * (1. + (lF(vPlace * vec3(2.2, 1., 3.4) + 5.) - .5) * .5 * fine);
  diffuseColor.rgb = mix(c, vec3(.82, .85, .83), smoothstep(.40, .60, foam)); }` : `
{ float up = smoothstep(1., 3.2, (vPlace.y - ${f(sea)}) * 7.), near = 1. - smoothstep(25., 80., length(vPlace - cameraPosition));
  float mid = smoothstep(.40, .64, lF(vPlace * 2.6 + 3.));
  vec3 c = mix(mix(vec3(.44, .32, .19), vec3(.300, .225, .115), mid * up), vec3(.165, .160, .062), smoothstep(.46, .58, up * lF(vPlace * .9)));
  vec2 at = (vec2(vPlace.x, -vPlace.z) * 7. + 430.) / vec2(540., 560.);      // worn ground of web/paths.png; its place comes from elmina/life.py
  float in4 = step(0., at.x) * step(at.x, 1.) * step(0., at.y) * step(at.y, 1.);
  c = mix(c, mix(vec3(.330, .200, .112), vec3(.235, .135, .073), mid), in4 * texture2D(worn, at).r * wear);
  c *= .82 + .36 * mix(.5, lF(vPlace * 9.), near) ;
  diffuseColor.rgb = c * mix(.62, 1., smoothstep(.0, .5, (vPlace.y - ${f(sea)}) * 7.)); }`);
  };
  material.customProgramCacheKey = () => water ? 'water' : 'land';
  return material;
}
