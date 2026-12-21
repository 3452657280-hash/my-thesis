r"""南昌大学科学技术学院·计算机系·2027届本科毕业设计《资料袋》一键归档与打印合订脚本。

运行方式：
    python -X utf8 _build/build_archive.py

功能：
1. 在 %TEMP% 中调用 Word COM 将资料袋封面、装订封面、任务书（指导教师下达的正式版）、开题报告、原创性申明、评审表的 docx 统一导出为定版 PDF；
2. 按照《5.毕业论文(设计)资料袋封面》与《6.毕业论文(设计)装订封面》规定的学校装袋/装订顺序，在根目录创建并清空重整：
   `毕业设计资料袋_7023123210_王禹博/`
   ├── 00_资料袋封面/
   ├── 01_毕业论文装订册（按装订顺序）/（按序包含：装订封面→任务书→开题报告→学位论文，并额外生成一份一键合订打印版 PDF）
   ├── 02_开题报告（单行本）/
   ├── 03_外文资料翻译及原文/（外文原文节选及中文译文 + 英文原文全文 + 合订打印版 PDF）
   ├── 04_评审表与答辩材料/（毕业设计评审表 + 原创性申明单页备用 + 答辩PPT与讲稿）
   └── 00_装袋核对与打印签字指南.md
3. 只打包现有成品，不重跑论文、开题、外文翻译、PPT 等上游构建脚本。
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
# 指导教师填写并下达的正式任务书（只复制，不改原文件；老师重新下达更正版后替换此文件再重跑）
TPL_ROOT = ROOT / "本科生毕业论文(设计)规范性材料-计算机系-2027届（各文档模板）" / "本科生毕业论文(设计)规范性材料-计算机系-2027届（各文档模板）"
OFFICIAL_TASK = TPL_ROOT / "7.毕业设计任务书（计算机系20261027）.docx"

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
    shutil.copy2(OFFICIAL_TASK, task_docx)  # 装订指导教师下达的正式任务书，不用脚本生成的建议稿
    # 任务书 PDF 每次都由 Word 从上面的 docx 重新导出（见下方 to_convert），不再沿用旧产物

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

    # 原创性申明（单页备用）与评审表，和上面的封面、任务书、开题报告一起由 Word 导出 PDF
    decl_docx = d04 / f"02_毕业论文(设计)原创性申明_单页备用_{STU_NAME}.docx"
    decl_pdf = d04 / f"02_毕业论文(设计)原创性申明_单页备用_{STU_NAME}.pdf"
    shutil.copy2(PROC / "10.毕业论文(设计)原创性申明_王禹博.docx", decl_docx)

    review_docx = d04 / f"01_毕业设计评审表_{STU_NAME}.docx"
    review_pdf = d04 / f"01_毕业设计评审表_{STU_NAME}.pdf"
    shutil.copy2(PROC / "11.毕业设计评审表_王禹博.docx", review_docx)

    to_convert = [
        (bag_cover_docx, bag_cover_pdf),
        (bind_cover_docx, bind_cover_pdf),
        (task_docx, task_pdf),
        (kaiti_docx_01, kaiti_pdf_01),
        (decl_docx, decl_pdf),
        (review_docx, review_pdf),
    ]

    print("Converting Word docs to PDF...")
    export_docx_batch_to_pdf(to_convert)
    with fitz.open(str(kaiti_pdf_01)) as doc_kaiti:
        kaiti_pages = doc_kaiti.page_count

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

    # 2) 02_开题报告（单行本，对应资料袋封面第 2 项“开题报告”）
    shutil.copy2(kaiti_docx_01, d02 / f"开题报告_{STU_ID}_{STU_NAME}.docx")
    shutil.copy2(kaiti_pdf_01, d02 / f"开题报告_{STU_ID}_{STU_NAME}.pdf")

    # 3) 03_外文资料翻译及原文（对应资料袋封面第 6 项“译文”，附外文原文）
    trans_merged_pdf = d03 / f"00_【合订打印版】外文资料翻译及原文_{STU_ID}_{STU_NAME}.pdf"
    shutil.copy2(ROOT / f"外文翻译_{TITLE}_合订版.pdf", trans_merged_pdf)
    shutil.copy2(
        ROOT / f"外文翻译_{TITLE}.docx",
        d03 / f"01_外文原文节选及中文译文_{STU_NAME}.docx",
    )
    if (HERE / "Bahr2025_original.pdf").exists():
        shutil.copy2(
            HERE / "Bahr2025_original.pdf",
            d03 / "02_外文原文_Bahr_et_al_2025_KG_Enhanced_RAG_FMEA.pdf",
        )

    # 4) 04_评审表与答辩材料（评审表对应资料袋封面第 7、8、9 项，不装订入论文册，单独交老师打分装袋；
    #    答辩PPT与讲稿列为第 12 项“其它”）
    shutil.copy2(
        ROOT / f"答辩PPT_{TITLE}.pptx",
        d04 / f"03_答辩PPT_{STU_ID}_{STU_NAME}.pptx",
    )
    ppt_pdf = d04 / f"03_答辩PPT_{STU_ID}_{STU_NAME}.pdf"
    shutil.copy2(ROOT / f"答辩PPT_{TITLE}.pdf", ppt_pdf)
    shutil.copy2(
        ROOT / f"答辩讲稿_{TITLE}.docx",
        d04 / f"04_答辩逐页讲稿_{STU_ID}_{STU_NAME}.docx",
    )
    shutil.copy2(
        ROOT / f"答辩讲稿_{TITLE}.md",
        d04 / f"04_答辩逐页讲稿_{STU_ID}_{STU_NAME}.md",
    )

    # 5) 生成《装袋核对与打印签字指南.md》（页数一律按实际 PDF 计算，避免说明文字过期）
    with fitz.open(str(trans_merged_pdf)) as doc_t:
        trans_total = doc_t.page_count
    orig_pages = 0
    if (HERE / "Bahr2025_original.pdf").exists():
        with fitz.open(str(HERE / "Bahr2025_original.pdf")) as doc_o:
            orig_pages = doc_o.page_count
    with fitz.open(str(review_pdf)) as doc_r:
        review_pages = doc_r.page_count
    with fitz.open(str(thesis_pdf_01)) as doc_th:
        thesis_pages = doc_th.page_count
    with fitz.open(str(ppt_pdf)) as doc_p:
        ppt_pages = doc_p.page_count
    readme = f"""# 毕业设计（论文）资料袋核对与打印签字指南

> **学生信息**：王禹博（学号：`7023123210`）｜信息学科部·计算机系·软件工程 234 班  
> **毕业设计题目**：基于知识图谱增强大模型的产线故障诊断系统设计与实现  
> **指导教师**：邓伦丹（副教授）  
> **重新打包命令**：`python -X utf8 _build/build_archive.py`（只打包现有成品；论文、开题等改动后须先重跑各自的构建脚本，见 AGENTS.md）

---

## 一、学校《资料袋封面》材料清单逐项对照

资料袋封面印有 12 项材料（1 任务书、2 开题报告、3 原创性申明、4 设计说明书、5 论文、6 译文、7 资格审查表、8 评阅人评审表、9 答辩评审表、10 图纸、11 软件或程序、12 其它），袋内有哪一项，就在封面该项的“袋内有者划 √”栏打勾。下表第一列即封面序号；第 4 项“设计说明书”（本课题以学位论文形式提交，是否划 √ 按系里要求）和第 10 项“图纸”（软件类课题，无单独图纸）没有单独文件：

| 资料袋封面序号 | 学校规定材料名称 | 份数 | 本归档包对应文件夹与文件 | 当前状态 |
| :-: | --- | :-: | --- | --- |
| 袋面 | **毕业论文（设计）资料袋封面** | 1 份 | `00_资料袋封面/毕业论文(设计)资料袋封面_王禹博.pdf` | 已填妥（贴档案袋外或随袋提交） |
| **1、3、5** | **任务书、原创性申明、论文**（与开题报告一并合订为学士学位论文装订册） | **1 本** | `01_毕业论文装订册（按装订顺序）/`<br>已按学校装订封面规定顺序合订为：<br>`00_【合订打印版】学士学位论文装订全册_7023123210_王禹博.pdf`（共 **{total_bound_pages} 页**） | 含装订外封面 + 任务书（指导教师下达版）+ 开题报告 + {thesis_pages} 页学位论文（致谢已定稿，密级已机打“公开”） |
| **2** | **开题报告** | 1 份 | `02_开题报告（单行本）/开题报告_7023123210_王禹博.pdf`（{kaiti_pages} 页） | 已定稿（亦含于装订册第 03 部分） |
| **6** | **译文**（附外文原文） | 1 份 | `03_外文资料翻译及原文/00_【合订打印版】外文资料翻译及原文_7023123210_王禹博.pdf`（{trans_total} 页） | 已定稿（封面、外文原文节选与中文译文共 {trans_total - orig_pages} 页在前，英文原文全文 {orig_pages} 页在后） |
| **7、8、9** | **资格审查表、评阅人评审表、答辩评审表**（即《毕业设计评审表》表一至表四，**切勿装订进论文册**） | 1 份 | `04_评审表与答辩材料/01_毕业设计评审表_王禹博.pdf`（{review_pages} 页） | 单独打印交指导教师、评阅教师与答辩小组评分签字后装入袋内 |
| **11** | **软件或程序（源码与实验数据）** | 1 份 | 代码仓库 `../fault_-ai_-project`（`main` 分支，勿用旧 `thesis` 分支）中的 `app/`、`frontend/src/`、`scripts/`、`tests/` 等源码（不含仓库根目录下的一次性处理脚本和中间文件），加本仓库 `data/` 下的实验原始结果（E1～E4 抽检表、评分表与对比记录；E1 抽检表与 E3 盲评表的设备号用 EQ 编号代替，E3 补评表与功能测试记录用真实设备号，已获公司同意；不含已停用的 `维修记录_脱敏.csv`）及本目录电子档；`CSV原数据与萃取/` 原始台账、Neo4j 图谱库和 Qdrant 向量库属企业生产数据，不随袋提交，确需提交须先征得公司同意 | 答辩后按系里通知刻盘/U盘或教务系统上传；刻录前确认所交文件中没有密钥或口令 |
| **12** | **其它：答辩演示 PPT 与逐页讲稿** | 1 套 | `04_评审表与答辩材料/03_答辩PPT_7023123210_王禹博.pptx`（{ppt_pages} 页宽屏，内嵌备注）及 `04_答辩逐页讲稿` | 内容以论文定稿数据为准，论文修改后需同步核对 |

---

## 二、学位论文装订顺序（严格对照《6.装订封面》第 2 页要求）

打印店胶装《学士学位论文》成册时，装订顺序如下（`01_毕业论文装订册` 内已按 `01`～`04` 编号排好，也可直接用 `00_【合订打印版】`）：

1. **装订外封面**（`01_学士学位论文装订封面_王禹博.pdf` 第 1 页，第 2 页为学校说明文字不装订）
2. **一、毕业设计（论文）任务书**（`02_毕业设计任务书_王禹博.pdf`，指导教师下达版）
3. **二、开题报告**（`03_开题报告_王禹博.pdf`）
4. **三、毕业设计（论文）主体**（`04_学士学位论文正文_王禹博.pdf`，共 {thesis_pages} 页，内部顺序已完全符合要求）：
   - 1、毕业设计（论文）内封面
   - 2、原创性申明与版权使用授权书（**打印后本人与导师手写签名**）
   - 3、中文摘要（页码 `I`）
   - 4、外文摘要 Abstract（页码 `II`）
   - 5、目录（页码自 `III` 起）
   - 6、正文第 1 章～第 7 章（阿拉伯数字页码从 `1` 起）
   - 7、参考文献（30 篇）
   - 8、致谢（已定稿，源文件 `论文/10_致谢.md`；如再补个人细节，改后重跑 `_build/rebuild_and_audit.py` 与 `_build/build_archive.py`）
   - 9、附录 A & 附录 B

---

## 三、定稿打印前最后 5 步检查单

1. **《致谢》**：已去掉占位并排入论文（`论文/10_致谢.md`）；如想补充个人细节，改这个文件后重跑 `_build/rebuild_and_audit.py` 与 `_build/build_archive.py`（不要直接改生成的 docx/pdf）。
2. **指导教师职称**：已确认为“副教授”，资料袋封面、评审表与论文内封面均已机打。
3. **请老师更正任务书**：装订的是指导教师下达的正式任务书，其中“含Vue前端”应为 React；“原始数据”一句列有“故障原因”字段，但原始台账没有原因列，原因字段是整理台账时推断补出的。这两处请老师更正后重新下达并签字（不要自行修改），拿到新文件后替换模板目录中的 `7.毕业设计任务书（计算机系20261027）.docx`，再重跑 `_build/build_archive.py`。`过程文档/7.毕业设计任务书_王禹博.docx` 是与正式版同文、已改好这两处的建议稿，可供老师参考。
4. **手写签名核对**：
   - 论文册内《原创性申明》：**作者签名 + 指导教师签名 + 日期**（必须手写，不可贴电子章）；
   - 《任务书》：第六部分 9 次指导的“学生主要工作”由本人手写，指导教师每两周签署审查意见并签章；末页“指导教师”“系负责人”“学生姓名”栏按老师要求签名；
   - 《开题报告》：学校模板没有评审签字栏，按指导教师要求提交即可；
   - 《毕业设计评审表》：单份打印不胶装，交指导教师、评阅人及答辩组签字盖章后装入资料袋。
5. **密级与授权书勾选**：装订外封面与论文内封面右上角的“密级”已机打“公开”；《学位论文版权使用授权书》中请手写勾选“不保密”，与密级保持一致。若公司或学院要求保密，先改 `_build/build_thesis.py` 的 `COVER[0]` 与 `_build/build_process_docs.py` 的 `SECRECY`，重跑后再勾选“保密”并填写解密年份。
"""
    (BAG_DIR / "00_装袋核对与打印签字指南.md").write_text(readme, encoding="utf-8")
    print(f"Archive built successfully: {BAG_DIR} (bound thesis total pages: {total_bound_pages})")


if __name__ == "__main__":
    main()
