"""Writes tiny.pdf: a two-page test PDF for lib/pdftext.py (no real data).

Page 1 uses a plain Helvetica font and an uncompressed content stream. Page 2 uses a Flate-compressed stream and a
two-byte font whose text is only readable through its ToUnicode map, with a line-break hyphen ("sup- ply").
"""
import zlib
from pathlib import Path

cmap = b"""/CIDInit /ProcSet findresource begin 12 dict begin begincmap
1 begincodespacerange <0000> <FFFF> endcodespacerange
2 beginbfrange <0001> <001A> <0061> <0021> <002A> <0041> endbfrange
3 beginbfchar <0030> <0020> <0031> <002D> <0032> <0024> endbfchar
endcmap end end"""


def enc(s):  # our test font: a-z = 0001.., A-J = 0021.., space 0030, hyphen 0031, $ 0032
    out = []
    for ch in s:
        if "a" <= ch <= "z":
            out.append(1 + ord(ch) - 97)
        elif "A" <= ch <= "J":
            out.append(0x21 + ord(ch) - 65)
        else:
            out.append({" ": 0x30, "-": 0x31, "$": 0x32}[ch])
    return "".join(f"{c:04X}" for c in out).encode()


p1 = b"BT /F1 12 Tf 72 720 Td (Free test service \\(sample\\)) Tj 0 -14 Td [(Call the ) -250 (office line)] TJ ET"
p2 = zlib.compress(b"BT /F2 12 Tf 72 720 Td <" + enc("Caps cost at $ per sup-") + b"> Tj T* <" + enc("ply for a month") + b"> Tj ET")
objs = [
    b"<< /Type /Catalog /Pages 2 0 R >>",
    b"<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>",
    b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 7 0 R >>",
    b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 8 0 R >>",
    b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    b"<< /Type /Font /Subtype /Type0 /BaseFont /Test /Encoding /Identity-H /ToUnicode 9 0 R >>",
    b"<< /Length %d >>\nstream\n" % len(p1) + p1 + b"\nendstream",
    b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(p2) + p2 + b"\nendstream",
    b"<< /Length %d >>\nstream\n" % len(cmap) + cmap + b"\nendstream",
]
out, offs = bytearray(b"%PDF-1.4\n"), []
for i, o in enumerate(objs, 1):
    offs.append(len(out))
    out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
x = len(out)
out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x)
Path(__file__).with_name("tiny.pdf").write_bytes(bytes(out))
