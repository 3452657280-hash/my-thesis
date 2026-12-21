r"""生成规范排版的《外文资料翻译》Word 文档与“译文+英文原文PDF”合订版。

1. 套用学校《13.毕业论文(设计)外文翻译封面样式（计算机系20261027）.doc》（_build/_tpl_docx/tpl_03.docx）：
   - 封面同步新题目《基于知识图谱增强大模型的产线故障诊断系统设计与实现》与学生信息；
   - 按模板章节结构排版“一、外文原文（节选）”与“二、译文”，支持行内/独立 OMML 数学公式、伪代码块与原图插图；
   - 输出：
     * 过程文档/13.毕业论文(设计)外文翻译_王禹博.docx
     * 外文翻译_基于知识图谱增强大模型的产线故障诊断系统设计与实现.docx
2. 经本地 Word 更新页码并导出 PDF（_build/_proc_out/proc_13_trans.pdf）；随后运行 merge_and_preview_trans.py，
   将 Bahr 2025 英文原文完整 13 页 PDF 追加合订为：
   - 外文翻译_基于知识图谱增强大模型的产线故障诊断系统设计与实现_合订版.pdf
   - 过程文档/13.毕业论文(设计)外文翻译_含原版全文合订_王禹博.pdf
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.image.image import Image as DocxImage
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE / "_pylib"))
sys.path.insert(0, str(HERE))

import build_kaiti as bk  # noqa: E402
from latex2mathml.converter import convert as latex_to_mathml  # noqa: E402

TPL = HERE / "_tpl_docx" / "tpl_03.docx"
MD_SRC = ROOT / "论文" / "外文翻译_Bahr2025_KG-RAG_FMEA.md"
ORIG_PDF = HERE / "Bahr2025_original.pdf"
MML2OMML = next(
    (
        p for p in [
            Path(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"),
            Path(r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL"),
            Path(r"C:\Program Files\Microsoft Office\Office16\MML2OMML.XSL"),
            Path(r"C:\Program Files (x86)\Microsoft Office\Office16\MML2OMML.XSL"),
            HERE / "MML2OMML.XSL",
        ]
        if p.exists()
    ),
    HERE / "MML2OMML.XSL",
)
_XSLT = etree.XSLT(etree.parse(str(MML2OMML)))

TITLE_LINES = ("基于知识图谱增强大模型的产线", "故障诊断系统设计与实现")
STUDENT = {
    "dept": "信息学科部",
    "major": "软件工程",
    "clazz": "软件工程234班",
    "sid": "7023123210",
    "name": "王禹博",
    "advisor": "邓伦丹",
}

BODY_PT = 12
SMALL_PT = 10.5


def latex_to_omml(latex: str):
    # 兼容 latex2mathml 对 \lVert / \rVert / \boldsymbol 的支持
    latex = latex.replace(r"\lVert", r"\|").replace(r"\rVert", r"\|")
    latex = re.sub(r"\\boldsymbol\{([^}]+)\}", r"\\mathbf{\1}", latex)
    mml = etree.fromstring(latex_to_mathml(latex).encode("utf-8"))
    return _XSLT(mml).getroot()


def remove_template_notes(doc):
    for r in doc.element.body.xpath(".//w:r[.//w:txbxContent][not(ancestor::w:txbxContent)]"):
        r.getparent().remove(r)


def underline_groups(par):
    groups, cur = [], []
    for r in par.runs:
        if r.underline:
            cur.append(r)
        elif cur:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def fill_underline_group(group, value, width=18, size=14):
    """用全角空格 \u3000 居中补齐，并关闭中日文与西文自动间距，保证下划线物理长度像素级一致。"""
    pPr = group[0]._element.getparent().find(qn("w:pPr"))
    if pPr is not None:
        for tag in ("w:autoSpaceDE", "w:autoSpaceDN"):
            old = pPr.find(qn(tag))
            if old is not None:
                pPr.remove(old)
            el = OxmlElement(tag)
            el.set(qn("w:val"), "0")
            pPr.append(el)
    zh_cnt = sum(1 for ch in value if ord(ch) >= 128)
    en_cnt = len(value) - zh_cnt
    extra_half = "\u2002" if (en_cnt % 2 == 1) else ""
    val_em = zh_cnt + (en_cnt + 1) // 2
    pad_em = max(2, width - val_em)
    left_em = pad_em // 2
    right_em = pad_em - left_em
    for r in group:
        r.text = ""
    group[0].text = ("\u3000" * left_em) + value + extra_half + ("\u3000" * right_em)
    bk.set_run_font(group[0], size=size, east="宋体", west="Times New Roman")
    group[0].underline = True


INLINE_RE = re.compile(r"(\*\*.+?\*\*|\$[^$]+\$|`[^`]+`)")


def add_rich_runs(p, text: str, size=BODY_PT, bold=False):
    for tok in INLINE_RE.split(text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            add_rich_runs(p, tok[2:-2], size=size, bold=True)
        elif tok.startswith("$") and tok.endswith("$") and len(tok) > 2:
            ltx = tok[1:-1].strip()
            try:
                p._p.append(latex_to_omml(ltx))
            except Exception:
                bk.set_run_font(p.add_run(ltx), size=size, bold=bold)
        elif tok.startswith("`") and tok.endswith("`"):
            bk.set_run_font(p.add_run(tok[1:-1]), size=size, bold=bold, west="Times New Roman")
        else:
            bk.set_run_font(p.add_run(tok), size=size, bold=bold)


class TransWriter:
    def __init__(self, doc, anchor):
        self.doc = doc
        self.anchor = anchor

    def _new_p(self):
        p = self.doc.add_paragraph()
        if self.anchor is not None:
            self.anchor.addprevious(p._p)
        return p

    def top_section_title(self, text: str, page_break=False):
        """一、外文原文 / 二、译文：中文黑体，四号居左。"""
        p = self._new_p()
        bk.set_spacing(p, first_indent=False, line=1.35, align=WD_ALIGN_PARAGRAPH.LEFT)
        pf = p.paragraph_format
        pf.space_before = Pt(8)
        pf.space_after = Pt(6)
        pf.keep_with_next = True
        pf.page_break_before = page_break
        r = p.add_run(text)
        bk.set_run_font(r, size=14, east="黑体", bold=False)
        r.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def paper_title(self, text: str, is_en=False):
        p = self._new_p()
        bk.set_spacing(p, first_indent=False, line=1.35, align=WD_ALIGN_PARAGRAPH.CENTER)
        pf = p.paragraph_format
        pf.space_before = Pt(6)
        pf.space_after = Pt(6)
        pf.keep_with_next = True
        r = p.add_run(text)
        if is_en:
            bk.set_run_font(r, size=14, bold=True)
        else:
            bk.set_run_font(r, size=14, east="黑体", bold=False)
        return p

    def sub_heading(self, text: str, level=2):
        p = self._new_p()
        bk.set_spacing(p, first_indent=False, line=1.35, align=WD_ALIGN_PARAGRAPH.LEFT)
        pf = p.paragraph_format
        pf.space_before = Pt(6 if level == 2 else 4)
        pf.space_after = Pt(4 if level == 2 else 2)
        pf.keep_with_next = True
        r = p.add_run(text)
        bk.set_run_font(r, size=12, east="黑体", bold=True)
        return p

    def body(self, text: str, first_indent=True):
        p = self._new_p()
        bk.set_spacing(p, first_indent=first_indent, line=1.35, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        add_rich_runs(p, text, size=BODY_PT)
        return p

    def bullet(self, text: str):
        p = self._new_p()
        bk.set_spacing(p, first_indent=False, line=1.35, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        p.paragraph_format.left_indent = Pt(BODY_PT * 2)
        p.paragraph_format.first_line_indent = Pt(-BODY_PT)
        add_rich_runs(p, "• " + text, size=BODY_PT)
        return p

    def equation(self, latex: str, num: str):
        p = self._new_p()
        bk.set_spacing(p, first_indent=False, line=1.35, align=WD_ALIGN_PARAGRAPH.LEFT)
        pf = p.paragraph_format
        pf.tab_stops.add_tab_stop(Cm(bk.TEXT_WIDTH_CM / 2), alignment=1)
        pf.tab_stops.add_tab_stop(Cm(bk.TEXT_WIDTH_CM - 0.05), alignment=2)
        bk.set_run_font(p.add_run("\t"), size=BODY_PT)
        try:
            p._p.append(latex_to_omml(latex))
        except Exception:
            bk.set_run_font(p.add_run(latex), size=BODY_PT)
        if num:
            bk.set_run_font(p.add_run(f"\t（{num}）"), size=BODY_PT)
        return p

    def algo_box(self, lines):
        t = self.doc.add_table(rows=1, cols=1)
        if self.anchor is not None:
            self.anchor.addprevious(t._tbl)
        bk.set_table_borders_three_line_single(t) if hasattr(bk, "set_table_borders_three_line_single") else None
        # 上下粗线算法框
        tblPr = t._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge, sz, val in (
            ("top", "12", "single"),
            ("bottom", "12", "single"),
            ("left", "0", "none"),
            ("right", "0", "none"),
            ("insideH", "0", "none"),
            ("insideV", "0", "none"),
        ):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), sz)
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "000000")
            borders.append(el)
        old = tblPr.find(qn("w:tblBorders"))
        if old is not None:
            tblPr.remove(old)
        tblPr.append(borders)

        cell = t.rows[0].cells[0]
        cell.width = Cm(bk.TEXT_WIDTH_CM)
        cell.text = ""
        for idx, ln in enumerate(lines):
            p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
            bk.set_spacing(p, first_indent=False, line=1.25, align=WD_ALIGN_PARAGRAPH.LEFT)
            if idx == 0:
                # 标题下方细线感：加一点段后间距
                p.paragraph_format.space_after = Pt(3)
            add_rich_runs(p, ln, size=SMALL_PT)
        # 算法框后空小段间距
        sp = self._new_p()
        bk.set_spacing(sp, first_indent=False, line=1.0)
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2)

    def figure(self, img_path: Path, caption: str, width_cm=11.5):
        img = DocxImage.from_file(str(img_path))
        w_cm = width_cm
        h_cm = w_cm * img.px_height / img.px_width
        if h_cm > 9.5:
            w_cm = 9.5 * img.px_width / img.px_height
        p = self._new_p()
        bk.set_spacing(p, first_indent=False, line=1.15, align=WD_ALIGN_PARAGRAPH.CENTER)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(img_path), width=Cm(w_cm))

        cp = self._new_p()
        bk.set_spacing(cp, first_indent=False, line=1.25, align=WD_ALIGN_PARAGRAPH.CENTER)
        cp.paragraph_format.space_after = Pt(6)
        bk.set_run_font(cp.add_run(caption), size=SMALL_PT, bold=True)


def render_md_section(w: TransWriter, md_text: str, base_dir: Path, is_en=False):
    lines = md_text.splitlines()
    i, n = 0, len(lines)
    while i < n:
        raw = lines[i].rstrip()
        s = raw.strip()
        if not s or s == "---":
            i += 1
            continue
        if s.startswith("# "):
            w.paper_title(s[2:].strip(), is_en=is_en)
        elif s.startswith("### "):
            w.sub_heading(s[4:].strip(), level=2)
        elif s.startswith("#### "):
            w.sub_heading(s[5:].strip(), level=3)
        elif s.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((\S+)\)", s)
            if m:
                cap, rel = m.group(1), m.group(2)
                img_path = (base_dir / rel).resolve()
                w_cm = 8.5 if "fig1" in rel else 12.5
                w.figure(img_path, cap, width_cm=w_cm)
        elif s.startswith("$$"):
            m = re.search(r"\\tag\{([^}]*)\}", s)
            num = m.group(1) if m else ""
            ltx = re.sub(r"\\tag\{[^}]*\}", "", s.strip("$")).strip()
            w.equation(ltx, num)
        elif s.startswith(">"):
            blk = []
            while i < n and lines[i].strip().startswith(">"):
                blk.append(lines[i].strip()[1:].lstrip())
                i += 1
            w.algo_box(blk)
            continue
        elif s.startswith("- "):
            w.bullet(s[2:].strip())
        elif s.startswith("**关键词**") or s.startswith("**Keywords**") or s.startswith("**作者**") or s.startswith("**单位**") or s.startswith("**原文出处**") or s.startswith("**翻译范围**"):
            w.body(s, first_indent=False)
        else:
            w.body(s, first_indent=True)
        i += 1


def build_docx():
    doc = Document(str(TPL))
    remove_template_notes(doc)
    paras = doc.paragraphs

    # 1. 封面题目（分两行，三号 16pt 宋体居中，下划线对齐）
    p10 = paras[10]
    for r in list(p10.runs):
        r._element.getparent().remove(r._element)
    pPr10 = p10._p.get_or_add_pPr()
    ind10 = pPr10.find(qn("w:ind"))
    if ind10 is not None:
        pPr10.remove(ind10)
    pf10 = p10.paragraph_format
    pf10.left_indent = Pt(18)
    pf10.first_line_indent = Pt(0)
    pf10.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf10.line_spacing = 1.4
    lbl = p10.add_run("题\u3000\u3000目：")
    bk.set_run_font(lbl, size=16)
    r_line1 = p10.add_run()
    line_em = 18
    pad1 = max(2, line_em - len(TITLE_LINES[0]))
    r_line1.text = ("\u3000" * (pad1 // 2)) + TITLE_LINES[0] + ("\u3000" * (pad1 - pad1 // 2))
    bk.set_run_font(r_line1, size=16)
    r_line1.underline = True

    p11 = paras[11]
    for r in list(p11.runs):
        r._element.getparent().remove(r._element)
    pPr11 = p11._p.get_or_add_pPr()
    ind11 = pPr11.find(qn("w:ind"))
    if ind11 is not None:
        pPr11.remove(ind11)
    pf11 = p11.paragraph_format
    pf11.first_line_indent = Pt(0)
    pf11.left_indent = Pt(18 + 16 * 5)
    pf11.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf11.line_spacing = 1.4
    r_line2 = p11.add_run()
    pad2 = max(2, line_em - len(TITLE_LINES[1]))
    r_line2.text = ("\u3000" * (pad2 // 2)) + TITLE_LINES[1] + ("\u3000" * (pad2 - pad2 // 2))
    bk.set_run_font(r_line2, size=16)
    r_line2.underline = True

    # 2. 封面其他信息行（统一宽度 17 全角单位，确保线条右端严格一致）
    cover_map = {
        14: STUDENT["dept"],
        15: STUDENT["major"],
        16: STUDENT["clazz"],
        17: STUDENT["sid"],
        18: STUDENT["name"],
        19: STUDENT["advisor"],
    }
    for idx, val in cover_map.items():
        fill_underline_group(underline_groups(paras[idx])[0], val, width=17, size=14)

    # 填表日期：2027 年 3 月 14 日（5 + 1("年") + 4 + 1("月") + 5 + 1("日") = 17 全角单位，与上方完全等长）
    g20 = underline_groups(paras[20])
    fill_underline_group(g20[0], "2027", width=5, size=14)
    fill_underline_group(g20[1], "3", width=4, size=14)
    fill_underline_group(g20[2], "14", width=5, size=14)

    # 3. 清理第 2 节中的占位段落（P23..P33），保留 P22（承载封面分节符 sectPr）
    for p in list(paras[23:]):
        p._p.getparent().remove(p._p)

    # 4. 读取 Markdown，拆分为元信息、译文、英文原文
    md_raw = re.sub(r"<!--.*?-->", "", MD_SRC.read_text(encoding="utf-8"), flags=re.S)
    parts_orig = md_raw.split("## 原文")
    zh_part = parts_orig[0]
    en_part = parts_orig[1] if len(parts_orig) > 1 else ""

    meta_and_zh = zh_part.split("## 译文")
    meta_lines = [
        ln.strip()
        for ln in meta_and_zh[0].splitlines()
        if ln.strip().startswith("**原文出处**") or ln.strip().startswith("**翻译范围**")
    ]
    zh_body = meta_and_zh[1] if len(meta_and_zh) > 1 else zh_part

    # 在英文原文中也补上对应图1、图2、图3，使图文对照更完整（图注照录原文全文）
    en_body = en_part.replace(
        "We further measure the performance of context recall and precision.",
        "We further measure the performance of context recall and precision.\n\n"
        "![Figure 1: Screen capture of the FMEA chatbot. The user interface is kept simple. Clicking on context reveals the information retrieved from the FMEA-KG.](../_build/_bahr_figs/bahr_fig1.png)",
    ).replace(
        "within the KG schema.",
        "within the KG schema. Figure 2 shows a visualization of the complete FMEA schema.\n\n"
        "![Figure 2: Overview of the proposed schema for the FMEA, including the symbols, literals, and relations. The nodes (n₁–n₅) represent a failure mode and illustrate how depth-first search is conducted on the tree-like graph structure.](../_build/_bahr_figs/bahr_fig2.png)",
    ).replace(
        "This can be expressed by $\\mathrm{LLM}(h_{\\mathrm{process}}(\\mathcal{R}, c))$.",
        "This can be expressed by $\\mathrm{LLM}(h_{\\mathrm{process}}(\\mathcal{R}, c))$.\n\n"
        "![Figure 3: Sketch of the proposed KG-RAG framework. The information is retrieved either by utilizing the graph query language of the KG or by using vector search. The framework employs an LLM to generate the query and to serve the result.](../_build/_bahr_figs/bahr_fig3.png)",
    )
    if en_body.count("](../_build/_bahr_figs/") - en_part.count("](../_build/_bahr_figs/") != 3:
        raise SystemExit("英文原文中有插图锚点句没有匹配上：改动译文 md 的英文原文后，请同步更新上面三处 replace 的锚点句")

    # 锚点设为 body 末尾 sectPr
    sect_pr = doc.element.body.find(qn("w:sectPr"))
    w = TransWriter(doc, sect_pr)

    # 按照学校《13.毕业论文(设计)外文翻译封面样式》规定顺序：
    # 一、外文原文 -> 二、译文（同时合订 PDF 末尾再附完整 13 页原版论文 PDF）
    w.top_section_title("一、外文原文", page_break=False)
    for ml in meta_lines:
        w.body(ml, first_indent=False)
    render_md_section(w, en_body, MD_SRC.parent, is_en=True)

    w.top_section_title("二、译文", page_break=True)
    for ml in meta_lines:
        w.body(ml, first_indent=False)
    render_md_section(w, zh_body, MD_SRC.parent, is_en=False)

    ascii_docx = HERE / "_proc_out" / "proc_13_trans.docx"
    ascii_docx.parent.mkdir(parents=True, exist_ok=True)
    out_proc = ROOT / "过程文档" / "13.毕业论文(设计)外文翻译_王禹博.docx"
    out_root = ROOT / "外文翻译_基于知识图谱增强大模型的产线故障诊断系统设计与实现.docx"

    doc.save(str(ascii_docx))
    shutil.copy2(ascii_docx, out_proc)
    shutil.copy2(ascii_docx, out_root)
    print("saved docx:", out_proc)
    return ascii_docx, out_proc, out_root


def export_and_merge_pdf(ascii_docx: Path, out_proc: Path, out_root: Path):
    # 更新页码域并导出 Word 部分 PDF
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(HERE / "word_update.ps1"),
            "-Docx",
            str(ascii_docx),
        ],
        check=True,
    )
    shutil.copy2(ascii_docx, out_proc)
    shutil.copy2(ascii_docx, out_root)

    ascii_pdf = HERE / "_proc_out" / "proc_13_trans.pdf"
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(HERE / "word_pdf.ps1"),
            "-Docx",
            str(ascii_docx),
            "-Pdf",
            str(ascii_pdf),
        ],
        check=True,
    )
    print("exported word pdf:", ascii_pdf)


if __name__ == "__main__":
    a, p, r = build_docx()
    export_and_merge_pdf(a, p, r)
