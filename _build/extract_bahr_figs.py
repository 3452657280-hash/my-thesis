"""从 Bahr2025_original.pdf 裁剪图1、图2、图3，供外文翻译插图使用。"""
import pathlib
import fitz

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_build" / "_bahr_figs"
OUT.mkdir(parents=True, exist_ok=True)

doc = fitz.open(str(ROOT / "_build" / "Bahr2025_original.pdf"))

# 先输出第2、5、6页的文本块位置，精确找到 Caption 的 y 坐标
for pno in (1, 4, 5):
    page = doc[pno]
    print(f"=== Page {pno+1} ({page.rect}) ===")
    for b in page.get_text("blocks"):
        txt = b[4].strip().replace("\n", " ")[:60]
        if any(k in txt for k in ("Figure", "Algorithm", "KG enhanced")):
            print(f"  rect=({b[0]:.1f}, {b[1]:.1f}, {b[2]:.1f}, {b[3]:.1f}) | {txt}")

crops = [
    (1, fitz.Rect(50, 62, 290, 350), "bahr_fig1.png"),
    (4, fitz.Rect(48, 62, 548, 260), "bahr_fig2.png"),
    (5, fitz.Rect(92, 62, 504, 238), "bahr_fig3.png"),
]
for pno, rect, name in crops:
    pix = doc[pno].get_pixmap(matrix=fitz.Matrix(3, 3), clip=rect)
    pix.save(str(OUT / name))
    print("saved:", name, pix.width, pix.height)
