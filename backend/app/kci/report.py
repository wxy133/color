from app.models import DiagnosisResult


def build_pdf_report(result: DiagnosisResult) -> bytes:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
    except ImportError:
        return _build_minimal_pdf_report(result)

    buffer = _BytesBuffer()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 56
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(48, y, "KFP-KCI 12 Type Personal Color Report")
    y -= 34

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(48, y, f"Result: {result.typeName} ({result.typeCode})")
    y -= 24

    pdf.setFont("Helvetica", 10)
    pdf.drawString(48, y, f"Family: {result.family}    Confidence: {result.confidence:.2f}    Source: {result.source}")
    y -= 20
    pdf.drawString(
        48,
        y,
        "Axes: hue={:.2f}, value={:.2f}, chroma={:.2f}, contrast={:.2f}".format(
            result.axisScores.hueWarmCool,
            result.axisScores.valueLightDeep,
            result.axisScores.chromaBrightSoft,
            result.axisScores.contrastHighLow,
        ),
    )
    y -= 28

    profile = result.typeProfile
    for label, key in (
        ("Definition", "definition"),
        ("Fit colors", "fitColors"),
        ("Avoid colors", "avoidColors"),
        ("Styling", "styling"),
        ("Makeup", "makeup"),
        ("Hair", "hair"),
        ("Jewelry", "jewelry"),
    ):
        value = profile.get(key)
        if isinstance(value, list):
            text = ", ".join(value)
        else:
            text = str(value or "")
        y = _draw_wrapped(pdf, f"{label}: {text}", 48, y, width - 96)
        y -= 10

    if result.boundaryChecks:
        y -= 8
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(48, y, "Boundary Checks")
        y -= 16
        pdf.setFont("Helvetica", 9)
        for check in result.boundaryChecks:
            y = _draw_wrapped(pdf, f"- {check.code}: {check.reason}", 56, y, width - 112)
            y -= 8

    pdf.setFont("Helvetica", 8)
    footer = [
        "Algorithm source note: Korea KFP KCI 12 type patent registration 10-2019-0081876.",
        "Skin Lab threshold source note: JKSC DOI:10.52660/JKSC.2022.28.5.1084.",
        "This backend strictly avoids Western True/Neutral seasonal naming.",
    ]
    y = 54
    for line in footer:
        pdf.drawString(48, y, line)
        y -= 11

    pdf.showPage()
    pdf.save()
    return buffer.getvalue()


def _draw_wrapped(pdf, text: str, x: float, y: float, width: float) -> float:
    pdf.setFont("Helvetica", 9)
    approx_chars = max(32, int(width / 5.2))
    remaining = text
    while remaining:
        line = remaining[:approx_chars]
        if len(remaining) > approx_chars and " " in line:
            line = line.rsplit(" ", 1)[0]
        pdf.drawString(x, y, line)
        remaining = remaining[len(line) :].strip()
        y -= 12
    return y


class _BytesBuffer:
    def __init__(self):
        from io import BytesIO

        self._buffer = BytesIO()

    def write(self, data):
        return self._buffer.write(data)

    def getvalue(self) -> bytes:
        return self._buffer.getvalue()


def _build_minimal_pdf_report(result: DiagnosisResult) -> bytes:
    lines = [
        "KFP-KCI 12 Type Personal Color Report",
        f"Result: {_ascii(result.typeName)} ({result.typeCode})",
        f"Family: {result.family}",
        f"Confidence: {result.confidence:.2f}",
        f"Source: {result.source}",
        "Axes: hue={:.2f}, value={:.2f}, chroma={:.2f}, contrast={:.2f}".format(
            result.axisScores.hueWarmCool,
            result.axisScores.valueLightDeep,
            result.axisScores.chromaBrightSoft,
            result.axisScores.contrastHighLow,
        ),
        "Algorithm source: KFP KCI patent 10-2019-0081876.",
        "Skin Lab source: DOI 10.52660/JKSC.2022.28.5.1084.",
        "System: Korean KCI, not Western True/Neutral seasonal naming.",
    ]
    stream_parts = ["BT", "/F1 12 Tf", "50 790 Td"]
    for index, line in enumerate(lines[:42]):
        if index:
            stream_parts.append("0 -18 Td")
        stream_parts.append(f"({_escape_pdf_text(line)}) Tj")
    stream_parts.append("ET")
    stream = "\n".join(stream_parts).encode("ascii")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")
    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)


def _ascii(value: str) -> str:
    return value.encode("ascii", errors="ignore").decode("ascii") or "KCI result"


def _escape_pdf_text(value: str) -> str:
    safe = _ascii(value)
    return safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
