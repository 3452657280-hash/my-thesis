"""在本地 %TEMP%（避开 OneDrive 文件同步锁）一键完成 Word 目录更新与 PDF 导出，再拷回仓库并执行版面体检。"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
# 自动使用当前运行的 Python 解释器（换电脑无需手动改路径）
CUR_PY = pathlib.Path(sys.executable)
_OLD_VENV = ROOT.parent / "fault_-ai_-project" / ".venv" / "Scripts" / "python.exe"
CONDA_PY = CUR_PY
VENV_PY = CUR_PY if not _OLD_VENV.exists() else CUR_PY

subprocess.run([str(CONDA_PY), "-X", "utf8", str(HERE / "kill_hung_word.py")], check=True)
subprocess.run([str(VENV_PY), "-X", "utf8", str(HERE / "build_thesis.py")], check=True)

import time
tmp_dir = pathlib.Path(tempfile.gettempdir()) / "my_thesis_build"
tmp_dir.mkdir(parents=True, exist_ok=True)
ts = int(time.time())
tmp_docx = tmp_dir / f"thesis_{ts}.docx"
tmp_pdf = tmp_dir / f"thesis_{ts}.pdf"
tmp_ps1 = tmp_dir / f"update_{ts}.ps1"

shutil.copy2(HERE / "_thesis_raw.docx", tmp_docx)

# 跨页表格：按 Word 实际分页拆表、加“续表X-Y”并重复表头（须在更新目录之前，标签会让正文后移）
subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                str(HERE / "word_continued_tables.ps1"), "-Docx", str(tmp_docx)], check=True)

ps_code = f"""
$docx = '{str(tmp_docx)}'
$pdf  = '{str(tmp_pdf)}'
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
$doc = $null
try {{
    $doc = $w.Documents.Open($docx)
    $doc.ActiveWindow.View.Type = 3
    foreach ($t in $doc.TablesOfContents) {{ $t.Update() }}
    $doc.Fields.Update() | Out-Null
    foreach ($t in $doc.TablesOfContents) {{ $t.Update() }}
    "pages=" + $doc.ComputeStatistics(2)
    $doc.Save()
    $doc.ExportAsFixedFormat($pdf, 17)
    "pdf_ok=" + (Test-Path $pdf)
}} finally {{
    if ($doc -ne $null) {{
        $doc.Saved = $true
        $doc.Close(0)
    }}
    $w.Quit()
}}
"""
tmp_ps1.write_text(ps_code, encoding="ascii")

subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(tmp_ps1)], check=True)

shutil.copy2(tmp_docx, ROOT / "论文_基于知识图谱增强大模型的产线故障诊断系统设计与实现.docx")
shutil.copy2(tmp_pdf, ROOT / "论文_基于知识图谱增强大模型的产线故障诊断系统设计与实现.pdf")
try:
    shutil.copy2(tmp_docx, HERE / "_thesis.docx")
except PermissionError:
    pass
shutil.copy2(tmp_pdf, HERE / "_thesis.pdf")

subprocess.run([str(CONDA_PY), "-X", "utf8", str(HERE / "audit_layout.py")], check=True)


