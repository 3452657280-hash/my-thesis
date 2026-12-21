"""将 答辩讲稿_基于知识图谱增强大模型的产线故障诊断系统设计与实现.md 生成排版清晰的 Word 讲稿文档，方便打印或平板阅读。"""
import re
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

import build_kaiti as bk

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "答辩讲稿_基于知识图谱增强大模型的产线故障诊断系统设计与实现.md"
OUT = ROOT / "答辩讲稿_基于知识图谱增强大模型的产线故障诊断系统设计与实现.docx"


def strip_math(text: str) -> str:
    """去掉 $…$ 数学标记，\\kappa 换成 κ（讲稿中只有 p 值、κ 值这类简单记号）。"""
    return re.sub(r"\$([^$]+)\$", r"\1", text.replace("\\kappa", "κ"))


def plain(text: str, keep_bold: bool = False) -> str:
    """标题和表格单元格不经过 add_md_runs：去掉 $…$ 与 `…` 标记，标题再去掉 **（表格的 ** 由 fill_cell 处理）。"""
    text = re.sub(r"`([^`]+)`", r"\1", strip_math(text))
    return text if keep_bold else re.sub(r"\*\*(.+?)\*\*", r"\1", text)


def add_md_runs(p, text: str, size=12):
    text = strip_math(text)
    for tok in re.split(r"(\*\*.+?\*\*|`[^`]+`|\*.+?\*)", text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            bk.set_run_font(p.add_run(tok[2:-2]), size=size, bold=True)
        elif tok.startswith("`") and tok.endswith("`"):
            bk.set_run_font(p.add_run(tok[1:-1]), size=size, west="Consolas")
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            bk.set_run_font(r, size=size)
            r.font.italic = True
            r.font.color.rgb = RGBColor(90, 90, 90)
        else:
            bk.set_run_font(p.add_run(tok), size=size)


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)

    lines = SRC.read_text(encoding="utf-8").splitlines()
    i, n = 0, len(lines)
    while i < n:
        s = lines[i].strip()
        if not s or s == "---":
            i += 1
            continue
        if s.startswith("# "):
            p = doc.add_paragraph()
            bk.set_spacing(p, first_indent=False, line=1.3, align=WD_ALIGN_PARAGRAPH.CENTER)
            p.paragraph_format.space_after = Pt(8)
            bk.set_run_font(p.add_run(plain(s[2:].strip())), size=16, east="黑体", bold=True)
        elif s.startswith("## "):
            p = doc.add_paragraph()
            bk.set_spacing(p, first_indent=False, line=1.35)
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            bk.set_run_font(p.add_run(plain(s[3:].strip())), size=14, east="黑体", bold=True)
        elif s.startswith("### "):
            p = doc.add_paragraph()
            bk.set_spacing(p, first_indent=False, line=1.35)
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(plain(s[4:].strip()))
            bk.set_run_font(r, size=12.5, east="黑体", bold=True)
            r.font.color.rgb = RGBColor(20, 60, 120)
        elif s.startswith("|"):
            blk = []
            while i < n and lines[i].strip().startswith("|"):
                blk.append(lines[i].strip())
                i += 1
            rows = [[c.strip() for c in r.strip("|").split("|")] for r in blk]
            header, data = rows[0], rows[2:]
            t = doc.add_table(rows=1 + len(data), cols=len(header))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            bk.three_line(t)
            for ci, h in enumerate(header):
                bk.fill_cell(t.cell(0, ci), plain(h, keep_bold=True), bold=True)
            for ri, row in enumerate(data, start=1):
                for ci, val in enumerate(row):
                    align = WD_ALIGN_PARAGRAPH.LEFT if ci == 3 else WD_ALIGN_PARAGRAPH.CENTER
                    bk.fill_cell(t.cell(ri, ci), plain(val, keep_bold=True), align=align)
            continue
        elif s.startswith("- ") or re.match(r"^\d+\.\s", s):
            p = doc.add_paragraph()
            bk.set_spacing(p, first_indent=False, line=1.4, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
            p.paragraph_format.left_indent = Pt(18)
            txt = "• " + s[2:].strip() if s.startswith("- ") else s
            add_md_runs(p, txt, size=11.5)
        else:
            p = doc.add_paragraph()
            bk.set_spacing(p, first_indent=True, line=1.45, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
            add_md_runs(p, s, size=12)
        i += 1

    doc.save(str(OUT))
    print("saved:", OUT)


if __name__ == "__main__":
    main()
