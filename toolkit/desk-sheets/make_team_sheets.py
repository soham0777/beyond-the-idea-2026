"""Desk name sheets as a Word file: two teams on each A4 page, with a line to cut along.
python make_team_sheets.py teams.txt [output.docx]     (one team name per line; no file = 20 blanks)"""
import re, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

SRC, OUT = Path(__file__).with_name("template.docx"), sys.argv[2] if len(sys.argv) > 2 else "Team_Name_Sheets.docx"
names = ([l.strip() for l in open(sys.argv[1], encoding="utf-8-sig") if l.strip()]
         if len(sys.argv) > 1 else ["TEAM NAME"] * 20)

BOX, GAP = 7350, 700  # twips: half-page box, strip between the boxes

def para(text, size, color, line=""):
    return (f'<w:p><w:pPr><w:spacing w:before="0" w:after="0"{line}/><w:jc w:val="center"/></w:pPr>'
            f'<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:b/><w:color w:val="{color}"/>'
            f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr><w:t>{escape(text)}</w:t></w:r></w:p>')

def box(name):
    # 60 pt; smaller only if a single long word would be split across lines
    size = min(120, int(1500 / max(len(w) for w in name.split())))
    edge = "".join(f'<w:{s} w:val="single" w:sz="18" w:space="0" w:color="D5A52B"/>' for s in ("top", "left", "bottom", "right"))
    return ('<w:tbl><w:tblPr><w:tblW w:w="10296" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/></w:tblPr>'
            '<w:tblGrid><w:gridCol w:w="10296"/></w:tblGrid>'
            f'<w:tr><w:trPr><w:cantSplit/><w:trHeight w:val="{BOX}" w:hRule="exact"/></w:trPr><w:tc><w:tcPr>'
            f'<w:tcW w:w="10296" w:type="dxa"/><w:tcBorders>{edge}</w:tcBorders>'
            '<w:shd w:val="clear" w:color="auto" w:fill="F8FBFF"/><w:vAlign w:val="center"/></w:tcPr>'
            f'{para(name, size, "12345A")}</w:tc></w:tr></w:tbl>')

cut = para("- " * 24 + " CUT HERE " + " -" * 24, 16, "828282", f' w:line="{GAP}" w:lineRule="exact"')
end = '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/></w:pPr></w:p>'
body = "".join(box(n) + (end if i % 2 else cut) for i, n in enumerate(names))

with zipfile.ZipFile(SRC) as zin, zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item)
        if item.filename == "word/document.xml":
            xml = data.decode("utf-8")
            head, sect = re.match(r"(.*?<w:body>).*(<w:sectPr.*)", xml, re.S).groups()
            data = (head + body + sect).encode("utf-8")
        zout.writestr(item.filename, data)
print(OUT, len(names), "teams,", (len(names) + 1) // 2, "pages expected")
