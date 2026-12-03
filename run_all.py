"""Run offline analysis and render both reports from this folder."""
import base64
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

def render_chinese():
    import mistune
    content=(ROOT/"REPORT.md").read_text(encoding="utf-8")
    html=mistune.create_markdown(plugins=["table"])(content)
    def embed(match):
        data=(ROOT/match.group(1)).read_bytes()
        return 'src="data:image/png;base64,'+base64.b64encode(data).decode("ascii")+'"'
    html=re.sub(r'src="(results/[^"]+\.png)"',embed,html)
    css="""body{max-width:900px;margin:42px auto;padding:0 24px;font:17px/1.8 system-ui,"Microsoft YaHei",sans-serif;color:#23343a}
h1{font-size:2em;line-height:1.3}h2{margin-top:2em;color:#215e64;font-size:1.4em}table{width:100%;border-collapse:collapse}
td,th{padding:7px 10px;border-bottom:1px solid #dbe3e1;text-align:left}th{background:#f1f5f4}img{max-width:100%;height:auto}
a{color:#195e70}@media print{h2{break-after:avoid}table,img{break-inside:avoid}body{margin:0}}"""
    (ROOT/"Report.html").write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>RecSys 合作网络研究</title><style>'+css+'</style><main>'+html+'</main></html>',encoding="utf-8")

def pdf_python():
    from importlib.util import find_spec
    if find_spec("reportlab"):
        return sys.executable
    poppler=shutil.which("pdftoppm")
    if poppler:
        for parent in Path(poppler).resolve().parents:
            if parent.name=="dependencies":
                bundled=parent/"python"/"python.exe"
                if bundled.is_file():
                    return str(bundled)
    raise SystemExit("Install the versions in requirements.txt to build the PDF.")

def main():
    for script in ("analyze.py","check_names.py","audit.py","describe_network.py",
                   "return_paths.py","forecast_links.py","structure_controls.py",
                   "title_forecast.py","learned_forecast.py","trace_mergers.py","broker_followup.py","verify_results.py","figures.py"):
        subprocess.run([sys.executable,str(ROOT/script)],cwd=ROOT,check=True)
    render_chinese()
    subprocess.run([pdf_python(),str(ROOT/"render_pdf.py")],cwd=ROOT,check=True)

if __name__=="__main__":
    main()

