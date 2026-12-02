"""Build vla_lab/docs/VLA_Architectures_Explained.pdf (ReportLab).

    python vla_lab/docs/build_vla_guide.py
"""

from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

OUT = Path(__file__).resolve().parent / "VLA_Architectures_Explained.pdf"
FONTS = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("Body", str(FONTS / "segoeui.ttf")))
pdfmetrics.registerFont(TTFont("Body-Bold", str(FONTS / "segoeuib.ttf")))
pdfmetrics.registerFont(TTFont("Body-Semi", str(FONTS / "seguisb.ttf")))
pdfmetrics.registerFont(TTFont("Body-Light", str(FONTS / "segoeuisl.ttf")))
pdfmetrics.registerFont(TTFont("Mono", str(FONTS / "consola.ttf")))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body", boldItalic="Body-Bold")

# ---------- palette & styles ----------
INK = colors.HexColor("#14171a")
INK2 = colors.HexColor("#4b5058")
MUTED = colors.HexColor("#868b92")
RULE = colors.HexColor("#dfe2e6")
ACCENT = colors.HexColor("#1f6fd1")
PANEL = colors.HexColor("#f4f6f8")
C = {  # diagram roles: fill, stroke
    "vision": ("#dbe9fb", "#2a78d6"), "lang": ("#ebe5fb", "#6250d6"), "backbone": ("#eceeef", "#52575e"),
    "head": ("#fde4d8", "#e0602e"), "state": ("#d9f2e7", "#1a9e6f"), "out": ("#1d232a", "#1d232a"),
    "input": ("#ffffff", "#9aa1a9"), "note": ("#fffbea", "#c9a227"),
}

PAGE_W, PAGE_H = A4
MARGIN = 18 * mm
CONTENT_W = PAGE_W - 2 * MARGIN

S = {
    "title": ParagraphStyle("title", fontName="Body-Bold", fontSize=30, leading=36, textColor=INK),
    "subtitle": ParagraphStyle("subtitle", fontName="Body-Light", fontSize=14, leading=20, textColor=INK2),
    "h1": ParagraphStyle("h1", fontName="Body-Bold", fontSize=20, leading=25, textColor=INK, spaceBefore=4, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Body-Semi", fontSize=13.5, leading=18, textColor=INK, spaceBefore=12, spaceAfter=4),
    "h3": ParagraphStyle("h3", fontName="Body-Semi", fontSize=11, leading=15, textColor=ACCENT, spaceBefore=8, spaceAfter=2),
    "eyebrow": ParagraphStyle("eyebrow", fontName="Body-Semi", fontSize=8.5, leading=11, textColor=MUTED),
    "body": ParagraphStyle("body", fontName="Body", fontSize=9.6, leading=14.2, textColor=INK, spaceAfter=5, alignment=TA_LEFT),
    "lead": ParagraphStyle("lead", fontName="Body", fontSize=11, leading=16, textColor=INK2, spaceAfter=8),
    "bullet": ParagraphStyle("bullet", fontName="Body", fontSize=9.6, leading=14, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=2.5),
    "num": ParagraphStyle("num", fontName="Body", fontSize=9.6, leading=14, textColor=INK, leftIndent=16, bulletIndent=0, spaceAfter=2.5),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=8.4, leading=11.2, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Body-Semi", fontSize=8.4, leading=11.2, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName="Body-Semi", fontSize=8.2, leading=11, textColor=INK2),
    "caption": ParagraphStyle("caption", fontName="Body", fontSize=8.4, leading=11.5, textColor=INK2, spaceBefore=3, spaceAfter=8),
    "callout": ParagraphStyle("callout", fontName="Body", fontSize=9.4, leading=13.6, textColor=INK, leftIndent=8, borderPadding=(6, 8, 6, 8)),
    "small": ParagraphStyle("small", fontName="Body", fontSize=8, leading=11, textColor=INK2),
    "ref": ParagraphStyle("ref", fontName="Body", fontSize=8.6, leading=12, textColor=INK, leftIndent=12, bulletIndent=0, spaceAfter=2),
}


def P(text, style="body"):
    return Paragraph(text, S[style])


def bullets(items, style="bullet"):
    return [Paragraph(t, S[style], bulletText="•") for t in items]


def steps(items):
    return [Paragraph(t, S["num"], bulletText=f"{i}.") for i, t in enumerate(items, 1)]


def facts_table(rows, col1=34 * mm):
    data = [[P(k, "cellb"), P(v, "cell")] for k, v in rows]
    t = Table(data, colWidths=[col1, CONTENT_W - col1])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, RULE),
        ("BACKGROUND", (0, 0), (0, -1), PANEL),
        ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("BOX", (0, 0), (-1, -1), 0.5, RULE),
    ]))
    return t


def grid_table(header, rows, widths, zebra=True, first_bold=True):
    data = [[P(h, "cellh") for h in header]]
    for r in rows:
        data.append([P(c, "cellb" if (first_bold and i == 0) else "cell") for i, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK2),
        ("LINEBELOW", (0, 1), (-1, -2), 0.4, RULE),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4.5), ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
    ]
    if zebra:
        for i in range(2, len(data), 2):
            style.append(("BACKGROUND", (0, i), (-1, i), PANEL))
    t.setStyle(TableStyle(style))
    return t


def callout(text, color=ACCENT):
    t = Table([[P(text, "callout")]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PANEL), ("LINEBEFORE", (0, 0), (0, -1), 2.5, color),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


# ---------- diagram helpers ----------
DW = CONTENT_W


def box(d, x, y, w, h, text, role="backbone", size=7.4, dashed=False, bold_first=True):
    fill, stroke = C[role]
    r = Rect(x, y, w, h, rx=4, ry=4, fillColor=colors.HexColor(fill), strokeColor=colors.HexColor(stroke), strokeWidth=0.9)
    if dashed:
        r.strokeDashArray = [3, 2]
    d.add(r)
    lines = text.split("\n")
    lead = size * 1.28
    y0 = y + h / 2 + (len(lines) - 1) * lead / 2 - size * 0.35
    for i, ln in enumerate(lines):
        font = "Body-Semi" if (i == 0 and bold_first) else "Body"
        col = colors.white if role == "out" else (INK if i == 0 else INK2)
        d.add(String(x + w / 2, y0 - i * lead, ln, fontName=font, fontSize=size, fillColor=col, textAnchor="middle"))


def region(d, x, y, w, h, label):
    r = Rect(x, y, w, h, rx=6, ry=6, fillColor=None, strokeColor=colors.HexColor("#9aa1a9"), strokeWidth=0.8)
    r.strokeDashArray = [4, 3]
    d.add(r)
    d.add(String(x + 6, y + h - 10, label, fontName="Body-Semi", fontSize=7, fillColor=MUTED))


def arrow(d, x1, y1, x2, y2, color="#6b727b", head=4.2, width=0.9, dashed=False):
    ln = Line(x1, y1, x2, y2, strokeColor=colors.HexColor(color), strokeWidth=width)
    if dashed:
        ln.strokeDashArray = [3, 2]
    d.add(ln)
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45))
    p2 = (x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=colors.HexColor(color), strokeColor=colors.HexColor(color), strokeWidth=0.4))


def label(d, x, y, text, size=6.8, color=MUTED, anchor="start"):
    d.add(String(x, y, text, fontName="Body", fontSize=size, fillColor=color, textAnchor=anchor))


def legend(d, y):
    items = [("vision", "vision"), ("lang", "language"), ("state", "robot state"), ("backbone", "backbone"),
             ("head", "action module"), ("out", "output")]
    x = 0
    for role, name in items:
        fill, stroke = C[role]
        d.add(Rect(x, y, 9, 7, rx=1.5, ry=1.5, fillColor=colors.HexColor(fill), strokeColor=colors.HexColor(stroke), strokeWidth=0.7))
        d.add(String(x + 12, y + 1, name, fontName="Body", fontSize=6.6, fillColor=INK2))
        x += 14 + pdfmetrics.stringWidth(name, "Body", 6.6) + 12


def diag_generic():
    d = Drawing(DW, 182)
    legend(d, 172)
    box(d, 0, 118, 92, 34, "Camera images\nscene + wrist", "input")
    box(d, 0, 70, 92, 34, "Instruction\n“pick up the milk”", "input")
    box(d, 0, 22, 92, 34, "Robot state\njoints, gripper", "input")
    box(d, 112, 118, 96, 34, "Vision encoder\nimage → patch tokens", "vision")
    box(d, 112, 70, 96, 34, "Tokenizer\ntext → tokens", "lang")
    box(d, 112, 22, 96, 34, "Small projector\nstate → token", "state")
    box(d, 230, 20, 112, 134, "VLM backbone\ntransformer reads every\ntoken; carries web\nknowledge", "backbone")
    box(d, 362, 62, 66, 50, "Action\nmodule\ntokens / diffusion /\nflow / regression", "head", size=7)
    box(d, 446, 66, 48, 42, "Action\nchunk", "out")
    for yy in (135, 87, 39):
        arrow(d, 92, yy, 112, yy)
    arrow(d, 208, 135, 230, 120); arrow(d, 208, 87, 230, 87); arrow(d, 208, 39, 230, 54)
    arrow(d, 342, 87, 362, 87); arrow(d, 428, 87, 446, 87)
    label(d, 446, 56, "e.g. 50 × 7 numbers", 6.4)
    return d


def diag_openvla():
    d = Drawing(DW, 196)
    legend(d, 186)
    box(d, 0, 118, 78, 36, "Camera image\n224 × 224, one view", "input", size=7)
    box(d, 96, 140, 82, 26, "DINOv2\nspatial features", "vision", size=7)
    box(d, 96, 106, 82, 26, "SigLIP\nsemantic features", "vision", size=7)
    box(d, 196, 113, 74, 46, "Concatenate\n+ 2-layer MLP\nprojector", "vision", size=7)
    box(d, 0, 50, 78, 36, "Instruction\n“put the cup…”", "input", size=7)
    box(d, 96, 54, 82, 28, "Llama tokenizer", "lang", size=7)
    box(d, 290, 22, 96, 152, "Llama 2 7B\ncausal decoder\n\ngenerates one\ntoken at a time", "backbone")
    box(d, 404, 112, 90, 40, "7 action tokens\n256 bins per\ndimension", "head", size=7)
    box(d, 404, 48, 90, 44, "Action (7-D)\n1 time step\nper ~7 passes", "out", size=7)
    arrow(d, 78, 140, 96, 152); arrow(d, 78, 132, 96, 119)
    arrow(d, 178, 153, 196, 142); arrow(d, 178, 119, 196, 128)
    arrow(d, 270, 136, 290, 128); arrow(d, 78, 68, 96, 68); arrow(d, 178, 68, 290, 68)
    arrow(d, 386, 132, 404, 132); arrow(d, 449, 112, 449, 92)
    arrow(d, 404, 122, 386, 112, color="#e0602e", dashed=True)
    label(d, 330, 12, "each new token is fed back in (autoregressive)", 6.4, anchor="middle")
    label(d, 452, 100, "bin → value", 6.2)
    return d


def diag_oft():
    d = Drawing(DW, 228)
    legend(d, 218)
    box(d, 0, 170, 76, 30, "Scene image", "input", size=7)
    box(d, 0, 132, 76, 30, "Wrist image(s)", "input", size=7)
    box(d, 0, 94, 76, 30, "Instruction", "input", size=7)
    box(d, 0, 56, 76, 30, "Proprio state", "input", size=7)
    box(d, 0, 12, 76, 34, "K × 7 empty\naction slots", "head", size=7)
    box(d, 94, 132, 92, 68, "DINOv2 + SigLIP\n(from OpenVLA)\nper image", "vision", size=7)
    box(d, 94, 94, 92, 30, "Llama tokenizer", "lang", size=7)
    box(d, 94, 56, 92, 30, "MLP projector", "state", size=7)
    box(d, 94, 12, 92, 34, "learned embedding\n+ position", "head", size=7)
    box(d, 206, 10, 104, 192, "Llama 2 7B\nstarts from OpenVLA\n\nbidirectional\nattention over\nthe action slots:\nall actions in\none forward pass", "backbone", size=7.2)
    box(d, 330, 92, 72, 44, "MLP action head\n4 layers\nL1 regression", "head", size=7)
    box(d, 420, 86, 74, 56, "Action chunk\nK × 7 continuous\nK = 8 (LIBERO)\nK = 25 (ALOHA)", "out", size=7)
    arrow(d, 76, 185, 94, 175); arrow(d, 76, 147, 94, 150)
    for yy in (109, 71, 29):
        arrow(d, 76, yy, 94, yy)
    arrow(d, 186, 166, 206, 160); arrow(d, 186, 109, 206, 109); arrow(d, 186, 71, 206, 71); arrow(d, 186, 29, 206, 40)
    arrow(d, 310, 114, 330, 114); arrow(d, 402, 114, 420, 114)
    return d


def diag_octo():
    d = Drawing(DW, 214)
    legend(d, 204)
    box(d, 0, 152, 84, 36, "Instruction\nor goal image", "input", size=7)
    box(d, 0, 104, 84, 36, "Camera frames\nt−1 and t", "input", size=7)
    box(d, 0, 58, 84, 36, "Wrist camera\n(optional)", "input", size=7)
    box(d, 0, 12, 84, 36, "Readout tokens\n(learned)", "head", size=7)
    box(d, 102, 152, 92, 36, "T5-base encoder\npretrained, frozen", "lang", size=7)
    box(d, 102, 104, 92, 36, "Shallow CNN stem\n→ patch tokens", "vision", size=7)
    box(d, 102, 58, 92, 36, "Shallow CNN stem\n→ patch tokens", "vision", size=7)
    box(d, 214, 10, 112, 180, "Transformer\ntrained from scratch\n27M (Small)\n93M (Base)\n\nblock-causal mask:\nnothing attends to\nreadout tokens", "backbone", size=7.2)
    box(d, 346, 76, 70, 50, "Diffusion head\nsmall network,\niterative denoising", "head", size=6.9)
    box(d, 432, 80, 62, 42, "Action\nchunk", "out")
    for yy in (170, 122, 76):
        arrow(d, 84, yy, 102, yy)
    arrow(d, 84, 30, 214, 30)
    arrow(d, 194, 170, 214, 160); arrow(d, 194, 122, 214, 120); arrow(d, 194, 76, 214, 80)
    arrow(d, 326, 101, 346, 101); arrow(d, 416, 101, 432, 101)
    label(d, 270, 2, "readout embeddings → head", 6.4, anchor="middle")
    return d


def diag_pi0():
    d = Drawing(DW, 236)
    legend(d, 226)
    box(d, 0, 170, 84, 34, "Images\nup to 3 cameras", "input", size=7)
    box(d, 0, 124, 84, 34, "Instruction", "input", size=7)
    box(d, 0, 78, 84, 34, "Robot state", "input", size=7)
    box(d, 0, 22, 84, 44, "Noisy action\nchunk (50 steps)\n+ flow time τ", "input", size=7)
    box(d, 100, 170, 86, 34, "SigLIP So400m\n→ image tokens", "vision", size=7)
    box(d, 100, 124, 86, 34, "Gemma tokenizer", "lang", size=7)
    box(d, 100, 78, 86, 34, "Linear\n→ 1 state token", "state", size=7)
    box(d, 100, 24, 86, 40, "Linear + MLP\n→ 50 action\ntokens", "head", size=7)
    region(d, 202, 8, 144, 208, "one transformer, shared attention")
    box(d, 212, 118, 124, 82, "Gemma 2B weights\n(VLM ‘expert’)\nprefix: images + text,\nbidirectional,\ncached once", "backbone", size=7)
    box(d, 212, 18, 124, 88, "Action expert\n~300M weights\nstate + action tokens;\nattend to the prefix,\nnot vice versa", "head", size=7)
    box(d, 362, 44, 56, 40, "velocity\nv(Aτ)", "head", size=7)
    box(d, 432, 40, 62, 48, "50-action\nchunk\nup to 50 Hz", "out", size=7)
    arrow(d, 84, 187, 100, 187); arrow(d, 84, 141, 100, 141); arrow(d, 84, 95, 100, 95); arrow(d, 84, 44, 100, 44)
    arrow(d, 186, 187, 212, 175); arrow(d, 186, 141, 212, 145); arrow(d, 186, 95, 212, 86); arrow(d, 186, 44, 212, 52)
    arrow(d, 274, 118, 274, 106, color="#52575e")
    arrow(d, 336, 64, 362, 64); arrow(d, 418, 64, 432, 64)
    arrow(d, 390, 84, 390, 110, color="#e0602e", dashed=True)
    arrow(d, 390, 110, 160, 110, color="#e0602e", dashed=True)
    arrow(d, 160, 110, 160, 64, color="#e0602e", dashed=True)
    label(d, 392, 114, "10 Euler steps: noise → actions", 6.3, color=colors.HexColor("#b04a1e"))
    return d


def diag_pi05():
    d = Drawing(DW, 250)
    legend(d, 240)
    box(d, 0, 180, 86, 34, "Images", "input", size=7)
    box(d, 0, 134, 86, 34, "High-level command\n“clean the kitchen”", "input", size=7)
    box(d, 0, 88, 86, 34, "Robot state", "input", size=7)
    box(d, 0, 24, 86, 44, "Noisy action\nchunk + flow time", "input", size=7)
    box(d, 106, 112, 132, 102, "PaliGemma-based VLM\nco-trained on robot data,\nweb data and\nsubtask labels", "backbone", size=7.1)
    box(d, 106, 14, 132, 82, "Action expert\nflow matching, 50 steps\n(openpi: time via\nadaptive RMSNorm)", "head", size=7)
    box(d, 262, 166, 104, 44, "1. Subtask text\n“pick up the plate”", "lang", size=7)
    box(d, 262, 36, 104, 44, "2. Action chunk\nfor that subtask", "out", size=7)
    box(d, 382, 96, 112, 108, "Training extras\n\nalso predicts FAST\naction tokens;\nknowledge insulation\nstops expert gradients\nfrom reaching the VLM", "note", size=6.9, dashed=True)
    arrow(d, 86, 197, 106, 190); arrow(d, 86, 151, 106, 155); arrow(d, 86, 105, 106, 125)
    arrow(d, 86, 46, 106, 52)
    arrow(d, 238, 188, 262, 188); arrow(d, 172, 112, 172, 96, color="#52575e")
    arrow(d, 314, 166, 314, 124, color="#6250d6", dashed=True); arrow(d, 314, 124, 238, 124, color="#6250d6", dashed=True)
    label(d, 318, 140, "subtask is fed back", 6.3, color=colors.HexColor("#6250d6"))
    label(d, 318, 132, "as part of the prompt", 6.3, color=colors.HexColor("#6250d6"))
    arrow(d, 238, 58, 262, 58)
    return d


def diag_smolvla():
    d = Drawing(DW, 230)
    legend(d, 220)
    box(d, 0, 166, 86, 36, "Cameras ≤ 3\n512 × 512, padded", "input", size=7)
    box(d, 0, 118, 86, 36, "Instruction", "input", size=7)
    box(d, 0, 72, 86, 36, "Robot state", "input", size=7)
    box(d, 0, 18, 86, 44, "Noisy action\nchunk (50) + t", "input", size=7)
    box(d, 104, 166, 100, 36, "SigLIP + pixel shuffle\n64 tokens / image", "vision", size=7)
    box(d, 104, 118, 100, 36, "SmolLM2 tokenizer", "lang", size=7)
    box(d, 104, 72, 100, 36, "Linear\n→ 1 state token", "state", size=7)
    box(d, 104, 20, 100, 40, "Linear\n→ action tokens", "head", size=7)
    box(d, 224, 100, 120, 104, "SmolVLM2-500M\nonly the first half of\nthe language layers\n(layer skipping)\nfrozen in training", "backbone", size=7.1)
    box(d, 224, 8, 120, 80, "Action expert ~100M\nalternating layers:\ncross-attention to VLM\n+ causal self-attention", "head", size=7)
    box(d, 364, 30, 58, 36, "10 flow\nsteps", "head", size=7)
    box(d, 438, 26, 56, 44, "50-action\nchunk", "out", size=7)
    for y1, y2 in ((184, 184), (136, 136), (90, 90), (40, 40)):
        arrow(d, 86, y1, 104, y2)
    arrow(d, 204, 184, 224, 175); arrow(d, 204, 136, 224, 145); arrow(d, 204, 90, 224, 118); arrow(d, 204, 40, 224, 46)
    arrow(d, 284, 100, 284, 88, color="#52575e")
    label(d, 290, 92, "VLM features", 6.3)
    arrow(d, 344, 48, 364, 48); arrow(d, 422, 48, 438, 48)
    return d


def diag_groot():
    d = Drawing(DW, 252)
    legend(d, 242)
    region(d, 96, 128, 266, 104, "System 2 · vision-language model · slow (~10 Hz in N1)")
    region(d, 96, 4, 316, 118, "System 1 · diffusion transformer action module · fast")
    box(d, 0, 182, 84, 32, "Camera images", "input", size=7)
    box(d, 0, 140, 84, 32, "Instruction", "input", size=7)
    box(d, 0, 74, 84, 32, "Robot state", "input", size=7)
    box(d, 0, 16, 84, 40, "Noisy action\nchunk + t", "input", size=7)
    box(d, 108, 138, 160, 78, "VLM backbone\nN1: Eagle-2 (SigLIP-2 + SmolLM2)\nN1.7: Cosmos-Reason2-2B\n(Qwen3-VL)", "backbone", size=7)
    box(d, 282, 150, 70, 54, "middle-layer\nfeatures\n(layer 12 / 16)", "backbone", size=6.8)
    box(d, 108, 72, 82, 36, "State encoder\nper embodiment", "state", size=6.8)
    box(d, 108, 16, 82, 40, "Action encoder\nper embodiment", "head", size=6.8)
    box(d, 206, 12, 112, 96, "Diffusion Transformer\nflow matching\nself-attention over\nstate + actions,\ncross-attention to VLM", "head", size=6.9)
    box(d, 330, 36, 74, 44, "Action decoder\nper embodiment", "head", size=6.8)
    box(d, 424, 34, 70, 48, "Action chunk\n16 (N1–N1.6)\n40 (N1.7)", "out", size=6.8)
    arrow(d, 84, 198, 108, 190); arrow(d, 84, 156, 108, 160)
    arrow(d, 268, 177, 282, 177)
    arrow(d, 84, 90, 108, 90); arrow(d, 84, 36, 108, 36)
    arrow(d, 190, 90, 206, 80); arrow(d, 190, 36, 206, 40)
    arrow(d, 317, 150, 290, 108, color="#52575e")
    label(d, 322, 128, "cross-attention", 6.3)
    arrow(d, 318, 58, 330, 58); arrow(d, 404, 58, 424, 58)
    return d


def figure(drawing, caption):
    return KeepTogether([drawing, P(caption, "caption")])


# ---------- page decoration ----------
def on_page(canv, doc):
    canv.saveState()
    if doc.page > 1:
        canv.setFont("Body", 7.6)
        canv.setFillColor(MUTED)
        canv.drawString(MARGIN, 11 * mm, "VLA Architectures Explained · BOTs VLA lab")
        canv.drawRightString(PAGE_W - MARGIN, 11 * mm, f"{doc.page}")
        canv.setStrokeColor(RULE)
        canv.setLineWidth(0.5)
        canv.line(MARGIN, 14 * mm, PAGE_W - MARGIN, 14 * mm)
    canv.restoreState()


def model_header(eyebrow, name, oneliner):
    return [CondPageBreak(120 * mm), P(eyebrow, "eyebrow"), P(name, "h1"), P(oneliner, "lead")]


# ---------- content ----------
story = []

# Cover
story += [Spacer(1, 40 * mm), P("BOTs VLA LAB · FIELD GUIDE · OCTOBER 2026", "eyebrow"), Spacer(1, 4 * mm),
          P("VLA Architectures Explained", "title"), Spacer(1, 4 * mm),
          P("How the seven open vision-language-action models we plan to test are built, trained and run: "
            "OpenVLA, OpenVLA-OFT, Octo, π<sub>0</sub>, π<sub>0.5</sub>, SmolVLA and GR00T N1.x.", "subtitle"),
          Spacer(1, 14 * mm)]
toc = [
    ["1", "Foundations: what every VLA is made of", "anatomy, action methods, chunking, training stages"],
    ["2", "OpenVLA", "7B, actions as tokens"],
    ["3", "OpenVLA-OFT", "the same 7B model, re-tuned for speed and accuracy"],
    ["4", "Octo", "a small transformer trained from scratch, diffusion head"],
    ["5", "π<sub>0</sub> (and π<sub>0</sub>-FAST)", "VLM + flow-matching action expert"],
    ["6", "π<sub>0.5</sub>", "co-training and subtask reasoning"],
    ["7", "SmolVLA", "the compact one we already run"],
    ["8", "GR00T N1.x", "dual system, per-robot heads, humanoid focus"],
    ["9", "Side-by-side comparison", ""],
    ["10", "In our lab: results so far and test plan", ""],
    ["11", "Glossary and references", ""],
]
t = Table([[P(a, "cellb"), P(b, "cellb"), P(c, "cell")] for a, b, c in toc], colWidths=[10 * mm, 70 * mm, CONTENT_W - 80 * mm])
t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -2), 0.4, RULE), ("TOPPADDING", (0, 0), (-1, -1), 4),
                       ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 2)]))
story += [t, Spacer(1, 12 * mm),
          callout("<b>How to read this guide.</b> Section 1 explains the shared vocabulary once: tokens, attention, the "
                  "five ways a model can produce actions, action chunks and training stages. Every model section then "
                  "follows the same pattern: a fact sheet, a diagram drawn in the same colors (blue = vision, purple = "
                  "language, green = robot state, grey = backbone, orange = action module, dark = output), how one "
                  "prediction is computed step by step, how it is trained, what is new about it, its limits, and what "
                  "it means for running it on our RTX A1000 (6 GB) laptop."),
          PageBreak()]

# 1 Foundations
story += [P("SECTION 1", "eyebrow"), P("Foundations", "h1"),
          P("A vision-language-action model (VLA) is a robot policy. At every control step it looks at camera images, "
            "reads a task instruction, checks the robot's own joint state, and outputs motor commands. The "
            "“vision-language” half usually comes from a vision-language model (VLM) pretrained on billions of web "
            "image-text pairs, which supplies object recognition and language understanding that robot data alone "
            "could never teach. The “action” half is the robotics-specific part: a way to turn the VLM's internal "
            "representation into precise, continuous motor commands, many times per second.", "lead"),
          figure(diag_generic(), "Figure 1.1 · The common anatomy. Inputs are turned into tokens, a transformer "
                 "backbone reads them all, and an action module turns the backbone's output into a chunk of future "
                 "actions. The models in this guide differ mainly in the backbone and, above all, in the action module."),
          P("1.1 Building blocks", "h2")]
story += bullets([
    "<b>Vision encoder.</b> Cuts an image into small patches (for example 14 × 14 pixels) and turns each patch into a "
    "vector: a <i>visual token</i>. <b>SigLIP</b> (trained to match images with captions) is good at <i>what</i> things "
    "are; <b>DINOv2</b> (self-supervised) is good at <i>where</i> things are and their shape.",
    "<b>Language-model backbone.</b> A transformer decoder (Llama 2, Gemma, SmolLM2, Qwen) that reads image tokens and "
    "text tokens in one sequence. Its weights hold the web knowledge: that a mug is held by the handle, what “left of” means.",
    "<b>Attention patterns.</b> <i>Causal</i>: a token sees only earlier tokens, which is how text is generated one token "
    "at a time. <i>Bidirectional</i>: tokens see each other freely. <i>Block-causal</i>: later blocks read earlier blocks "
    "but not the reverse, so a cached prefix can be reused. <i>Cross-attention</i>: one group of tokens (actions) reads "
    "another group (VLM features) without being read back.",
    "<b>Robot state (proprioception).</b> Joint angles, gripper opening, end-effector pose. Usually projected into one or "
    "a few tokens by a small linear layer.",
    "<b>Action space.</b> What the output numbers mean. LIBERO uses 7 numbers per step: end-effector deltas (Δx, Δy, Δz, "
    "Δroll, Δpitch, Δyaw) and the gripper. Joint positions or absolute poses are other common choices. The action "
    "space must match the robot's low-level controller exactly.",
    "<b>Embodiment.</b> A specific robot body. Models that serve many bodies either pad every action vector to one "
    "maximum length and mask the unused part (π<sub>0</sub>, SmolVLA) or give each body its own small input and output "
    "layers (Octo heads, GR00T embodiment encoders).",
    "<b>Normalization statistics.</b> States and actions are rescaled per dataset (mean and standard deviation, or "
    "1st–99th percentile) before training. The statistics ship with the checkpoint; using the wrong ones at inference "
    "silently breaks a policy.",
])

story += [P("1.2 Five ways to produce actions", "h2"),
          P("This is the single most important design choice. It decides precision, speed and how well the model copes "
            "with demonstrations that solve the same task in different ways (“multimodal” behavior)."),
          grid_table(["Method", "How it works", "Training loss", "Strengths", "Weaknesses", "Used by"], [
              ["Discrete tokens", "Each action dimension is split into 256 bins; each bin is a token the language "
               "model writes, one after another.", "Cross-entropy", "Reuses the language model unchanged",
               "Coarse (256 levels); one forward pass per token, so slow", "OpenVLA, RT-2"],
              ["FAST tokens", "A whole action chunk is compressed with a frequency transform (DCT), quantized and "
               "byte-pair encoded into a few tokens.", "Cross-entropy", "Few tokens for a long chunk; fast training",
               "Still decoded token by token at inference", "π<sub>0</sub>-FAST, π<sub>0.5</sub> training"],
              ["Diffusion", "Start from random noise and remove it step by step until an action chunk remains.",
               "Predict the added noise (MSE)", "Continuous; handles several valid solutions",
               "Many denoising steps", "Octo, Diffusion Policy"],
              ["Flow matching", "Learn a velocity field that carries noise straight to the action chunk; follow it "
               "for about 4–10 steps.", "Match the velocity (MSE)", "Continuous, multimodal, fewer steps than diffusion",
               "Needs a separate action module to be efficient", "π<sub>0</sub>, π<sub>0.5</sub>, SmolVLA, GR00T"],
              ["Regression", "Predict the numbers directly in one pass.", "L1 or L2", "Simplest and fastest",
               "Averages between different valid solutions", "OpenVLA-OFT"],
          ], [22 * mm, 44 * mm, 22 * mm, 30 * mm, 30 * mm, CONTENT_W - 148 * mm]),
          Spacer(1, 6),
          P("1.3 Flow matching in one paragraph", "h3"),
          P("Take a real action chunk <i>a</i> from a demonstration and a sample of Gaussian noise <i>ε</i> of the same "
            "shape. Pick a time <i>t</i> between 0 and 1 and mix them: <i>x<sub>t</sub></i> = <i>t·a</i> + (1 − <i>t</i>)·<i>ε</i>. "
            "The straight line from noise to data has velocity <i>a − ε</i>, and the network is trained to predict that "
            "velocity from <i>x<sub>t</sub></i>, <i>t</i> and the observation. At inference the robot starts from fresh "
            "noise and takes a few Euler steps along the predicted velocity, "
            "<i>x</i> ← <i>x</i> + Δ<i>t</i> · <i>v</i><sub>θ</sub>(<i>x</i>, <i>t</i>, observation), ending at a "
            "clean action chunk. Different noise samples can land on different valid solutions, which is why this "
            "handles multimodal demonstrations better than regression. (Papers differ in which end of the time axis "
            "they call noise; the idea is the same.)"),
          P("1.4 Action chunks and how they are executed", "h3"),
          P("Almost every modern VLA predicts a <b>chunk</b> of future actions (8 to 50 steps) instead of one. Chunks "
            "reduce jitter and compounding errors, and let a slow model drive a fast robot. The robot then executes "
            "the first <i>n</i> actions (LeRobot calls this <font name='Mono'>n_action_steps</font>) before asking for a "
            "new chunk. <i>n</i> = 1 reacts fastest to surprises but runs the full model every step, which is how "
            "our SmolVLA LIBERO runs worked; larger <i>n</i> is many times faster and smoother but reacts later. "
            "Extra techniques blend or overlap chunks: temporal ensembling (ACT), asynchronous inference "
            "(SmolVLA computes the next chunk while the current one runs) and real-time chunking (Physical Intelligence)."),
          P("1.5 How VLAs are trained", "h2"),
          grid_table(["Stage", "What happens", "Who does it", "Data scale"], [
              ["0. VLM pretraining", "Learn images and language from the web", "VLM authors (Google, Meta, NVIDIA, Hugging Face)", "Billions of image-text pairs"],
              ["1. Robot pretraining", "Learn to act across many robots and tasks; often co-trained with web data so "
               "knowledge is not forgotten", "VLA authors", "10<super>4</super>–10<super>6</super> episodes, thousands of hours; sometimes simulation and human video"],
              ["2. Post-training / fine-tuning", "Adapt to one robot and task set; full fine-tuning or LoRA adapters",
               "You", "Tens to thousands of demos (LIBERO: about 40 per task)"],
              ["3. Improvement from experience", "Learn from the model's own successes and failures: filtered imitation, "
               "RL, human corrections", "Research frontier", "The robot's own rollouts"],
          ], [33 * mm, 62 * mm, 40 * mm, CONTENT_W - 135 * mm]),
          Spacer(1, 6),
          P("Not every part trains in every stage. A common pattern, used by SmolVLA and recent GR00T versions, keeps the "
            "large VLM frozen and trains only the action module, which saves memory and protects the web knowledge."),
          P("1.6 Reading a model's spec sheet", "h3")]
story += bullets([
    "<b>Memory to run it.</b> In 16-bit precision each parameter takes 2 bytes, so a 3B model needs about 6–7 GB for the "
    "weights alone, before activations. A 7B model needs about 15 GB.",
    "<b>Memory to fine-tune it.</b> Adam keeps extra copies per trained parameter (roughly 12–16 bytes each), which is why "
    "freezing the VLM or using LoRA matters so much.",
    "<b>Model speed vs control rate.</b> A model that produces a 50-step chunk 5 times a second can drive a 50 Hz robot. "
    "Always check whether a quoted “Hz” is model calls or robot actions.",
    "<b>Benchmark numbers.</b> Success rates depend on the episodes, seeds, chunk execution and number of trials. Our own "
    "SmolVLA runs showed ±10–15 points of noise at 30 episodes. Compare models only under one protocol.",
])

# 2 OpenVLA
story += model_header("SECTION 2 · ACTIONS AS TOKENS", "OpenVLA",
                      "The first strong open VLA: a 7B vision-language model that writes robot actions as words.")
story += [facts_table([
    ("Released", "June 2024 · Stanford, UC Berkeley, Toyota Research Institute, Google DeepMind and others"),
    ("Size", "7B parameters (the Prismatic-7B VLM)"),
    ("Vision", "DINOv2 and SigLIP run side by side; their features are concatenated per patch. One 224 × 224 camera image."),
    ("Language model", "Llama 2 7B"),
    ("Action output", "7 discrete tokens, one per action dimension, 256 bins each; one time step per prediction"),
    ("Inputs", "One third-person image and the instruction. No robot state, no history, no wrist camera."),
    ("Pretraining data", "About 970,000 trajectories from the Open X-Embodiment dataset"),
    ("Training compute", "64 A100 GPUs for about 14 days"),
    ("Speed", "About 6 Hz on an RTX 4090 in bfloat16 (about 15 GB of GPU memory)"),
    ("Code and weights", "github.com/openvla/openvla · Hugging Face <font name='Mono'>openvla/openvla-7b</font> and LIBERO "
     "fine-tunes (<font name='Mono'>openvla-7b-finetuned-libero-*</font>)"),
    ("On our 6 GB GPU", "No. 4-bit quantization brings it to about 7 GB and runs slowly. Use a rented 24 GB GPU."),
]), Spacer(1, 8),
    figure(diag_openvla(), "Figure 2.1 · OpenVLA. Two vision encoders feed a projector, Llama 2 reads image and text "
           "tokens, then writes seven action tokens one at a time. Each token is mapped back to the center of its bin.")]
story += [P("How one prediction works", "h3")] + steps([
    "The camera image goes through DINOv2 and SigLIP. For each of the 256 patches, the two feature vectors are "
    "concatenated.",
    "A two-layer MLP projects these into Llama's embedding space, producing image tokens.",
    "The prompt “What action should the robot take to <i>instruction</i>?” is tokenized and placed after the image tokens.",
    "Llama generates 7 tokens, one forward pass each. OpenVLA overwrote the 256 least-used words of Llama's vocabulary "
    "to stand for action bins.",
    "Each token is turned back into the center value of its bin (bins span the 1st–99th percentile of that "
    "dimension in the training data), then un-normalized with the dataset statistics. The robot executes this single step and the loop repeats.",
])
story += [P("How it is trained", "h3"),
          P("Ordinary next-token prediction (cross-entropy), computed only on the action tokens. All weights train, "
            "including both vision encoders; the authors found that freezing the vision encoder hurt. Pretraining ran "
            "for many passes over the data (about 27 epochs). For new tasks the authors showed LoRA fine-tuning "
            "matches full fine-tuning while training only a small fraction of the weights."),
          P("What is new", "h3")] + bullets([
    "Showed an open 7B model can beat the closed 55B RT-2-X: about 16.5 points higher average success across 29 tasks.",
    "Fusing DINOv2 (spatial) with SigLIP (semantic) features helped spatial reasoning.",
    "Released code, weights and fine-tuning recipes, which most later open VLAs build on or compare against.",
]) + [P("Limitations", "h3")] + bullets([
    "One time step per prediction and about 7 forward passes per step make it slow (about 6 Hz).",
    "No robot state, wrist camera or history; 256 levels per dimension limits precision.",
    "On LIBERO, fine-tuned OpenVLA averages about 76.5%. OpenVLA-OFT, the next section, fixes most of this with the same backbone.",
]) + [P("In our lab", "h3"),
      P("Worth running once to see the token approach and its speed, but OpenVLA-OFT is the version to benchmark. Both need a cloud GPU.")]

# 3 OpenVLA-OFT
story += model_header("SECTION 3 · THE FINE-TUNING RECIPE", "OpenVLA-OFT",
                      "The same 7B OpenVLA backbone with a new output design: all actions in one pass, as continuous numbers, in chunks.")
story += [facts_table([
    ("Released", "February 2025 · Moo Jin Kim, Chelsea Finn, Percy Liang (Stanford), RSS 2025"),
    ("Size", "About 7.5B: the OpenVLA backbone plus a small MLP action head"),
    ("Vision", "OpenVLA's fused DINOv2 + SigLIP encoder, applied to each camera (third-person plus wrist cameras)"),
    ("Language model", "Llama 2 7B, initialized from OpenVLA"),
    ("Action output", "Continuous action chunk from a 4-layer MLP head, trained with L1 loss; chunk K = 8 on LIBERO, 25 on ALOHA"),
    ("Inputs", "Up to 3 images, robot state (proprioception) and the instruction"),
    ("Key result", "LIBERO average 97.1% (OpenVLA: 76.5%); 26× (chunk 8) to 43× (chunk 25) higher action throughput"),
    ("Code and weights", "github.com/moojink/openvla-oft · LIBERO checkpoints on Hugging Face"),
    ("On our 6 GB GPU", "No. Same size as OpenVLA; plan on a 24 GB GPU for inference and a large GPU for fine-tuning."),
]), Spacer(1, 8),
    figure(diag_oft(), "Figure 3.1 · OpenVLA-OFT. Empty action slots, identical except for their position, are appended "
           "to the input. Bidirectional attention fills all of them in one forward pass, and an MLP head reads out a "
           "continuous K × 7 chunk.")]
story += [P("How one prediction works", "h3")] + steps([
    "Each camera image is encoded into tokens; the robot state is projected into a token; the instruction is tokenized.",
    "K × 7 “empty” action embeddings are appended. They are the same learned vector, differing only in position.",
    "One forward pass of Llama runs with bidirectional attention over these slots, so every action position can see "
    "every other one. No token-by-token decoding.",
    "The hidden states at the action positions go through the MLP head, which outputs K × 7 continuous values.",
    "The robot executes the chunk (open loop for K steps) and asks again.",
])
story += [P("How it is trained", "h3"),
          P("OFT is a fine-tuning recipe, not a new pretraining run. Starting from OpenVLA, the authors fine-tune with "
            "LoRA on the target data using an L1 loss on the continuous actions. Their ablations show the three "
            "ingredients do different jobs: parallel decoding and chunking give the speed; continuous L1 regression "
            "gives most of the accuracy gain over 256-bin tokens. In the “OFT+” variant for the ALOHA robot they add "
            "FiLM, which injects language into the vision features, because the policy otherwise tended to ignore "
            "the instruction. FiLM was not needed on LIBERO."),
          P("What is new", "h3")] + bullets([
    "A clear demonstration that the output design and fine-tuning recipe matter as much as the base model: the same "
    "backbone went from 76.5% to 97.1% on LIBERO.",
    "On real bimanual ALOHA tasks, OFT+ outperformed π<sub>0</sub> and RDT-1B in the authors' tests.",
]) + [P("Limitations", "h3")] + bullets([
    "Still a 7B model; needs a large GPU.",
    "Regression averages between different valid ways of doing a task, which can matter when demonstrations disagree.",
    "Usually fine-tuned per task suite rather than used as one general policy.",
]) + [P("In our lab", "h3"),
      P("The strongest published LIBERO baseline among the token-family models, and a good contrast with SmolVLA's flow "
        "matching. Run it on a rented GPU with the authors' LIBERO checkpoints.")]

# 4 Octo
story += model_header("SECTION 4 · TRAINED FROM SCRATCH", "Octo",
                      "A small, modular transformer policy trained from scratch on robot data, with a diffusion action head.")
story += [facts_table([
    ("Released", "May 2024 · Octo Model Team (UC Berkeley, Stanford, CMU, Google DeepMind), RSS 2024"),
    ("Size", "Octo-Small 27M and Octo-Base 93M parameters, plus a frozen T5-base language encoder"),
    ("Vision", "A shallow convolutional stem turns images into patch tokens; trained from scratch (no pretrained VLM)"),
    ("Task input", "Language through T5-base, or a goal image"),
    ("Backbone", "Transformer trained from scratch with a block-causal attention mask and learned readout tokens"),
    ("Action output", "Diffusion head on the readout embeddings, predicting a short chunk of consecutive actions"),
    ("Inputs", "A short history of observations (two frames), third-person and optional wrist camera"),
    ("Pretraining data", "About 800,000 trajectories from 25 Open X-Embodiment datasets"),
    ("Code and weights", "github.com/octo-models/octo (JAX) · Hugging Face <font name='Mono'>rail-berkeley/octo-small-1.5</font>, <font name='Mono'>octo-base-1.5</font>"),
    ("On our 6 GB GPU", "Yes, for inference and small fine-tunes. JAX needs Linux for GPU support, so run it in WSL."),
]), Spacer(1, 8),
    figure(diag_octo(), "Figure 4.1 · Octo. Every input becomes tokens; the transformer mixes them; readout tokens "
           "collect a summary that a small diffusion head turns into an action chunk.")]
story += [P("How one prediction works", "h3")] + steps([
    "The instruction goes through the frozen T5 encoder (or a goal image through a CNN stem), giving task tokens.",
    "Each camera frame in the short history goes through a CNN stem and is cut into patch tokens.",
    "Learned readout tokens are added for each time step.",
    "The transformer runs with a block-causal mask: observation tokens attend to the task and to observations at the "
    "same or earlier steps; readout tokens attend to everything before them, but no token attends to the readouts.",
    "The readout embedding conditions a small diffusion network that starts from noise and denoises a chunk of actions over several steps.",
])
story += [P("How it is trained", "h3"),
          P("From scratch, with the diffusion loss, on a weighted mix of Open X-Embodiment datasets. Because nothing "
            "attends to readout tokens, new heads or new input tokenizers can be attached during fine-tuning without "
            "changing what the backbone computes. The authors fine-tuned to new robots, new cameras and new action "
            "spaces this way with about 100 demonstrations, in a few hours on one 24 GB GPU."),
          P("What is new", "h3")] + bullets([
    "The first fully open generalist robot policy with a full training pipeline.",
    "Modular by design: adding a sensor or a new action space means adding a tokenizer or a head.",
    "Small and fast enough for real-time control on modest hardware.",
]) + [P("Limitations", "h3")] + bullets([
    "No web-pretrained VLM, so it has far less semantic knowledge and weaker instruction following than VLM-based models.",
    "Fine-tuned on LIBERO it averages about 75% (as reported in the OpenVLA paper), similar to OpenVLA and well below newer models.",
    "Uses JAX and TensorFlow datasets (RLDS), a different stack from our LeRobot setup.",
]) + [P("In our lab", "h3"),
      P("The other model that fits our GPU. Good as a lightweight baseline: it shows how much a pretrained VLM is "
        "worth. LIBERO data in its native RLDS format exists as <font name='Mono'>openvla/modified_libero_rlds</font>.")]

# 5 pi0
story += model_header("SECTION 5 · VLM + FLOW-MATCHING EXPERT", "π<sub>0</sub> (and π<sub>0</sub>-FAST)",
                      "Physical Intelligence's flagship design: a 3B VLM with a separate 300M “action expert” that generates smooth 50-step chunks with flow matching.")
story += [facts_table([
    ("Released", "October 2024 · Physical Intelligence; open weights in the openpi repository since February 2025"),
    ("Size", "3.3B: the PaliGemma 3B VLM plus an action expert of about 300M parameters"),
    ("Vision", "SigLIP (So400m), 224 × 224, up to three cameras"),
    ("Language model", "Gemma 2B"),
    ("Action output", "Flow matching; chunk of H = 50 actions; 10 integration steps; up to 50 Hz control"),
    ("Inputs", "Images, instruction and robot state; action vectors padded to a common maximum size across robots"),
    ("Pretraining data", "About 10,000 hours of Physical Intelligence robot data (7 robot configurations, 68 tasks) plus Open X-Embodiment"),
    ("Variant", "π<sub>0</sub>-FAST: the same backbone writes FAST action tokens autoregressively instead of using the flow expert"),
    ("Code and weights", "github.com/Physical-Intelligence/openpi (JAX and PyTorch) · base and fine-tuned checkpoints (DROID, ALOHA, LIBERO)"),
    ("GPU memory (openpi)", "Inference &gt; 8 GB · LoRA fine-tuning &gt; 22.5 GB · full fine-tuning &gt; 70 GB"),
    ("On our 6 GB GPU", "No. Run the model as a policy server on a rented GPU; openpi ships a websocket server and client for exactly this."),
]), Spacer(1, 8),
    figure(diag_pi0(), "Figure 5.1 · π<sub>0</sub>. One transformer with two sets of weights. Image and text tokens use "
           "the Gemma weights; state and action tokens use the smaller action-expert weights. Attention is shared, so "
           "the action tokens read the VLM's prefix. Ten flow steps turn noise into a 50-action chunk.")]
story += [P("How one prediction works", "h3")] + steps([
    "Images go through SigLIP and the instruction is tokenized. This prefix is processed once with bidirectional "
    "attention using the Gemma weights, and its keys and values are cached.",
    "The robot state becomes one token. A noisy action chunk (50 × action dimensions), together with the flow time, "
    "becomes 50 action tokens. These tokens use the action-expert weights.",
    "Attention is block-causal: action tokens see the prefix, the state and each other; the prefix never sees them. "
    "Because of the cache, only the small expert re-runs at each flow step.",
    "The expert outputs a velocity for every action. Starting from pure noise, 10 Euler steps produce the final chunk.",
    "The robot executes part or all of the chunk, then asks again.",
])
story += [P("How it is trained", "h3"),
          P("With the flow-matching loss on the action tokens. The flow time is sampled from a skewed distribution "
            "that spends more training on the noisy end, where prediction is hardest. Training mirrors large language "
            "models: broad <b>pretraining</b> on the full mixture, then <b>post-training</b> on a smaller set of "
            "high-quality demonstrations for hard skills such as laundry folding, box assembly and table bussing."),
          P("What is new", "h3")] + bullets([
    "The “action expert”: give the action tokens their own, smaller weights inside the same transformer. The VLM keeps "
    "its knowledge, and the actions get a dedicated, fast module.",
    "Flow-matched 50-step chunks made genuinely dexterous, long tasks possible.",
    "π<sub>0</sub>-FAST showed that good action tokens (FAST) train about five times faster, at the cost of slower decoding.",
]) + [P("Limitations", "h3")] + bullets([
    "3B parameters: beyond consumer laptop GPUs.",
    "Pretraining data is proprietary; you get the weights, not the data.",
    "Language following is weaker than in π<sub>0.5</sub>; π<sub>0</sub>-FAST and π<sub>0.5</sub> improved it.",
]) + [P("In our lab", "h3"),
      P("Test it through a policy server on a rented GPU with our LIBERO simulation as the client. LeRobot also has "
        "PyTorch ports of π<sub>0</sub> and π<sub>0.5</sub>, which would let us reuse our evaluation scripts.")]

# 6 pi0.5
story += model_header("SECTION 6 · CO-TRAINING AND SUBTASKS", "π<sub>0.5</sub>",
                      "π<sub>0</sub>'s architecture, trained on a much broader mix of data so it generalizes to new environments, and able to plan its next subtask in words.")
story += [facts_table([
    ("Released", "April 2025 · Physical Intelligence; open weights in openpi (base, DROID and LIBERO checkpoints)"),
    ("Architecture", "Same family as π<sub>0</sub>: a PaliGemma-based VLM plus a flow-matching action expert (about 3B in total)"),
    ("Inputs", "Images, a high-level command, robot state"),
    ("Outputs", "Optionally a subtask in text (“pick up the plate”), then a 50-step action chunk for that subtask"),
    ("Training data", "Mobile manipulators in about 100 homes, other robots, web data (captioning, question answering, object "
     "detection), verbal instructions and subtask annotations, all co-trained together"),
    ("Training recipe", "Pretraining with discrete FAST action tokens; post-training adds the flow-matching expert. The openpi "
     "checkpoints use knowledge insulation (see below)."),
    ("LIBERO", "96.85% average with openpi's checkpoint; 97.5% in LeRobot's re-training"),
    ("GPU memory", "Same as π<sub>0</sub>"),
    ("On our 6 GB GPU", "No. Same approach as π<sub>0</sub>: a cloud policy server."),
]), Spacer(1, 8),
    figure(diag_pi05(), "Figure 6.1 · π<sub>0.5</sub>. The VLM first states the next subtask in words, then the action "
           "expert produces the motion for it. In training, the backbone also learns discrete FAST tokens, and "
           "knowledge insulation keeps the action expert's gradients out of the VLM.")]
story += [P("How one prediction works", "h3")] + steps([
    "The VLM reads the images and the high-level command, for example “clean the kitchen”.",
    "It can generate a short subtask in text, for example “pick up the plate”. That is the high-level reasoning step, "
    "done by the same network.",
    "The action expert, attending to the VLM's representation of images, command and subtask, generates a 50-step "
    "chunk by flow matching, as in π<sub>0</sub>.",
    "In openpi's implementation the flow time enters the action expert through adaptive normalization layers rather "
    "than as an extra input, and the robot state is given to the VLM as text-like tokens. Check the code before "
    "relying on these details; they differ from π<sub>0</sub>.",
])
story += [P("How it is trained", "h3"),
          P("<b>Co-training</b> is the core idea: every batch mixes robot actions with web vision-language tasks and "
            "subtask labels, so the model keeps its common sense while learning to act. Training happens in two "
            "phases: first the backbone learns actions as discrete FAST tokens (fast to train), then the flow-matching "
            "action expert is added for smooth continuous control. <b>Knowledge insulation</b> (a follow-up paper) "
            "stops gradients from the action expert at the VLM boundary: the VLM learns actions only through the FAST "
            "tokens and the expert learns to read the VLM, which trains faster and generalizes better."),
          P("What is new", "h3")] + bullets([
    "Generalization to entirely new homes on long tasks (cleaning a kitchen or bedroom, 10–15 minutes) without any "
    "training data from those homes.",
    "One network does both the high-level planning (in words) and the low-level control.",
    "Showed that diverse, partly non-robot data matters more for generalization than more data from one setting.",
]) + [P("Limitations", "h3")] + bullets([
    "Heavy to run and fine-tune; full fine-tuning needs data-center GPUs.",
    "The subtask hierarchy helps most on long tasks; LIBERO's short tasks barely use it.",
    "Physical Intelligence's successor, π<sub>0.6</sub>, adds learning from experience and corrections (RECAP); "
    "check openpi for which versions have open weights.",
]) + [P("In our lab", "h3"),
      P("The model to beat on LIBERO, and the best reference for what our SmolVLA fine-tunes are missing. LeRobot's "
        "<font name='Mono'>lerobot/pi05_libero_finetuned</font> runs with our evaluation script on a large GPU.")]

# 7 SmolVLA
story += model_header("SECTION 7 · SMALL AND EFFICIENT", "SmolVLA",
                      "Hugging Face's compact take on the π<sub>0</sub> design: a trimmed 500M VLM plus a 100M flow-matching expert, trained on community data.")
story += [facts_table([
    ("Released", "June 2025 · Hugging Face (LeRobot team)"),
    ("Size", "About 450M parameters in total, of which about 100M are the action expert"),
    ("VLM", "SmolVLM2-500M (SigLIP vision encoder + SmolLM2 language model). Only the first half of the language layers "
     "is used; features come from the middle layer (layer skipping)."),
    ("Visual tokens", "64 per image after pixel shuffle; images padded to 512 × 512; no image tiling"),
    ("Action output", "Flow-matching expert with alternating cross-attention and causal self-attention layers; hidden width "
     "0.75 × the VLM's; chunk of 50, 10 steps"),
    ("Inputs", "Up to 3 cameras, instruction, robot state projected into a single token"),
    ("Pretraining data", "481 community datasets from the Hugging Face Hub: 22.9K episodes, 10.6M frames, mostly SO-100 "
     "arms. Task descriptions were rewritten with Qwen2.5-VL-3B; camera names standardized (top, wrist, side)."),
    ("Pretraining compute", "200,000 steps at batch 256 on 4 GPUs, VLM frozen, action expert trained"),
    ("Code and weights", "LeRobot · <font name='Mono'>lerobot/smolvla_base</font>, <font name='Mono'>HuggingFaceVLA/smolvla_libero</font>"),
    ("On our 6 GB GPU", "Yes. We ran inference and fine-tuned it ourselves (4.8 GB peak at batch 16)."),
]), Spacer(1, 8),
    figure(diag_smolvla(), "Figure 7.1 · SmolVLA. Images are squeezed to 64 tokens each, only half of the language "
           "model runs, and a small expert alternates between reading the VLM features and refining the action chunk.")]
story += [P("How one prediction works", "h3")] + steps([
    "Each camera image is encoded and shrunk to 64 visual tokens; the instruction is tokenized; the robot state "
    "becomes one token.",
    "These pass through the first half of SmolLM2's layers. The middle-layer features are what the action expert reads.",
    "The noisy action chunk passes through the expert, whose layers alternate: cross-attention to the VLM features, "
    "then causal self-attention among the action tokens.",
    "Ten flow steps turn noise into a 50-step chunk. The robot executes <font name='Mono'>n_action_steps</font> of them "
    "(the LIBERO checkpoint uses 1) and asks again.",
])
story += [P("How it is trained", "h3"),
          P("Flow matching on the action chunk, with the VLM frozen and the action expert and state projection "
            "trained. That is why it fine-tunes on a 6 GB laptop GPU: only about 100M parameters need optimizer "
            "state. For deployment, LeRobot's asynchronous inference lets a separate server compute the next chunk "
            "while the robot is still executing the current one."),
          P("What is new", "h3")] + bullets([
    "Efficiency tricks that keep most of the benefit: layer skipping, 64 tokens per image, a narrow expert.",
    "Pretrained entirely on public community data from low-cost robots.",
    "Runs and fine-tunes on consumer hardware.",
]) + [P("Limitations", "h3")] + bullets([
    "Small capacity; behind π<sub>0.5</sub> and OpenVLA-OFT on LIBERO.",
    "Its robot pretraining (real SO-100 arms) is very different from LIBERO's simulated Panda; the paper's own LIBERO "
    "numbers come from training on LIBERO starting from the VLM.",
    "Prone to the failure modes we saw: missed grasps followed by an empty-handed carry, and hovering without committing.",
]) + [P("In our lab", "h3"),
      P("Our working baseline: see section 10 for every number we measured.")]

# 8 GR00T
story += model_header("SECTION 8 · DUAL SYSTEM", "GR00T N1.x",
                      "NVIDIA's open foundation model for humanoids: a slow-thinking VLM and a fast diffusion-transformer action module, with small per-robot input and output layers.")
story += [facts_table([
    ("Released", "N1: March 2025 · N1.5: mid 2025 · N1.6 · N1.7: 2026 (current release) · NVIDIA"),
    ("Size", "N1: 2.2B (1.34B in the VLM) · N1.7: 3B"),
    ("System 2 (VLM)", "N1: Eagle-2 (SigLIP-2 + SmolLM2), features from layer 12 · N1.6: Eagle-based backbone, layer 16, "
     "top 4 language layers tuned · N1.7: Cosmos-Reason2-2B (Qwen3-VL based), layer 12, frozen"),
    ("System 1 (actions)", "Diffusion transformer trained with flow matching; self-attention over state and noisy action "
     "tokens, cross-attention to the VLM features; 4 denoising steps in N1"),
    ("Chunk", "16 actions (N1–N1.6), 40 actions (N1.7)"),
    ("Embodiments", "Per-embodiment MLP encoders and decoders for state and actions; tags include LIBERO_PANDA, "
     "UNITREE_G1 and NEW_EMBODIMENT for your own robot"),
    ("Training data", "A “data pyramid”: web data and human video at the base, synthetic data (simulation and "
     "video-generated trajectories) in the middle, real robot data on top. N1.7 adds 20K hours of human video."),
    ("Speed", "N1: VLM about 10 Hz on an L40, action module about 120 Hz · N1.7: about 40 Hz end to end with TensorRT on an RTX PRO 6000"),
    ("GPU memory", "Inference 16 GB+ · fine-tuning 40 GB+ recommended (per the repository)"),
    ("Code and weights", "github.com/NVIDIA/Isaac-GR00T · <font name='Mono'>nvidia/GR00T-N1.7-3B</font>, <font name='Mono'>nvidia/GR00T-N1.7-LIBERO</font>"),
    ("On our 6 GB GPU", "No. Use a rented 24 GB+ GPU."),
]), Spacer(1, 8),
    figure(diag_groot(), "Figure 8.1 · GR00T N1.x. System 2 reads images and language and hands middle-layer features "
           "to System 1. System 1 encodes the state and noisy actions with robot-specific layers, refines them with a "
           "diffusion transformer, and decodes a chunk with robot-specific layers.")]
story += [P("How one prediction works", "h3")] + steps([
    "System 2 runs the VLM on the images and instruction and takes features from a middle layer, not the last one. "
    "The authors found this both faster and better for control.",
    "System 1 encodes the robot state and a noisy action chunk with the MLP encoders for this robot's embodiment tag.",
    "The diffusion transformer alternates self-attention among state and action tokens with cross-attention to the "
    "VLM features, and predicts a flow velocity.",
    "A few denoising steps (4 in N1) produce the chunk, which the embodiment's decoder turns into real joint or "
    "end-effector commands.",
])
story += [P("How it is trained", "h3"),
          P("Pretraining spans the whole data pyramid. Human videos have no robot actions, so N1 gives them pseudo "
            "actions: learned latent actions and labels from an inverse-dynamics model. Synthetic data comes from "
            "simulation (multiplied with tools like DexMimicGen) and from video-generation models. Post-training "
            "fine-tunes on a target robot, often starting a NEW_EMBODIMENT head. Later versions keep more of the VLM "
            "frozen: N1.7 trains only the projector, the diffusion transformer and a small adapter."),
          P("What is new", "h3")] + bullets([
    "The explicit two-system split: a slow VLM for understanding, a fast action module for control.",
    "Per-embodiment encoders and decoders let one model serve humanoids, single arms and two-armed setups.",
    "Heavy use of synthetic and human-video data to make up for scarce real robot data.",
]) + [P("Limitations", "h3")] + bullets([
    "Large GPU requirements; not for our laptop.",
    "Versions change a lot (backbone, chunk length, action space), so results and configs do not carry across versions.",
    "Data configuration (which cameras, states and actions, and their names) is more involved than in LeRobot.",
    "NVIDIA previewed a world-model-based successor (GR00T N2) in 2026; we have not confirmed a release.",
]) + [P("In our lab", "h3"),
      P("The natural choice later for humanoid work (Unitree G1). For LIBERO, test the official "
        "<font name='Mono'>GR00T-N1.7-LIBERO</font> checkpoint on a rented GPU.")]

# 9 Comparison
story += [CondPageBreak(175 * mm), P("SECTION 9", "eyebrow"), P("Side-by-side comparison", "h1"),
          grid_table(["Model", "Params", "Vision-language backbone", "How actions are produced", "Chunk", "Inputs",
                      "LIBERO avg (reported)", "Our 6 GB GPU"], [
              ["OpenVLA", "7B", "DINOv2 + SigLIP, Llama 2 7B", "256-bin tokens, autoregressive", "1", "1 image", "76.5%", "No"],
              ["OpenVLA-OFT", "7.5B", "Same", "L1 regression, parallel decoding", "8–25", "≤3 images + state", "97.1%", "No"],
              ["Octo-Base", "93M (+T5)", "None (from scratch); T5 for text", "Diffusion head", "short", "2-frame history", "75.1%", "Yes"],
              ["π<sub>0</sub>", "3.3B", "PaliGemma (SigLIP + Gemma 2B)", "Flow-matching expert", "50", "≤3 images + state", "94.2%*", "No"],
              ["π<sub>0</sub>-FAST", "3B", "PaliGemma", "FAST tokens, autoregressive", "chunk", "≤3 images + state", "85.5%*", "No"],
              ["π<sub>0.5</sub>", "~3B", "PaliGemma, co-trained", "Flow expert + FAST; subtask text", "50", "images + state", "96.9%", "No"],
              ["SmolVLA", "0.45B", "SmolVLM2 (half the layers)", "Flow-matching expert", "50", "≤3 images + state", "~87%†", "Yes"],
              ["GR00T N1.7", "3B", "Cosmos-Reason2-2B", "Flow-matching DiT, per-robot heads", "40", "images + state", "not given", "No"],
          ], [21 * mm, 15 * mm, 33 * mm, 33 * mm, 12 * mm, 24 * mm, 19 * mm, CONTENT_W - 157 * mm]),
          Spacer(1, 4),
          P("Sources: OpenVLA and Octo from the OpenVLA paper (fine-tuned per suite); OpenVLA-OFT from its paper; "
            "π<sub>0.5</sub> from openpi as quoted in LeRobot's documentation. * π<sub>0</sub> and π<sub>0</sub>-FAST "
            "figures are from openpi's LIBERO example and should be re-checked before citing. † SmolVLA average implied "
            "by a later paper's comparison; per-suite figures not confirmed. Protocols differ between papers; only our "
            "own runs are directly comparable.", "small"),
          P("Design families at a glance", "h2")]
story += bullets([
    "<b>Language model writes the actions</b> (OpenVLA, π<sub>0</sub>-FAST): simplest to build on an existing VLM, slowest at inference.",
    "<b>Same model, continuous output in one pass</b> (OpenVLA-OFT): fastest, very strong after task-specific fine-tuning.",
    "<b>VLM plus a separate action expert</b> (π<sub>0</sub>, π<sub>0.5</sub>, SmolVLA, GR00T): the dominant design "
    "today. The VLM understands; a smaller module produces smooth continuous chunks by flow matching.",
    "<b>No VLM</b> (Octo): small and modular, but with far less built-in knowledge of objects and language.",
])
story += [P("Which model for which question", "h2"),
          grid_table(["If you want to learn about…", "Look at"], [
              ["How much a web-pretrained VLM is worth", "Octo vs SmolVLA on the same tasks"],
              ["Tokens vs continuous actions", "OpenVLA vs OpenVLA-OFT (same backbone)"],
              ["Flow matching at small vs large scale", "SmolVLA vs π<sub>0</sub>"],
              ["What diverse data and co-training buy", "π<sub>0</sub> vs π<sub>0.5</sub>"],
              ["Serving many different robots", "GR00T's per-embodiment heads vs π<sub>0</sub>'s padding"],
              ["Running on modest hardware", "SmolVLA and Octo"],
          ], [80 * mm, CONTENT_W - 80 * mm], first_bold=False)]

# 10 Lab
story += [CondPageBreak(165 * mm), P("SECTION 10", "eyebrow"), P("In our lab: results so far and test plan", "h1"),
          P("All our runs use one protocol: LIBERO-Object, 10 tasks × 3 episodes, seed 1000, one action executed per "
            "prediction (<font name='Mono'>n_action_steps = 1</font>), RTX A1000 6 GB in WSL2. Full details, graphs and "
            "scripts are in the published SmolVLA report and in <font name='Mono'>vla_lab/README.md</font>."),
          P("SmolVLA results", "h2"),
          grid_table(["Model", "Training", "LIBERO-Object", "Notes"], [
              ["Official checkpoint", "HuggingFaceVLA/smolvla_libero", "76.7% (23/30)", "Struggles on cream cheese and milk"],
              ["Our fine-tune", "smolvla_base → 24k steps on lerobot/libero", "66.7% (20/30)", "8 h 11 min on our GPU"],
              ["+5k continued", "lr 5e-5, image augmentation", "66.7% (20/30)", ""],
              ["+10k continued", "same run", "<b>93.3% (28/30)</b>", "Best; p = 0.15 vs official, so not proven better; re-test with a new seed"],
              ["+15k continued", "same run", "70.0% (21/30)", ""],
              ["+20k continued", "same run", "66.7% (20/30)", "Tasks 1–6 and 7–10 measured in two sessions"],
              ["LIBERO-Plus fine-tune", "+10k model → 15k steps on lerobot/libero_plus", "Pending", "Training finished. The first test "
               "stopped at a restart after 6 tasks (all 3/3); the 15k, 10k and 5k checkpoints are queued for testing."],
          ], [32 * mm, 52 * mm, 26 * mm, CONTENT_W - 110 * mm]),
          Spacer(1, 6),
          P("Test plan for the other models", "h2"),
          grid_table(["Model", "Where it runs", "Environment", "LIBERO starting point", "Watch for"], [
              ["Octo", "Locally, in WSL", "JAX (separate venv)", "Fine-tune on openvla/modified_libero_rlds", "Language following without a VLM"],
              ["π<sub>0.5</sub>", "Rented GPU (24 GB+)", "LeRobot port or openpi server", "lerobot/pi05_libero_finetuned or openpi pi05_libero", "The reference ceiling (~97%)"],
              ["π<sub>0</sub>", "Rented GPU (24 GB+)", "LeRobot port or openpi", "Fine-tune pi0_base, or a published LIBERO fine-tune", "Gap to π<sub>0.5</sub>"],
              ["OpenVLA-OFT", "Rented GPU (24 GB+)", "Authors' repo", "Authors' LIBERO checkpoints", "Speed with chunk 8"],
              ["OpenVLA", "Rented GPU (24 GB)", "Authors' repo", "openvla-7b-finetuned-libero-*", "Token decoding speed"],
              ["GR00T N1.7", "Rented GPU (24 GB+)", "Isaac-GR00T", "nvidia/GR00T-N1.7-LIBERO", "Setup complexity, version differences"],
          ], [22 * mm, 30 * mm, 32 * mm, 50 * mm, CONTENT_W - 134 * mm]),
          Spacer(1, 6),
          callout("<b>To compare fairly:</b> evaluate every model on the same suites, seeds and episode counts; record "
                  "success per task, time per episode and GPU memory; save the videos and look at how each one fails, "
                  "not only how often. For decisions, use 10 episodes per task and more than one seed.")]

# 11 Glossary & refs
story += [CondPageBreak(140 * mm), P("SECTION 11", "eyebrow"), P("Glossary", "h1"),
          grid_table(["Term", "Meaning"], [
              ["Action chunk", "A block of future actions predicted at once (for example 50 steps)"],
              ["Action expert", "A smaller set of transformer weights used only for action tokens, sharing attention with the VLM"],
              ["Autoregressive", "Producing output one token at a time, each conditioned on the previous ones"],
              ["Co-training", "Mixing different kinds of data (robot, web, subtask labels) in every training batch"],
              ["Cross-embodiment", "Training one model on data from many different robot bodies"],
              ["DCT", "Discrete cosine transform: describes a signal as a sum of frequencies; the basis of FAST tokens"],
              ["Diffusion / flow matching", "Generating outputs by gradually turning random noise into data"],
              ["Embodiment", "A specific robot body with its own sensors and action space"],
              ["FiLM", "Feature-wise linear modulation: one input (language) scales and shifts another's features (vision)"],
              ["Knowledge insulation", "Stopping action-expert gradients from flowing into the VLM, so it keeps its web knowledge"],
              ["LoRA", "Low-rank adaptation: fine-tuning small added matrices instead of all weights"],
              ["n_action_steps", "How many actions from each predicted chunk are executed before predicting again"],
              ["Proprioception", "The robot's sense of its own body: joint angles, gripper opening, end-effector pose"],
              ["Readout token", "A learned token that collects information for an output head (Octo)"],
              ["VLM", "Vision-language model: a model that reads images and text together"],
          ], [38 * mm, CONTENT_W - 38 * mm]),
          P("References", "h1")]
refs = [
    "Kim et al., <i>OpenVLA: An Open-Source Vision-Language-Action Model</i>, arXiv 2406.09246 (2024).",
    "Kim, Finn, Liang, <i>Fine-Tuning Vision-Language-Action Models: Optimizing Speed and Success</i> (OpenVLA-OFT), arXiv 2502.19645 (2025).",
    "Octo Model Team, <i>Octo: An Open-Source Generalist Robot Policy</i>, arXiv 2405.12213 (2024).",
    "Black et al., <i>π<sub>0</sub>: A Vision-Language-Action Flow Model for General Robot Control</i>, arXiv 2410.24164 (2024).",
    "Pertsch et al., <i>FAST: Efficient Action Tokenization for Vision-Language-Action Models</i>, arXiv 2501.09747 (2025).",
    "Physical Intelligence, <i>π<sub>0.5</sub>: a Vision-Language-Action Model with Open-World Generalization</i>, arXiv 2504.16054 (2025).",
    "Driess et al., <i>Knowledge Insulating Vision-Language-Action Models</i>, arXiv 2505.23705 (2025).",
    "Shukor et al., <i>SmolVLA: A Vision-Language-Action Model for Affordable and Efficient Robotics</i>, arXiv 2506.01844 (2025).",
    "NVIDIA, <i>GR00T N1: An Open Foundation Model for Generalist Humanoid Robots</i>, arXiv 2503.14734 (2025).",
    "Brohan et al., <i>RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control</i>, arXiv 2307.15818 (2023).",
    "Chi et al., <i>Diffusion Policy</i>, arXiv 2303.04137 (2023) · Zhao et al., <i>ACT / ALOHA</i>, arXiv 2304.13705 (2023).",
    "Lipman et al., <i>Flow Matching for Generative Modeling</i>, arXiv 2210.02747 (2022).",
    "Liu et al., <i>LIBERO</i>, arXiv 2306.03310 (2023) · <i>LIBERO-Plus</i>, arXiv 2510.13626 (2025).",
    "Open X-Embodiment Collaboration, arXiv 2310.08864 (2023) · Beyer et al., <i>PaliGemma</i>, arXiv 2407.07726 (2024).",
    "Code: github.com/openvla/openvla · github.com/moojink/openvla-oft · github.com/octo-models/octo · "
    "github.com/Physical-Intelligence/openpi · github.com/huggingface/lerobot · github.com/NVIDIA/Isaac-GR00T",
]
story += [Paragraph(r, S["ref"], bulletText="–") for r in refs]
story += [Spacer(1, 6), P("Facts were checked against the papers and repositories listed above where possible, in October "
                          "2026. Model versions and repository details change; check the source before relying on a specific number.", "small")]

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=16 * mm,
                        bottomMargin=20 * mm, title="VLA Architectures Explained", author="BOTs VLA lab",
                        subject="Architectures of OpenVLA, OpenVLA-OFT, Octo, pi0, pi0.5, SmolVLA and GR00T N1.x")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("wrote", OUT)
