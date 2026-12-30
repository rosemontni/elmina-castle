-- Turns paper.md or supplement.md into the body of a LaTeX article. Numbers in the text are checked against LaTeX's own in build.sh.
local stringify = pandoc.utils.stringify
local function tex(inl) return (pandoc.write(pandoc.Pandoc({pandoc.Plain(inl)}), 'latex'):gsub('%s+$', '')) end
local raw = function(s) return pandoc.RawBlock('latex', s) end
local size, wide = {}, {}
local function fig(s, w, o) size[s] = o; wide[s] = w end
fig('sculpture-model.jpg', false, 'width=\\linewidth'); fig('castle-model.jpg', true, 'width=\\linewidth'); fig('figure-map.svg', false, 'width=\\linewidth')
fig('figure-3-rooms.svg', true, 'width=.62\\linewidth'); fig('figure-postures.svg', true, 'width=.80\\linewidth'); fig('figure-rooms-by-number.svg', true, 'width=.82\\linewidth')
fig('figure-threshold.svg', true, 'width=.72\\linewidth'); fig('figure-ship-and-rooms.svg', true, 'height=.60\\textheight')
fig('figure-capacity.svg', false, 'width=.88\\linewidth'); fig('figure-largest-room.svg', false, 'width=\\linewidth'); fig('figure-brookes.svg', false, 'width=.92\\linewidth')
local supp = false
local inrefs = false
local function strip(inl, n)            -- drop the first n words and the spaces after them
  local i = 1
  while n > 0 do if inl[i].t == 'Space' or inl[i].t == 'SoftBreak' then n = n - 1 end; i = i + 1 end
  local o = pandoc.List(); for k = i, #inl do o:insert(inl[k]) end; return o
end
local function caption(p)               -- *Figure 3. text* -> kind, number, inlines
  if not p or p.t ~= 'Para' or #p.content ~= 1 or p.content[1].t ~= 'Emph' then return end
  local c = p.content[1].content; local k, n = stringify(c):match('^(%a+) (S?%d+)%.')
  if k == 'Figure' or k == 'Table' then return k, n, strip(c, 2) end
end
local function cells(row) local o = {}; for _, c in ipairs(row.cells) do o[#o+1] = c.contents[1] and c.contents[1].content or pandoc.List() end; return o end
local units
local function tab(t, cap)
  local head, rows = cells(t.head.rows[1]), {}
  for _, r in ipairs(t.bodies[1].body) do rows[#rows+1] = cells(r) end
  local n, len, num, sum = #head, {}, {}, 0
  for c = 1, n do
    local m, tot, isnum = 0, 0, c > 1
    for _, r in ipairs(rows) do local s = stringify(r[c]); local l = utf8.len(s); m = math.max(m, l); tot = tot + l; if l > 22 or not s:match('^[%d≈]') then isnum = false end end
    local longest = 0; for w in stringify(head[c]):gmatch('%S+') do longest = math.max(longest, utf8.len(w)) end
    num[c] = isnum; len[c] = math.max(longest + 1, isnum and math.max(m + 2, 8, utf8.len(stringify(head[c])) / 2) or math.min(math.max(m, 10, utf8.len(stringify(head[c])) / 2.6), 14 + 1.8 * math.sqrt(tot / #rows) + tot / #rows * .25)); sum = sum + len[c]
  end
  if sum > 74 then                      -- too wide: only the wide text columns give way
    local pool = 0; for c = 1, n do local m = c == 1 and 21 or 13; if not num[c] and len[c] > m then pool = pool + len[c] - m end end
    if pool > 0 then local f = math.min(1, (sum - 74) / pool); for c = 1, n do local m = c == 1 and 21 or 13; if not num[c] and len[c] > m then local d = (len[c] - m) * f; len[c] = len[c] - d; sum = sum - d end end end
  end
  local full = sum > 62 or (cap and not supp); local tight = sum > 79; local spec = {}
  for c = 1, n do
    local w = string.format('\\dimexpr %.4f\\linewidth-%.4f\\tabcolsep\\relax', full and len[c] / sum or len[c] / 74, 2 * (n - 1) / n)
    spec[c] = (num[c] and '>{\\centering\\arraybackslash}p{' or '>{\\raggedright\\arraybackslash}p{') .. w .. '}'
  end
  local function line(r) local o = {}; for c = 1, n do o[c] = tex(units(pandoc.Inlines(r[c]))) end; return table.concat(o, ' & ') .. ' \\\\\n' end
  local hd = '\\toprule\n'; do local o = {}; for c = 1, n do o[c] = '\\bfseries ' .. tex(units(pandoc.Inlines(head[c]))) end; hd = hd .. table.concat(o, ' & ') .. ' \\\\\n\\midrule\n' end
  local b = {}; for i, r in ipairs(rows) do b[i] = line(r) end
  local body = table.concat(b, '\\addlinespace[1.5pt]\n'); local cs = '{@{}' .. table.concat(spec) .. '@{}}\n'
  if #rows > 9 and not cap then return raw('{\\tablefont\\begin{longtable}' .. cs .. hd .. '\\endhead\n\\bottomrule\\endlastfoot\n' .. body .. '\\end{longtable}}') end
  local core = (tight and '\\tablefont\\footnotesize\\setlength{\\tabcolsep}{3.5pt}' or '\\tablefont') .. '\\begin{tabular}' .. cs .. hd .. body .. '\\bottomrule\\end{tabular}'
  local st = (cap and not supp and sum > 45) and '*' or ''
  if cap then return raw('\\begin{table' .. st .. '}[tbp]\\centering\\caption{' .. cap[2] .. '}\\label{table:' .. cap[1] .. '}\n' .. core .. '\\end{table' .. st .. '}') end
  return raw('\\begin{center}' .. core .. '\\end{center}')
end
local function refs(inl)                -- "section 5.2" and "Figure 3" become links inside the document
  local o = pandoc.List(); local i = 1
  while i <= #inl do
    local a, s, b = inl[i], inl[i+1], inl[i+2]; local done = false
    if a.t == 'Str' and s and (s.t == 'Space' or s.t == 'SoftBreak') and b and b.t == 'Str' then
      local pre, w = a.text:match('^(%(?)(%a+)$'); local num, post = b.text:match('^(S?%d+%.?%d*)(.*)$')
      if num then local d = num:match('^(.-)%.$'); if d then num = d; post = '.' .. post end end
      local kind = w and ({section='sec', Section='sec', Figure='figure', Table='table'})[w]
      local after = stringify({inl[i+3] or pandoc.Str(''), inl[i+4] or pandoc.Str(''), inl[i+5] or pandoc.Str('')})
      if kind and num and LABELS[kind .. ':' .. num] and not after:match('^ of the paper') and not after:match('^ of an') then
        o:insert(pandoc.RawInline('latex', pre .. '\\hyperref[' .. kind .. ':' .. num .. ']{' .. (w == 'Figure' and 'Fig.' or w) .. '~' .. num .. '}')); o:insert(pandoc.Str(post)); i = i + 3; done = true
      elseif kind and num then o:insert(pandoc.RawInline('latex', pre .. (w == 'Figure' and 'Fig.' or w) .. '~' .. num)); o:insert(pandoc.Str(post)); i = i + 3; done = true end
    end
    if not done then o:insert(a); i = i + 1 end
  end
  return o
end
units = function(inl)               -- no line break between a number and its unit
  local U = {['m²']=1, m=1, cm=1, mm=1, km=1, percent=1, litres=1, guilders=1}
  for i = 2, #inl - 1 do
    if inl[i].t == 'Space' and inl[i-1].t == 'Str' and inl[i-1].text:match('%d$') and inl[i+1].t == 'Str' and U[inl[i+1].text:gsub('[%.,;%)]+$', '')] then inl[i] = pandoc.RawInline('latex', '~') end
  end
  return inl
end
function Pandoc(d)
  supp = stringify(d.blocks[1]):match('^Supplement') and true or false
  LABELS = {}
  for _, b in ipairs(d.blocks) do
    if b.t == 'Header' then local n = stringify(b):match('^(S?%d[%d%.]*) '); if n then LABELS['sec:' .. n:gsub('%.$', '')] = true end end
    local k, n = caption(b); if k then LABELS[(k == 'Figure' and 'figure:' or 'table:') .. n] = true end
  end
  local title, abstract, out, i = '', {}, pandoc.List(), 1; local bl = d.blocks
  local fix = {Inlines = function(x) return refs(units(x)) end}
  local past = false
  for k, b in ipairs(bl) do if b.t == 'Header' and stringify(b) == 'References' then past = true end; if not (past and b.t == 'BulletList') and b.t ~= 'Table' and b.t ~= 'Header' and not caption(b) then bl[k] = b:walk(fix) end end
  local plain = caption; local caption = function(p) local k, n, c = plain(p); if k then return k, n, refs(units(pandoc.Inlines(c))) end end
  while i <= #bl do
    local b = bl[i]
    if b.t == 'Header' then
      local s = stringify(b)
      if b.level == 1 then title = b.content
      elseif s == 'Abstract' then i = i + 1; while bl[i].t ~= 'Header' do abstract[#abstract+1] = bl[i]; i = i + 1 end; i = i - 1
      else
        local n = s:match('^(S?%d[%d%.]*) '); local c = n and strip(b.content, 1) or b.content; inrefs = s == 'References'
        local cmd = ({[2]='section', [3]='subsection', [4]='subsection'})[b.level]
        if n then n = n:gsub('%.$', ''); out:insert(raw('\\' .. cmd .. '{' .. tex(c) .. '}\\label{sec:' .. n .. '}\\checknumber{' .. n .. '}{\\the' .. cmd .. '}'))
        else out:insert(raw('\\' .. cmd .. '*{' .. tex(c) .. '}\\addcontentsline{toc}{' .. cmd .. '}{' .. tex(c) .. '}')) end
      end
    elseif b.t == 'Para' and #b.content == 1 and b.content[1].t == 'Image' then
      local im = b.content[1]; local k, n, c = caption(bl[i+1]); assert(k == 'Figure', 'figure without a caption: ' .. im.src); i = i + 1
      local st = (wide[im.src] and not supp) and '*' or ''; local place = 'tbp'
      out:insert(raw('\\begin{figure' .. st .. '}[' .. place .. ']\\centering\\includegraphics[' .. (size[im.src] or 'width=\\linewidth') .. ']{' .. im.src:gsub('%.svg$', '.pdf') .. '}\n\\caption{' .. tex(c) .. '}\\label{figure:' .. n .. '}\\checknumber{' .. n .. '}{\\thefigure}\\end{figure' .. st .. '}'))
    elseif caption(b) then local _, n, c = caption(b); i = i + 1; assert(bl[i].t == 'Table'); out:insert(tab(bl[i], {n, tex(c)}))
    elseif b.t == 'Table' then out:insert(tab(b))
    elseif inrefs and b.t == 'BulletList' then
      out:insert(raw('\\begin{references}'))
      for _, it in ipairs(b.content) do
        local c = pandoc.List(it[1].content):map(function(x) return x end)
        c = pandoc.Inlines(c):walk({Link = function(l) local t = l.target; return pandoc.Inlines({pandoc.RawInline('latex', '\\href{' .. t:gsub('([%%#])', '\\%1') .. '}{' .. tex(l.content) .. '} \\refurl{' .. t:gsub('([%%#])', '\\%1') .. '}')}) end})
        out:insert(raw('\\item ' .. tex(c)))
      end
      out:insert(raw('\\end{references}'))
    else out:insert(b) end
    i = i + 1
  end
  local short = 'Inside Elmina Castle' .. (stringify(title):match('^Supplement') and ': Supplement' or '')
  d.meta = pandoc.Meta({ttl = pandoc.MetaInlines({pandoc.RawInline('latex', (tex(title):gsub(': A Sim', ': A Sim')))}), plain = stringify(title), short = short, abstract = pandoc.MetaBlocks(abstract), supp = stringify(title):match('^Supplement') and true or nil,
    author = os.getenv('AUTHOR') or 'Lagostim Gomes et al.', version = os.getenv('VERSIONLINE'), doi = os.getenv('DOI')})
  d.blocks = out; return d
end
