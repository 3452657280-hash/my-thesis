"""全面精确扫描 _build/_thesis.pdf 与 template_shuxie.docx 的真实版面问题。"""
import pathlib
import sys
import re
import fitz
from docx import Document

ROOT = pathlib.Path(__file__).resolve().parent.parent


def footer_text(page):
    """页脚区域（页面最下 10%）的全部文字。"""
    h = page.rect.height
    return "".join(s["text"].strip() for b in page.get_text("dict")["blocks"] for ln in b.get("lines", [])
                   for s in ln["spans"] if s["bbox"][1] > 0.9 * h and s["text"].strip())


def audit_page_numbers(pdf):
    """正文页码须从 1 起逐页连续（模板文本框曾把两位数页码截成一位）。"""
    nums = [(i, footer_text(p)) for i, p in enumerate(pdf, start=1)]
    arabic = [(i, int(n)) for i, n in nums if n.isdigit()]
    if not arabic:
        print("[页码异常] 未读到任何阿拉伯数字页码")
        return
    first_i, first_n = arabic[0]
    bad = [(i, n, first_n + i - first_i) for i, n in arabic if n != first_n + i - first_i]
    for i, n, want in bad:
        print(f"[页码异常] P{i:02d}: 页脚显示 {n}，应为 {want}")
    print(f"正文页码 {first_n}–{arabic[-1][1]}（PDF 第 {first_i}–{arabic[-1][0]} 页），异常 {len(bad)} 处")


def audit_pdf(pdf_path=None):
    pdf = fitz.open(str(pdf_path or ROOT / "_build" / "_thesis.pdf"))
    print(f"Total PDF pages: {len(pdf)}")
    audit_page_numbers(pdf)
    for idx, page in enumerate(pdf, start=1):
        raw_blocks = page.get_text("blocks")
        # 文本块 + 图片（get_text("blocks") 默认不含图片，图片位置取自 get_image_info），过滤页眉页脚 (y < 65 or y > 775)
        items = []
        for info in page.get_image_info():
            y0, y1 = info["bbox"][1], info["bbox"][3]
            if y1 >= 65 and y0 <= 775:
                items.append((y0, y1, "IMG", "[IMAGE]"))
        for b in raw_blocks:
            if b[1] < 65 or b[1] > 775 or b[6] != 0:
                continue
            if b[4].strip():
                for ln in b[4].splitlines():
                    if ln.strip():
                        items.append((b[1], b[3], "TXT", ln.strip()))
        items.sort(key=lambda x: x[0])
        max_y = max((x[1] for x in items), default=0)

        # 1. 页面留白过多（max_y < 460，即下半页超过 45% 空白，排除章末页）
        next_first = ""
        if idx < len(pdf):
            nb = [b[4].strip() for b in pdf[idx].get_text("blocks") if b[6] == 0 and 65 <= b[1] <= 775 and b[4].strip()]
            next_first = nb[0].splitlines()[0].strip() if nb else ""
        is_before_new_chapter = bool(re.match(r"^(第\s*\d+\s*章|参考文献|致谢|附录[AB]|Abstract)", next_first)) or idx in (1, 2, 4, 8)
        if max_y < 480:
            tag = "章末/前置短页" if is_before_new_chapter else "非章末留白偏多"
            preview = [x[3][:30] for x in items[:3]]
            print(f"[{tag}] P{idx:02d}: max_y={max_y:.0f}/770, items={len(items)} | {preview} -> next={next_first[:22]!r}")

        # 2. 真正的图名与图片分离（图名在页首且其上方没有图片）
        if items and items[0][2] == "TXT" and re.match(r"^图\d+-\d+\s", items[0][3]):
            print(f"[真·图名掉页] P{idx:02d}: {items[0][3]}")

        # 3. 表名在页底无表，或表头孤立在页底（y > 650）
        for li, (y0, y1, kind, txt) in enumerate(items):
            if kind == "TXT" and re.match(r"^表\d+-\d+\s", txt) and y0 > 630:
                rem = [x[3] for x in items[li:]]
                print(f"[页底短表头] P{idx:02d} y={y0:.0f}: {rem}")

        # 4. 全部表格单元格断词扫描：检查单字/双字母被挤断行（如 CAUSED_B + Y、2461 + 0）
        for b in raw_blocks:
            if b[6] == 0 and 65 <= b[1] <= 775:
                lns = [x.strip() for x in b[4].splitlines() if x.strip()]
                for k in range(1, len(lns)):
                    prev, cur = lns[k - 1], lns[k]
                    if len(cur) <= 3 and re.fullmatch(r"[A-Za-z0-9_%/.]+", cur) and re.search(r"[A-Za-z0-9_]", prev[-1:]):
                        print(f"[单元格断词] P{idx:02d}: {prev!r} -> {cur!r}")


def inspect_abstract_template():
    doc = Document(str(ROOT / "_build" / "template_shuxie.docx"))
    print("\n=== template_shuxie.docx P41..P63（中英文摘要 + 目录）===")
    for i in range(41, 63):
        p = doc.paragraphs[i]
        pf = p.paragraph_format
        sect = p._p.xpath(".//w:sectPr")
        print(
            f"P{i:02d} sect={len(sect)} sb={pf.space_before.pt if pf.space_before else None} "
            f"sa={pf.space_after.pt if pf.space_after else None} ls={pf.line_spacing} text={p.text!r}"
        )


def inspect_declaration_xml():
    doc = Document(str(ROOT / "_build" / "template_shuxie.docx"))
    print("\n=== template_shuxie.docx P22..P42 详细内容（含文本框）===")
    for i in range(22, 42):
        p = doc.paragraphs[i]
        txbx = ["".join(t.text or "" for t in r.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")) for r in p._p.xpath(".//w:r[.//w:txbxContent]")]
        print(f"P{i:02d} text={p.text!r} txbx={txbx}")

    # 扫描全文所有表格的窄列折行（同一 x 坐标上下紧邻行的断词）
    pdf = fitz.open(str(ROOT / "_build" / "_thesis.pdf"))
    print("\n=== 全文表格单元格内不自然折行扫描 ===")
    for idx, page in enumerate(pdf, start=1):
        d = page.get_text("dict")
        spans = []
        for b in d["blocks"]:
            if b["type"] != 0:
                continue
            for ln in b["lines"]:
                x0, y0, x1, y1 = ln["bbox"]
                if y0 < 65 or y0 > 775:
                    continue
                txt = "".join(s["text"] for s in ln["spans"]).strip()
                sz = ln["spans"][0]["size"] if ln["spans"] else 12
                if txt and sz <= 11.0:  # 五号字（10.5pt）主要是表格内容与图名表名
                    spans.append((round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1), txt))
        # 按相近左边界或水平重叠分组找同一单元格内的上下两行
        for a_i, (ax0, ay0, ax1, ay1, atxt) in enumerate(spans):
            if re.match(r"^(表|图)\d+-\d+", atxt) or re.match(r"^\[", atxt):
                continue
            for bx0, by0, bx1, by1, btxt in spans[a_i + 1 :]:
                if 2 <= (by0 - ay1) <= 8 and abs((ax0 + ax1) / 2 - (bx0 + bx1) / 2) < 25:
                    # 同一居中短列折行，或者同一左对齐列折了 1-2 个字符
                    if len(btxt) <= 3 or re.search(r"[A-Za-z_0-9]$", atxt) and re.match(r"^[A-Za-z0-9]", btxt):
                        print(f"  P{idx:02d} y={ay0:.0f}: {atxt!r} / {btxt!r}")


if __name__ == "__main__":
    audit_pdf(sys.argv[1] if len(sys.argv) > 1 else None)  # 可传入其他 PDF 路径



