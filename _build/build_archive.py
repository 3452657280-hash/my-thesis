r"""南昌大学科学技术学院·计算机系·2027届本科毕业设计《资料袋》一键归档与打印合订脚本。

运行方式：
    python -X utf8 _build/build_archive.py

功能：
1. 在 %TEMP% 中调用 Word COM 将尚未生成 PDF 的 docx（资料袋封面、装订封面、开题报告、原创性申明、评审表）统一导出为定版 PDF；
2. 按照《5.毕业论文(设计)资料袋封面》与《6.毕业论文(设计)装订封面》规定的学校装袋/装订顺序，在根目录创建并清空重整：
   `毕业设计资料袋_7023123210_王禹博/`
   ├── 00_资料袋封面/
   ├── 01_毕业论文装订成册（按序包含：装订封面→任务书→开题报告→学位论文66页，并额外生成一份一键合订打印版 PDF）/
   ├── 02_开题报告（单行本）/
   ├── 03_外文资料及译文（中文译文 + 英文原文 + 32页合订打印版 PDF）/
   ├── 04_评审与答辩材料（毕业设计评审表 + 原创性申明单页备用 + 12页答辩PPT与讲稿）/
   └── 00_装袋核对与打印签字指南.md
"""
from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import tempfile
import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROC = ROOT / "过程文档"
BAG_DIR = ROOT / "毕业设计资料袋_7023123210_王禹博"

STU_ID = "7023123210"
STU_NAME = "王禹博"
TITLE = "基于知识图谱增强大模型的产线故障诊断系统设计与实现"


def export_docx_batch_to_pdf(pairs: list[tuple[Path, Path]]) -> None:
    """用单次 Word COM 会话在 %TEMP% 中批量将 docx 转为 pdf，避开 OneDrive 文件锁。"""
    need = [(src, dst) for src, dst in pairs if src.exists()]
    if not need:
        return
    with tempfile.TemporaryDirectory(prefix="bag_pdf_") as td:
        td_path = Path(td)
        ps_lines = [
            "$ErrorActionPreference = 'Stop'",
            "$w = New-Object -ComObject Word.Application",
            "$w.Visible = $false",
            "$w.DisplayAlerts = 0",
            "try {",
        ]
        staged: list[tuple[Path, Path]] = []
        for idx, (src, dst) in enumerate(need):
            t_in = td_path / f"in_{idx}.docx"
            t_out = td_path / f"out_{idx}.pdf"
            shutil.copy2(src, t_in)
            staged.append((t_out, dst))
            ps_lines.append(f"  $d = $w.Documents.Open('{t_in}', $false, $true)")
            ps_lines.append(f"  $d.ExportAsFixedFormat('{t_out}', 17)")
            ps_lines.append("  $d.Close(0)")
        ps_lines.extend([
            "} finally {",
            "  $w.Quit()",
            "}",
        ])
        ps_file = td_path / "batch.ps1"
        ps_file.write_text("\n".join(ps_lines), encoding="utf-8")
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_file)],
            check=True,
            timeout=180,
        )
        for t_out, dst in staged:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(t_out, dst)


def merge_pdfs(pdf_list: list[Path], out_pdf: Path) -> int:
    """按顺序无损合并多份 PDF，返回总页数。"""
    merged = fitz.open()
    for p in pdf_list:
        with fitz.open(str(p)) as src:
            merged.insert_pdf(src)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    merged.save(str(out_pdf))
    total = len(merged)
    merged.close()
    return total


def main() -> None:
    # 准备清理并重建资料袋目录
    if BAG_DIR.exists():
        shutil.rmtree(BAG_DIR)

    d00 = BAG_DIR / "00_资料袋封面"
    d01 = BAG_DIR / "01_毕业论文装订册（按装订顺序）"
    d02 = BAG_DIR / "02_开题报告（单行本）"
    d03 = BAG_DIR / "03_外文资料翻译及原文"
    d04 = BAG_DIR / "04_评审表与答辩材料"
    for d in (d00, d01, d02, d03, d04):
        d.mkdir(parents=True, exist_ok=True)

    # 1) 拷贝各模块 Word/PPT/PDF 源文件到标准归档位
    bag_cover_docx = d00 / f"毕业论文(设计)资料袋封面_{STU_NAME}.docx"
    bag_cover_pdf = d00 / f"毕业论文(设计)资料袋封面_{STU_NAME}.pdf"
    shutil.copy2(PROC / "5.毕业论文(设计)资料袋封面_王禹博.docx", bag_cover_docx)

    bind_cover_docx = d01 / f"01_学士学位论文装订封面_{STU_NAME}.docx"
    bind_cover_pdf = d01 / f"01_学士学位论文装订封面_{STU_NAME}.pdf"
    shutil.copy2(PROC / "6.毕业论文(设计)装订封面_王禹博.docx", bind_cover_docx)

    task_docx = d01 / f"02_毕业设计任务书_{STU_NAME}.docx"
    task_pdf = d01 / f"02_毕业设计任务书_{STU_NAME}.pdf"
    shutil.copy2(PROC / "7.毕业设计任务书_王禹博.docx", task_docx)
    if (HERE / "_proc_out" / "proc_07_task.pdf").exists():
        shutil.copy2(HERE / "_proc_out" / "proc_07_task.pdf", task_pdf)

    kaiti_src = ROOT / f"开题报告_{TITLE}.docx"
    kaiti_docx_01 = d01 / f"03_开题报告_{STU_NAME}.docx"
    kaiti_pdf_01 = d01 / f"03_开题报告_{STU_NAME}.pdf"
    shutil.copy2(kaiti_src, kaiti_docx_01)

    thesis_src_docx = ROOT / f"论文_{TITLE}.docx"
    thesis_src_pdf = ROOT / f"论文_{TITLE}.pdf"
    thesis_docx_01 = d01 / f"04_学士学位论文正文_{STU_NAME}.docx"
    thesis_pdf_01 = d01 / f"04_学士学位论文正文_{STU_NAME}.pdf"
    shutil.copy2(thesis_src_docx, thesis_docx_01)
    shutil.copy2(thesis_src_pdf, thesis_pdf_01)

    # 转换缺失的 PDF
    decl_docx = d04 / f"02_毕业论文(设计)原创性申明_单页备用_{STU_NAME}.docx"
    decl_pdf = d04 / f"02_毕业论文(设计)原创性申明_单页备用_{STU_NAME}.pdf"
    shutil.copy2(PROC / "10.毕业论文(设计)原创性申明_王禹博.docx", decl_docx)

    review_docx = d04 / f"01_毕业设计评审表_{STU_NAME}.docx"
    review_pdf = d04 / f"01_毕业设计评审表_{STU_NAME}.pdf"
    shutil.copy2(PROC / "11.毕业设计评审表_王禹博.docx", review_docx)

    to_convert = [
        (bag_cover_docx, bag_cover_pdf),
        (bind_cover_docx, bind_cover_pdf),
        (kaiti_docx_01, kaiti_pdf_01),
        (decl_docx, decl_pdf),
        (review_docx, review_pdf),
    ]
    if not task_pdf.exists():
        to_convert.append((task_docx, task_pdf))

    print("Converting Word docs to PDF...")
    export_docx_batch_to_pdf(to_convert)

    # 装订册说明页第2页是模板自带的《装订要求说明》，只取装订封面第1页参与合订，同时保留原2页PDF供查阅
    bind_cover_page1_pdf = d01 / f"_cover_p1.pdf"
    with fitz.open(str(bind_cover_pdf)) as doc_cov:
        one = fitz.open()
        one.insert_pdf(doc_cov, from_page=0, to_page=0)
        one.save(str(bind_cover_page1_pdf))
        one.close()

    combined_thesis_pdf = d01 / f"00_【合订打印版】学士学位论文装订全册_{STU_ID}_{STU_NAME}.pdf"
    total_bound_pages = merge_pdfs(
        [bind_cover_page1_pdf, task_pdf, kaiti_pdf_01, thesis_pdf_01],
        combined_thesis_pdf,
    )
    bind_cover_page1_pdf.unlink(missing_ok=True)

    # 2) 02_开题报告（单行本，对应资料袋清单第 1 项独立备查）
    shutil.copy2(kaiti_docx_01, d02 / f"开题报告_{STU_ID}_{STU_NAME}.docx")
    shutil.copy2(kaiti_pdf_01, d02 / f"开题报告_{STU_ID}_{STU_NAME}.pdf")

    # 3) 03_外文资料翻译及原文（对应资料袋清单第 3 项：译文在前、原文在后）
    shutil.copy2(
        ROOT / f"外文翻译_{TITLE}_合订版.pdf",
        d03 / f"00_【合订打印版】外文资料翻译及原文_{STU_ID}_{STU_NAME}.pdf",
    )
    shutil.copy2(
        ROOT / f"外文翻译_{TITLE}.docx",
        d03 / f"01_外文资料中文译文_{STU_NAME}.docx",
    )
    if (HERE / "Bahr2025_original.pdf").exists():
        shutil.copy2(
            HERE / "Bahr2025_original.pdf",
            d03 / "02_外文原文_Bahr_et_al_2025_KG_Enhanced_LLM_FMEA.pdf",
        )

    # 4) 04_评审表与答辩材料（评审表不装订入论文册，单独交老师打分装袋；附答辩PPT与讲稿）
    shutil.copy2(
        ROOT / f"答辩PPT_{TITLE}.pptx",
        d04 / f"03_答辩PPT_{STU_ID}_{STU_NAME}.pptx",
    )
    shutil.copy2(
        ROOT / f"答辩PPT_{TITLE}.pdf",
        d04 / f"03_答辩PPT_{STU_ID}_{STU_NAME}.pdf",
    )
    shutil.copy2(
        ROOT / f"答辩讲稿_{TITLE}.docx",
        d04 / f"04_答辩逐页讲稿_{STU_ID}_{STU_NAME}.docx",
    )
    shutil.copy2(
        ROOT / f"答辩讲稿_{TITLE}.md",
        d04 / f"04_答辩逐页讲稿_{STU_ID}_{STU_NAME}.md",
    )

    # 5) 生成《装袋核对与打印签字指南.md》
    readme = f"""# 毕业设计（论文）资料袋核对与打印签字指南

> **学生信息**：王禹博（学号：`7023123210`）｜信息学科部·计算机系·软件工程 234 班  
> **毕业设计题目**：基于知识图谱增强大模型的产线故障诊断系统设计与实现  
> **指导教师**：邓伦丹（职称栏当前已按要求留白，确认职称后可手填或重跑脚本一键更新）  
> **一键重生成命令**：`python -X utf8 _build/build_archive.py`

---

## 一、学校《资料袋封面》材料清单逐项对照

根据学院《5.毕业论文(设计)资料袋封面》与《6.毕业论文(设计)装订封面》规范，袋内材料编号及本目录对应位置如下：

| 资料袋清单序号 | 学校规定材料名称 | 份数 | 本归档包对应文件夹与文件 | 当前状态 |
| :-: | --- | :-: | --- | --- |
| 袋面 | **毕业论文（设计）资料袋封面** | 1 份 | `00_资料袋封面/毕业论文(设计)资料袋封面_王禹博.pdf` | 已填妥（贴档案袋外或随袋提交） |
| **1** | **开题报告** | 1 份 | `02_开题报告（单行本）/开题报告_7023123210_王禹博.pdf`（11 页） | 已定稿（亦含于装订册第 03 部分） |
| **2** | **毕业论文（设计）装订册** | **1 本** | `01_毕业论文装订册（按装订顺序）/`<br>已按学校装订封面规定顺序合订为：<br>`00_【合订打印版】学士学位论文装订全册_7023123210_王禹博.pdf`（共 **{total_bound_pages} 页**） | 含装订外封面 + 任务书 + 开题报告 + 66 页学位论文（仅剩第 64 页《致谢》待定稿填入） |
| **3** | **外文资料及译文** | 1 份 | `03_外文资料翻译及原文/00_【合订打印版】外文资料翻译及原文_7023123210_王禹博.pdf`（32 页） | 已定稿（中文译文 13 页在前 + IEEE 英文原文 19 页在后） |
| **4** | **光盘或其它电子介质（软件工程源码与数据）** | 1 份 | 本地代码仓库 `../fault_-ai_-project`（`thesis` 分支 `cb3d4ec`）及本目录电子档 | 答辩后按系里通知刻盘/U盘或教务系统上传 |
| 另附 | **毕业设计评审表**（**切勿装订进论文册**） | 1 份 | `04_评审表与答辩材料/01_毕业设计评审表_王禹博.pdf`（3 页） | 单独打印交指导教师、评阅教师与答辩小组评分签字后装入袋内 |
| 答辩 | **答辩演示 PPT 与逐页讲稿** | 1 套 | `04_评审表与答辩材料/03_答辩PPT_7023123210_王禹博.pptx`（12 页宽屏，内嵌备注）及 `04_答辩逐页讲稿` | 已与 66 页定稿实验数据 100% 对齐 |

---

## 二、学位论文装订顺序（严格对照《6.装订封面》第 2 页要求）

打印店胶装《学士学位论文》成册时，装订顺序如下（`01_毕业论文装订册` 内已按 `01`～`04` 编号排好，也可直接用 `00_【合订打印版】`）：

1. **装订外封面**（`01_学士学位论文装订封面_王禹博.pdf` 第 1 页，第 2 页为学校说明文字不装订）
2. **一、毕业设计（论文）任务书**（`02_毕业设计任务书_王禹博.pdf`）
3. **二、开题报告**（`03_开题报告_王禹博.pdf`）
4. **三、毕业设计（论文）主体**（`04_学士学位论文正文_王禹博.pdf`，共 66 页，内部顺序已完全符合要求）：
   - 1、毕业设计（论文）内封面
   - 2、原创性申明与版权使用授权书（**打印后本人与导师手写签名**）
   - 3、中文摘要（页码 `I`）
   - 4、外文摘要 Abstract（页码 `II`）
   - 5、目录（页码 `III`–`IV`）
   - 6、正文第 1 章～第 7 章（阿拉伯数字页码从 `1` 起）
   - 7、参考文献（30 篇）
   - 8、致谢（第 64 页，补入正文后重跑 `_build/rebuild_and_audit.py` 与 `_build/build_archive.py` 即可）
   - 9、附录 A & 附录 B

---

## 三、定稿打印前最后 3 步检查单

1. **填入《致谢》**：将定稿致谢发给助手排入 `_build/build_thesis.py`（或替换第 64 页占位段），消除全文最后一处黄底提示。
2. **确认指导教师职称（可选手填或机打）**：目前所有表格及论文内封面的“职称”栏均已设为空白下划线（无任何 `【职称】` 字样）；问清邓伦丹老师职称后可重跑脚本机打，打印后手填亦完全合规。
3. **手写签名核对**：
   - 论文册内《原创性申明》：**作者签名 + 指导教师签名 + 日期**（必须手写，不可贴电子章）；
   - 《任务书》末页：**指导教师签名、系主任签名、学生签名**；
   - 《开题报告》评审页：**指导教师意见及签名、开题小组意见及签名**；
   - 《毕业设计评审表》：单份打印不胶装，交指导教师、评阅人及答辩组签字盖章后装入资料袋。
"""
    (BAG_DIR / "00_装袋核对与打印签字指南.md").write_text(readme, encoding="utf-8")
    print(f"Archive built successfully: {BAG_DIR} (bound thesis total pages: {total_bound_pages})")


if __name__ == "__main__":
    main()
