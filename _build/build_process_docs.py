"""生成学校全套配套过程文档（统一同步新题目与学生信息），输出到 过程文档/ 目录。

包含：
1. 5.毕业论文(设计)资料袋封面_王禹博.docx
2. 6.毕业论文(设计)装订封面_王禹博.docx
3. 7.毕业设计任务书_王禹博.docx
4. 10.毕业论文(设计)原创性申明_王禹博.docx
5. 11.毕业设计评审表_王禹博.docx

用法：python -X utf8 _build/build_process_docs.py
"""
import copy
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

import build_kaiti as bk

ROOT = Path(__file__).resolve().parent.parent
TPL_DIR = ROOT / "_build" / "_tpl_docx"
OUT_DIR = ROOT / "过程文档"
ASCII_DIR = ROOT / "_build" / "_proc_out"

TITLE = "基于知识图谱增强大模型的产线故障诊断系统设计与实现"
TITLE_LINES = ("基于知识图谱增强大模型的产线", "故障诊断系统设计与实现")

STUDENT = {
    "dept": "信息学科部",
    "sub_dept": "计算机系",
    "major": "软件工程",
    "clazz": "软件工程234班",
    "sid": "7023123210",
    "name": "王禹博",
    "advisor": "邓伦丹",
    "advisor_title": "",  # 指导教师职称待用户确认后填写，暂留空下划线以便手填或后续重生成
    "dean": "黄玉水",
    "chair": "熊婷",
}


def remove_template_notes(doc):
    for r in doc.element.body.xpath(".//w:r[.//w:txbxContent][not(ancestor::w:txbxContent)]"):
        r.getparent().remove(r)


def underline_groups(par):
    groups, cur = [], []
    for r in par.runs:
        if r.underline:
            cur.append(r)
        elif cur:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def fill_underline_group(group, value, width=None, size=14):
    orig_w = sum(bk.display_width(r.text) for r in group)
    target_w = width if width is not None else orig_w
    val_w = bk.display_width(value)
    pad = max(2, target_w - val_w)
    left = pad // 2
    for r in group:
        r.text = ""
    group[0].text = " " * left + value + " " * (pad - left)
    bk.set_run_font(group[0], size=size)
    group[0].underline = True


def set_cell_centered(cell, text, size=12, bold=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(0)
    if text:
        bk.set_run_font(p.add_run(text), size=size, bold=bold)


def build_bag_cover():
    """5.毕业论文(设计)资料袋封面"""
    doc = Document(str(TPL_DIR / "tpl_07.docx"))
    remove_template_notes(doc)
    t = doc.tables[0]
    set_cell_centered(t.rows[0].cells[2], TITLE, size=12)
    set_cell_centered(t.rows[1].cells[2], STUDENT["name"], size=12)
    set_cell_centered(t.rows[1].cells[5], STUDENT["sid"], size=12)
    set_cell_centered(t.rows[1].cells[9], STUDENT["major"], size=12)
    set_cell_centered(t.rows[2].cells[2], STUDENT["dept"], size=12)
    set_cell_centered(t.rows[2].cells[5], STUDENT["advisor"], size=12)
    if STUDENT["advisor_title"]:
        set_cell_centered(t.rows[2].cells[9], STUDENT["advisor_title"], size=12)
    save_both(doc, "5.毕业论文(设计)资料袋封面_王禹博.docx", "proc_05_bag.docx")


def build_binding_cover():
    """6.毕业论文(设计)装订封面式样"""
    doc = Document(str(TPL_DIR / "tpl_08.docx"))
    remove_template_notes(doc)
    paras = doc.paragraphs

    # 避免 Heading 2 污染样式
    h2 = paras[4].style
    cover = doc.styles.add_style("Cover Title", WD_STYLE_TYPE.PARAGRAPH)
    cover.base_style = h2.base_style
    for tag in ("w:pPr", "w:rPr"):
        src = h2.element.find(qn(tag))
        if src is not None:
            old = cover.element.find(qn(tag))
            if old is not None:
                cover.element.remove(old)
            cover.element.append(copy.deepcopy(src))
    for el in cover.element.iter(qn("w:outlineLvl")):
        el.getparent().remove(el)
    paras[4].style = cover

    # 年份（2023—2027年）
    for r in list(paras[5].runs):
        r._element.getparent().remove(r._element)
    bk.set_run_font(paras[5].add_run("（2023—2027年）"), size=14)
    paras[5].alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 题目分两行，下划线等宽居中对齐
    g1 = underline_groups(paras[9])[0]
    line_w = 40
    fill_underline_group(g1, TITLE_LINES[0], width=line_w, size=16)

    # 第二行题目放在 paras[10]，左缩进与第一行下划线起点对齐（“题   目”共 7 半角字符 = 3.5 全角）
    p10 = paras[10]
    for r in list(p10.runs):
        r._element.getparent().remove(r._element)
    pf10 = p10.paragraph_format
    pf10.first_line_indent = Pt(0)
    pf10.left_indent = Pt(16 * 3.5)
    pf10.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf10.line_spacing = 1.35
    r2 = p10.add_run()
    pad2 = max(2, line_w - bk.display_width(TITLE_LINES[1]))
    r2.text = " " * (pad2 // 2) + TITLE_LINES[1] + " " * (pad2 - pad2 // 2)
    bk.set_run_font(r2, size=16)
    r2.underline = True

    # 封面各字段统一宽度 32 半角单位
    fields = {
        12: STUDENT["dept"],
        13: STUDENT["major"],
        14: STUDENT["clazz"],
        15: STUDENT["sid"],
        16: STUDENT["name"],
        17: STUDENT["advisor"],
    }
    for idx, val in fields.items():
        fill_underline_group(underline_groups(paras[idx])[0], val, width=32, size=14)

    # 底部年月：2027 年 4 月
    for r in list(paras[20].runs):
        r._element.getparent().remove(r._element)
    bk.set_run_font(paras[20].add_run("2027 年 4 月"), size=16, bold=True)
    paras[20].alignment = WD_ALIGN_PARAGRAPH.CENTER

    save_both(doc, "6.毕业论文(设计)装订封面_王禹博.docx", "proc_06_bind.docx")


def build_declaration():
    """10.毕业论文(设计)原创性申明"""
    doc = Document(str(TPL_DIR / "tpl_01.docx"))
    remove_template_notes(doc)
    save_both(doc, "10.毕业论文(设计)原创性申明_王禹博.docx", "proc_10_decl.docx")


def build_review_form():
    """11.毕业设计评审表"""
    doc = Document(str(TPL_DIR / "tpl_02.docx"))
    remove_template_notes(doc)
    paras = doc.paragraphs

    # P06: 题目（带悬挂缩进，两行下划线自动对齐）
    p6 = paras[6]
    for r in list(p6.runs):
        r._element.getparent().remove(r._element)
    pPr = p6._p.get_or_add_pPr()
    for tag in ("w:tabs", "w:ind", "w:spacing"):
        el = pPr.find(qn(tag))
        if el is not None:
            pPr.remove(el)
    pf6 = p6.paragraph_format
    pf6.space_before = Pt(12)
    pf6.space_after = Pt(4)
    pf6.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf6.line_spacing = 1.5
    pf6.left_indent = Pt(14 * 1.5 + 16 * 3)
    pf6.first_line_indent = Pt(-16 * 3)
    lbl = p6.add_run("题目：")
    bk.set_run_font(lbl, size=16)
    lbl.underline = False
    val = p6.add_run("  " + TITLE + "  " + " " * 26)
    bk.set_run_font(val, size=16)
    val.underline = True

    # P09: 学科部、系
    g9 = underline_groups(paras[9])
    fill_underline_group(g9[0], STUDENT["dept"], width=17, size=14)
    fill_underline_group(g9[1], STUDENT["sub_dept"], width=15, size=14)

    # P10: 专业班级
    fill_underline_group(underline_groups(paras[10])[0], STUDENT["clazz"], width=36, size=14)

    # P11: 学生姓名、学号
    g11 = underline_groups(paras[11])
    fill_underline_group(g11[0], STUDENT["name"], width=16, size=14)
    fill_underline_group(g11[1], STUDENT["sid"], width=14, size=14)

    # P12: 指导教师、职称
    g12 = underline_groups(paras[12])
    fill_underline_group(g12[0], STUDENT["advisor"], width=16, size=14)
    fill_underline_group(g12[1], STUDENT["advisor_title"], width=14, size=14)

    save_both(doc, "11.毕业设计评审表_王禹博.docx", "proc_11_review.docx")


def _append_body_para(cell, text):
    p = cell.add_paragraph()
    bk.set_spacing(p, first_indent=True, line=1.35, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    bk.add_inline(p, text, size=12, cite_superscript=False)
    return p


def build_task_book():
    """7.毕业设计任务书"""
    doc = Document(str(TPL_DIR / "tpl_09.docx"))
    remove_template_notes(doc)
    paras = doc.paragraphs

    # 1) 封面题目（paras[7] 自带悬挂缩进，补足空格使两行下划线右端对齐）
    p7 = paras[7]
    ug7 = underline_groups(p7)[0]
    for r in ug7:
        r.text = ""
    ug7[0].text = TITLE + " " * 68
    bk.set_run_font(ug7[0], size=16)
    ug7[0].underline = True

    # 2) 封面单字段行（统一宽度 39）
    single_fields = {
        10: STUDENT["dept"],
        11: STUDENT["major"],
        12: STUDENT["clazz"],
        13: STUDENT["sid"],
        14: STUDENT["name"],
        15: "2026年11月16日—2027年4月25日",
        17: STUDENT["dean"],
        18: "2026年11月",
    }
    for idx, val in single_fields.items():
        fill_underline_group(underline_groups(paras[idx])[0], val, width=39, size=14)

    # P16: 指导教师 + 职称（总宽度与 39 对齐：17 + 6("职称：") + 16 = 39）
    g16 = underline_groups(paras[16])
    fill_underline_group(g16[0], STUDENT["advisor"], width=17, size=14)
    fill_underline_group(g16[1], STUDENT["advisor_title"], width=16, size=14)

    # 3) 表 T0：一、二、三、四、五
    t0 = doc.tables[0]

    # 一、毕业设计的要求和内容
    c0 = t0.rows[0].cells[0]
    for p in list(c0.paragraphs[1:]):
        p._p.getparent().remove(p._p)
    req_paras = [
        "1. 原始数据：依托某汽车零部件制造企业机加工车间2023—2025年积累的15319条真实设备维修记录（含区域、设备编号、故障现象、故障原因及解决对策等字段）。",
        "2. 技术要求：（1）设计包含区域、设备、部件、故障现象、故障原因和处理措施六类实体的故障本体，结合大模型抽取、规则校验、专家复核与实体规范化构建Neo4j故障知识图谱，保留来源记录编号实现溯源；（2）设计基于图谱实体词典、IDF加权二元字组覆盖度与BGE-M3语义向量的统一检索方法，结合Qdrant向量库实现知识图谱子图与相似历史记录检索；（3）将检索到的知识图谱链路与相似历史记录组织为结构化证据，调用大模型生成按原因分支、先易后难排序的排查决策树，并在无网络或大模型不可用时自动按规则生成决策树；（4）开发Web端诊断与图谱管理界面，实现分阶段流式返回、图谱交互高亮与证据溯源。",
        "3. 工作要求：严格遵守毕业设计学术规范，独立完成需求分析、总体设计、核心模块编码实现、对比与消融实验评估、外文资料翻译及毕业设计论文撰写。",
    ]
    for txt in req_paras:
        _append_body_para(c0, txt)

    # 二、毕业设计图纸内容、张数及要求
    c1 = t0.rows[1].cells[0]
    _append_body_para(
        c1,
        "绘制系统技术路线图、用例图、总体架构图、故障知识图谱本体与图模式图、三阶段诊断时序图、统一检索与决策树生成流程图等设计图表不少于6幅，要求逻辑清晰、符号规范，符合学校毕业设计编写格式规范。",
    )

    # 三、毕业设计计算书、实物内容及要求
    c2 = t0.rows[2].cells[0]
    for p in list(c2.paragraphs[1:]):
        p._p.getparent().remove(p._p)
    _append_body_para(
        c2,
        "1. 提交可独立运行与现场演示的《基于知识图谱增强大模型的产线故障诊断系统》软件1套（含Vue前端、FastAPI后端、Neo4j故障知识图谱及Qdrant向量检索库）；",
    )
    _append_body_para(
        c2,
        "2. 完成图谱抽取质量抽检、检索对比实验、决策树消融实验与性能测试，提交完整毕业设计论文1份（正文不少于1.2万字，文字复制比符合学校规定）。",
    )

    # 四、毕业设计进度计划（与开题报告表2完全一致）
    schedule = [
        ("开题报告", "2026/11/16---2026/11/29", "查阅文献，明确研究方案，完成开题报告。"),
        ("需求分析与存储设计", "2026/11/30---2026/12/13", "完成需求分析、数据清洗，设计图谱本体、Neo4j图模式与Qdrant集合。"),
        ("系统总体结构设计", "2026/12/14---2026/12/27", "划分系统功能模块，设计大模型接入与无网规则决策树生成机制。"),
        ("核心模块设计与实验一", "2026/12/28---2027/01/10", "实现统一检索与决策树生成模块，完成图谱抽取质量评估实验。"),
        ("系统实现与论文初稿", "2027/01/11---2027/02/28", "完成系统全部前后端功能及检索、消融、性能实验，撰写论文初稿。"),
        ("系统联调与外文翻译", "2027/03/01---2027/03/14", "完成系统功能联调测试，完成外文专业文献翻译。"),
        ("完善系统与修改论文", "2027/03/15---2027/03/28", "根据指导教师意见完善系统细节，修改打磨毕业论文。"),
        ("论文定稿与查重检测", "2027/03/29---2027/04/11", "核对图表与参考文献格式，完成论文定稿与文字复制比检测。"),
        ("整理材料与准备答辩", "2027/04/12---2027/04/25", "整理归档毕业设计过程材料，制作答辩PPT并准备演示与答辩。"),
    ]
    for idx, (stage_name, date_str, note_str) in enumerate(schedule, start=5):
        row = t0.rows[idx]
        set_cell_centered(row.cells[1], stage_name, size=10.5)
        set_cell_centered(row.cells[3], date_str, size=10.5)
        p = row.cells[4].paragraphs[0]
        row.cells[4].text = ""
        p = row.cells[4].paragraphs[0]
        bk.set_spacing(p, first_indent=False, line=1.2, align=WD_ALIGN_PARAGRAPH.LEFT)
        bk.set_run_font(p.add_run(note_str), size=10.5)

    # 五、主要参考资料
    c14 = t0.rows[14].cells[0]
    for p in list(c14.paragraphs[1:]):
        p._p.getparent().remove(p._p)
    refs = [
        "[1] 陶家琦, 李心雨, 郑湃, 等. 制造领域知识图谱的应用研究现状与前沿[J]. 计算机集成制造系统, 2022, 28(12): 3720-3736.",
        "[2] PAN S, LUO L, WANG Y, et al. Unifying large language models and knowledge graphs: a roadmap[J]. IEEE Transactions on Knowledge and Data Engineering, 2024, 36(7): 3580-3599.",
        "[3] LEWIS P, PEREZ E, PIKTUS A, et al. Retrieval-augmented generation for knowledge-intensive NLP tasks[C]//Advances in Neural Information Processing Systems 33. 2020: 9459-9474.",
        "[4] 刘晶, 唐震, 王晓茜, 等. 基于元学习的设备故障知识图谱构建及推理方法[J]. 计算机集成制造系统, 2023, 29(11): 3600-3613.",
        "[5] CHEN J, XIAO S, ZHANG P, et al. M3-Embedding: multi-linguality, multi-functionality, multi-granularity text embeddings through self-knowledge distillation[C]//Findings of ACL 2024. 2024: 2318-2335.",
        "[6] BAHR L, WEHNER C, WEWERKA J, et al. Knowledge graph enhanced retrieval-augmented generation for failure mode and effects analysis[J]. Journal of Industrial Information Integration, 2025, 45: 100807.",
        "[7] 程玉杰, 胡峥, 高永梅, 等. 知识图谱与大模型融合驱动的航空电子装备故障诊断[J]. 航空学报, 2026, 47(19): 233284.",
        "[8] 刘雪颖, 云静, 李博, 等. 基于大型语言模型的检索增强生成综述[J]. 计算机工程与应用, 2025, 61(13): 1-25.",
    ]
    for ref in refs:
        p = c14.add_paragraph()
        bk.set_spacing(p, first_indent=False, line=1.25, align=WD_ALIGN_PARAGRAPH.LEFT)
        pf = p.paragraph_format
        pf.left_indent = Pt(21)
        pf.first_line_indent = Pt(-21)
        bk.set_run_font(p.add_run(ref), size=10.5)

    # 七、其他（学生提交）底部签名区对齐填写（避免超长换行）
    c_last = doc.tables[1].rows[6].cells[0]
    p_list = c_last.paragraphs
    fill_underline_group(underline_groups(p_list[15])[0], STUDENT["advisor"], width=18, size=14)
    fill_underline_group(underline_groups(p_list[16])[0], STUDENT["chair"], width=18, size=14)
    fill_underline_group(underline_groups(p_list[18])[0], "2026年11月16日", width=18, size=14)
    fill_underline_group(underline_groups(p_list[19])[0], STUDENT["name"], width=18, size=14)
    # p_list[20] 去掉字符额外间距使日期不折行，并与上方右端对齐
    for sp in p_list[20]._p.xpath(".//w:spacing"):
        if sp.getparent().tag == qn("w:rPr"):
            sp.getparent().remove(sp)
    fill_underline_group(underline_groups(p_list[20])[0], "2027年4月25日", width=15, size=14)

    save_both(doc, "7.毕业设计任务书_王禹博.docx", "proc_07_task.docx")


def save_both(doc, zh_name, ascii_name):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ASCII_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / zh_name
    ascii_path = ASCII_DIR / ascii_name
    doc.save(str(out_path))
    doc.save(str(ascii_path))
    print("saved:", out_path)


def main():
    build_bag_cover()
    build_binding_cover()
    build_task_book()
    build_declaration()
    build_review_form()


if __name__ == "__main__":
    main()
