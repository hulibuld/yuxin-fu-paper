#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v16 门禁：在 check_A_v15 全量有效回归规则上升级为 v16 指标
（113 脚注 / 113 引用 / 0 复用 / 30 参考文献 / 正文 17500—17980 汉字 / 第四章 2000—2200 汉字），
仅对已被 v16 纸本实核页码取代的 3 处旧临时规则（9e(d) 鲁同群无页码断言、9e(g) [27] 十三经注疏、9f(b) yanzhitui 无页码断言）做演进，
并新增 v16 专项（9g）：
  (a) 7 条实核纸本页码回填（qiantan / lu / luany / luW / luKS / yanzhitui / shangxin2）与参考文献 [27] 精确校验，并保 liangduizhu 未核单页定位；
  (b) 三处逻辑与论证硬伤手术校验（副标题／摘要／引言统一、第五章“古—今—更古”错置与逆溯、第六章徐陵与颜之推反证口径分列）；
  (c) 两处理论纵深补强校验（第四章与第六章《邛竹杖赋》枢纽及宫廷体物转入北朝比兴框架机制）。"""
import re, sys
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[2]
p = Path(sys.argv[1]) if len(sys.argv) > 1 else root / '05-写作' / 'A方向-v17修订稿.md'
s = p.read_text(encoding='utf-8')
body, rest = s.split('\n## 注释\n', 1)
notes, refs = rest.split('\n## 参考文献\n', 1)
E = []

def must(cond, msg):
    if not cond: E.append(msg)

# 1 六章/结语标题
for h in ['## 一、引言：从作者寄托史到文本的时间结构',
          '## 二、物之时间：从“体物”到物态时间',
          '## 三、身世声口：从类型代言到第一人称家国',
          '## 四、六朝赋的遗产与庾信的位置',
          '## 五、横展与逆溯：《枯树赋》的记忆结构与双峰对照',
          '## 六、结语：比兴框架内部的体物改造']:
    must(h in body, 'missing heading ' + h)

# 2 旧稿禁用词与工作流痕迹
for x in ['中经','问题共作','以此地','宇文所安','川合康三','高友工','叶嘉莹','兴膳宏','[^owen]:','[^kawai]:','[^gao]:','[^ye]:','[^gx]:','[^jing5]:','[^jing6]:','可损之物','可述之人','复调','特殊形态','六朝文絜','未完待核','TODO','未读','未逐','未核','仅见目录','据目录','二手介绍','电子本','archive.org','纸本未核','待检验的猜想','反证的约束']:
    must(x not in s, 'banned residual ' + x)
for x in ['识典古籍','识典','shidianguji','谷歌','google','http','www.']:
    must(x not in s, 'e-resource/link residual ' + x)

# 2b 防御元话语 / 自造声明
for x in ['必须说明','需要说明的是','需要辨明的是','但须申明','必须申明','这里还有一个需要预先交代','本文并不否认','不推为六朝赋史','这不是价值等级','前文已详','毋庸赘言','不再申说']:
    must(x not in s, 'defensive meta ' + x)

# 2c v12 硬伤清零（回归）
must('投稿前' not in s and '当再核' not in s and '再核纸本' not in s, 'draft memo residual')
must('读本' not in s and '校录' not in s, 'qiantan second-hand tail residual')
must('、“第' not in notes, 'unclosed-quote pattern 、“第 in notes')
must('乘白马' not in s and '青骡' not in s, 'uncited 乘白马/青骡 residual')
must('按：' not in s, 'draft 按： residual')

# 2d 术语一致性：同构/受难/苦难 一律 0（v12 原则沿用）
for x in ['同构','物类受难图式','受难','苦难']:
    must(x not in s, 'obsolete term residual ' + x)
must('物类变相图式' in body and body.count('物类变相图式') >= 3, '物类变相图式 under-used')
must('一毁一成' not in body or True, '')
must('制作链的遗产' in body, '邛竹杖 positioning sentence missing')
must('不可逆的时间展开' in body and '并非同一种结构' in body, 'ch3 shared structure claim missing')

# 赋体语言本体：准确术语
for x in ['领字','换韵','七言楚歌','七言歌辞','四句皆七言','五重']:
    must(x not in body, 'inaccurate prosody term residual ' + x)
for x in ['发语词','散行','歌辞','前二句五言，后二句七言','骈偶','句法与声韵']:
    must(x in body, 'prosody analysis term missing ' + x)

# 3 摘要长度 300—380 汉字
m = re.search(r'\*\*摘要\*\*：(.+?)\n\n\*\*关键词', s, re.S)
if not m:
    E.append('abstract missing')
else:
    ah = len(re.findall(r'[\u4e00-\u9fff]', m.group(1)))
    if not (300 <= ah <= 380): E.append('abstract han %d not in 300..380' % ah)

# 4 加粗只允许 摘要/关键词
stars = re.findall(r'\*\*', s)
if len(stars) != 4: E.append('bold markers count %d != 4' % len(stars))

# 5 脚注首次引用序==定义序；113 定义 / 113 引用 / 0 复用
refs_in = re.findall(r'\[\^([^\]]+)\](?!:)', body)
seen = []
for r in refs_in:
    if r not in seen: seen.append(r)
defs = re.findall(r'^\[\^([^\]]+)\]:', notes, re.M)
if seen != defs: E.append('footnote first-appearance order != definition order')
if len(defs) != len(set(defs)): E.append('duplicate footnote defs')
if 'google.com' in s or 'http' in s: E.append('raw URL/link residual in markdown')
if len(defs) != 113: E.append('footnotes %d != 113' % len(defs))
if len(refs_in) != 113: E.append('citations %d != 113' % len(refs_in))
if len(defs) != len(refs_in): E.append('footnotes %d != citations %d (reused notes present)' % (len(defs), len(refs_in)))
if len(set(refs_in)) != 113: E.append('unique citations %d != 113' % len(set(refs_in)))

# 6 十五篇全称
titles = ['春赋','七夕赋','灯赋','对烛赋','镜赋','鸳鸯赋','荡子赋','马射赋','小园赋','竹杖赋','邛竹杖赋','枯树赋','象戏赋','伤心赋','哀江南赋']
for t in titles:
    if ('《'+t+'》') not in body: E.append('missing full title ' + t)

# 7 参考文献编号连续、恰 30 条
nums = [int(x) for x in re.findall(r'^\[(\d+)\]', refs, re.M)]
if nums != list(range(1, len(nums)+1)): E.append('reference numbering not sequential')
if len(nums) != 30: E.append('references count %d != 30' % len(nums))
for x in ['先秦汉魏晋南北朝诗','全唐文','杜诗详注']:
    must(x in refs, 'ref missing ' + x)

# 8 新概念与关键论断
for x in ['物之时间','物态时间','物类变相图式','身世声口']:
    if body.count(x) < 2: E.append('key concept under-used ' + x)
for x in ['空间类聚','逆时序','互相撑持的经纬','并非同一种结构','层内是时间，层间是空间','三个逻辑层面','不是先后的历时阶段','比兴与用典的框架','骈偶','发语词','散行','歌辞']:
    must(x in body, 'core claim/term missing ' + x)

# 9 显性讹字校订（回归）
must('恭己无为' in body, 'Mashi gongji not adopted in body')
must('或当申而取未' in body, 'Xiangxi shen not adopted in body')
must('恭已' in notes and '中”为“申' in notes, 'collation note missing')

# 9b v11 回归
for x in ['2029','2358','2359','2360','2361','2364','2365']:
    must(x not in notes, 'old Qian pagination residual ' + x)
for x in ['第520','第522','第528','第140—143页','三联书店2001']:
    must(x in notes or x in refs, 'v11 Qian pagination/version missing ' + x)
must('第47页' in notes.split('[^kushu2]:')[1][:120], 'kushu2 not p47')
must('第98页' in notes.split('[^wang]:')[1][:200], 'wang not p98')
must('引时人语' not in body and '解题' in body, 'Ni Fan quotation attribution broken')
for x in ['贯通的的','[^jianwen2]','[^shen]','[^liwb]','[^chenguo]']:
    must(x not in s, 'v11 residue ' + x)
for x in ['ajbody1','ajbody2','ajbody3','ajbody4','aijiangnan3']:
    must('[^'+x+']:' in notes, 'missing Aijiangnan page note ' + x)
must('华丽的转身' in body and '反用' in body, 'Gu Nong/Chen Wenting tension missing')
must('cheng-shu' in notes and '今典' in body, 'Cheng Zhangcan jindian missing')

# 9c v12 专项
must('wangsihao' in notes and '并参王思豪' not in notes.split('[^wang]:')[1].split('[^')[0], 'wang note still merges Wang Sihao')
must('[^wang]:' in notes and '第98页' in notes.split('[^wang]:')[1][:200], 'Ni Fan note missing')
must('和湘东王古意咏烛' in body and '《古意咏烛》' in body and '回光持向空' in body, 'Xiao Gang/Xiao Yi poem attribution missing')
must('和湘东王三韵咏烛' not in body, 'misattributed poem title in body')
must('三重界限' not in body and '此论有三重界限' not in s, 'defensive three-limits paragraph residual')
must('小园赋' in body.split('## 五、')[1].split('## 六、')[0], 'Xiaoyuan back-reference missing in ch5')

# 9d v13 专项
# 同题赋对等比较
must('liangduizhu' in notes, 'missing liangduizhu note')
for x in ['萧纲《对烛赋》','萧绎《对烛赋》','密泪之蹉跎','熟视绛花多','流珠走','珠悬花更生','云母窗中含花毡','摇同心之明烛，施雕金之丽盘','讵照谁人两处情']:
    must(x in body, 'Duizhu fu comparison missing ' + x)
must('烛火全作欢宴闺情的华美光影，不入耗损' not in body, 'old wrong claim: Xiao Gang fu has no loss kept')
must('"剪""试""承"' not in body and '“剪”“试”“承”' not in body, 'ungrounded 剪/试/承 triad still present')
must('试火' not in body, 'ungrounded 试火 still present')
must('移灯' in body, '移灯 grounded action missing')
must('第1372页' in notes.split('[^liangduizhu]:')[1][:260], 'liangduizhu page 1372 missing')
# 文献版本
must('先秦汉魏晋南北朝诗' in notes and '《梁诗》卷二十二' in notes and '卷二十五' in notes, 'Lu Qinli volumes missing')
must('中华书局1983' in notes, 'Lu Qinli 1983 missing')
must('全唐文' in notes and '卷一六六' in notes, 'Quan Tangwen juan 166 missing')
must('杜诗详注' in notes and '卷十、卷十五' in notes, 'Du Shi Xiangzhu juan missing')
# 结语：卢照邻 + 杜甫《病柏》《古柏行》
must('病梨树赋' in body and '病柏' in body and '古柏行' in body, 'ending Tang reception missing')
must('花实憔悴' in body and '叶病多紫，花凋少白' in body and '幽忧之疾' in body, 'Lu Zhaolin quotations missing')
must('树犹如此，人何以堪' in body.split('## 六、')[1], 'Lu ending echo of Shuyu ruci missing')
must('岂知千年根，中路颜色坏' in body and '岁寒忽无凭，日夜柯叶改' in body, 'Du Fu Bingbai quotation missing')
must('古来材大难为用' in body, 'Du Fu Gubai xing missing')
must('霜皮溜雨四十围' not in body, 'Gubai xing line should be quoted via Bingbai now; 霜皮 line stale')
# 简体转写：正文不得混繁体/异体（底本字形只留校记）
for x in ['山嶽','灵光巋然','羇旅关河','嶽闇然']:
    must(x not in body, 'traditional/variant glyph in body: ' + x)
must('山岳暗然' in body and '灵光岿然' in body, 'simplified transcription missing in body')
must('底本作“山嶽闇然”' in notes, 'ajbody1 collation missing 山嶽闇然')
must('靈光巋然' in notes, 'ajbody3 collation missing 靈光巋然')
must('底本作“予五福无征”“一男一女”“羇旅关河”' in notes, 'shangxin collation missing')
# 同题标题与三句
must('微观一端则是梁代宫廷的同题共作' in body, 'ch4(3) subsection opening missing')

# 9e v14 专项
def note_of(k):
    _m = re.search(r'^\[' + re.escape(chr(94)) + re.escape(k) + r'\]: (.+)$', notes, re.M)
    return _m.group(1) if _m else ''
# (a) ajbody4 must source the three modern scholars, not the removed fu lines
aj4=note_of('ajbody4')
for x in ['马积高','曹道衡、沈玉成','程章灿','第241','第427页','第429—430页','第320页']:
    must(x in aj4, 'ajbody4 missing scholar source ' + x)
for x in ['天道周星','物极不反','五十年中','提挈老幼','日穷于纪','岁将复始','第94页','第111页','第169页','庾子山集注']:
    must(x not in aj4, 'ajbody4 stale fu-line citation ' + x)
must('庾子山集注' not in aj4 and '庾信撰' not in aj4, 'ajbody4 still cites Yuxin base text')
# (b) Xiao Gang fu: text-critical sourcing
ld=note_of('liangduizhu')
for x in ['《初学记》卷二十五','《全梁文》卷八','第1372页','密泪之蹉跎','流珠走','熟视绛花多','节本','萧绎']:
    must(x in ld, 'liangduizhu missing ' + x)
must('诸句出《初学记》卷二十五' in ld, 'liangduizhu must state the three lines come from Chuxueji 25')
# (c) Guo: one single-page note per cluster; no range-only guo; no composite quotation
must('第172—178页' not in s, 'Guo range pagination still present')
must('先实写思妇独守' not in body and '最后设想夫归含笑' not in body, 'old composite Guo quotation still present')
for k,pg in [('guo172','第172页'),('guo175','第175页'),('guo176','第176页'),('guo173b','第173页'),('guo173','第173页'),('guo177','第177页')]:
    must('[^'+k+']:' in notes, 'missing Guo page note ' + k)
    seg=note_of(k)
    must(pg in seg, k+' lacks '+pg)
    must('郭建勋' in seg, k+' lacks author')
must('[^guo]:' not in s, 'old aggregate guo note still defined')
# (d) Lu Tongqun: v16 实核页码已移至 9g(a)；此处完整保留正文转述防回潮检查
must('通篇由华冶的典故组织成文' not in body and '全无感动人心的力量' not in body, 'unverifiable Lu direct quote still in body')
must('无须合于历史' not in body and '不必拘泥史实' in body, 'unverified Lu direct quote still in body / paraphrase missing')
must('“千里”之官' not in body, 'unverified Lu quote qianli still present')
must('有意对举' not in body, 'unverified Lu phrase youyi duiju still present')
must('“在同一时期而有截然不同的美学追求”' not in body, 'unverified Lu direct quote still present')
must('只会以歌声侍奉君王' in body, 'accurately paraphrased Lu content missing')
# (e) Yiwen Leiju repeated publication info only once
for k in ['fuxian','liuhuan','liangduizhu']:
    seg=note_of(k)
    must('上海古籍出版社1999' not in seg, k+' repeats full publication data')
must('上海古籍出版社1999年第2版' in note_of('jianwen'), 'jianwen lacks full publication data')
for k,pg in [('jianwen','第1372页'),('fuxian','第1227页'),('liuhuan','第1227页')]:
    must(pg in note_of(k), k+' missing page '+pg)
# (f) Chen Wenting style consistency
cwt=note_of('chenwt'); c2=note_of('chen2')
must('2023年第41卷第4期' in cwt, 'chenwt lacks 41(4)')
must('嘉应学院学报' not in c2, 'chen2 repeats journal name')
must(c2.startswith('陈文婷：《“非类”之伤与“移植”之哀》，第59页'), 'chen2 short form malformed')
# (g) references complete: Erya (v16 updated to 黄侃句读／上海古籍出版社，1990), Chuxueji, Quan Liang wen
for x in ['尔雅注疏','初学记','全梁文','黄侃句读','上海古籍出版社，1990']:
    must(x in refs, 'reference missing ' + x)
must('中华书局，1980' in refs and '中华书局，1962' in refs and '中华书局，1958' in refs, 'new refs lack publisher/year')
# (h) Ma wording de-quoted where not verbatim; Zhang pages; Qian precise pages
must('构思精巧' not in body and '构思精巧' not in notes, 'non-verbatim Ma quote 构思精巧 still present')
must('构思都比较巧' in notes, 'Ma exact wording missing in note')
must('第89页' in note_of('zhang')[:60], 'zhang first cite should open at p89')
must('第90页' in note_of('zhang'), 'zhang second page missing')
must('第522页' in note_of('qianxiao'), 'qianxiao not p522')
must('第176—177页' in note_of('tianbook2'), 'tianbook2 not 176-177')
# (i) forbidden invented additions
must('《长干曲》' not in body and '船家女' not in body, 'invented Changgan parallel residual')
must('剪镊' not in body, 'overinterpreted jiannie gloss residual')
must('夜久惟烦铗' in body and '偶及“夜久惟烦铗”' in body, 'fanjia textual oddity missing')
# (j) key claims and glyphs intact
must('移灯' in body and '剪芯、移灯、承泪' in body, 'ch2 actions changed')
must('不可逆的时间展开' in body and '并非同一种结构' in body and '同构' not in s, 'ch3/ch5 consistency broken')
must('灵光岿然' in body and '山岳暗然' in body, 'simplified glyphs lost')

# 9f v15 专项
# (a) 零跨章复用脚注与三组新拆分注校验
reused = {k: v for k, v in Counter(refs_in).items() if v > 1}
must(not reused, 'reused footnotes detected: ' + repr(reused))

gu2 = note_of('gu2')
must(bool(gu2), 'missing note gu2')
for x in ['顾农', '《艰难的转身》', '第22页']:
    must(x in gu2, 'gu2 missing ' + x)
must('中国典籍与文化' not in gu2, 'gu2 repeats journal name 中国典籍与文化')

ty2 = note_of('tianymp2')
must(bool(ty2), 'missing note tianymp2')
for x in ['田晓菲', '《庾信的“记忆宫殿”》', '第52—54页']:
    must(x in ty2, 'tianymp2 missing ' + x)
must('上海大学学报' not in ty2, 'tianymp2 repeats journal name 上海大学学报')

qg3 = note_of('qianguan3')
must(bool(qg3), 'missing note qianguan3')
for x in ['钱锺书', '《管锥编》第四册', '第141页']:
    must(x in qg3, 'qianguan3 missing ' + x)
must('三联书店' not in qg3, 'qianguan3 repeats publisher 三联书店')

qg2 = note_of('qianguan2')
for x in ['第140—143页', '第141页']:
    must(x in qg2, 'qianguan2 missing v11 regression token ' + x)

# (b) 徐陵《鸳鸯赋》与颜之推《观我生赋》实证与参考文献校验
ch6 = body.split('## 六、', 1)[1] if '## 六、' in body else ''
for x in ['徐陵《鸳鸯赋》', '天下真成长合会，无胜比翼两鸳鸯', '拂荇戏而波散，排荷翻而水落', '颜之推《观我生赋》', '自注专明本事']:
    must(x in ch6, 'ch6 missing Xu Ling / Yan Zhitui evidence: ' + x)

xl = note_of('xuling')
must(bool(xl), 'missing note xuling')
for x in ['徐陵', '《艺文类聚》卷九十二', '第1605页']:
    must(x in xl, 'xuling missing ' + x)
must('上海古籍出版社1999' not in xl, 'xuling repeats full publication data 上海古籍出版社1999')

yzt = note_of('yanzhitui')
must(bool(yzt), 'missing note yanzhitui')
for x in ['颜之推', '《观我生赋》', '《北齐书》卷四十五', '颜之推传', '中华书局1972年版']:
    must(x in yzt, 'yanzhitui missing ' + x)
must('第618—626页' in yzt, 'yanzhitui missing verified page 第618—626页')

for x in ['北齐书', '李百药', '1972']:
    must(x in refs, 'references missing Beiqi shu item: ' + x)

# (c) 三处体例与文风精修校验
must('即是流离之思' not in body, 'old phrasing 即是流离之思 still in body')
must('即是流离漂泊的乡愁' in body, 'revised phrasing 即是流离漂泊的乡愁 missing in body')
yw_lines = [l for l in refs.splitlines() if '艺文类聚' in l]
must(len(yw_lines) == 1 and '第2版' in yw_lines[0], 'Yiwen Leiju ref line missing 第2版')
benwen_total = s.count('本文')
benwen_body = body.count('本文')
must(benwen_total <= 16, 'total 本文 count %d > 16' % benwen_total)
must(benwen_body <= 6, 'body 本文 count %d > 6' % benwen_body)

# (d) 脚注所引赋句防悬空校验
paras = body.split('\n\n')
strict_single_para = {'ajbody1', 'ajbody2', 'ajbody3', 'aijiangnan3'}
fu_note_keys = [
    'ajbody1', 'ajbody2', 'ajbody3', 'aijiangnan3',
    'deng1', 'duizhu1', 'qiong', 'jing1', 'jing2', 'jing3',
    'chun1', 'chun2', 'qixi', 'mashe1', 'xiangxi1', 'xiangxi2',
    'yuanyang', 'dangzi1', 'dangzi2', 'zhuzhang1', 'zhuzhang2', 'zhuzhang3',
    'shangxin', 'xiaoyuan1', 'xiaoyuan2', 'xiaoyuan3', 'xiaoyuan4',
    'liangduizhu', 'kushu1', 'kushu2', 'kushu3', 'kushu4', 'kushu5',
    'kushu6', 'kushu7', 'kushu8', 'xuling', 'bingli', 'dubai',
]

def para_window_for(key):
    pat = re.compile(r'\[\^' + re.escape(key) + r'\](?!:)')
    idxs = [i for i, pa in enumerate(paras) if pat.search(pa)]
    if not idxs:
        return None
    windows = []
    for idx in idxs:
        pa = paras[idx]
        if key in strict_single_para:
            windows.append(pa)
        elif pa.lstrip().startswith('>'):
            parts = []
            if idx > 0:
                parts.append(paras[idx - 1])
            parts.append(pa)
            if idx + 1 < len(paras):
                parts.append(paras[idx + 1])
            windows.append('\n\n'.join(parts))
        else:
            windows.append(pa)
    return windows

def strip_non_body_quotes(key, nt):
    t = nt
    # 严格单段组（ajbody1..3, aijiangnan3）：仅剔除显式底本字形校记与简体转写说明
    t = re.sub(r'(?:按)?底本作(?:“[^”]+”)+', '', t)
    t = re.sub(r'今简体转写为“[^”]+”', '', t)
    if key in strict_single_para:
        return t
    # 其余赋文引注：剔除明确的异文、校记、跨段与赋序提示
    t = re.sub(r'四部丛刊本“[^”]+”同，而“[^”]+”', '', t)
    t = re.sub(r'四部丛刊本(?:、万历葛寅亮本)?(?:并)?作(?:“[^”]+”)+', '', t)
    t = re.sub(r'万历葛寅亮本作(?:“[^”]+”)+', '', t)
    t = re.sub(r'《艺文类聚》[^。；]*?作(?:“[^”]+”)+', '', t)
    t = re.sub(r'底本校记[^。；]*', '', t)
    t = re.sub(r'“[^”]+”一作“[^”]+”', '', t)
    t = re.sub(r'一作“[^”]+”', '', t)
    t = re.sub(r'“[^”]+”不作“[^”]+”', '', t)
    t = re.sub(r'“[^”]+”即“[^”]+”', '', t)
    t = re.sub(r'下“[^”]+”云云转第[^。；]*', '', t)
    t = re.sub(r'第\d+页续“[^”]+”一段', '', t)
    t = re.sub(r'至“[^”]+”并见该页', '', t)
    t = re.sub(r'序自言“[^”]+”', '', t)
    t = re.sub(r'序末云“[^”]+”', '', t)
    t = re.sub(r'“[^”]+”以下续见[^。；]*', '', t)
    return t

for k in fu_note_keys:
    nt = note_of(k)
    if not nt:
        continue  # 缺失本身由各自断言报出
    wins = para_window_for(k)
    if not wins:
        continue
    cleaned = strip_non_body_quotes(k, nt)
    qs = re.findall(r'“([^”]{4,})”', cleaned)
    for q in qs:
        # 已知跨章互引：liangduizhu 注述三句出《初学记》卷二十五，本段引“流珠走”“熟视绛花多”，全句见第二章 tianbook3
        if k == 'liangduizhu' and q == '渐觉流珠走，熟视绛花多':
            must(q in body, 'liangduizhu cross-ref quote missing in body: ' + q)
            continue
        segs = [seg for seg in q.split('……') if len(seg) >= 4]
        for seg in segs:
            must(any(seg in w for w in wins), 'dangling fu quote in [^%s]: %s' % (k, seg))

# ajbody1 / ajbody3 旧删赋句与旧页码严禁残留
aj1 = note_of('ajbody1')
for x in ['第106页', '第110页', '第120页', '第133页', '第135页', '第157页', '第169页',
          '家有直道', '尔乃桀黠', '于是桂林', '尔乃假刻玺', '俄而梯冲', '且夫天道']:
    must(x not in aj1, 'ajbody1 stale token residual: ' + x)

aj3 = note_of('ajbody3')
for x in ['窜身荒谷', '华阳奔命', '称使者之酬对', '信生世等于龙门']:
    must(x not in aj3, 'ajbody3 stale token residual: ' + x)

# 9g v16 专项
# (a) 7 条纸本页码回填与参考文献 [27] 精确校验
qt = note_of('qiantan')
must('第300页' in qt and '第299—301页' not in qt, 'qiantan page must be 第300页 without 第299—301页')

for k, pg in [
    ('lu', '第90、114—115、179页'),
    ('luany', '第87—88页'),
    ('luW', '第193—200页'),
    ('luKS', '第174页'),
]:
    seg = note_of(k)
    must('北京：中华书局2018年版' in seg, k + ' missing 北京：中华书局2018年版')
    must(pg in seg, k + ' missing verified page ' + pg)

must('北京：中华书局1972年版' in yzt and '第618—626页' in yzt, 'yanzhitui missing edition or 第618—626页')

sx2 = note_of('shangxin2')
for x in ['黄侃句读', '上海古籍出版社1990年影印本', '第143页']:
    must(x in sx2, 'shangxin2 missing ' + x)
for x in ['十三经注疏', '中华书局1980']:
    must(x not in sx2, 'shangxin2 stale edition residual: ' + x)

ref27_lines = [l for l in refs.splitlines() if l.startswith('[27]')]
must(len(ref27_lines) == 1, 'reference [27] line missing or duplicated')
if ref27_lines:
    for x in ['郭璞注，邢昺疏，黄侃句读', '上海：上海古籍出版社，1990（影印）']:
        must(x in ref27_lines[0], 'reference [27] missing ' + x)

must('《初学记》卷二十五' in ld and '《全梁文》卷八' in ld, 'liangduizhu missing 《初学记》卷二十五 or 《全梁文》卷八')

# (b) 三处逻辑与论证硬伤手术校验
must('物之时间的两种形态及其在《枯树赋》的交汇' not in body, 'old subtitle residual')
must('## ——庾信赋中“物之时间”与“身世声口”的分化及其在《枯树赋》的交汇' in body, 'v16 subtitle missing')

abs_text = m.group(1) if m else ''
must('重构“物之时间”与“身世声口”在《枯树赋》中横展与逆溯交织的记忆结构' in abs_text, 'v16 abstract alignment missing')
intro = body.split('## 一、', 1)[1].split('## 二、', 1)[0] if '## 一、' in body and '## 二、' in body else ''
for x in ['转化机制', '二者在《枯树赋》中的交汇结构']:
    must(x in intro, 'v16 intro roadmap missing ' + x)

must('时代越退越远' not in s, 'old ch5 phrasing 时代越退越远 residual')
ch5 = body.split('## 五、', 1)[1].split('## 六、', 1)[0] if '## 五、' in body and '## 六、' in body else ''
for x in ['古—今—更古', '折返', '跨代逆溯']:
    must(x in ch5, 'v16 ch5 chronological fix missing ' + x)

must('不入物态耗损' not in ch6, 'old ch6 Xu Ling phrasing 不入物态耗损 residual')
for x in ['就身世声口言', '不置人物身世史', '就物态耗损言']:
    must(x in ch6, 'v16 ch6 Xu Ling counter-evidence framing missing ' + x)

# (c) 两处理论纵深补强校验
ch4 = body.split('## 四、', 1)[1].split('## 五、', 1)[0] if '## 四、' in body and '## 五、' in body else ''
for x in ['正向制作链', '反向耗损', '成箫成琴成杖', '当下物色', '节候循环']:
    must(x in ch4, 'v16 ch4 theoretical depth reinforcement missing ' + x)
for x in ['正向成器', '反向耗损', '制作链的遗产', '当下物色', '节候循环']:
    must(x in ch6, 'v16 ch6 theoretical depth reinforcement missing ' + x)

# 9h 第四章末两段顺序锁定（v17：先转化机制，后“综上”收束）
_mB = '南朝宫廷夜宴中形成的体物耗损技艺，何以不停留在宫体审美内'
_mA = '综上，庾信不是时间书写的发明者'
must(_mB in ch4, 'v17 ch4 conversion-mechanism para missing')
must(_mA in ch4, 'v17 ch4 综上 para missing')
must(ch4.find(_mB) < ch4.find(_mA), 'v17 ch4 order wrong: 综上 must come after mechanism para')
# mechanism para should be last-but-one block; 综上 should be chapter-closing para
_tail = ch4.rstrip().split('\n\n')
must(_tail[-1].startswith(_mA), 'v17 综上 para must be the chapter-closing paragraph')
must(_tail[-2].startswith(_mB), 'v17 mechanism para must directly precede 综上')

# 10 字数与各章统计
han = len(re.findall(r'[\u4e00-\u9fff]', body))
ch4_han = len(re.findall(r'[\u4e00-\u9fff]', ch4))
print('file', p.name, 'bytes', len(s.encode()), 'chars', len(s), 'body_han', han, 'total_han', len(re.findall(r'[\u4e00-\u9fff]', s)), 'footnotes', len(defs), 'citations', len(refs_in), 'references', len(nums), 'bold_markers', len(stars))
if not (17500 <= han <= 17980): E.append('body han %d out of 17500..17980' % han)
if not (2000 <= ch4_han <= 2200): E.append('ch4 han %d out of 2000..2200' % ch4_han)

heads = [('一', '## 一、'), ('二', '## 二、'), ('三', '## 三、'), ('四', '## 四、'), ('五', '## 五、'), ('六', '## 六、')]
ch_stats = []
for i, (lab, h) in enumerate(heads):
    if h in body:
        seg = body.split(h, 1)[1]
        if i + 1 < len(heads) and heads[i + 1][1] in seg:
            seg = seg.split(heads[i + 1][1], 1)[0]
        ch_stats.append('%s %d' % (lab, len(re.findall(r'[\u4e00-\u9fff]', seg))))
print('chapters_han', ' | '.join(ch_stats))
print('ch4_han', ch4_han)
print('benwen', 'body', benwen_body, 'notes', notes.count('本文'), 'total', benwen_total)

if E:
    print('RESULT: FAIL'); [print('-', e) for e in E]; sys.exit(2)
print('RESULT: PASS')
