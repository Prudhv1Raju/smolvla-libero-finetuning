"""Inject results.json into template.html -> smolvla_libero_report.html.

    python vla_lab/report/build_report.py
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
data = (HERE / "results.json").read_text(encoding="utf-8")
html = (HERE / "template.html").read_text(encoding="utf-8").replace("/*__DATA__*/", data.replace("</", "<\\/"))
(HERE / "smolvla_libero_report.html").write_text(html, encoding="utf-8")
print("wrote", HERE / "smolvla_libero_report.html", f"({len(html) / 1024:.0f} KB)")
