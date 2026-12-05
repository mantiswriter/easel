"""Text of a PDF, for checking that a quote appears in an official PDF.

    text, method = pdf_text(raw_bytes)     # method: "pypdf", "pdftotext", "builtin" or None (no text)

Uses pypdf or poppler's pdftotext when installed. Otherwise a small standard-library reader handles the common
case (Flate-compressed content streams, object streams, ToUnicode maps, WinAnsi text). It never makes text up:
every character it returns comes from a text-showing operator in the file, so a quote found in its output is in
the PDF. When it cannot read a file it returns no text, and the caller treats the quote as not checked.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import zlib

_OBJ = re.compile(rb"(\d+)\s+(\d+)\s+obj\b(.*?)\bendobj", re.S)
_REF = re.compile(rb"(\d+)\s+\d+\s+R")


def pdf_text(raw: bytes) -> tuple[str | None, str | None]:
    if not raw.startswith(b"%PDF"):
        return None, None
    try:
        import pypdf  # type: ignore
        import io
        r = pypdf.PdfReader(io.BytesIO(raw))
        t = "\n".join((p.extract_text() or "") for p in r.pages)
        if t.strip():
            return t, "pypdf"
    except Exception:
        pass
    exe = shutil.which("pdftotext")
    if exe:
        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
                f.write(raw)
                f.flush()
                out = subprocess.run([exe, "-q", "-enc", "UTF-8", f.name, "-"], capture_output=True, timeout=120)
            t = out.stdout.decode("utf-8", "replace")
            if t.strip():
                return t, "pdftotext"
        except Exception:
            pass
    try:
        t = _Reader(raw).text()
    except Exception:
        t = ""
    return (t, "builtin") if t.strip() else (None, None)


# ---------------------------------------------------------------- built-in reader
def _inflate(data: bytes) -> bytes:
    try:
        return zlib.decompress(data)
    except zlib.error:
        d = zlib.decompressobj()
        try:
            return d.decompress(data)
        except zlib.error:
            return b""


def _split_stream(body: bytes):
    i = body.find(b"stream")
    if i < 0:
        return body, None
    head = body[:i]
    j = i + 6
    if body[j:j + 2] == b"\r\n":
        j += 2
    elif body[j:j + 1] in (b"\n", b"\r"):
        j += 1
    k = body.rfind(b"endstream")
    data = body[j:k if k > j else len(body)]
    m = re.search(rb"/Length\s+(\d+)(?!\s+\d+\s+R)", head)
    if m and int(m.group(1)) <= len(data):
        data = data[:int(m.group(1))]
    return head, data


class _Reader:
    def __init__(self, raw: bytes):
        self.objs: dict[int, bytes] = {}
        for m in _OBJ.finditer(raw):
            self.objs[int(m.group(1))] = m.group(3)
        for n, body in list(self.objs.items()):  # objects packed in object streams (PDF 1.5+)
            if b"/ObjStm" in body[:400]:
                head, data = self.stream(n)
                first = int(re.search(rb"/First\s+(\d+)", head).group(1))
                nums = [int(x) for x in data[:first].split()]
                pairs = list(zip(nums[::2], nums[1::2]))
                for i, (on, off) in enumerate(pairs):
                    end = pairs[i + 1][1] if i + 1 < len(pairs) else len(data) - first
                    self.objs.setdefault(on, data[first + off:first + end])
        self.cmaps: dict[int, tuple[dict[bytes, str], int]] = {}

    def stream(self, n: int):
        head, data = _split_stream(self.objs.get(n, b""))
        if data is None:
            return head, b""
        if b"/FlateDecode" in head or b"/Fl " in head or head.rstrip().endswith(b"/Fl"):
            data = _inflate(data)
        elif b"/Filter" in head:
            return head, b""  # other filters (images, LZW): no text for us
        return head, data

    def deref(self, b: bytes) -> bytes:
        m = re.fullmatch(rb"\s*(\d+)\s+\d+\s+R\s*", b)
        return self.objs.get(int(m.group(1)), b"") if m else b

    @staticmethod
    def _dict_val(body: bytes, key: bytes) -> bytes | None:
        """Value of /key in a dictionary: a reference, an inline << >> dict, an [array] or a token."""
        m = re.search(rb"/" + key + rb"(?![A-Za-z])\s*", body)
        if not m:
            return None
        s = body[m.end():]
        r = re.match(rb"\d+\s+\d+\s+R", s)
        if r:
            return r.group(0)
        if s.startswith(b"<<"):
            depth, i = 0, 0
            while i < len(s):
                if s.startswith(b"<<", i):
                    depth += 1
                    i += 2
                elif s.startswith(b">>", i):
                    depth -= 1
                    i += 2
                    if depth == 0:
                        return s[:i]
                else:
                    i += 1
            return s
        if s.startswith(b"["):
            return s[:s.find(b"]") + 1]
        t = re.match(rb"[^\s/<>\[\]]+", s)
        return t.group(0) if t else None

    def pages(self):
        out = []
        for n, body in sorted(self.objs.items()):
            if re.search(rb"/Type\s*/Page(?![s\w])", body):
                out.append(n)
        return out

    def resources(self, n: int) -> bytes:
        body = self.objs.get(n, b"")
        for _ in range(20):
            r = self._dict_val(body, b"Resources")
            if r is not None:
                return self.deref(r)
            p = self._dict_val(body, b"Parent")
            if not p:
                return b""
            body = self.deref(p)
        return b""

    def fonts(self, res: bytes) -> dict[bytes, int | None]:
        f = self._dict_val(res, b"Font")
        if f is None:
            return {}
        f = self.deref(f)
        return {m.group(1): int(m.group(2)) for m in re.finditer(rb"/([^\s/<>\[\]()]+)\s+(\d+)\s+\d+\s+R", f)}

    def cmap(self, font_obj: int | None):
        if font_obj is None:
            return {}, 1
        if font_obj in self.cmaps:
            return self.cmaps[font_obj]
        body = self.objs.get(font_obj, b"")
        res: tuple[dict[bytes, str], int] = ({}, 2 if b"/Type0" in body else 1)
        tu = self._dict_val(body, b"ToUnicode")
        if tu and _REF.match(tu):
            _, data = self.stream(int(_REF.match(tu).group(1)))
            res = _parse_cmap(data, res[1])
        self.cmaps[font_obj] = res
        return res

    def text(self) -> str:
        parts = []
        for n in self.pages():
            body = self.objs[n]
            fonts = self.fonts(self.resources(n))
            c = self._dict_val(body, b"Contents")
            if not c:
                continue
            refs = [int(x) for x in _REF.findall(c)]
            data = b"".join(self.stream(r)[1] + b"\n" for r in refs)
            parts.append(self._show(data, fonts))
        return "\n".join(parts)

    def _show(self, data: bytes, fonts) -> str:
        out, cur, operands = [], ({}, 1), []
        for tok in _tokens(data):
            if isinstance(tok, tuple):  # operand
                operands.append(tok)
                continue
            op = tok
            if op == b"Tf" and len(operands) >= 2 and operands[-2][0] == "name":
                cur = self.cmap(fonts.get(operands[-2][1]))
            elif op in (b"Tj", b"'", b'"'):
                if op != b"Tj":
                    out.append("\n")
                for o in operands[-1:]:
                    if o[0] == "str":
                        out.append(_decode(o[1], cur))
            elif op == b"TJ" and operands and operands[-1][0] == "arr":
                for o in operands[-1][1]:
                    if o[0] == "str":
                        out.append(_decode(o[1], cur))
                    elif o[0] == "num" and o[1] < -180:
                        out.append(" ")
            elif op in (b"Td", b"TD", b"T*", b"Tm", b"ET", b"BT"):
                out.append("\n" if op in (b"T*", b"ET") else " ")
            operands = []
        return "".join(out)


def _decode(b: bytes, cm) -> str:
    table, width = cm
    if not table:
        return b.decode("cp1252", "replace") if width == 1 else ""
    out = []
    i = 0
    while i < len(b):
        for w in (width, 1, 2):
            k = b[i:i + w]
            if len(k) == w and k in table:
                out.append(table[k])
                i += w
                break
        else:
            i += width
    return "".join(out)


def _hex_to_str(h: bytes) -> str:
    h = re.sub(rb"\s", b"", h)
    if len(h) % 4:
        return bytes.fromhex(h.decode()).decode("latin-1")
    return bytes.fromhex(h.decode()).decode("utf-16-be", "replace")


def _parse_cmap(data: bytes, width: int):
    table: dict[bytes, str] = {}
    m = re.search(rb"begincodespacerange\s*<([0-9A-Fa-f]+)>", data)
    if m:
        width = len(m.group(1)) // 2
    for blk in re.findall(rb"beginbfchar(.*?)endbfchar", data, re.S):
        for src, dst in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]*)>", blk):
            table[bytes.fromhex(src.decode())] = _hex_to_str(dst)
    for blk in re.findall(rb"beginbfrange(.*?)endbfrange", data, re.S):
        for lo, hi, rest in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(<[0-9A-Fa-f]*>|\[[^\]]*\])", blk):
            a, z, w = int(lo, 16), int(hi, 16), len(lo) // 2
            if rest.startswith(b"["):
                for i, d in enumerate(re.findall(rb"<([0-9A-Fa-f]*)>", rest)):
                    table[(a + i).to_bytes(w, "big")] = _hex_to_str(d)
            else:
                d = bytes.fromhex(rest[1:-1].decode())
                base = int.from_bytes(d, "big")
                for i in range(min(z - a, 65535) + 1):
                    v = (base + i).to_bytes(len(d), "big")
                    table[(a + i).to_bytes(w, "big")] = v.decode("utf-16-be", "replace")
    return table, width


_ESC = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f", b"(": b"(", b")": b")", b"\\": b"\\"}


def _tokens(d: bytes):
    """Content-stream tokens: operators as bytes, operands as (kind, value) tuples."""
    i, n = 0, len(d)
    stack: list[list] = []

    def emit(t):
        if stack:
            stack[-1].append(t)
            return None
        return t

    while i < n:
        c = d[i:i + 1]
        if c in b" \t\r\n\f\x00":
            i += 1
        elif c == b"%":
            j = d.find(b"\n", i)
            i = n if j < 0 else j
        elif c == b"(":
            depth, j, buf = 1, i + 1, bytearray()
            while j < n and depth:
                ch = d[j:j + 1]
                if ch == b"\\":
                    nx = d[j + 1:j + 2]
                    if nx in _ESC:
                        buf += _ESC[nx]
                        j += 2
                    elif nx.isdigit():
                        m = re.match(rb"[0-7]{1,3}", d[j + 1:j + 4])
                        buf.append(int(m.group(0), 8) & 255)
                        j += 1 + len(m.group(0))
                    else:
                        j += 2
                    continue
                if ch == b"(":
                    depth += 1
                elif ch == b")":
                    depth -= 1
                    if depth == 0:
                        break
                buf += ch
                j += 1
            t = emit(("str", bytes(buf)))
            if t:
                yield t
            i = j + 1
        elif c == b"<" and d[i:i + 2] != b"<<":
            j = d.find(b">", i)
            h = re.sub(rb"[^0-9A-Fa-f]", b"", d[i + 1:j])
            if len(h) % 2:
                h += b"0"
            t = emit(("str", bytes.fromhex(h.decode())))
            if t:
                yield t
            i = j + 1
        elif d[i:i + 2] in (b"<<", b">>"):
            i += 2
        elif c == b"[":
            stack.append([])
            i += 1
        elif c == b"]":
            arr = stack.pop() if stack else []
            t = emit(("arr", arr))
            if t:
                yield t
            i += 1
        elif c == b"/":
            m = re.match(rb"/([^\s/<>\[\]()%{}]*)", d[i:])
            t = emit(("name", m.group(1)))
            if t:
                yield t
            i += len(m.group(0))
        else:
            m = re.match(rb"[^\s/<>\[\]()%{}]+", d[i:])
            if not m:
                i += 1
                continue
            w = m.group(0)
            i += len(w)
            if re.fullmatch(rb"[+-]?(\d+\.?\d*|\.\d+)", w):
                t = emit(("num", float(w)))
                if t:
                    yield t
            elif w == b"BI":  # inline image: skip to EI
                j = d.find(b"EI", i)
                i = n if j < 0 else j + 2
            elif not stack:
                yield w
