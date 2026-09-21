#!/usr/bin/env python3
"""Generate a real one-page PDF from the generated report metrics and text."""
import argparse
import json
from pathlib import Path
from html import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from pypdf import PdfReader
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
font_dir=Path(reportlab.__file__).parent/'fonts'
pdfmetrics.registerFont(TTFont('WorkflowSans',str(font_dir/'Vera.ttf')))
pdfmetrics.registerFont(TTFont('WorkflowSans-Bold',str(font_dir/'VeraBd.ttf')))

p=argparse.ArgumentParser();p.add_argument('--reports',default='reports');args=p.parse_args()
root=Path(args.reports);metrics=json.loads((root/'metrics.json').read_text());a=json.loads((root/'latest-assessment.json').read_text())
md=(root/'management-brief.md').read_text()
sections={}
for part in md.split('\n## ')[1:]:
    heading,body=part.split('\n',1)
    sections[heading]=body.strip().split('\n\n')[0]
output=root/'management-brief.pdf'
c=canvas.Canvas(str(output),pagesize=(612,792));c.setTitle('Microsoft 365 security workflow - management brief');c.setAuthor('M365 Security Workflow')
navy=HexColor('#12304A');teal=HexColor('#007B79');gray=HexColor('#496071');light=HexColor('#EAF3F4')
c.setFillColor(navy);c.rect(0,646,612,146,fill=1,stroke=0)
c.setFillColor(HexColor('#88DED6'));c.setFont('WorkflowSans-Bold',10);c.drawString(40,753,'SECURITY ENGINEERING / PORTFOLIO DEMONSTRATION')
c.setFillColor(white);c.setFont('WorkflowSans-Bold',25);c.drawString(40,716,'Microsoft 365 security')
c.setFont('WorkflowSans',14);c.drawString(40,690,'Management brief  |  Evidence-driven remediation')
c.setFont('WorkflowSans-Bold',10);c.drawString(40,667,'ASSESSMENT MODE: '+a['mode'])

# Counts are read from the same generated data as the technical report.
items=[('SCOPED',str(metrics['controls_in_scope'])),('PASS / FAIL',f"{metrics['passed']} / {metrics['failed']}"),('UNAVAILABLE',str(metrics['unable_to_assess'])),('VERIFIED CLOSED',str(metrics['verified_closed']))]
for i,(label,value) in enumerate(items):
    x=40+i*135
    c.setFillColor(light);c.roundRect(x,571,126,57,6,fill=1,stroke=0)
    c.setFillColor(teal);c.setFont('WorkflowSans-Bold',22);c.drawString(x+11,595,value)
    c.setFillColor(gray);c.setFont('WorkflowSans-Bold',8);c.drawString(x+11,579,label)
style=ParagraphStyle('body',fontName='WorkflowSans',fontSize=10,leading=14,textColor=navy)
y=550
for heading in ['Security posture','What we found','What changed','What remains','Business impact','Decisions needed']:
    c.setFillColor(teal);c.setFont('WorkflowSans-Bold',10);c.drawString(40,y,heading.upper());y-=9
    para=Paragraph(escape(sections[heading]),style)
    w,h=para.wrap(530,500)
    para.drawOn(c,40,y-h);y-=h+18
if y<116:
    raise SystemExit('Brief content exceeds one-page design; shorten source copy before exporting')
footer=('Simulation only: no Microsoft tenant was assessed or changed. Tickets are local GitHub Issues mocks; the REST adapter is mock-tested. Separate simulated readback supported closure. ServiceNow was not used.' if a['mode']=='SIMULATION' else 'Imported authorized tenant results. Live remediation and authenticated live verification are outside this implementation.')
c.setStrokeColor(HexColor('#C9D9DF'));c.line(40,98,572,98)
small=ParagraphStyle('small',fontName='WorkflowSans',fontSize=8,leading=11,textColor=gray)
para=Paragraph(escape(footer),small);w,h=para.wrap(532,60);para.drawOn(c,40,88-h)
c.setFillColor(gray);c.setFont('WorkflowSans',7);c.drawString(40,35,'Evidence: normalized-findings.json | latest-assessment.json | audit-events.json')
c.drawRightString(572,35,'1 / 1');c.save()
if len(PdfReader(output).pages)!=1:
    raise SystemExit('Management brief must be exactly one page')
print(str(output))
