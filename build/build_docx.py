#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v17 docx 生成：md -> pandoc docx（真实脚注）-> python-docx 排版（加标题/作者/单位/简介，标准中文论文版式）。
作者与单位信息从同目录 author.json 读取（正文 md 不动，保证门禁字数不变）。
"""
import re, json, subprocess, shutil, sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

root = Path(__file__).resolve().parents[3]
md = root/'05-写作'/'A方向-v17修订稿.md'
outdir = root/'05-写作'
work = root/'05-写作'/'工作底稿'/'v17'
docx_out = outdir/'A方向-v17修订稿.docx'
tmp_md = work/'_v17_docx_src.md'
meta = json.loads((work/'author.json').read_text(encoding='utf-8'))
PANDOC = shutil.which('pandoc') or '/opt/homebrew/bin/pandoc'

SONG='Songti SC'; HEI='Heiti SC'; KAI='Kaiti SC'
BODY_PT=10.5

def srfont(run, name, size=None, bold=None):
    run.font.name = name
    if size is not None: run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:ascii','w:hAnsi','w:eastAsia','w:cs'):
        rf.set(qn(a), name)

def stfont(style, name, size=None, bold=None, color=None):
    style.font.name = name
    if size is not None: style.font.size = Pt(size)
    if bold is not None: style.font.bold = bold
    if color is not None: style.font.color.rgb = RGBColor(*color)
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:ascii','w:hAnsi','w:eastAsia','w:cs'):
        rf.set(qn(a), name)

def para(style, align=None, before=None, after=None, line=None, first=None,
         left=None, right=None, keep=False):
    pf = style.paragraph_format
    if align is not None: pf.alignment = align
    if before is not None: pf.space_before = Pt(before)
    if after is not None: pf.space_after = Pt(after)
    if line is not None: pf.line_spacing = line
    if first is not None: pf.first_line_indent = Pt(first)
    if left is not None: pf.left_indent = Pt(left)
    if right is not None: pf.right_indent = Pt(right)
    if keep: pf.keep_with_next = True

# ---- preprocess md ----
s = md.read_text(encoding='utf-8')
lines = s.split('\n')
title = lines[0][2:].strip()
si = next(i for i,ln in enumerate(lines) if i>0 and ln.startswith('## '))
subtitle = lines[si][3:].strip()
body = '\n'.join(lines[si+1:])
body = body.replace('\n## 注释\n','\n',1)
ol=[]
for ln in body.split('\n'):
    if ln.startswith('### '): ol.append('## '+ln[4:])
    elif ln.startswith('## '): ol.append('# '+ln[3:])
    else: ol.append(ln)
body='\n'.join(ol)
ix=body.index('# 参考文献')
head=body[:ix+len('# 参考文献')]; rb=body[ix+len('# 参考文献'):]
rl=[l for l in rb.split('\n') if l.strip()]
body=head+'\n\n'+'\n\n'.join(rl)+'\n'
tmp_md.write_text(body, encoding='utf-8')

# ---- pandoc -> docx ----
subprocess.run([PANDOC, str(tmp_md), '-f','markdown','-t','docx','-o',str(docx_out)], check=True)

doc = Document(docx_out)
S = doc.styles
stfont(S['Normal'], SONG, BODY_PT); para(S['Normal'], after=0, line=1.5)
for nm in ['Body Text','First Paragraph','Compact']:
    try:
        st=S[nm]; stfont(st,SONG,BODY_PT); para(st, before=0, after=0, line=1.5, first=BODY_PT*2)
    except KeyError: pass
try:
    stfont(S['Heading 1'],HEI,12,bold=True); para(S['Heading 1'], align=WD_ALIGN_PARAGRAPH.CENTER, before=12, after=6, line=1.3, keep=True)
except KeyError: pass
try:
    stfont(S['Heading 2'],HEI,BODY_PT,bold=True); para(S['Heading 2'], align=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=3, line=1.3, keep=True)
except KeyError: pass
try:
    stfont(S['Block Text'],KAI,BODY_PT); para(S['Block Text'], left=BODY_PT*2, right=BODY_PT*2, first=0, before=3, after=3, line=1.4)
except KeyError: pass
try:
    stfont(S['Footnote Text'],SONG,9); para(S['Footnote Text'], before=0, after=0, line=1.0, first=0)
except KeyError: pass

# page A4 + margins
for sec in doc.sections:
    sec.page_width=Cm(21); sec.page_height=Cm(29.7)
    sec.top_margin=Cm(2.54); sec.bottom_margin=Cm(2.54)
    sec.left_margin=Cm(3.17); sec.right_margin=Cm(3.17)

# ---- insert title block at top ----
first = doc.paragraphs[0]
def newblock(text, font, size, bold=False, after=2, before=0, italic=False):
    np = first.insert_paragraph_before()
    np.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf=np.paragraph_format; pf.space_before=Pt(before); pf.space_after=Pt(after); pf.line_spacing=1.2
    r=np.add_run(text); srfont(r,font,size,bold); r.italic=italic
    return np
newblock(title, HEI, 22, True, after=6)                       # 题目
newblock(subtitle, KAI, 15, False, after=14)                  # 副标题
newblock(meta['name'], KAI, 14, False, after=2)               # 作者
aff = '（%s %s，%s %s）' % (meta['school'], meta['college'], meta['city'], meta['postal'])
newblock(aff, SONG, 9, False, after=10)                       # 单位

# ---- 摘要 / 关键词 段落样式 ----
def style_special(prefix):
    for para_obj in doc.paragraphs:
        t=para_obj.text.lstrip()
        if t.startswith(prefix):
            pf=para_obj.paragraph_format
            pf.line_spacing=1.45; pf.space_before=Pt(0); pf.space_after=Pt(4)
            pf.first_line_indent=Pt(18); pf.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
            for r in para_obj.runs:
                base_name = HEI if r.bold else SONG
                srfont(r, base_name, 9, r.bold)
            return
style_special('摘要')
style_special('关键词')

# ---- 参考文献条目：悬挂缩进 ----
in_refs=False
for para_obj in doc.paragraphs:
    if para_obj.text.strip().startswith('参考文献'):
        in_refs=True; continue
    if in_refs and re.match(r'^\[\d+\]', para_obj.text.strip()):
        pf=para_obj.paragraph_format
        pf.left_indent=Pt(21); pf.first_line_indent=Pt(-21)
        pf.line_spacing=1.3; pf.space_after=Pt(2)
        for r in para_obj.runs: srfont(r,SONG,9,r.bold)

# ---- 作者简介（文末） ----
ap = doc.add_paragraph()
ap.paragraph_format.space_before=Pt(12); ap.paragraph_format.line_spacing=1.4
ap.paragraph_format.first_line_indent=Pt(0)
r1=ap.add_run('作者简介：'); srfont(r1,HEI,9,True)
r2=ap.add_run(meta['bio']); srfont(r2,SONG,9,False)

doc.save(docx_out)
print('docx written:', docx_out.name, docx_out.stat().st_size, 'bytes')
import zipfile
with zipfile.ZipFile(docx_out) as z:
    xml=z.read('word/document.xml').decode('utf-8')
print('footnoteReference count:', len(re.findall(r'<w:footnoteReference', xml)))
print('title/author inserted:', title in xml and meta['name'] in xml)
