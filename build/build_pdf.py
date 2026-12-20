#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v17 PDF 生成：md -> pandoc(html5) -> 脚注内联浮动 -> 加标题/作者/单位/简介 -> WeasyPrint。
版式与 docx 对齐：A4、宋体正文五号、黑体标题、楷体引文、页底真脚注、页脚页码。
作者信息从 author.json 读取。
"""
import re, json, subprocess
from pathlib import Path
from lxml import html as LH
from weasyprint import HTML

root = Path("/Users/joyfon620/Documents/deepseek/default-workspace/庾信镜赋枯树赋论文")
md = root/'05-写作'/'A方向-v17修订稿.md'
work = root/'05-写作'/'工作底稿'/'v17'
outdir = root/'05-写作'
tmp_md = work/'_v17_html_src.md'
body_html = work/'_v17_body.html'
pdf_out = outdir/'A方向-v17修订稿.pdf'
meta = json.loads((work/'author.json').read_text(encoding='utf-8'))
PANDOC='/opt/homebrew/bin/pandoc'

s = md.read_text(encoding='utf-8'); lines=s.split('\n')
title=lines[0][2:].strip()
si=next(i for i,ln in enumerate(lines) if i>0 and ln.startswith('## '))
subtitle=lines[si][3:].strip()
body='\n'.join(lines[si+1:]); body=body.replace('\n## 注释\n','\n',1)
ol=[]
for ln in body.split('\n'):
    if ln.startswith('### '): ol.append('## '+ln[4:])
    elif ln.startswith('## '): ol.append('# '+ln[3:])
    else: ol.append(ln)
body='\n'.join(ol)
ix=body.index('# 参考文献'); head=body[:ix+len('# 参考文献')]; rb=body[ix+len('# 参考文献'):]
rl=[l for l in rb.split('\n') if l.strip()]
body=head+'\n\n'+'\n\n'.join(rl)+'\n'
tmp_md.write_text(body, encoding='utf-8')
subprocess.run([PANDOC,str(tmp_md),'-f','markdown','-t','html5','--syntax-highlighting=none','-o',str(body_html)],check=True)
frag=body_html.read_text(encoding='utf-8')
doc=LH.fragment_fromstring(frag, create_parent='div')

fmap={}
for li in doc.xpath('//li[@id]'):
    fid=li.get('id')
    if not fid.startswith('fn'): continue
    n=fid[2:]
    for a in li.xpath('.//a[contains(@class,"footnote-back")]'):
        a.getparent().remove(a)
    inner=(li.text or '')+''.join(LH.tostring(c,encoding='unicode') for c in li)
    fmap[n]=LH.fromstring('<div>'+inner+'</div>').text_content().strip()
nref=0
for a in doc.xpath('//a[contains(@class,"footnote-ref")]'):
    href=(a.get('href') or '').lstrip('#'); n=href[2:] if href.startswith('fn') else href
    span=LH.Element('span'); span.set('class','fn'); span.text=fmap.get(n,'')
    a.getparent().replace(a,span); nref+=1
for sec in doc.xpath('//section[contains(@class,"footnotes")]'):
    sec.getparent().remove(sec)
assert nref==113 and len(fmap)==113, (nref,len(fmap))

# classify paragraphs
for p_el in doc.xpath('//p'):
    t=(p_el.text_content() or '').strip()
    if t.startswith('摘要') or t.startswith('关键词'):
        p_el.set('class', (p_el.get('class') or '')+' abs')
    elif re.match(r'^\[\d+\]', t):
        p_el.set('class', (p_el.get('class') or '')+' ref')

inner=''.join(LH.tostring(c,encoding='unicode') for c in doc)
aff = '（%s %s，%s %s）' % (meta['school'], meta['college'], meta['city'], meta['postal'])
headhtml = ('<div class="title">%s</div><div class="subtitle">%s</div>'
            '<div class="author">%s</div><div class="affil">%s</div>') % (title, subtitle, meta['name'], aff)
biohtml = '<p class="bio"><b>作者简介：</b>%s</p>' % meta['bio']

CSS = '''
@page { size:A4; margin:2.54cm 3.17cm 2.4cm 3.17cm;
  @bottom-center { content: counter(page); font-family:"Songti SC"; font-size:9pt; color:#333; } }
html{font-family:"Songti SC",serif;}
body{font-size:10.5pt; line-height:1.6; color:#000; text-align:justify;}
.title{font-family:"Heiti SC"; font-size:22pt; font-weight:bold; text-align:center; margin:0 0 6pt 0; line-height:1.25;}
.subtitle{font-family:"Kaiti SC"; font-size:15pt; text-align:center; margin:0 0 14pt 0; line-height:1.35;}
.author{font-family:"Kaiti SC"; font-size:14pt; text-align:center; margin:0 0 2pt 0;}
.affil{font-family:"Songti SC"; font-size:9pt; text-align:center; margin:0 0 10pt 0;}
h1{font-family:"Heiti SC"; font-size:12pt; font-weight:bold; text-align:center; margin:12pt 0 6pt 0; page-break-after:avoid; line-height:1.35;}
h2{font-family:"Heiti SC"; font-size:10.5pt; font-weight:bold; margin:6pt 0 3pt 0; page-break-after:avoid; text-align:left;}
p{margin:0 0 3pt 0; text-indent:2em;}
p.abs{font-size:9pt; line-height:1.45; margin:0 0 4pt 0; text-indent:2em; text-align:justify;}
p.abs strong{font-family:"Heiti SC";}
p.ref{font-size:9pt; line-height:1.35; text-indent:0; padding-left:2em; text-indent:-2em; margin:0 0 2pt 0;}
p.bio{font-size:9pt; line-height:1.45; text-indent:0; margin:12pt 0 0 0;}
p.bio b{font-family:"Heiti SC";}
strong{font-family:"Heiti SC";}
blockquote{margin:3pt 2em; padding:0;}
blockquote p{text-indent:0; font-family:"Kaiti SC"; font-size:10.5pt; line-height:1.5;}
.fn{float:footnote; font-family:"Songti SC"; font-size:9pt; line-height:1.3; text-indent:0;}
::footnote-call{content:counter(footnote); vertical-align:super; font-size:62%;}
::footnote-marker{content:counter(footnote) " ";}
*{orphans:2; widows:2;}
'''
full='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s%s%s</body></html>' % (title,CSS,headhtml,inner,biohtml)
HTML(string=full).write_pdf(str(pdf_out))
print('pdf written:', pdf_out.name, pdf_out.stat().st_size, 'bytes; footnotes', nref)
