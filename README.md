# 庾信《镜赋》《枯树赋》研究 · A方向 v17 工作稿

这是一篇中文学术论文的写作与验证存档：现行稿、生成脚本、门禁脚本、核对记录、所依据的现代研究与核验用书页图像，都在这里。目的是让“改了什么、怎么验的、能不能复现”三件事留下可查的痕迹。

作者：钱禹舟（云南经济管理学院 教育学院 · 汉语言文学（非师范）2026 级）。

## 现在有什么

```text
manuscript/   现行稿 v17 的 md / docx / pdf，以及上一版 v16（md，只读基线）
build/        从 v16 重建 v17 的脚本、门禁脚本、docx 与 pdf 生成脚本、作者信息 author.json
records/      交接文档、门禁记录、论文工作区说明、验证日志、全仓库 SHA-256 清单
literature/   现代研究论文 PDF 与 OCR 全文（.txt）
evidence/images/  核对引文用的书页图像（《艺文类聚》相关页）
```

## 这一版做了什么

v17 相对 v16 只有一处改动：把第四章末尾的两段对调——先讲“南朝宫廷体物耗损技艺为何转入北朝《枯树赋》的比兴框架”这一转化机制，最后用“综上，庾信不是时间书写的发明者……”收束全章。字句、数字、脚注一概未动。

规模：正文汉字 17,960，第四章 2,038；脚注 113 条、正文引用标记 113 处（零复用）；参考文献 30 条。

docx 与 pdf 都是标准中文论文版式：题目（黑体二号）／副标题（楷体小三）／作者（楷体四号）／单位（宋体小五）／摘要·关键词（宋体小五）／正文（宋体五号，1.5 倍行距，首行缩进 2 字符）／页下真脚注（宋体小五）／文末作者简介。docx 含真实 Word 脚注 113 条；pdf 为 16 页、A4、页底脚注、可检索文本。作者与单位信息在 build/author.json，正文 md 不含（以免影响门禁字数基线）。

## 怎么验证

在仓库根目录照抄即可（需要 python3；docx 校验需要 python-docx，pdf 校验需要 pypdf）：

```bash
# 1) 门禁：现行稿应 PASS；对 v16 应 FAIL（旧顺序被拦）
python3 build/check_A_v17.py manuscript/A方向-v17修订稿.md
python3 build/check_A_v17.py manuscript/A方向-v16修订稿.md ; echo "EXIT=$?"

# 2) 指纹：与 records/SHA256SUMS.txt 对照
shasum -a 256 manuscript/A方向-v17修订稿.md manuscript/A方向-v17修订稿.docx manuscript/A方向-v17修订稿.pdf

# 3) docx：脚注引用应为 113，且含作者与单位
python3 - <<PY
import zipfile,re
x=zipfile.ZipFile("manuscript/A方向-v17修订稿.docx").read("word/document.xml").decode("utf-8")
print("footnoteReference =", len(re.findall(r"<w:footnoteReference", x)))
print("author =", "钱禹舟" in x, "| school =", "云南经济管理学院" in x)
PY

# 4) pdf：页数应为 16，字体含 Songti-SC / Heiti-SC-Bold / Kaiti-SC
python3 - <<PY
from pypdf import PdfReader
r=PdfReader("manuscript/A方向-v17修订稿.pdf"); print("pages =", len(r.pages))
PY
```

## 版本与状态

- 现行：`manuscript/A方向-v17修订稿.md`（SHA-256 `637c5cbd…`）。
- 上一版：`manuscript/A方向-v16修订稿.md`（只读基线，SHA-256 `81bbd27a…`）。
- **内部修订稿，未投稿、未外审，不是投稿包**；docx/PDF 为工作稿排版，非刊物最终版式。

## 说明

- 大体积底本（如《文苑英华》《庾子山集注》整本扫描、字典类工具书）未纳入本仓库，只保留核验用书页图像与转写文本；需要时请自备纸本或 PDF。
- `build/` 里的脚本是当时实际运行的版本，路径按原工作目录写好；若在别处复跑，改一下脚本顶部的根目录即可。
