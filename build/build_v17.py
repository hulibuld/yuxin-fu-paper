#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v17 builder: start from v16 delivery (read-only), apply one edit:
Swap the last two paragraphs of Chapter 4 so the conversion-mechanism
paragraph comes first and the "综上" paragraph closes the chapter.

Input:  05-写作/A方向-v16修订稿.md (untouched, read-only).
Output: 05-写作/A方向-v17修订稿.md.
Pure paragraph reorder: body_han, ch4_han, footnote/citation/ref counts unchanged.
"""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[3]
src = root / '05-写作' / 'A方向-v16修订稿.md'
out = root / '05-写作' / 'A方向-v17修订稿.md'

s = src.read_text(encoding='utf-8')

A = ('综上，庾信不是时间书写的发明者：制作链有《洞箫》《琴赋》，假托有《雪》《月》，'
     '类型铺陈有《别赋》，今昔废墟有《芜城》，宫廷物色有齐梁同题。'
     '他所做的是重新分配、强化并组合这些资源：把制作链从颂圣里析出，让老者对话带上真实身史，'
     '把类型序列压成一人之深度，把整体性的盛衰图景与宫廷体物技艺一同编织进多声部的历史声口之中。')
B = ('南朝宫廷夜宴中形成的体物耗损技艺，何以不停留在宫体审美内，而转入北朝《枯树赋》的比兴框架？'
     '这有诗学与历史两重原因。一方面，传统比兴依赖“比德”的德性恒常与“物色”的节候循环安顿哀痛，'
     '草木零落仍含复返慰藉；江陵破亡后的羁旅断裂打破了这一循环，旧范式难再容纳不可逆失落。'
     '另一方面，宫廷中可供赏玩的“当下物色”失效后，庾信早年在《灯》《对烛》练就的体物目光失去宴饮缓冲，'
     '转向凝视不可逆的材质毁坏，以此恢复比兴的切肤痛感，使“草木零落”化为“火入空心”的不可逆过程。')

old = A + '\n\n' + B   # current order: 综上 first, mechanism second
new = B + '\n\n' + A   # desired order: mechanism first, 综上 last

cnt = s.count(old)
if cnt != 1:
    raise SystemExit(f'PARA BLOCK NOT FOUND UNIQUELY: count={cnt}')

s2 = s.replace(old, new)
if s2 == s:
    raise SystemExit('NO CHANGE')

# --- assertions: pure reorder, nothing else moved ---
def han(t):
    return len(re.findall(r'[\u4e00-\u9fff]', t))

b16 = s.split('\n## 注释\n', 1)[0]
b17 = s2.split('\n## 注释\n', 1)[0]
assert han(b16) == han(b17), f'body_han changed: {han(b16)} -> {han(b17)}'
assert han(b16.split('## 四、',1)[1].split('## 五、',1)[0]) == han(b17.split('## 四、',1)[1].split('## 五、',1)[0])
assert s2.count('[^') == s.count('[^'), 'footnote tokens changed'
assert len(re.findall(r'^\[\^[^\]]+\]: ', s2, re.M)) == 113, 'note defs != 113'
# position assertions in body
bi, ai = b17.find(B), b17.find(A)
assert bi != -1 and ai != -1 and bi < ai, 'order not swapped'
# ensure B immediately precedes A (only blank line between)
assert b17.find(B) + len(B) + 2 == ai, 'B not directly followed by A'

out.write_text(s2, encoding='utf-8')
print('wrote', out.name)
print('body_han', han(b17), 'ch4_han', han(b17.split('## 四、',1)[1].split('## 五、',1)[0]))
print('B_pos', bi, 'A_pos', ai)
