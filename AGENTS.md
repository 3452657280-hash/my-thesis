# AGENTS.md

王禹博本科毕业设计《基于知识图谱增强大模型的产线故障诊断系统设计与实现》（南昌大学科学技术学院·计算机系·2027届，指导教师：邓伦丹）论文、过程文档、外文翻译与答辩材料目录。

- 论文与文档仓库：`my_thesis`（独立 Git 仓库，`origin` → `https://github.com/3452657280-hash/my-thesis.git`，分支 `main`；不同步公司公共盘）
- 配套故障诊断系统代码仓：`fault_-ai_-project` / `fault_ai_project`（`origin` → `https://github.com/3452657280-hash/fault_ai_project.git`，分支 `main`，已合并全部毕设提交并脱除明文密钥）
- 配套运行环境与数据仓：`fault-ai-data`（`origin` → `https://github.com/3452657280-hash/fault-ai-data.git`，Git 存轻量状态与一键拉取/启动脚本，GitHub Releases 存便携版 Java21+Neo4j 与 Qdrant 分包）

## 开工自检（每个新会话第一件事，不用用户提醒）
1. 先读 `docs/当前进度.md` 和 `.vio/skills/thesis-kg-llm-fault-diagnosis.md`（若工作区就是 `my_thesis` 可直接加载该 skill），用三五行复述当前进展、待确认项与下一步，再开始本次任务。
2. 交接口令：
   - 旧账号走之前：**「收工交接」**
   - 新账号接手时：**「接着上次：先读 AGENTS.md 和 docs/当前进度.md，再继续〔要做的事〕」**

## 工作方式与文档生成规则
- 开工前用 `manage_todo` 列计划，每完成一步立即标 `completed`。
- **严禁直接手工修改生成的 `.docx` / `.pdf` 成品**（重跑构建脚本会被覆盖），一律修改 Markdown 源文件或构建脚本后重新生成：
  - **毕业论文（66 页）**：改 `论文/*.md` 或 `_build/build_thesis.py` → 运行 `"C:\Users\uig42036\AppData\Local\miniconda3\python.exe" -X utf8 _build/rebuild_and_audit.py`（自动在 `%TEMP%` 调用本地 Word 更新目录与页码、导出 `论文_基于知识图谱增强大模型的产线故障诊断系统设计与实现.pdf` 与 `.docx` 并执行逐页版面体检）。
  - **开题报告（11 页）**：改 `01_开题报告.md` → 运行 `..\fault_-ai_-project\.venv\Scripts\python.exe -X utf8 _build/build_kaiti.py` + `_build/word_update.ps1`。
  - **学校配套过程文档（5 份）**：改 `_build/build_process_docs.py` → 输出到 `过程文档/`。
  - **外文翻译及合订版（19 页 Word / 32 页合订 PDF）**：改 `论文/外文翻译_Bahr2025_KG-RAG_FMEA.md` → 运行 `_build/build_translation.py` + `_build/merge_and_preview_trans.py`。
  - **答辩 PPT 与讲稿（12 页 16:9 宽屏，内嵌演讲者备注）**：改 `_build/build_ppt.py` 或 `答辩讲稿_基于知识图谱增强大模型的产线故障诊断系统设计与实现.md` → 运行 `"C:\Users\uig42036\AppData\Local\miniconda3\python.exe" -X utf8 _build/build_ppt.py` 与 `_build/build_defense_script.py`（直接落盘 `.pptx` + `.pdf` + `.docx`）。
  - **毕业设计资料袋一键归档（88 页装订全册合订版 + 4 袋分册）**：任何上游文档重出后，运行 `"C:\Users\uig42036\AppData\Local\miniconda3\python.exe" -X utf8 _build/build_archive.py` 即可刷新 `毕业设计资料袋_7023123210_王禹博/`。
- **安全与合规红线**：论文、截图、演示已获公司允许使用真实设备编号与区域名，但**严禁出现真实人名、API Key、明文密码、企业内网 URL/IP**。
- **代码冻结联动**：若在 `fault_-ai_-project` 修改了检索打分、图谱链路筛选或决策树生成逻辑，必须同步核查 E2a / E3 实验结果与论文第 5、6 章描述是否仍一致。

## 校验命令
```bat
REM 1) 论文全文查重风险与引用顺序核查
"..\fault_-ai_-project\.venv\Scripts\python.exe" -X utf8 _build\check_plagiarism.py

REM 2) 论文一键重生成 + Word 更新目录导出 PDF + 版面逐页体检
"C:\Users\uig42036\AppData\Local\miniconda3\python.exe" -X utf8 _build\rebuild_and_audit.py

REM 3) 配套系统代码单元测试（24 passed）
cd /d "C:\Users\uig42036\OneDrive - Aumovio SE\桌面\fault_-ai_-project" && .venv\Scripts\python.exe -X utf8 -m pytest tests -q -p no:cacheprovider
```
