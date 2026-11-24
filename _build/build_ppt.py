r"""生成本科毕业设计答辩 PPT（16:9 宽屏，12 页，与答辩讲稿逐页对应并内嵌演讲者备注）。

输出：
- 答辩PPT_基于知识图谱增强大模型的产线故障诊断系统设计与实现.pptx
- 答辩PPT_基于知识图谱增强大模型的产线故障诊断系统设计与实现.pdf（若本机安装 PowerPoint）

用法：
"C:\Users\uig42036\AppData\Local\miniconda3\python.exe" -X utf8 _build/build_ppt.py
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIG_DIR = ROOT / "论文" / "fig"
SCRIPT_MD = ROOT / "答辩讲稿_基于知识图谱增强大模型的产线故障诊断系统设计与实现.md"

OUT_PPTX = ROOT / "答辩PPT_基于知识图谱增强大模型的产线故障诊断系统设计与实现.pptx"
OUT_PDF = ROOT / "答辩PPT_基于知识图谱增强大模型的产线故障诊断系统设计与实现.pdf"

# ---------------------------------------------------------------- 配色与字体规范
C_NAVY = RGBColor(15, 42, 74)        # 主深蓝 #0F2A4A
C_NAVY_DARK = RGBColor(10, 28, 52)   # 封面深底 #0A1C34
C_BLUE = RGBColor(29, 91, 162)       # 强调蓝 #1D5BA2
C_BLUE_LIGHT = RGBColor(236, 243, 252)  # 浅蓝卡片底
C_TEAL = RGBColor(13, 122, 111)      # 青绿（正确/提升）
C_TEAL_BG = RGBColor(232, 247, 244)
C_AMBER = RGBColor(194, 106, 16)     # 琥珀橙（痛点/警示）
C_AMBER_BG = RGBColor(254, 245, 232)
C_BG = RGBColor(247, 249, 252)       # 页面浅灰蓝底
C_WHITE = RGBColor(255, 255, 255)
C_BORDER = RGBColor(214, 223, 235)
C_TEXT = RGBColor(30, 41, 59)        # 主文字深灰蓝
C_MUTED = RGBColor(94, 108, 128)     # 次要说明字

FONT_CN = "微软雅黑"
FONT_EN = "Segoe UI"

SW, SH = 13.333, 7.5  # 16:9 英寸


def set_ea_font(run, font_cn=FONT_CN, font_en=FONT_EN):
    run.font.name = font_en
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = OxmlElement("a:ea")
        rpr.append(ea)
    ea.set("typeface", font_cn)


def style_run(run, text: str, size=14, bold=False, color=C_TEXT, italic=False):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    set_ea_font(run)


def add_rect(slide, x, y, w, h, fill=C_WHITE, border=C_BORDER, border_pt=1.0, radius=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if border is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    return shp


def add_textbox(slide, x, y, w, h, text="", size=14, bold=False, italic=False, color=C_TEXT,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.25):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    if text:
        for idx, ln in enumerate(text.split("\n")):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
            add_rich_runs(p, ln, size=size, bold=bold, italic=italic, color=color)
    return tf


def add_rich_runs(p, text: str, size=13.5, bold=False, italic=False, color=C_TEXT, accent=C_BLUE):
    """支持 **加粗高亮** 标记。"""
    tokens = re.split(r"(\*\*.+?\*\*)", text)
    for tok in tokens:
        if not tok:
            continue
        r = p.add_run()
        if tok.startswith("**") and tok.endswith("**"):
            style_run(r, tok[2:-2], size=size, bold=True, italic=italic, color=accent if not bold else color)
        else:
            style_run(r, tok, size=size, bold=bold, italic=italic, color=color)


def add_bullets(slide, x, y, w, h, items, size=13, space_after=6, line_spacing=1.25,
                color=C_TEXT, accent=C_BLUE, bullet="▪ "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        if bullet:
            rb = p.add_run()
            style_run(rb, bullet, size=size, bold=True, color=accent)
        add_rich_runs(p, item, size=size, color=color, accent=accent)
    return tf


def add_picture_contain(slide, img_path: Path, x, y, w, h, border=True):
    """将图片等比缩放居中放入 (x, y, w, h) 框内，绝不拉伸变形。"""
    if border:
        add_rect(slide, x, y, w, h, fill=C_WHITE, border=C_BORDER, border_pt=0.8, radius=False)
    pad = 0.08 if border else 0.0
    bx, by, bw, bh = x + pad, y + pad, w - 2 * pad, h - 2 * pad
    with Image.open(img_path) as im:
        iw, ih = im.size
    scale = min(bw / iw, bh / ih)
    pw, ph = iw * scale, ih * scale
    px = bx + (bw - pw) / 2
    py = by + (bh - ph) / 2
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), Inches(pw), Inches(ph))


def set_slide_bg(slide, color=C_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_chrome(slide, section_tag: str, title: str, page_no: int, total_pages: int = 12):
    """内容页统一页眉与页脚。"""
    set_slide_bg(slide, C_BG)
    # 顶部细深蓝装饰条
    add_rect(slide, 0, 0, SW, 0.08, fill=C_NAVY, border=None)
    # 章节胶囊标签
    badge = add_rect(slide, 0.55, 0.26, 1.35, 0.36, fill=C_NAVY, border=None, radius=True)
    tf = badge.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    style_run(p.add_run(), section_tag, size=11.5, bold=True, color=C_WHITE)
    # 页面主标题
    add_textbox(slide, 2.02, 0.20, 10.7, 0.48, title, size=22, bold=True, color=C_NAVY,
                anchor=MSO_ANCHOR.MIDDLE)
    # 标题下分割线
    add_rect(slide, 0.55, 0.76, SW - 1.10, 0.02, fill=C_BORDER, border=None)
    # 页脚
    add_rect(slide, 0.55, 7.12, SW - 1.10, 0.015, fill=C_BORDER, border=None)
    add_textbox(slide, 0.55, 7.15, 8.5, 0.28,
                "南昌大学科学技术学院 · 2027届本科毕业设计答辩  |  王禹博（指导教师：邓伦丹）",
                size=9.5, color=C_MUTED)
    add_textbox(slide, SW - 2.2, 7.15, 1.65, 0.28,
                f"{page_no} / {total_pages}", size=10, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)


def add_card_header(slide, x, y, w, h, title: str, accent=C_NAVY, fill=C_WHITE):
    """带左侧色条或顶部标题栏的卡片。"""
    add_rect(slide, x, y, w, h, fill=fill, border=C_BORDER, border_pt=1.0, radius=True)
    add_rect(slide, x, y, 0.08, h, fill=accent, border=None)
    add_textbox(slide, x + 0.18, y + 0.10, w - 0.30, 0.36, title, size=14.5, bold=True, color=accent)


def style_table(table, col_widths, header_bg=C_NAVY, font_size=11.5, row_h=0.40, highlight_row=None):
    for ci, w in enumerate(col_widths):
        table.columns[ci].width = Inches(w)
    for ri, row in enumerate(table.rows):
        row.height = Inches(row_h)
        is_hdr = ri == 0
        is_hi = highlight_row is not None and ri == highlight_row
        for ci, cell in enumerate(row.cells):
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            if is_hdr:
                cell.fill.fore_color.rgb = header_bg
            elif is_hi:
                cell.fill.fore_color.rgb = C_BLUE_LIGHT
            elif ri % 2 == 1:
                cell.fill.fore_color.rgb = C_WHITE
            else:
                cell.fill.fore_color.rgb = RGBColor(246, 248, 252)
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if (ci == 0 and not is_hdr) else PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.size = Pt(font_size)
                    r.font.bold = is_hdr or is_hi
                    r.font.color.rgb = C_WHITE if is_hdr else (C_NAVY if is_hi else C_TEXT)
                    set_ea_font(r)


def parse_speaker_notes() -> dict[int, str]:
    """从答辩讲稿 Markdown 解析第 1～12 页口播词写入 PPT 演讲者备注。"""
    if not SCRIPT_MD.exists():
        return {}
    txt = SCRIPT_MD.read_text(encoding="utf-8")
    notes: dict[int, str] = {}
    parts = re.split(r"^### 【第\s*(\d+)\s*页[：:][^】]*】", txt, flags=re.M)
    for idx in range(1, len(parts), 2):
        page_num = int(parts[idx])
        body = parts[idx + 1].split("\n## ")[0].split("\n---")[0].strip()
        body = re.sub(r"\*\*(.+?)\*\*", r"\1", body)
        body = re.sub(r"`([^`]+)`", r"\1", body)
        notes[page_num] = body
    return notes


# ================================================================ 12 页构建函数

def build_slide_01_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_NAVY_DARK)
    # 几何装饰色块
    add_rect(slide, 0, 0, 0.28, SH, fill=C_BLUE, border=None)
    add_rect(slide, 0.28, 0, 0.08, SH, fill=C_TEAL, border=None)
    add_rect(slide, 9.6, -0.5, 4.2, 2.2, fill=RGBColor(18, 48, 86), border=None)

    # 学校与答辩标识
    badge = add_rect(slide, 1.05, 1.05, 4.65, 0.46, fill=RGBColor(24, 62, 108),
                     border=RGBColor(64, 118, 184), border_pt=1.0, radius=True)
    tf = badge.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    style_run(p.add_run(), "南昌大学科学技术学院  ·  2027 届本科毕业设计答辩",
              size=13.5, bold=True, color=RGBColor(210, 230, 255))

    # 主标题（两行均衡排版）
    add_textbox(slide, 1.02, 1.85, 11.4, 1.65,
                "基于知识图谱增强大模型的产线\n故障诊断系统设计与实现",
                size=36, bold=True, color=C_WHITE, line_spacing=1.22)

    # 英文副标题
    add_textbox(slide, 1.05, 3.62, 11.2, 0.72,
                "Design and Implementation of a Production Line Fault Diagnosis System\n"
                "Based on Knowledge Graph Enhanced Large Language Model",
                size=13.5, italic=True, color=RGBColor(168, 194, 226), line_spacing=1.25)

    # 分隔装饰线
    add_rect(slide, 1.05, 4.55, 2.6, 0.06, fill=C_TEAL, border=None)

    # 学生与导师信息卡
    card = add_rect(slide, 1.05, 4.92, 11.2, 1.65, fill=RGBColor(17, 45, 78),
                    border=RGBColor(48, 88, 138), border_pt=1.0, radius=True)
    _ = card
    info_left = [
        "答 辩 人 ：王禹博（学号：7023123210）",
        "专业班级：软件工程专业  ·  软件工程 234 班",
    ]
    info_right = [
        "指导教师：邓伦丹",
        "院系归属：信息学科部  ·  计算机系",
    ]
    add_bullets(slide, 1.35, 5.18, 5.4, 1.25, info_left, size=14.5, space_after=10,
                color=RGBColor(235, 243, 255), accent=C_TEAL, bullet="▸ ")
    add_bullets(slide, 6.85, 5.18, 5.1, 1.25, info_right, size=14.5, space_after=10,
                color=RGBColor(235, 243, 255), accent=C_TEAL, bullet="▸ ")


def build_slide_02_bg(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "01 课题背景", "研究背景与车间现场排故痛点", 2)

    # 顶部三组核心数据指标卡
    kpis = [
        ("15,319 条", "2023—2025 年真实维修工单", "覆盖 3 个机加区域、99 台核心产线设备", C_BLUE),
        ("6,993 / 21,919", "六元组实体节点 / 业务链路关系", "由 2023 年专家复核 5,454 条记录构建入库", C_TEAL),
        ("仅 2.0%", "无证据裸大模型根因命中率", "缺少车间私有台账易编造事实，且受内网波动制约", C_AMBER),
    ]
    for i, (num, label, sub, col) in enumerate(kpis):
        x = 0.55 + i * 4.16
        add_rect(slide, x, 0.96, 3.92, 1.48, fill=C_WHITE, border=C_BORDER, radius=True)
        add_rect(slide, x, 0.96, 3.92, 0.08, fill=col, border=None)
        add_textbox(slide, x + 0.18, 1.10, 3.55, 0.55, num, size=26, bold=True, color=col)
        add_textbox(slide, x + 0.18, 1.66, 3.55, 0.34, label, size=13.5, bold=True, color=C_NAVY)
        add_textbox(slide, x + 0.18, 1.98, 3.55, 0.36, sub, size=11, color=C_MUTED)

    # 中部三大痛点卡片
    pains = [
        ("痛点一：口语短文本难检索", C_NAVY, [
            "现场记录夹杂大量工位代号、缩写与同义异写（如“开不了 / 打不开”）。",
            "传统关键词匹配漏检严重（旧版精确匹配图谱**空结果率高达 50.3%**）。",
        ]),
        ("痛点二：多级因果关系被割裂", C_BLUE, [
            "Excel 表格行式存储难以呈现“一障多因、一因多策”的全局关联。",
            "新员工翻阅零散工单试错耗时长，停机易引发上下游工序待料。",
        ]),
        ("痛点三：裸大模型幻觉与断网风险", C_AMBER, [
            "通用大模型不了解特定机床型号与改造历史，直接提问易产生误导拆机。",
            "车间内网偶发中断，纯依赖远程模型会导致排故辅助中断。",
        ]),
    ]
    for i, (ptitle, col, bullets) in enumerate(pains):
        x = 0.55 + i * 4.16
        add_card_header(slide, x, 2.66, 3.92, 2.55, ptitle, accent=col)
        add_bullets(slide, x + 0.18, 3.16, 3.60, 1.95, bullets, size=12.5, space_after=8, accent=col)

    # 底部本文核心目标横幅
    add_rect(slide, 0.55, 5.45, SW - 1.10, 1.42, fill=C_BLUE_LIGHT, border=C_BLUE, border_pt=1.2, radius=True)
    add_textbox(slide, 0.78, 5.56, 2.2, 0.38, "🎯 本文核心研究目标", size=15, bold=True, color=C_NAVY)
    add_bullets(slide, 0.78, 5.96, 11.7, 0.85, [
        "构建支持**单条记录溯源的产线故障知识图谱**，实现字面覆盖度与稠密向量融合的**统一混合检索**；",
        "以**图谱因果链路 + 相似历史记录**双路证据约束大模型生成先易后难的**排查决策树**，有网由大模型生成、无网按规则毫秒级生成。",
    ], size=13, space_after=4, color=C_NAVY, accent=C_BLUE)


def build_slide_03_arch(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "02 总体设计", "系统四层 B/S 总体架构设计", 3)

    # 左侧：论文图 4-1 系统架构图
    add_picture_contain(slide, FIG_DIR / "图4-1_系统架构.png", 0.55, 0.96, 6.35, 5.65, border=True)
    add_textbox(slide, 0.55, 6.66, 6.35, 0.34,
                "图 4-1  产线故障诊断系统四层架构图（内网本地数据闭环 + 企业大模型接口）",
                size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # 右侧：四层职责拆解卡片
    layers = [
        ("展示层（React 单页应用）", C_BLUE,
         "**Cytoscape.js** 渲染交互式故障图谱（支持层级/力导向与单链路高亮）；**Mermaid** 渲染排查决策树；支持溯源查看与导出。"),
        ("接口层（FastAPI + SSE 流式）", C_TEAL,
         "提供 RESTful 接口；诊断接口采用 **SSE 分阶段流式推送**，约 **2 s** 先推图谱与记录，后台并行生成决策树消除等待焦虑。"),
        ("业务层（七大功能模块）", C_NAVY,
         "涵盖**故障诊断、统一检索、决策树生成（大模型/规则双通道）、图谱管理、数据导入、配置管理、会话与流程图库**。"),
        ("数据层（全内网本地存储）", C_AMBER,
         "**Neo4j** 存故障图谱、**Qdrant** 存 1024 维 BGE-M3 记录向量、**SQLite** 存会话与流程图库；JSONL 变更日志支持逐条/整组回滚。"),
    ]
    for i, (ltitle, col, desc) in enumerate(layers):
        y = 0.96 + i * 1.48
        add_card_header(slide, 7.12, y, 5.66, 1.34, ltitle, accent=col)
        add_textbox(slide, 7.30, y + 0.44, 5.34, 0.84, desc, size=12, color=C_TEXT, line_spacing=1.22)


def build_slide_04_ontology(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "02 总体设计", "故障知识图谱六元组本体与单链路溯源机制", 4)

    # 左上：论文图 4-3 本体图
    add_picture_contain(slide, FIG_DIR / "图4-3_本体.png", 0.55, 0.96, 6.30, 2.72, border=True)
    add_textbox(slide, 0.55, 3.70, 6.30, 0.28,
                "图 4-3  六类实体与五类有向关系的故障本体模型",
                size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # 左下：单链路高亮实机截图 图 5-3
    add_picture_contain(slide, FIG_DIR / "图5-3_图谱高亮.png", 0.55, 4.04, 6.30, 2.66, border=True)
    add_textbox(slide, 0.55, 6.72, 6.30, 0.28,
                "图 5-3  基于 source_row 交集的单条维修链路精准高亮（2023#4657）",
                size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # 右上：表 4-3 图谱规模表
    add_textbox(slide, 7.08, 0.92, 5.7, 0.34, "▪ 知识图谱实建规模（2023 年专家复核 5,454 条记录）",
                size=13.5, bold=True, color=C_NAVY)
    rows = [
        ["实体类型", "节点数量", "关系 / 统计项", "数量"],
        ["区域 Area / 设备 Equipment", "3 / 99", "INCLUDE（区域→设备）", "103"],
        ["部件 Component", "775", "HAS_PART / HAS_FAULT", "各 5,454"],
        ["故障现象 Problem", "1,717", "CAUSED_BY / SOLVED_BY", "各 5,454"],
        ["原因 Cause / 措施 Solution", "1,482 / 2,917", "辅助分类节点 / IS_A 边", "82 / 6,891"],
        ["六元组实体节点合计", "6,993", "业务链路边 / 全图总边", "21,919 / 28,815"],
    ]
    tbl_shp = slide.shapes.add_table(len(rows), 4, Inches(7.08), Inches(1.30), Inches(5.70), Inches(2.40))
    for ri, r in enumerate(rows):
        for ci, val in enumerate(r):
            tbl_shp.table.cell(ri, ci).text = val
    style_table(tbl_shp.table, [1.85, 0.95, 1.85, 1.05], font_size=10.5, row_h=0.38, highlight_row=5)

    # 右下：核心工程机制说明卡
    add_card_header(slide, 7.08, 3.92, 5.70, 2.96,
                    "关键设计：节点共享与单条记录溯源兼顾", accent=C_TEAL, fill=C_TEAL_BG)
    add_bullets(slide, 7.26, 4.42, 5.38, 2.38, [
        "**同名实体 MERGE 共享**：相同部件、故障现象汇聚到同一节点，直观呈现“同一故障有哪些不同历史原因”。",
        "**问题挑战**：节点合并后，仅凭拓扑遍历会把记录 A 的原因串接到记录 B 的措施（跨工单张冠李戴）。",
        "**解决方案**：每条关系边将 `source_row=\"年份#行号\"` 纳入唯一键；前端高亮与后端提取因果链时均严格检验上下游 `source_row` **交集非空**，兼顾全局归纳与精确溯源。",
    ], size=11.8, space_after=7, accent=C_TEAL)


def build_slide_05_extract(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "03 关键技术一", "离线知识抽取、规则校验与两步实体规范化", 5)

    # 顶部五步流水线块
    steps = [
        ("1. 原始维修工单", "区域/工位 + 口语现象\n原因 + 对策短文本", C_NAVY),
        ("2. 约束提示词抽取", "字段边界定义 + 难例反例\n严格 JSON 六元组输出", C_BLUE),
        ("3. 程序校验 & 复核", "拦截非部件词/重复拷贝\n车间工程师人工复核", C_BLUE),
        ("4. 两步实体规范化", "① 正则统一大小写与修饰\n② 同部件内大模型归并", C_TEAL),
        ("5. Neo4j 溯源入库", "MERGE 实体 + source_row\n支持在线编辑与回滚", C_TEAL),
    ]
    for i, (stitle, sdesc, col) in enumerate(steps):
        x = 0.55 + i * 2.48
        add_rect(slide, x, 1.00, 2.26, 1.38, fill=C_WHITE, border=col, border_pt=1.5, radius=True)
        hdr = add_rect(slide, x, 1.00, 2.26, 0.42, fill=col, border=None)
        tf = hdr.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        style_run(p.add_run(), stitle, size=12, bold=True, color=C_WHITE)
        add_textbox(slide, x + 0.08, 1.48, 2.10, 0.82, sdesc, size=11, color=C_TEXT,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if i < 4:
            add_textbox(slide, x + 2.26, 1.44, 0.22, 0.45, "➔", size=15, bold=True,
                        color=C_BLUE, align=PP_ALIGN.CENTER)

    # 下方左右双栏深度解析
    add_card_header(slide, 0.55, 2.66, 5.95, 4.18,
                    "抽取提示词设计：明确边界 + 工业难例反例约束", accent=C_BLUE)
    add_bullets(slide, 0.75, 3.18, 5.60, 3.50, [
        "**部件（Component）边界**：须为具体发生故障的物理部件；明确**禁止**将“拆钣金、换刀”等维修动作或整机代号填入部件。",
        "**故障现象 vs 故障原因解耦**：禁止把现象直接复抄为原因；若多步尝试后排故成功，**措施（Solution）**只保留最终生效动作。",
        "**程序级自动清洗**：过滤空字段、超长异常串与非法 JSON，导出结构化复核表供车间人员确认。",
        "**实验复盘启发（见第 9 页 E1）**：初期提示词要求“尽量不填未知”易诱发模型硬补失效模式，论文如实报告并给出改进方案。",
    ], size=12.5, space_after=9, accent=C_BLUE)

    add_card_header(slide, 6.78, 2.66, 6.00, 4.18,
                    "两步实体规范化：消除同义冗余且防止跨部件误并", accent=C_TEAL)
    add_bullets(slide, 6.98, 3.18, 5.65, 3.50, [
        "**第一步：确定性正则清洗**：统一英文字母大小写、全半角符号、编号连字符，剥离“故障/异常/报警”等冗余后缀修饰。",
        "**第二步：同部件作用域内语义归并**：仅在**同一部件（Component）**下聚集候选故障名与原因名，调用大模型识别同义表达（如“刀库门开不了”与“刀库门打不开”）。",
        "**人工确认与安全回滚**：归并映射表经人工审阅后批量写入；系统内置图谱管理模块，所有节点增删改均写入日志，支持**一键按组回滚**。",
    ], size=12.5, space_after=9, accent=C_TEAL)


def build_slide_06_retrieval(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "03 关键技术二", "字面覆盖度与稠密向量融合的统一检索", 6)

    # 左侧：论文图 4-4 诊断与统一检索流程
    add_picture_contain(slide, FIG_DIR / "图4-4_诊断流程.png", 0.55, 0.96, 5.15, 5.68, border=True)
    add_textbox(slide, 0.55, 6.68, 5.15, 0.30,
                "图 4-4  统一混合检索与三段式诊断数据流",
                size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # 右上：核心打分公式高亮框
    add_rect(slide, 5.95, 0.96, 6.83, 1.46, fill=C_NAVY, border=None, radius=True)
    add_textbox(slide, 6.18, 1.05, 6.40, 0.34,
                "统一混合检索综合相关度打分公式（实验选型 S3）：",
                size=12.5, bold=True, color=RGBColor(180, 212, 250))
    add_textbox(slide, 6.18, 1.42, 6.40, 0.50,
                "Score(q, d) = 0.65 × Lex_IDF(q, d)  +  0.35 × CosSim_BGE-M3(q, d)",
                size=16.5, bold=True, color=C_WHITE)
    add_textbox(slide, 6.18, 1.96, 6.40, 0.34,
                "兼顾专业术语/报警号精确匹配（0.65）与车间口语同义表达（0.35），Hit@1 显著优于纯向量（p = 0.004）",
                size=10.8, color=RGBColor(210, 232, 248))

    # 右下：三项核心设计要点
    cards = [
        ("1. 图谱实体词典最长匹配解析（0.2 ms）", C_BLUE,
         "从 Neo4j 自动导出设备与区域词典，按**最长前缀匹配**精准锁定问句工位（严格区分 `EM21-B2` 与 `EM21-B12`），在 Qdrant 中按 `station` 缩小候选池。"),
        ("2. 一次打分，三处共用（消除双路证据割裂）", C_TEAL,
         "改变早期“图谱与向量各自检索、证据矛盾”的弊端：同一批混合打分结果同时驱动**知识图谱子图裁剪、Top-15 相似记录表、决策树输入证据**。"),
        ("3. 子图“问句最长故障名”精确过滤", C_AMBER,
         "当问句包含明确故障名（如“刀库门报警”）时，子图只保留最长匹配的故障链路，剔除同部件无关故障干扰，平均每题聚焦 **3.7 条**高相关链路。"),
    ]
    for i, (ctitle, col, cbody) in enumerate(cards):
        y = 2.62 + i * 1.44
        add_card_header(slide, 5.95, y, 6.83, 1.30, ctitle, accent=col)
        add_textbox(slide, 6.15, y + 0.44, 6.48, 0.80, cbody, size=11.8, color=C_TEXT, line_spacing=1.22)


def build_slide_07_tree(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "03 关键技术三", "双路证据增强决策树生成（有网大模型 / 无网规则）", 7)

    # 上半部分：有网大模型生成 vs 无网规则生成 双通道并列
    add_card_header(slide, 0.55, 0.96, 6.00, 2.88,
                    "有网络：大模型融合双路证据生成（generator = llm）", accent=C_BLUE, fill=C_WHITE)
    add_bullets(slide, 0.75, 1.46, 5.65, 2.30, [
        "**双路结构化输入**：图谱按 `部件 → 故障 → 原因 → 措施（频次）` 成链输入 + **前 6 条**相似历史工单（附预估成本等级）。",
        "**强证据防幻觉约束**：提示词限定仅允许使用证据内出现的部件与动作，每个分支必须标注证据编号 `[R1]~[R6]`，温度设为 0。",
        "**优势**：自动提炼通用前置检查、具体处置步骤与修复后验证闭环（质量均分 **3.81**）。",
    ], size=12, space_after=6, accent=C_BLUE)

    add_card_header(slide, 6.78, 0.96, 6.00, 2.88,
                    "无网络：本地规则毫秒级生成（generator = rule）", accent=C_TEAL, fill=C_TEAL_BG)
    add_bullets(slide, 6.98, 1.46, 5.65, 2.30, [
        "**触发条件**：3 秒 TCP 连通性探测（缓存 30 s）不可达、开启“模拟断网”、调用超 45 s 或 JSON 校验无效。",
        "**生成算法**：对检索记录按原因分组（跳过“未找到原因/交接”），按**累计综合相关度 w** 选前 4 因，取高频措施组装树。",
        "**优势**：纯本地计算仅耗时 **0.7 ms**，根因命中率仍保持 **36%**，标题栏透明标注“规则生成”及原因。",
    ], size=12, space_after=6, accent=C_TEAL)

    # 下半部分：确定性五级成本重排表（表 5-2）
    add_textbox(slide, 0.55, 4.02, 12.2, 0.36,
                "▪ 确定性“先易后难”分支重排：五级成本与耗时关键词规则（表 5-2，剥离型号防漏配，同输入 100% 可复现）",
                size=13.5, bold=True, color=C_NAVY)
    rows = [
        ["等级", "处置定位", "代表性成本关键词", "代表性耗时关键词", "排故优先级"],
        ["1 级", "观察复位（零备件）", "目视、检查、紧固、复位、重启、调整参数", "目视、确认、复位、重启、紧固、插紧", "最优先排查"],
        ["2 级", "清洁润滑与常规接线", "焊接、接线、润滑、加油（未命中默认 2 级）", "清洁、清理、吹扫、接线、润滑、调整", "次优先排查"],
        ["3 级", "更换小型传感检测件", "更换传感器 / 感应器 / 编码器、打磨", "焊接、更换小件、打磨", "中等成本"],
        ["4 级", "机械拆装与精密部件", "更换轴承 / 油封 / 主轴、拆装", "更换轴承 / 油封、拆装", "高成本后置"],
        ["5 级", "大修与动力总成更换", "更换电机 / 齿轮箱 / 减速机 / 总成", "更换总成 / 电机、等备件", "最后排查"],
    ]
    tbl_shp = slide.shapes.add_table(len(rows), 5, Inches(0.55), Inches(4.42), Inches(12.23), Inches(2.48))
    for ri, r in enumerate(rows):
        for ci, val in enumerate(r):
            tbl_shp.table.cell(ri, ci).text = val
    style_table(tbl_shp.table, [0.95, 2.25, 3.85, 3.58, 1.60], font_size=11, row_h=0.39)


def build_slide_08_ui(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "03 系统实现", "Web 诊断界面、溯源交互与双模式运行实机展示", 8)

    # 左上：图 5-1a 知识图谱子图
    add_picture_contain(slide, FIG_DIR / "图5-1a_知识图谱.png", 0.55, 0.94, 5.75, 2.55, border=True)
    add_textbox(slide, 0.55, 3.51, 5.75, 0.28,
                "① SSE 首帧（~2 s）：知识图谱子图层级展示（实例：PM16-B2 刀库门报警）",
                size=10.2, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)

    # 左下：图 5-1b 相似记录 + 图 5-5 设置页
    add_picture_contain(slide, FIG_DIR / "图5-1b_相似记录.png", 0.55, 3.86, 5.75, 1.85, border=True)
    add_picture_contain(slide, FIG_DIR / "图5-5_设置页.png", 0.55, 5.78, 5.75, 0.98, border=True)
    add_textbox(slide, 0.55, 6.78, 5.75, 0.28,
                "② Top-15 相似历史工单溯源列表  &  诊断数据源 / 模拟断网实时配置页",
                size=10.2, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)

    # 右侧并列对比：大模型生成决策树（图 5-1c） vs 无网规则生成决策树（图 5-4）
    add_picture_contain(slide, FIG_DIR / "图5-1c_决策树.png", 6.52, 0.94, 3.05, 5.78, border=True)
    add_textbox(slide, 6.52, 6.76, 3.05, 0.30,
                "③ 有网：大模型生成决策树",
                size=10.5, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER)

    add_picture_contain(slide, FIG_DIR / "图5-4_规则生成.png", 9.73, 0.94, 3.05, 5.78, border=True)
    add_textbox(slide, 9.73, 6.76, 3.05, 0.30,
                "④ 无网：规则生成决策树（0.7 ms）",
                size=10.5, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)


def build_slide_09_e1_e2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "04 实验评估一", "功能测试、图谱抽取质量（E1）与检索效果对比（E2）", 9)

    # 左栏：功能测试 + E1 人工抽检
    add_card_header(slide, 0.55, 0.96, 5.55, 1.16,
                    "自动化功能测试：21 / 21 项全部通过（表 6-1）", accent=C_TEAL, fill=C_TEAL_BG)
    add_textbox(slide, 0.75, 1.42, 5.20, 0.62,
                "覆盖中英文诊断、SSE 分阶段返回、记录与图谱边溯源、无网规则生成、各数据源独立开关、图谱节点增删改与一键回滚。",
                size=11.5, color=C_TEXT)

    add_textbox(slide, 0.55, 2.26, 5.55, 0.34,
                "▪ 实验一（E1）：六元组抽取质量人工抽检（49 条，表 6-2）",
                size=13, bold=True, color=C_NAVY)
    e1_rows = [
        ["抽检字段", "人工准确率", "95% Wilson 置信区间"],
        ["故障现象 Problem", "71.4%（35/49）", "[57.6%, 82.2%]"],
        ["部件 Component", "65.3%（32/49）", "[51.3%, 77.1%]"],
        ["处理措施 Solution", "65.3%（32/49）", "[51.3%, 77.1%]"],
        ["故障原因 Cause", "55.1%（27/49）", "[41.3%, 68.1%]"],
        ["四项全对（整条）", "32.7%（16/49）", "[21.2%, 46.6%]"],
    ]
    t1 = slide.shapes.add_table(len(e1_rows), 3, Inches(0.55), Inches(2.62), Inches(5.55), Inches(2.22))
    for ri, r in enumerate(e1_rows):
        for ci, val in enumerate(r):
            t1.table.cell(ri, ci).text = val
    style_table(t1.table, [2.05, 1.75, 1.75], font_size=10.5, row_h=0.36)

    add_card_header(slide, 0.55, 5.00, 5.55, 1.92,
                    "E1 误差深度归因与工程应对", accent=C_AMBER, fill=C_AMBER_BG)
    add_bullets(slide, 0.73, 5.46, 5.25, 1.40, [
        "**主因**：① 提示词不鼓励填“未知”致模型硬补失效模式；② 含 9 条未完结“交班交接”记录（仅对 2 条）；③ 部分原文现象与对策同句。",
        "**应对**：现象（71.4%）与措施（65.3%）保证了检索定位，且诊断时**并入原始相似记录弥补抽取损耗**。",
    ], size=11, space_after=4, accent=C_AMBER)

    # 右栏：E2a 子图检索 + E2b 相似记录检索与精排实证
    add_textbox(slide, 6.38, 0.92, 6.40, 0.34,
                "▪ 实验二（E2a）：知识图谱子图检索对比（留一法 300 条，表 6-3）",
                size=13, bold=True, color=C_NAVY)
    e2a_rows = [
        ["检索方案", "空结果率 ↓", "含同类率 ↑", "链路精度 ↑", "平均链路"],
        ["A 旧版节点精确匹配", "50.3%", "40.0%", "34.7%", "2.8 条"],
        ["B1 词典识别 + 字面打分", "8.0%", "80.0%", "75.0%", "3.6 条"],
        ["B2 词典 + 混合打分（本文）", "7.3%", "81.0%", "75.6%", "3.7 条"],
    ]
    t2 = slide.shapes.add_table(len(e2a_rows), 5, Inches(6.38), Inches(1.28), Inches(6.40), Inches(1.56))
    for ri, r in enumerate(e2a_rows):
        for ci, val in enumerate(r):
            t2.table.cell(ri, ci).text = val
    style_table(t2.table, [2.36, 1.02, 1.02, 1.02, 0.98], font_size=10.5, row_h=0.38, highlight_row=3)

    add_textbox(slide, 6.38, 3.02, 6.40, 0.34,
                "▪ 实验二（E2b）：相似记录检索与交叉编码器精排对比（285 条，表 6-4 / 6-5）",
                size=13, bold=True, color=C_NAVY)
    e2b_rows = [
        ["检索 / 精排方案", "Hit@1 ↑", "Hit@5 ↑", "MRR ↑", "P@5 ↑"],
        ["S1 纯字面（IDF 二元字组）", "83.2%", "93.7%", "0.875", "61.3%"],
        ["S2 纯向量（BGE-M3 1024维）", "79.3%", "94.4%", "0.861", "58.7%"],
        ["S3 字面0.65 + 向量0.35（本文）", "83.9%", "95.8%", "0.888", "62.4%"],
        ["S6 RRF 排名融合", "83.2%", "95.8%", "0.883", "61.8%"],
        ["R1 bge-reranker 精排（对齐后）", "80.7% (+5.3s)", "93.7%", "0.866", "59.8%"],
    ]
    t3 = slide.shapes.add_table(len(e2b_rows), 5, Inches(6.38), Inches(3.38), Inches(6.40), Inches(2.26))
    for ri, r in enumerate(e2b_rows):
        for ci, val in enumerate(r):
            t3.table.cell(ri, ci).text = val
    style_table(t3.table, [2.56, 1.24, 0.88, 0.86, 0.86], font_size=10.5, row_h=0.37, highlight_row=3)

    add_rect(slide, 6.38, 5.78, 6.40, 1.14, fill=C_BLUE_LIGHT, border=C_BLUE, radius=True)
    add_bullets(slide, 6.52, 5.86, 6.15, 1.00, [
        "**混合检索显著更优**：S3 在 Hit@1 上显著优于纯向量 S2（McNemar **p = 0.004**），Hit@5 达 **95.8%**。",
        "**实事求是关闭精排**：定位并修复精排输入格式偏差（68.4%→80.7%），但通用精排在车间短文本上仍无正收益且单次慢 5.3 s，故保留开关、**默认关闭**。",
    ], size=10.8, space_after=4, color=C_NAVY, accent=C_BLUE)


def build_slide_10_e3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "04 实验评估二", "排查决策树五组消融实验与盲评校验（E3，100 条留一法）", 10)

    # 上方：表 6-6 & 表 6-8 合并核心指标大表
    rows = [
        ["实验组别（100 条留一法测试集）", "根因命中率", "措施命中率", "大模型生成率", "大模型均分（≥4分）", "作者盲评均分（≥4分）"],
        ["G0  规则决策树（图谱 + 记录）", "36% [27,46]", "33% [25,43]", "0%（纯规则）", "3.09（38%）", "2.70（20%）"],
        ["G1  裸大模型（无任何检索证据）", "2% [1,7]", "4% [2,10]", "58%（42%空）", "1.60（0%）", "1.90（10%）"],
        ["G2  大模型 + 相似历史记录", "41% [32,51]", "37% [28,47]", "97%", "3.74（65%）", "3.30（50%）"],
        ["G3  大模型 + 知识图谱链路", "25% [18,34]", "18% [12,27]", "78%", "2.80（31%）", "2.30（10%）"],
        ["G4  大模型 + 图谱 + 记录（本文完整方案）", "45% [36,55]", "33% [25,43]", "97%", "3.81（67%）", "3.40（60%）"],
    ]
    t = slide.shapes.add_table(len(rows), 6, Inches(0.55), Inches(0.96), Inches(12.23), Inches(2.58))
    for ri, r in enumerate(rows):
        for ci, val in enumerate(r):
            t.table.cell(ri, ci).text = val
    style_table(t.table, [3.48, 1.55, 1.55, 1.55, 2.05, 2.05], font_size=11, row_h=0.41, highlight_row=5)

    # 左下：原生绘制横向条形对比图（直观视觉冲击）
    add_rect(slide, 0.55, 3.74, 5.85, 3.16, fill=C_WHITE, border=C_BORDER, radius=True)
    add_textbox(slide, 0.75, 3.84, 5.5, 0.34,
                "📊 五组根因命中率与质量均分直观对比", size=13.5, bold=True, color=C_NAVY)
    bars = [
        ("G1 无证据", 0.02, 1.60, RGBColor(160, 174, 192)),
        ("G3 仅图谱", 0.25, 2.80, RGBColor(100, 140, 190)),
        ("G0 纯规则", 0.36, 3.09, C_AMBER),
        ("G2 仅记录", 0.41, 3.74, C_BLUE),
        ("G4 双路融合", 0.45, 3.81, C_TEAL),
    ]
    for idx, (lbl, hit, score, col) in enumerate(bars):
        y = 4.30 + idx * 0.49
        add_textbox(slide, 0.72, y, 1.25, 0.34, lbl, size=11, bold=(idx == 4), color=C_TEXT)
        # 根因命中条（最大按 55% 映射 2.1 英寸）
        bw1 = max(0.08, (hit / 0.50) * 1.92)
        add_rect(slide, 1.98, y + 0.05, bw1, 0.24, fill=col, border=None)
        add_textbox(slide, 2.02 + bw1, y, 0.56, 0.34, f"{int(hit*100)}%", size=10.5, bold=True, color=col)
        # 质量评分条（5 分满分映射 1.55 英寸，避开左侧百分比框）
        bw2 = (score / 5.0) * 1.55
        add_rect(slide, 4.30, y + 0.05, bw2, 0.24, fill=col, border=None)
        add_textbox(slide, 4.34 + bw2, y, 0.72, 0.34, f"{score:.2f}分", size=10.5, bold=True, color=col)
    add_textbox(slide, 1.98, 6.62, 2.0, 0.24, "◀ 根因命中率（%）", size=9.5, color=C_MUTED)
    add_textbox(slide, 4.30, 6.62, 2.0, 0.24, "◀ 决策树质量评分（满分5）", size=9.5, color=C_MUTED)

    # 右下：三大核心实验结论卡
    add_card_header(slide, 6.62, 3.74, 6.16, 3.16,
                    "E3 消融实验与盲评一致性核心结论", accent=C_BLUE)
    add_bullets(slide, 6.82, 4.22, 5.80, 2.60, [
        "**人工与大模型盲评高度一致**：50 棵树双盲打分**加权 κ = 0.81、Spearman = 0.81**，相差≤1 分占 **94%**，验证评价客观可靠。",
        "**检索证据是可用前提**：G1 裸模型根因命中仅 **2%**（42% 输出为空）；G4 提升至 **45%**（McNemar **p < 0.001**）。",
        "**大模型显著优于纯规则**：质量评分 G4（**3.81**，67%≥4分）配对符号检验显著优于 G0（3.09，60胜3负，**p < 0.001**），证明大模型能把零散记录组织为可执行的排故闭环。",
        "**双路证据互补分析**：G4 各项最高，相比 G2（41% / 3.74）提升未达统计显著（p=0.289，因图谱抽自同批记录），但图谱提供了不可替代的**多因归纳与单链可视化溯源**。",
    ], size=11.3, space_after=5, accent=C_BLUE)


def build_slide_11_e4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "04 实验评估三", "系统性能测试（E4）与 SSE 流式响应工程优化", 11)

    # 上方：表 6-10 耗时明细表
    add_textbox(slide, 0.55, 0.92, 12.2, 0.34,
                "▪ 实验四（E4）：各阶段响应耗时实测（无独显普通笔记本 Ryzen 5 PRO 5650U CPU / 7.3 GB 内存，30 条，表 6-10）",
                size=13, bold=True, color=C_NAVY)
    rows = [
        ["诊断执行阶段", "中位数耗时", "95 分位耗时", "平均值", "性能评估与现场体验说明"],
        ["1. 问句解析（设备/区域/品牌词典匹配）", "0.2 ms", "1.0 ms", "0.4 ms", "内存前缀匹配，几乎零开销"],
        ["2. 向量检索（BGE-M3 CPU 编码 + Qdrant）", "1.23 s", "2.43 s", "1.49 s", "占检索耗时约一半（CPU 编码问句）"],
        ["3. 完整混合检索（含字面打分 + 图谱子图）", "2.38 s", "5.39 s", "2.77 s", "全库 1.5 万条不带设备号检索中位数 1.20 s"],
        ["4a. 决策树生成：有网大模型（30/30成功）", "41.2 s", "60.5 s", "40.2 s", "取决于企业内部大模型平台推理速度"],
        ["4b. 决策树生成：无网本地规则", "0.7 ms", "5.0 ms", "1.5 ms", "无网络时端到端整个诊断约 2 秒完成"],
        ["端到端总计（完整检索 + 有网大模型）", "44.5 s", "62.3 s", "42.9 s", "满足“一般 1 分钟内完成”的非功能指标"],
    ]
    t = slide.shapes.add_table(len(rows), 5, Inches(0.55), Inches(1.30), Inches(12.23), Inches(2.85))
    for ri, r in enumerate(rows):
        for ci, val in enumerate(r):
            t.table.cell(ri, ci).text = val
    style_table(t.table, [3.55, 1.35, 1.35, 1.25, 4.73], font_size=11, row_h=0.39, highlight_row=3)

    # 下方左右两张工程优化亮点卡片
    add_card_header(slide, 0.55, 4.38, 6.00, 2.52,
                    "体验优化一：SSE 三段式流式推送化解 40 秒等待", accent=C_BLUE)
    add_bullets(slide, 0.75, 4.88, 5.65, 1.92, [
        "**T ≈ 0 s**：维修人员提交“设备号 + 故障现象”问句；",
        "**T ≈ 2.4 s**：前端立即渲染**知识图谱子图**与 **Top-15 相似历史记录**，工程师即刻开始查阅历史原因与原文溯源；",
        "**T ≈ 44 s**：阅读历史记录期间后台完成大模型推理并无缝推送决策树上屏；若现场无网则 **~2.4 s 全部出齐**。",
    ], size=12, space_after=6, accent=C_BLUE)

    add_card_header(slide, 6.78, 4.38, 6.00, 2.52,
                    "体验优化二：索引缓存后台异步刷新消除卡顿峰值", accent=C_TEAL)
    add_bullets(slide, 6.98, 4.88, 5.65, 1.92, [
        "**问题定位**：早期测试偶发首帧 13～22 s 卡顿，排查发现检索词典缓存每 120 s 过期后会阻塞当前请求同步重建。",
        "**工程改进**：将缓存有效期延长至 **3600 s**，并改为**过期先返回旧索引响应查询、后台线程异步重建新索引**。",
        "**实测成效**：改进后 30 次连续实测零卡顿，完整检索 95 分位耗时稳定在 **5.39 s**。",
    ], size=12, space_after=6, accent=C_TEAL)


def build_slide_12_summary(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, "05 总结展望", "全文工作总结、客观局限与后续展望", 12)

    # 左栏：四项核心完成工作
    add_card_header(slide, 0.55, 0.96, 6.05, 4.65,
                    "已完成的核心工作（完整工程与实验闭环）", accent=C_NAVY)
    add_bullets(slide, 0.75, 1.48, 5.70, 4.00, [
        "**1. 可溯源产线故障知识图谱构建**\n定义六元组故障本体，通过约束抽取、专家复核与同部件两步规范化建成 **6,993 节点 / 21,919 业务边**图谱，以边属性 `source_row` 解决节点共享下的单链路溯源。",
        "**2. 字面与向量融合的统一检索**\n提出实体词典最长匹配 + **0.65 字面覆盖度 : 0.35 BGE-M3 向量**统一检索，子图空结果率从 **50.3% 降至 7.3%**，记录检索 **Hit@5 达 95.8%**。",
        "**3. 双路证据增强决策树与有网/无网双模生成**\n融合图谱因果链与相似记录约束大模型（根因命中 **45%**、质量均分 **3.81**），结合确定性**五级成本重排**与无网 **0.7 ms** 规则生成。",
        "**4. Web 诊断系统落地与消融实证**\n实现 SSE 流式三段展示、在线图谱编辑回滚及 21 项自动化测试、4 组严格留一法实验（含精排负结果实证分析）。",
    ], size=11.6, space_after=8, accent=C_BLUE)

    # 右栏：客观不足与未来展望
    add_card_header(slide, 6.82, 0.96, 5.96, 4.65,
                    "客观局限认识与后续改进展望", accent=C_TEAL)
    add_bullets(slide, 7.02, 1.48, 5.62, 4.00, [
        "**1. 提升离线六元组自动抽取准确率（针对 E1 32.7%）**\n修改抽取提示词允许并鼓励在证据不足时输出“未知”，合并跨班次“交接”记录后再抽取，增加部件非现象词校验。",
        "**2. 引入多源异构知识增强图谱独立增量（针对 E3 图谱增益）**\n融入设备 BOM 装配层级、说明书报警码表与 FMEA 失效模式知识，打破单一工单同源信息重叠。",
        "**3. 推进 2024—2025 年工单增量入图**\n利用已建成的抽取—规范化—复核流水线将其余近万条维修记录纳入图谱，扩大长尾故障覆盖面。",
        "**4. 探索车间本地轻量化模型部署（针对 E4 生成耗时）**\n评估在企业内网本地显卡部署 7B/14B 量化蒸馏模型，将决策树生成压缩至数秒内。",
    ], size=11.6, space_after=8, accent=C_TEAL)

    # 底部致谢横幅
    banner = add_rect(slide, 0.55, 5.82, SW - 1.10, 1.08, fill=C_NAVY, border=None, radius=True)
    tf = banner.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    style_run(p.add_run(), "汇报完毕  ·  感谢邓伦丹老师悉心指导，恳请各位评委老师批评指正！",
              size=19, bold=True, color=C_WHITE)


def export_pdf_and_pngs(pptx_path: Path, pdf_path: Path, png_dir: Path):
    """在 %TEMP% 中通过 PowerPoint COM 导出 PDF（避开 OneDrive 锁），再用 PyMuPDF 渲染逐页预览 PNG。"""
    with tempfile.TemporaryDirectory(prefix="thesis_ppt_") as td:
        td_path = Path(td)
        tmp_pptx = td_path / "deck.pptx"
        tmp_pdf = td_path / "deck.pdf"
        shutil.copy2(pptx_path, tmp_pptx)
        ps_cmd = (
            "$ErrorActionPreference='Stop'; "
            "$app = New-Object -ComObject PowerPoint.Application; "
            "try { "
            f"$pres = $app.Presentations.Open('{tmp_pptx}', $true, $false, $false); "
            f"$pres.SaveAs('{tmp_pdf}', 32); "
            "$pres.Close() "
            "} finally { $app.Quit() }"
        )
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd],
                             capture_output=True, text=True, timeout=90)
        if res.returncode != 0 or not tmp_pdf.exists():
            print("WARN: PowerPoint PDF export skipped/failed:", res.stderr.strip())
            return False
        shutil.copy2(tmp_pdf, pdf_path)

    import fitz
    png_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf_path))
    for i, page in enumerate(doc, start=1):
        pix = page.get_pixmap(dpi=144)
        pix.save(str(png_dir / f"slide_{i:02d}.png"))
    doc.close()
    return True


def main():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    builders = [
        build_slide_01_cover,
        build_slide_02_bg,
        build_slide_03_arch,
        build_slide_04_ontology,
        build_slide_05_extract,
        build_slide_06_retrieval,
        build_slide_07_tree,
        build_slide_08_ui,
        build_slide_09_e1_e2,
        build_slide_10_e3,
        build_slide_11_e4,
        build_slide_12_summary,
    ]
    notes_map = parse_speaker_notes()
    for idx, fn in enumerate(builders, start=1):
        fn(prs)
        if idx in notes_map:
            ns = prs.slides[idx - 1].notes_slide
            ns.notes_text_frame.text = notes_map[idx]

    # 先写 %TEMP% 再原子复制到 OneDrive 目录，避开同步句柄冲突
    with tempfile.TemporaryDirectory(prefix="ppt_save_") as td:
        tmp_out = Path(td) / "out.pptx"
        prs.save(str(tmp_out))
        shutil.copy2(tmp_out, OUT_PPTX)
    print("saved pptx:", OUT_PPTX, f"({len(prs.slides)} slides)")

    preview_dir = HERE / "_ppt_pages"
    ok = export_pdf_and_pngs(OUT_PPTX, OUT_PDF, preview_dir)
    if ok:
        print("saved pdf :", OUT_PDF)
        print("rendered  :", preview_dir)


if __name__ == "__main__":
    main()
