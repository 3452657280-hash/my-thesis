"""开题报告一键重生成：build_kaiti.py → 在 %TEMP%（避开 OneDrive 文件锁）用 Word 插入“续表”、更新域、导出 PDF → 拷回仓库。

用法：python -X utf8 _build/rebuild_kaiti.py
输出：根目录 开题报告_….docx（成品）、_build/_kaiti.docx（ASCII 路径副本）、_build/_kaiti.pdf（逐页检查用，不入库）。
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT_DOCX = ROOT / "开题报告_基于知识图谱增强大模型的产线故障诊断系统设计与实现.docx"
PS = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]

subprocess.run([sys.executable, "-X", "utf8", str(HERE / "kill_hung_word.py")], check=True)
subprocess.run([sys.executable, "-X", "utf8", str(HERE / "build_kaiti.py")], check=True)

tmp_dir = pathlib.Path(tempfile.gettempdir()) / "my_thesis_build"
tmp_dir.mkdir(parents=True, exist_ok=True)
ts = int(time.time())
tmp_docx = tmp_dir / f"kaiti_{ts}.docx"
tmp_pdf = tmp_dir / f"kaiti_{ts}.pdf"
shutil.copy2(HERE / "_kaiti.docx", tmp_docx)

subprocess.run(PS + [str(HERE / "word_continued_tables.ps1"), "-Docx", str(tmp_docx)], check=True)
subprocess.run(PS + [str(HERE / "word_update.ps1"), "-Docx", str(tmp_docx)], check=True)
subprocess.run(PS + [str(HERE / "word_pdf.ps1"), "-Docx", str(tmp_docx), "-Pdf", str(tmp_pdf)], check=True)

shutil.copy2(tmp_docx, OUT_DOCX)
shutil.copy2(tmp_docx, HERE / "_kaiti.docx")
shutil.copy2(tmp_pdf, HERE / "_kaiti.pdf")
print("开题报告:", OUT_DOCX)
print("检查用 PDF:", HERE / "_kaiti.pdf")
