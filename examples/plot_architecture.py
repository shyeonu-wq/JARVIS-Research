"""Generate the research architecture diagram."""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "architecture.svg"

parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" '
    'width="1000" height="940" viewBox="0 0 1000 940">',
    '<rect width="1000" height="940" rx="16" fill="#F8FAFC"/>',
]


def text(x, y, value, size=18,
         color="#0F172A", weight="normal"):
    parts.append(
        f'<text x="{x}" y="{y}" '
        f'font-family="Arial, sans-serif" '
        f'font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" '
        f'text-anchor="middle">'
        f'{escape(value)}</text>'
    )


def box(x, y, w, h, fill="#FFFFFF"):
    parts.append(
        f'<rect x="{x}" y="{y}" '
        f'width="{w}" height="{h}" rx="10" '
        f'fill="{fill}" stroke="#CBD5E1"/>'
    )


def arrow(x, y1, y2):
    parts.append(
        f'<path d="M{x} {y1} V{y2} '
        f'm-5 -7 l5 7 l5 -7" '
        'fill="none" stroke="#64748B" '
        'stroke-width="2"/>'
    )


text(500, 48, "JARVIS RESEARCH", 32,
     weight="bold")

text(500, 78, "Quantitative Research Framework",
     19, "#64748B")

text(500, 112, "01 / SYNTHETIC DATA GENERATION",
     15, "#64748B", "bold")

sources = [
    (50, "Market Data", "Synthetic OHLCV"),
    (355, "Financial Data", "Quarterly / YTD"),
    (660, "Macro Data", "Synthetic vintages"),
]

for x, title, subtitle in sources:
    box(x, 130, 290, 76, "#E2E8F0")
    text(x + 145, 159, title, 20, weight="bold")
    text(x + 145, 184, subtitle, 16, "#475569")

    parts.append(
        f'<path d="M{x + 145} 206 V224 H500" '
        'fill="none" stroke="#94A3B8" '
        'stroke-width="2"/>'
    )

arrow(500, 224, 244)

stages = [
    ("02 / Point-in-Time Alignment",
     "Financial filing dates and macro vintage availability"),

    ("03 / Feature Engineering",
     "Technical indicators, financial ratios and macro variables"),

    ("04 / Chronological Dataset",
     "Five-day forward labels and purged temporal splits"),

    ("05 / Predictive Modeling",
     "Logistic regression, random forest, XGBoost and ensemble"),

    ("06 / Portfolio Simulation",
     "Staggered positions and transaction cost sensitivity"),

    ("07 / Research Evaluation",
     "Accuracy, ROC-AUC, Brier score, NAV and risk metrics"),
]

for i, (title, subtitle) in enumerate(stages):
    y = 244 + i * 94

    box(
        120, y, 760, 72,
        "#DBEAFE" if i == 5 else "#FFFFFF"
    )

    text(500, y + 28, title, 20, weight="bold")
    text(500, y + 53, subtitle, 16, "#475569")

    if i < len(stages) - 1:
        arrow(500, y + 72, y + 94)

box(120, 816, 760, 72, "#0F172A")

text(500, 844, "Cross-cutting Verification",
     20, "#FFFFFF", "bold")

text(500, 870,
     "Automated unit tests and reproducibility checks",
     16, "#CBD5E1")

text(500, 918,
     "Synthetic data only | Research and educational use",
     14, "#64748B")

parts.append("</svg>")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(parts), encoding="utf-8")

print("ARCHITECTURE SVG PASS")
