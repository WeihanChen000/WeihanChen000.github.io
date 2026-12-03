"""Typeset Final_Report.md as a paginated English report with embedded figures."""
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab import rl_config
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent
rl_config.invariant = 1
WIDTH = A4[0] - 96
INK = colors.HexColor("#203138")
TEAL = colors.HexColor("#225e63")
def style(name, size, leading, **extra):
    return ParagraphStyle(name, fontName="Helvetica",fontSize=size,leading=leading,textColor=INK,
                          alignment=TA_LEFT,spaceAfter=6,**extra)

body = style("body",10.8,15.8)
head = ParagraphStyle(
    "section",parent=body,fontName="Helvetica-Bold",fontSize=21,leading=25,textColor=TEAL,spaceAfter=12)
sub = ParagraphStyle("sub",parent=body,fontName="Helvetica-Bold",fontSize=13,leading=17,spaceBefore=8)
title = ParagraphStyle("title",parent=head,fontSize=32,leading=37,textColor=INK,spaceAfter=7)
small = style("small",9,12.5)
caption = ParagraphStyle("caption",parent=small,textColor=TEAL,spaceAfter=12)

def formatted(s):
    escaped=escape(s.replace("−","-"))
    return re.sub(r'https://[^\s]+',lambda m:'<a color="#215f68" href="'+m[0]+'">'+m[0]+'</a>',escaped)

def table(rows):
    n=len(rows[0])
    ratios={2:[.42,.58],3:[.56,.22,.22],4:[.20,.29,.29,.22],7:[.16,.13,.13,.14,.16,.16,.12]}[n]
    grid=[]
    for i,row in enumerate(rows):
        grid.append([Paragraph(("<b>"+formatted(x)+"</b>") if i==0 else formatted(x),small) for x in row])
    tab=Table(grid,colWidths=[w*WIDTH for w in ratios],repeatRows=1,hAlign="LEFT")
    tab.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#eaf1ef")),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LINEBELOW",(0,0),(-1,-1),.45,colors.HexColor("#cbd8d5")),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    return tab

def footer(canvas,doc):
    w,h=A4
    canvas.setFont("Helvetica",8.3)
    canvas.setFillColor(TEAL)
    canvas.drawString(48,h-33,"CITY UNIVERSITY OF HONG KONG  /  DSC6026 SOCIAL NETWORK ANALYSIS")
    canvas.setStrokeColor(colors.HexColor("#d5dfdc"))
    canvas.line(48,38,w-48,38)
    canvas.drawString(48,24,"Returning to RecSys")
    canvas.drawRightString(w-48,24,str(doc.page))

def main():
    doc=SimpleDocTemplate(str(ROOT/"Final_Report.pdf"),pagesize=A4,leftMargin=48,rightMargin=48,
                          topMargin=58,bottomMargin=53,title="Returning to RecSys",author="DSC6026 Social Network Analysis")
    flow=[]
    lines=(ROOT/"Final_Report.md").read_text(encoding="utf-8").splitlines()
    i=0
    while i<len(lines):
        line=lines[i].strip()
        i+=1
        if not line: continue
        if line=="---":
            flow.append(PageBreak())
        elif line.startswith("#"):
            prefix,content=line.split(" ",1)
            flow.append(Paragraph(formatted(content),{"#":title,"##":head,"###":sub}[prefix]))
        elif line.startswith("|"):
            rows=[line.strip("|").split("|")]
            while i<len(lines) and lines[i].startswith("|"):
                if not re.fullmatch(r"[|:\s-]+",lines[i]):
                    rows.append(lines[i].strip("|").split("|"))
                i+=1
            flow.extend([table([[s.strip() for s in row] for row in rows]),Spacer(1,10)])
        elif line.startswith("!["):
            alt,path=re.fullmatch(r"!\[(.*)\]\((.*)\)",line).groups()
            filename=str(ROOT/path)
            w,h=ImageReader(filename).getSize()
            factor=min(WIDTH/w,258/h)
            flow.extend([Image(filename,width=w*factor,height=h*factor),Paragraph(formatted(alt),caption)])
        else:
            flow.append(Paragraph(formatted(line),small if line.startswith("[") else body))
    doc.build(flow,onFirstPage=footer,onLaterPages=footer)

if __name__=="__main__":
    main()

