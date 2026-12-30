// Puts paper/paper.md into index.html between the two paper marks. Run from the repository root: node paper/build.js
const fs = require('fs');
const PICTURES = {  // current renders on the site stand in for the files named in the text
  'sculpture-model.jpg': ['site/sculpture-night.jpg', 2000, 1250], 'castle-model.jpg': ['site/castle-above.jpg?v=3', 2400, 1500],
  'figure-map.svg': ['paper/figure-map.svg', 780, 949],
  'figure-ship-and-rooms.svg': ['paper/figure-ship-and-rooms.svg?v=2', 760, 1004], 'figure-threshold.svg': ['paper/figure-threshold.svg', 750, 426], 'figure-3-rooms.svg': ['paper/figure-3-rooms.svg?v=2', 780, 730], 'figure-rooms-by-number.svg': ['paper/figure-rooms-by-number.svg', 760, 482],
  'figure-capacity.svg': ['paper/figure-capacity.svg', 760, 600], 'figure-brookes.svg': ['paper/figure-brookes.svg', 740, 673],
  'figure-postures.svg': ['paper/figure-postures.svg', 870, 312], 'figure-largest-room.svg': ['paper/figure-largest-room.svg', 760, 666] };
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const inline = s => esc(s).replace(/\[((?:[^\[\]])+)\]\((https?:[^)\s]+)\)/g, '<a href="$2">$1</a>')
  .replace(/(^|\s)(https:\/\/[^\s<]+)/g, '$1<a href="$2">$2</a>')
  .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\*(.+?)\*/g, '<em>$1</em>');
const slug = s => 'paper-' + s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const blocks = fs.readFileSync('paper/paper.md', 'utf8').replace(/\r\n/g, '\n').trim().split(/\n{2,}/);
const out = [], parts = [];
for (let i = 0; i < blocks.length; i++) {
  const b = blocks[i], lines = b.split('\n'), head = /^(#+) (.+)$/.exec(b), pic = /^!\[(.*)\]\((.+)\)$/.exec(b);
  if (head) {
    const level = head[1].length;
    if (level === 1) continue;                                      // the page already carries the title
    if (level === 2) parts.push([slug(head[2]), head[2]]);
    out.push(level === 2 ? `<h3 id="${slug(head[2])}">${inline(head[2])}</h3>` : `<h4 id="${slug(head[2])}">${inline(head[2])}</h4>`);
  } else if (pic) {
    const [src, w, h] = PICTURES[pic[2]], cap = /^\*(Figure[\s\S]+)\*$/.exec(blocks[i + 1] || '');
    if (cap) i++;
    out.push(`<figure${src.includes('.svg') ? ' class="chart"' : ''}><img loading="lazy" width="${w}" height="${h}" src="${src}" alt="${esc(pic[1])}">${cap ? `<figcaption>${inline(cap[1])}</figcaption>` : ''}</figure>`);
  } else if (lines[0].startsWith('|')) {
    const rows = lines.filter((_, k) => k !== 1).map(l => l.slice(1, -1).split('|').map(c => inline(c.trim())));
    out.push('<div class="scroll"><table>\n' + rows.map((r, k) => '<tr>' + r.map((c, n) => k ? `<td data-l="${rows[0][n]}">${c}</td>` : `<th>${c}</th>`).join('') + '</tr>').join('\n') + '\n</table></div>');
  } else if (/^- /.test(b)) out.push('<ul>\n' + lines.map(l => `<li>${inline(l.slice(2))}</li>`).join('\n') + '\n</ul>');
  else if (/^\d+\. /.test(b)) out.push('<ol>\n' + lines.map(l => `<li>${inline(l.replace(/^\d+\. /, ''))}</li>`).join('\n') + '\n</ol>');
  else if (/^\*Table \d+\. [\s\S]+\*$/.test(b)) out.push(`<p class="caption">${inline(b.slice(1, -1).replace(/\n/g, ' '))}</p>`);
  else out.push(`<p>${inline(b.replace(/\n/g, ' '))}</p>`);
}
const size = f => Math.round(fs.statSync('paper/' + f).size / 1024);
const html = `<!-- paper: start -->
<section id="paper"><div class="wrap">
<div class="sheet"><div><h2>The paper</h2>
<p>Lagostim Gomes et al.<br>30 December 2026<br><a href="https://doi.org/10.5281/zenodo.25777907">https://doi.org/10.5281/zenodo.25777907</a></p></div>
<div class="gets"><a class="get" href="paper/inside-elmina-castle.pdf" download>Download the PDF <span>${size('inside-elmina-castle.pdf')} KB</span></a><a class="get" href="paper/supplement.pdf" download>Supplement with method and tables <span>${size('supplement.pdf')} KB</span></a></div></div>
<p class="parts">${parts.map(([id, t]) => `<a href="#${id}">${esc(t)}</a>`).join(' ')}</p>
<div class="text">
${out.join('\n')}
</div>
<p><strong>To cite this paper:</strong> Lagostim Gomes et al. (2026). <em>Inside Elmina Castle: A Simulation of the Rooms Where Captives Were Held</em>. <a href="https://doi.org/10.5281/zenodo.25777907">https://doi.org/10.5281/zenodo.25777907</a></p>
</div></section>
<!-- paper: end -->`;
let page = fs.readFileSync('index.html', 'utf8').replace(/\r\n/g, '\n');
const a = page.indexOf('<!-- paper: start -->'), z = page.indexOf('<!-- paper: end -->');
if (a < 0 || z < a) throw Error('paper marks not found in index.html');
fs.writeFileSync('index.html', page.slice(0, a) + html + page.slice(z + '<!-- paper: end -->'.length));
console.log(blocks.length, 'blocks', parts.length, 'parts');
