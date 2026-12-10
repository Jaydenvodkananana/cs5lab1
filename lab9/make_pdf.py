from pathlib import Path
import mistune
from weasyprint import HTML
from html import escape
p=Path(__file__).resolve().parent
md=(p/'report.md').read_text(encoding='utf8')
html=mistune.create_markdown(plugins=['table','strikethrough'])(md)
css='''
@page { size: A4; margin: 19mm 16mm 17mm 16mm; @bottom-center { content: "Lab 9 • PDDL   |   " counter(page) " / " counter(pages); font: 8pt Noto Sans; color: #67778b; } }
@font-face { font-family: 'Noto Sans'; src: url('file:///usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'); font-weight: 400; }
@font-face { font-family: 'Noto Sans'; src: url('file:///usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'); font-weight: 700; }
body { font-family: 'Noto Sans', sans-serif; font-size: 9.4pt; line-height: 1.5; color: #243044; }
h1 { font-size: 18pt; line-height:1.22; color:#0b2e53; border-bottom: 3px solid #2779bb; padding-bottom: 9pt; margin: 0 0 17pt; }
h2 { font-size: 12pt; color:#0c4b7a; border-bottom:1px solid #d7e5f0; padding-bottom: 5pt; margin:19pt 0 9pt; break-after: avoid; }
p { margin: 0 0 8pt; text-align: justify; orphans: 2; widows: 2; }
table { border-collapse: collapse; width:100%; table-layout: auto; font-size: 8pt; margin: 8pt 0 13pt; }
th { background: #123d66; color: white; padding:6pt 5pt; border:1px solid #123d66; text-align:left; font-weight:bold; }
td { border:1px solid #d1dae2; padding:5pt; vertical-align: top; overflow-wrap: anywhere; }
tr:nth-child(even) td {background:#f0f5f9;}
tr { break-inside: avoid; }
pre { padding:10pt; background:#f1f4f7; color:#133451; font-size: 8.5pt; border-left: 3px solid #2779bb; white-space: pre-wrap; }
code { font-size: 8.3pt; color: #0b4e85; }
strong { color: #173757; }
'''
full=f'<!doctype html><html lang="mn"><head><meta charset="utf-8"><style>{css}</style></head><body>{html}</body></html>'
HTML(string=full,base_url=str(p)).write_pdf(str(p/'report.pdf'))
print('PDF:',(p/'report.pdf').stat().st_size)
