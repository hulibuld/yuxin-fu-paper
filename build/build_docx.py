#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v17 生成链：md -> docx（真实 Word 脚注）-> pdf，同源生成。
输入：05-写作/A方向-v17修订稿.md（只读）
输出：05-写作/A方向-v17修订稿.docx 与 .pdf
字体：正文宋体(Songti SC)，标题黑体(Heiti SC)，引文楷体(Kaiti SC)。
"""
import re, subprocess, sys, shutil
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

root = Path(__file__).resolve().parents[3]
md = root / '05-写作' / 'A方向-v17修订稿.md'
outdir = root / '05-写作'
work = root / '05-写作' / '工作底稿' / 'v17'
docx_out = outdir / 'A方向-v17修订稿.docx'
tmp_md = work / '_v17_for_pandoc.md'
ref_styled = work / 'reference_styled.docx'
ref_default = work / 'ref_default.docx'
PANDOC = shutil.which('pandoc') or '/opt/homebrew/bin/pandoc'
SOFFICE = shutil.which('soffice') or '/opt/homebrew/bin/soffice'

BODY = 'Songti SC'; HEI = 'Heiti SC'; KAI = 'Kaiti SC'

if not ref_default.exists():
    with open(ref_default, 'wb') as f:
        subprocess.run([PANDOC, '--print-default-data-file', 'reference.docx'], stdout=f, check=True)

def set_font(style, name, size=None, bold=None, color=None):
    f = style.font
    f.name = name
    if size is not None: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if color is not None: f.color.rgb = RGBColor(*color)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts'); rpr.append(rfonts)
    for a in ('w:ascii','w:hAnsi','w:eastAsia','w:cs'):
        rfonts.set(qn(a), name)

def set_para(style, align=None, before=None, after=None, line=None,
             first_indent_pt=None, left_pt=None, right_pt=None, keep_next=False):
    pf = style.paragraph_format
    if align is not None: pf.alignment = align
    if before is not None: pf.space_before = Pt(before)
    if after is not None: pf.space_after = Pt(after)
    if line is not None: pf.line_spacing = line
    if first_indent_pt is not None: pf.first_line_indent = Pt(first_indent_pt)
    if left_pt is not None: pf.left_indent = Pt(left_pt)
    if right_pt is not None: pf.right_indent = Pt(right_pt)
    if keep_next: pf.keep_with_next = True

doc = Document(ref_default)
S = doc.styles
set_font(S['Normal'], BODY, 12); set_para(S['Normal'], after=0)
for nm in ['Body Text','First Paragraph','Compact']:
    try:
        st = S[nm]; set_font(st, BODY, 12); set_para(st, before=0, after=0, line=1.5, first_indent_pt=24)
    except KeyError: pass
# Title / Subtitle
set_font(S['Title'], HEI, 22, bold=True); set_para(S['Title'], align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=6)
set_font(S['Subtitle'], KAI, 15, bold=False); set_para(S['Subtitle'], align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=18)
# Headings
set_font(S['Heading 1'], HEI, 16, bold=True); set_para(S['Heading 1'], align=WD_ALIGN_PARAGRAPH.CENTER, before=18, after=12, line=1.3, keep_next=True)
set_font(S['Heading 2'], HEI, 14, bold=True); set_para(S['Heading 2'], align=WD_ALIGN_PARAGRAPH.LEFT, before=12, after=6, line=1.3, keep_next=True)
# Block quote -> 楷体缩进
set_font(S['Block Text'], KAI, 12); set_para(S['Block Text'], left_pt=24, right_pt=24, before=3, after=3, line=1.4, first_indent_pt=0)
# Footnote
set_font(S['Footnote Text'], BODY, 9); set_para(S['Footnote Text'], before=0, after=0, line=1.0, first_indent_pt=0)
try:
    set_font(S['Bibliography'], BODY, 10.5); set_para(S['Bibliography'], line=1.25, before=0, after=2, first_indent_pt=0, left_pt=18)
except KeyError: pass

# A4 + margins
for sec in doc.sections:
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(2.8); sec.right_margin = Cm(2.8)
doc.save(ref_styled)

# --- preprocess md ---
s = md.read_text(encoding='utf-8')
lines = s.split('\n')
assert lines[0].startswith('# ')
title = lines[0][2:].strip()
sub_i = next(i for i, ln in enumerate(lines) if i > 0 and ln.startswith('## '))
subtitle = lines[sub_i][3:].strip()
body = '\n'.join(lines[sub_i+1:])
body = body.replace('\n## 注释\n', '\n', 1)  # footnote defs consumed by pandoc; drop redundant heading
out_lines = []
for ln in body.split('\n'):
    if ln.startswith('### '): out_lines.append('## ' + ln[4:])
    elif ln.startswith('## '): out_lines.append('# ' + ln[3:])
    else: out_lines.append(ln)
body2 = '\n'.join(out_lines)
# references: blank line between entries
idx = body2.index('# 参考文献')
head = body2[:idx+len('# 参考文献')]
refblk = body2[idx+len('# 参考文献'):]
reflines = [l for l in refblk.split('\n') if l.strip()]
body2 = head + '\n\n' + '\n\n'.join(reflines) + '\n'
yaml = '---\ntitle: "%s"\nsubtitle: "%s"\nlang: zh-CN\n---\n\n' % (title, subtitle)
tmp_md.write_text(yaml + body2, encoding='utf-8')

# --- pandoc -> docx ---
subprocess.run([PANDOC, str(tmp_md), '-f', 'markdown', '-t', 'docx',
                '--reference-doc', str(ref_styled), '-o', str(docx_out)], check=True)
print('docx written:', docx_out.name, docx_out.stat().st_size, 'bytes')

# --- verify footnotes in docx ---
import zipfile
with zipfile.ZipFile(docx_out) as z:
    xml = z.read('word/document.xml').decode('utf-8')
    n_ref = len(re.findall(r'<w:footnoteReference', xml))
    has_fn = 'word/footnotes.xml' in z.namelist()
print('footnoteReference count:', n_ref, 'footnotes.xml:', has_fn)

# --- pdf via soffice ---
subprocess.run([SOFFICE, '--headless', '--convert-to', 'pdf', '--outdir', str(outdir), str(docx_out)],
               check=True, timeout=300)
pdf_out = outdir / (docx_out.stem + '.pdf')
print('pdf written:', pdf_out.name, pdf_out.exists(), pdf_out.stat().st_size if pdf_out.exists() else '-')
