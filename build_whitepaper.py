"""Render the release whitepaper from its Markdown source using ReportLab 4."""
from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors, pagesizes
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parent
INK = colors.HexColor("#142935")
GREEN = colors.HexColor("#166452")
BASE = "https://github.com/Vanite-VNTE/vanite-docs/blob/main/"


def links(text):
    def anchor(match):
        label, url = match.groups()
        url = url if url.startswith("https://") else BASE + url
        return f'<a href="{url}" color="#166452"><u>{label}</u></a>'
    return re.sub(r"\[([^]]+)\]\(([^)]+)\)", anchor, escape(text))


def furniture(canvas, document):
    width, height = pagesizes.letter
    canvas.saveState()
    canvas.setFillColor(GREEN)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(54, height - 39, "VANITE")
    canvas.setFillColor(INK)
    canvas.setFont("Helvetica", 8.5)
    canvas.drawRightString(width - 54, height - 39, "PROTOCOL WHITEPAPER")
    canvas.setStrokeColor(colors.HexColor("#B7CBC4"))
    canvas.line(54, height - 49, width - 54, height - 49)
    canvas.line(54, 43, width - 54, 43)
    canvas.drawString(54, 27, "VanityPoW  /  Public testnet")
    canvas.drawRightString(width - 54, 27, str(document.page))
    canvas.restoreState()


def build():
    doc = SimpleDocTemplate(str(ROOT / "Vanite-Whitepaper.pdf"), pagesize=pagesizes.letter,
                            leftMargin=52, rightMargin=52, topMargin=66, bottomMargin=54,
                            title="Vanite: VanityPoW and split-key address bounties",
                            author="Vanite contributors", subject="Public testnet protocol", invariant=1)
    settings = {
        "title": ("Times-Bold", 47, 50, 10), "section": ("Times-Bold", 25, 29, 10),
        "heading": ("Helvetica-Bold", 12, 15, 5), "body": ("Times-Roman", 11.6, 15.1, 8),
        "equations": ("Courier", 8.75, 13, 9),
    }
    styles = {name: ParagraphStyle(name, fontName=font, fontSize=size, leading=leading,
                                   spaceAfter=after, textColor=GREEN if name=="heading" else INK,
                                   keepWithNext=name in ("title","section","heading"))
              for name,(font,size,leading,after) in settings.items()}
    story, block = [], None
    for line in (ROOT / "WHITEPAPER.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("~~~"):
            if block is None:
                block = []
            else:
                story.extend((Preformatted("\n".join(block), styles["equations"]), Spacer(1, 4)))
                block = None
        elif block is not None:
            block.append(line)
        elif line == "---":
            story.append(PageBreak())
        elif line:
            key = "heading" if line.startswith("### ") else "section" if line.startswith("## ") else "title" if line.startswith("# ") else "body"
            story.append(Paragraph(links(line.lstrip("# ")), styles[key]))
    doc.build(story, onFirstPage=furniture, onLaterPages=furniture)


if __name__ == "__main__":
    build()
