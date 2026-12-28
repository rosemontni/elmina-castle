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
