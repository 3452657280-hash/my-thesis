"""探查 tpl_03.docx 关键段落的缩进与行距。"""
from docx import Document

doc = Document("_build/_tpl_docx/tpl_03.docx")
for i in (10, 11, 14, 15, 16, 17, 18, 19, 20, 23, 31):
    p = doc.paragraphs[i]
    pf = p.paragraph_format
    print(
        f"P{i:02d}: align={p.alignment}, left={pf.left_indent.pt if pf.left_indent else None}, "
        f"first={pf.first_line_indent.pt if pf.first_line_indent else None}, "
        f"ls={pf.line_spacing}, rule={pf.line_spacing_rule}, text={p.text!r}"
    )

