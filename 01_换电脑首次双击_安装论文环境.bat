@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================================
echo   正在为本机 Python 安装毕业论文/PPT/资料袋生成所需依赖...
echo ========================================================
python -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install python-docx python-pptx lxml pymupdf pillow openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.
echo [完成] 依赖安装完毕！请确保本机已安装 Microsoft Office（Word 和 PowerPoint 桌面版）。
pause
