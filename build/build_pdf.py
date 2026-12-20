#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v17 PDF 生成链：md -> 预处理 -> pandoc(html5) -> 脚注内联浮动 -> WeasyPrint -> PDF。
与 docx 同一份 md 同源；脚注为页底真脚注（CSS float:footnote），中文可检索。
在 weasyprint venv 中运行（含 lxml）。
"""
import re, subprocess, sys
from pathlib import Path
from lxml import html as LH
from weasyprint import HTML

root = Path("/Users/joyfon620/Documents/deepseek/default-workspace/庾信镜赋枯树赋论文")
md = root / '05-写作' / 'A方向-v17修订稿.md'
outdir = root / '05-写作'
work = outdir / '工作底稿' / 'v17'
tmp_md = work / '_v17_html.md'
body_html = work / '_v17_body.html'
pdf_out = outdir / 'A方向-v17修订稿.pdf'
PANDOC = '/opt/homebrew/bin/pandoc'

# ---- preprocess md (same as docx chain) ----
s = md.read_text(encoding='utf-8')
lines = s.split('\n')
assert lines[0].startswith('# ')
title = lines[0][2:].strip()
sub_i = next(i for i, ln in enumerate(lines) if i > 0 and ln.startswith('## '))
subtitle = lines[sub_i][3:].strip()
body = '\n'.join(lines[sub_i+1:])
body = body.replace('\n## 注释\n', '\n', 1)
out_lines = []
for ln in body.split('\n'):
    if ln.startswith('### '): out_lines.append('## ' + ln[4:])
    elif ln.startswith('## '): out_lines.append('# ' + ln[3:])
    else: out_lines.append(ln)
body2 = '\n'.join(out_lines)
idx = body2.index('# 参考文献')
head = body2[:idx+len('# 参考文献')]
refblk = body2[idx+len('# 参考文献'):]
reflines = [l for l in refblk.split('\n') if l.strip()]
body2 = head + '\n\n' + '\n\n'.join(reflines) + '\n'
tmp_md.write_text(body2, encoding='utf-8')

# ---- pandoc -> html5 fragment (footnotes as endnote section) ----
subprocess.run([PANDOC, str(tmp_md), '-f', 'markdown', '-t', 'html5',
                '--no-highlight', '-o', str(body_html)], check=True)
frag = body_html.read_text(encoding='utf-8')

doc = LH.fragment_fromstring(frag, create_parent='div')

# map footnote id -> inner html
fmap = {}
for li in doc.xpath('//li[@id]'):
    fid = li.get('id')
    if not fid.startswith('fn'):
        continue
    n = fid[2:]
    for a in li.xpath('.//a[contains(@class,"footnote-back")]'):
        a.getparent().remove(a)
    # join children html, keep text
    inner = (li.text or '') + ''.join(LH.tostring(c, encoding='unicode') for c in li)
    fmap[n] = LH.fromstring('<div>' + inner + '</div>').text_content().strip()

# replace footnote-ref anchor with <span class=fn>content</span>
nref = 0
for a in doc.xpath('//a[contains(@class,"footnote-ref")]'):
    href = (a.get('href') or '').lstrip('#')
    n = href[2:] if href.startswith('fn') else href
    span = LH.Element('span'); span.set('class', 'fn'); span.text = fmap.get(n, '')
    a.getparent().replace(a, span)
    nref += 1
# remove footnotes section
for sec in doc.xpath('//section[contains(@class,"footnotes")]'):
    sec.getparent().remove(sec)

inner_html = ''.join(LH.tostring(c, encoding='unicode') for c in doc)
print('inlined footnote refs:', nref, '/ defs:', len(fmap))
assert nref == 113, f'expected 113 inlined footnotes, got {nref}'
assert len(fmap) == 113, f'expected 113 footnote defs, got {len(fmap)}'

CSS = '''
@page {
  size: A4;
  margin: 2.54cm 2.8cm 2.4cm 2.8cm;
  @bottom-center { content: counter(page); font-family:"Songti SC"; font-size:9pt; color:#333; }
}
html { font-family:"Songti SC", serif; }
body { font-size:12pt; line-height:1.62; color:#000; }
.title { font-family:"Heiti SC"; font-size:22pt; font-weight:bold; text-align:center; margin:0 0 4pt 0; }
.subtitle { font-family:"Kaiti SC"; font-size:14.5pt; text-align:center; margin:0 0 18pt 0; }
h1 { font-family:"Heiti SC"; font-size:16pt; font-weight:bold; text-align:center;
     margin:16pt 0 10pt 0; page-break-after:avoid; line-height:1.35; }
h2 { font-family:"Heiti SC"; font-size:13.5pt; font-weight:bold;
     margin:12pt 0 6pt 0; page-break-after:avoid; text-align:left; }
p { margin:0 0 5pt 0; text-indent:2em; text-align:justify; }
strong { font-family:"Heiti SC"; }
blockquote { margin:6pt 2.2em; padding:0; }
blockquote p { text-indent:0; font-family:"Kaiti SC"; font-size:11.5pt; line-height:1.55; }
.fn { float:footnote; font-family:"Songti SC"; font-size:9pt; line-height:1.3; }
::footnote-call { content: counter(footnote); vertical-align: super; font-size:60%; }
::footnote-marker { content: counter(footnote) " "; }
* { orphans:2; widows:2; }
'''

full = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<title>%s</title><style>%s</style></head><body>'
        '<div class="title">%s</div><div class="subtitle">%s</div>%s</body></html>'
        % (title, CSS, title, subtitle, inner_html))

HTML(string=full).write_pdf(str(pdf_out))
print('pdf written:', pdf_out.name, pdf_out.stat().st_size, 'bytes')
