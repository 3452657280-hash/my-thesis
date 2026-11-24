"""渲染外文翻译 PDF 各页预览图，并将完整 13 页英文原版论文 PDF 追加合订。"""
import pathlib
import shutil
import fitz

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROC = ROOT / "_build" / "_proc_out"
P13 = PROC / "p13"
P13.mkdir(parents=True, exist_ok=True)

trans_pdf = PROC / "proc_13_trans.pdf"
orig_pdf = ROOT / "_build" / "Bahr2025_original.pdf"

doc = fitz.open(str(trans_pdf))
print("trans_pdf pages:", len(doc))
for idx, page in enumerate(doc, start=1):
    pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6))
    pix.save(str(P13 / f"page{idx:02d}.png"))

# 生成带 13 页英文原版全文附件的合订 PDF
merged = fitz.open(str(trans_pdf))
orig = fitz.open(str(orig_pdf))
merged.insert_pdf(orig)

merged_proc = ROOT / "过程文档" / "13.毕业论文(设计)外文翻译_含原版全文合订_王禹博.pdf"
merged_root = ROOT / "外文翻译_基于知识图谱增强大模型的产线故障诊断系统设计与实现_合订版.pdf"
merged.save(str(merged_proc))
shutil.copy2(merged_proc, merged_root)
print("merged total pages:", len(merged), "->", merged_proc)
