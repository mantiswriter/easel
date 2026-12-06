#!/usr/bin/env python3
"""Write each synthetic case as a Word file in the same layout as the team's EASEL originals
(title, synthetic note, staff role, setting, variables table, transcript). Stdlib only.
    python3 web/demo/evals/export_docx.py [out_dir]     # default: web/demo/evals/cases/docx"""
import json, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent


def para(text, bold=False, size=None, italic=False):
    rpr = ("<w:b/>" if bold else "") + ("<w:i/>" if italic else "") + (f'<w:sz w:val="{size}"/>' if size else "")
    return (f'<w:p><w:r>{"<w:rPr>" + rpr + "</w:rPr>" if rpr else ""}'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')


def cell(text, bold=False):
    return f'<w:tc><w:tcPr><w:tcW w:w="4500" w:type="dxa"/></w:tcPr>{para(text, bold)}</w:tc>'


def table(rows):
    border = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="999999"/>'
                     for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    body = "".join(f"<w:tr>{cell(a, i == 0)}{cell(b, i == 0)}</w:tr>" for i, (a, b) in enumerate(rows))
    return f'<w:tbl><w:tblPr><w:tblW w:w="9000" w:type="dxa"/><w:tblBorders>{border}</w:tblBorders></w:tblPr>{body}</w:tbl>'


def document(c):
    num = c["label"].split()[-1]
    parts = [para(f"Test Case {num}: Simulated Conversation Transcript", True, 32),
             para("Fictional transcript created for testing purposes only. Not a real conversation.", italic=True),
             para(f"Staff role: {c['staff_role']}"), para("Setting: Washington State")]
    if c.get("setting_note"):
        parts.append(para(c["setting_note"]))
    parts += [para("Test Case Variables", True, 28), table([("Variable", "Value")] + list(c["expected"].items())),
              para("Transcript", True, 28)]
    parts += [para(line) for line in c["transcript"].split("\n") if line.strip()]
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
            + "".join(parts) + "</w:body></w:document>")


FILES = {
    "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>',
    "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
}

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "cases" / "docx"
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted((HERE / "cases").glob("SYN-*.json")):
        c = json.loads(f.read_text())
        name = out / f"EASEL_Test_Case_{c['label'].split()[-1]}_Transcript_SYN.docx"
        with zipfile.ZipFile(name, "w", zipfile.ZIP_DEFLATED) as z:
            for k, v in FILES.items():
                z.writestr(k, v)
            z.writestr("word/document.xml", document(c))
        print(name.name)
