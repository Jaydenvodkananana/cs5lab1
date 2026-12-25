"""report.md -> report.html (mistune). PDF: Word-оор report.html-ийг нээгээд PDF болгон хадгална.

Ажиллуулах:  python make_pdf.py      (дараа нь PowerShell командыг README/доорх тайлбараас)
"""
from pathlib import Path

import mistune

HERE = Path(__file__).resolve().parent
md = (HERE / "report.md").read_text(encoding="utf-8")
body = mistune.create_markdown(plugins=["table", "strikethrough"])(md)
css = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10pt; line-height: 1.45; color: #243044; }
h1 { font-size: 17pt; color: #0b2e53; border-bottom: 3px solid #2779bb; padding-bottom: 6pt; }
h2 { font-size: 12.5pt; color: #0c4b7a; border-bottom: 1px solid #d7e5f0; padding-bottom: 3pt; margin-top: 16pt; }
p { margin: 0 0 7pt; text-align: justify; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6pt 0 10pt; }
th { background: #123d66; color: white; padding: 4pt 5pt; border: 1px solid #123d66; text-align: left; }
td { border: 1px solid #c9d3dc; padding: 4pt 5pt; vertical-align: top; }
code { font-family: Consolas, monospace; font-size: 9pt; color: #0b4e85; }
th code { color: #ffffff; }
img { display: block; margin: 6pt auto; width: 260px; }
hr { border: 0; border-top: 1px solid #d7e5f0; }
"""
html = (f'<!doctype html><html lang="mn"><head><meta charset="utf-8"><title>Lab 10 report</title>'
        f'<style>{css}</style></head><body>{body}</body></html>')
(HERE / "report.html").write_text(html, encoding="utf-8")
print("report.html written")
