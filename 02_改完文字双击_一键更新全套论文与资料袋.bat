@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================================
echo   正在一键重生成：毕业论文 + 过程文档 + 答辩PPT + 资料袋合订包
echo ========================================================
python -X utf8 _build\rebuild_and_audit.py
if errorlevel 1 goto :err
python -X utf8 _build\build_process_docs.py
if errorlevel 1 goto :err
python -X utf8 _build\build_ppt.py
if errorlevel 1 goto :err
python -X utf8 _build\build_defense_script.py
if errorlevel 1 goto :err
python -X utf8 _build\build_archive.py
if errorlevel 1 goto :err
echo.
echo [全部完成] 论文、PPT 与资料袋已全部刷新完毕！
pause
exit /b 0
:err
echo.
echo [出错] 请检查本机是否安装了 Python 依赖（先运行 01_换电脑首次双击_安装论文环境.bat）及 Microsoft Office。
pause
exit /b 1
