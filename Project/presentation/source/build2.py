from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from copy import deepcopy
import uuid

NAVY=RGBColor(0x1F,0x2B,0x3A); INK=RGBColor(0x1F,0x2B,0x3A); GREY=RGBColor(0x7A,0x72,0x66)
LIGHT=RGBColor(0xE8,0xDE,0xCB); WHITE=RGBColor(0xFB,0xF6,0xEC)
RES=RGBColor(0x1F,0x5F,0x6B); RES_BG=RGBColor(0xCF,0xE0,0xDC)
WRI=RGBColor(0xB8,0x80,0x1F); WRI_BG=RGBColor(0xF3,0xDE,0xB0)
GATE=RGBColor(0xD0,0x5A,0x3C); GATE_BG=RGBColor(0xF6,0xD3,0xC4)
YES=RGBColor(0x3F,0x8A,0x7E); NO=RGBColor(0xE2,0xD8,0xC6); MAYBE=RGBColor(0xE4,0xA6,0x3A)
SKILL=RGBColor(0x8C,0x4A,0x6B); TOOL=RGBColor(0x1F,0x5F,0x6B); LIMIT=RGBColor(0x9A,0x8F,0x80)
CTRL=RGBColor(0x1F,0x2B,0x3A)
LINE=RGBColor(0x1F,0x2B,0x3A)
OCHRE_TXT=RGBColor(0x8A,0x5E,0x12)
FONT_H="Futura"; FONT_B="Avenir Next"

prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
BLANK=prs.slide_layouts[6]; SCRIPT=[]

def tb(s,x,y,w,h,text,size=18,bold=False,color=INK,align=PP_ALIGN.LEFT,anchor=MSO_ANCHOR.TOP):
    b=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=b.text_frame; tf.word_wrap=True; tf.vertical_anchor=anchor
    for i,line in enumerate(text if isinstance(text,list) else [text]):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.alignment=align
        r=p.add_run(); r.text=line; r.font.size=Pt(size); r.font.bold=bold; r.font.color.rgb=color; r.font.name=(FONT_H if bold else FONT_B)
    return b

def shape(s,kind,x,y,w,h,fill=None,line=None,lw=1.25,text=None,size=16,bold=False,color=INK,align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE):
    sh=s.shapes.add_shape(kind,Inches(x),Inches(y),Inches(w),Inches(h))
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb=fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb=line; sh.line.width=Pt(lw)
    sh.shadow.inherit=False
    if kind==MSO_SHAPE.ROUNDED_RECTANGLE:
        try: sh.adjustments[0]=0.18
        except Exception: pass
    if text is not None:
        tf=sh.text_frame; tf.word_wrap=True; tf.vertical_anchor=anchor
        tf.margin_left=tf.margin_right=Inches(0.06); tf.margin_top=tf.margin_bottom=Inches(0.03)
        for i,line_ in enumerate(text if isinstance(text,list) else [text]):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.alignment=align
            r=p.add_run(); r.text=line_; r.font.name=(FONT_H if bold else FONT_B); r.font.color.rgb=color
            r.font.size=Pt(size if i==0 else max(size-4,10)); r.font.bold=bold if i==0 else False
    return sh

from pptx.enum.shapes import MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree
def line(s,x1,y1,x2,y2,color=LINE,width=1.5,head=True,dash=False):
    c=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2))
    c.line.color.rgb=color; c.line.width=Pt(width)
    ln=c.line._get_or_add_ln()
    if dash:
        d=etree.SubElement(ln,qn("a:prstDash")); d.set("val","dash")
    if head:
        t=etree.SubElement(ln,qn("a:tailEnd")); t.set("type","triangle"); t.set("w","sm"); t.set("len","sm")
    return c
def boxed(s,kind,x,y,w,h,col,alpha_pct=20,lw=3,**kw):
    kw.setdefault("color",col)
    sh=shape(s,kind,x,y,w,h,fill=col,line=col,lw=lw,**kw)
    sf=sh.fill._xPr.find(qn("a:solidFill"))
    e=etree.SubElement(sf[0],qn("a:alpha")); e.set("val",str(int(alpha_pct*1000)))
    return sh
def arrow(s,x,y,w=0.45,h=0.32,kind=MSO_SHAPE.RIGHT_ARROW,color=LINE):
    cy=y+h/2; cx=x+w/2
    if kind==MSO_SHAPE.RIGHT_ARROW: return line(s,x,cy,x+w,cy,color)
    if kind==MSO_SHAPE.LEFT_ARROW: return line(s,x+w,cy,x,cy,color)
    if kind==MSO_SHAPE.DOWN_ARROW: return line(s,cx,y,cx,y+h,color)
    return line(s,x,cy,x+w,cy,color)

def slide_number_field(sh,n):
    p=sh.text_frame.paragraphs[0]._p
    run=p.find(qn("a:r")); field=etree.Element(qn("a:fld"))
    field.set("id","{"+str(uuid.uuid4())+"}"); field.set("type","slidenum")
    rpr=run.find(qn("a:rPr"))
    if rpr is not None: field.append(deepcopy(rpr))
    text=etree.SubElement(field,qn("a:t")); text.text=str(n)
    p.replace(run,field)
    return sh

def install_master_slide_number(prs):
    master=prs.slide_masters[0]
    master_tree=master._element.cSld.spTree
    for tree in [master_tree]+[layout._element.cSld.spTree for layout in prs.slide_layouts]:
        for node in list(tree):
            ph=node.find(".//"+qn("p:ph"))
            if ph is not None and ph.get("type")=="sldNum": tree.remove(node)
    badge=shape(prs.slides[1],MSO_SHAPE.OVAL,12.22,6.72,0.55,0.55,
                fill=NAVY,text="1",size=10,bold=True,color=WHITE)
    slide_number_field(badge,1)
    element=badge._element; element.getparent().remove(element)
    c_nv_pr=element.find(".//"+qn("p:cNvPr"))
    ids=[int(x.get("id")) for x in master_tree.findall(".//"+qn("p:cNvPr")) if x.get("id","0").isdigit()]
    c_nv_pr.set("id",str(max(ids+[0])+1)); c_nv_pr.set("name","Dynamic master slide number")
    master_tree.append(element)

def header(s,title,n):
    tb(s,0.6,0.35,11.5,0.9,title,size=28,bold=True,color=NAVY)
    shape(s,MSO_SHAPE.RECTANGLE,0.62,1.12,0.9,0.06,fill=GATE)
    number=shape(s,MSO_SHAPE.OVAL,12.22,6.72,0.55,0.55,fill=NAVY,
                 text=str(n),size=10,bold=True,color=WHITE)
    slide_number_field(number,n)

def new(title,notes,minutes):
    s=prs.slides.add_slide(BLANK); n=len(prs.slides)
    s.shapes.add_picture("/Users/ufukkeskin/Project/presentation/source/paper.png",0,0,prs.slide_width,prs.slide_height)
    if title: header(s,title,n)
    s.notes_slide.notes_text_frame.text=notes; SCRIPT.append((n,title or "Title",notes,minutes)); return s

def table(s,x,y,rows,col_w,size=15,row_h=0.55):
    t=s.shapes.add_table(len(rows),len(rows[0]),Inches(x),Inches(y),Inches(sum(col_w)),Inches(row_h*len(rows))).table
    for j,cw in enumerate(col_w): t.columns[j].width=Inches(cw)
    for i,row in enumerate(rows):
        for j,val in enumerate(row):
            c=t.cell(i,j); c.text=""; r=c.text_frame.paragraphs[0].add_run(); r.text=val
            r.font.size=Pt(size); r.font.bold=(i==0); r.font.name=(FONT_H if bold else FONT_B); r.font.color.rgb=WHITE if i==0 else INK
            c.fill.solid(); c.fill.fore_color.rgb=NAVY if i==0 else (LIGHT if i%2 else WHITE)

# Shared geometry for slides 2-3: Research | loop | Me | accept | Writing
RX,RY,RW,RH=0.7,2.35,4.1,2.9
WX,WY,WW,WH=9.05,2.35,3.6,2.9
GD=1.3; GX=6.55; GY=RY+RH/2-GD/2
CY=RY+RH/2

def deco(s):
    shape(s,MSO_SHAPE.OVAL,11.6,0.25,1.2,1.2,fill=WRI_BG)
    shape(s,MSO_SHAPE.OVAL,-1.2,6.3,4.0,2.6,fill=RES_BG)
    shape(s,MSO_SHAPE.OVAL,10.6,6.6,4.2,2.2,fill=GATE_BG)

def curve(s,p0,c,p2,color,width=2.75,dash=False,n=40):
    pts=[]
    for i in range(n+1):
        t=i/n
        x=(1-t)**2*p0[0]+2*(1-t)*t*c[0]+t*t*p2[0]
        y=(1-t)**2*p0[1]+2*(1-t)*t*c[1]+t*t*p2[1]
        pts.append((int(Inches(x)),int(Inches(y))))
    fb=s.shapes.build_freeform(pts[0][0],pts[0][1],scale=1.0)
    fb.add_line_segments(pts[1:],close=False)
    sh=fb.convert_to_shape()
    sh.fill.background(); sh.shadow.inherit=False
    sh.line.color.rgb=color; sh.line.width=Pt(width)
    ln=sh.line._get_or_add_ln()
    if dash:
        d=etree.SubElement(ln,qn("a:prstDash")); d.set("val","dash")
    t_=etree.SubElement(ln,qn("a:tailEnd")); t_.set("type","triangle"); t_.set("w","med"); t_.set("len","med")
    return sh

def me(s):
    x0=RX+RW+0.08; x1=GX+0.05
    # Research -> Me : proposals (teal, arcing over)
    curve(s,(x0,CY-0.75),((x0+x1)/2,CY-2.05),(x1+0.12,GY+0.22),RES)
    tb(s,x0-0.25,CY-2.1,x1-x0+0.6,0.6,["proposals","+ review PDF"],size=13,bold=True,color=RES,align=PP_ALIGN.CENTER)
    # Me -> Research : veto / comments / untick (coral, arcing under)
    curve(s,(x1+0.12,GY+GD-0.22),((x0+x1)/2,CY+2.05),(x0,CY+0.75),GATE)
    tb(s,x0-0.35,CY+1.45,x1-x0+0.8,0.75,["veto + comments","untick ideas"],size=13,bold=True,color=GATE,align=PP_ALIGN.CENTER)
    # loop hint in the middle of the eye-shaped loop
    tb(s,x0,CY-0.22,x1-x0+0.05,0.45,"until I accept",size=11,color=GREY,align=PP_ALIGN.CENTER)
    # Me
    shape(s,MSO_SHAPE.OVAL,GX-0.12,GY-0.12,GD+0.24,GD+0.24,line=GATE,lw=1.25)
    human=shape(s,MSO_SHAPE.OVAL,GX,GY,GD,GD,fill=GATE,text="Human",size=13,bold=True,color=WHITE)
    human.text_frame.word_wrap=False
    human.text_frame.margin_left=human.text_frame.margin_right=Inches(0.02)
    tb(s,GX-0.4,GY+GD+0.15,GD+0.8,0.4,"reject → stop",size=12,color=GREY,align=PP_ALIGN.CENTER)
    # Me -> Writing : accept only
    line(s,GX+GD+0.08,CY,WX-0.08,CY,GATE,2.75)
    tb(s,GX+GD,CY-0.48,WX-GX-GD,0.4,"accept",size=14,bold=True,color=GATE,align=PP_ALIGN.CENTER)

def feedback(s):
    yb=RY+RH+0.75
    line(s,WX+WW/2,RY+RH+0.05,WX+WW/2,yb,GREY,1.25,head=False,dash=True)
    line(s,WX+WW/2,yb,RX+RW/2,yb,GREY,1.25,head=False,dash=True)
    line(s,RX+RW/2,yb,RX+RW/2,RY+RH+0.08,GREY,1.25,dash=True)
    tb(s,RX,yb+0.05,WX+WW-RX,0.4,"Correcter feedback for a later run",size=12,color=GREY,align=PP_ALIGN.CENTER)

# ---------- 1. Title
s=new(None,("Hi, everyone. I’ll walk through the workflow I’ve been building to help revise my research paper. "
 "I’ll show how it works, where the agents fit, and what I still want to improve."),0.25)
s._element.set("showMasterSp","0")
s.shapes.add_picture("/Users/ufukkeskin/Project/presentation/source/title_illus.png",0,0,prs.slide_width,prs.slide_height)
tb(s,0.8,2.1,7.0,1.45,["AI-assisted paper revision","with human review"],size=34,bold=True,color=WHITE)
shape(s,MSO_SHAPE.RECTANGLE,0.85,3.8,1.1,0.07,fill=WRI)
tb(s,0.8,4.1,6.4,0.8,"Research proposals, approvals, and manuscript edits",size=19,color=RGBColor(0xE8,0xDE,0xCB))
tb(s,0.8,6.45,6.4,0.5,"Ufuk Keskin  ·  16.S893",size=15,color=RGBColor(0xC9,0xBF,0xAE))

# ---------- 2. Research | Writing
s=new('Research, approval, and writing',("I’ve split the workflow into research and writing. First, the agents find papers and turn them into proposals for my quantum decision-process paper. I review those proposals: I can drop an accepted idea, or veto the direction and send the team back for another round. Rejecting the run stops it altogether. Writing starts only after I accept the final set of proposals. Writer then prepares changes in a copy of the manuscript. After that version is published, Correcter can suggest things to consider next time. Keeping the two stages separate gives me a chance to check the mathematical claims before they make it into the paper."),1)
deco(s)
boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,RX,RY,RW,RH,RES,
      text=["Research","","find papers","propose ideas","check them"],size=30,bold=True)
boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,WX,WY,WW,WH,WRI,
      text=["Writing","","edit LaTeX","build","publish"],size=30,bold=True,color=OCHRE_TXT)
me(s); feedback(s)

# ---------- 3. Agents inside the boxes
s=new('The agents in each part of the workflow',('There are three agents in the research stage. Scout finds and checks papers, Researcher uses the brief and evidence to develop proposals, and Auditor reviews them independently. If I keep an idea, it goes through three refinement rounds. In the writing stage, Writer prepares a patch, and Correcter can offer suggestions after publication. The important hand-off is my decision: I can accept, reject, or send the proposal back for another cycle. The workflow stops for my review at each gate; the agents can’t publish changes by themselves.'),1.5)
deco(s)
boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,RX,RY,RW,RH,RES,alpha_pct=16)
tb(s,RX+0.25,RY+0.12,3,0.45,"Research",size=18,bold=True,color=RES)
boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,WX,WY,WW,WH,WRI,alpha_pct=16)
tb(s,WX+0.25,WY+0.12,3,0.45,"Writing",size=18,bold=True,color=OCHRE_TXT)
aw,ah=1.1,0.95; ay=RY+0.85
names=[("Scout","papers"),("Researcher","ideas"),("Auditor","verdicts")]
for i,(t1,t2) in enumerate(names):
    x=RX+0.2+i*(aw+0.2)
    card=shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,ay,aw,ah,fill=WHITE,line=RES,lw=2,text=[t1,t2],size=11,bold=True,color=RES); card.text_frame.word_wrap=False; card.text_frame.margin_left=card.text_frame.margin_right=Inches(0.02)
    if i<2: line(s,x+aw+0.02,ay+ah/2,x+aw+0.18,ay+ah/2,RES,1.5)
# loop line under the three agents
ly=ay+ah+0.35
line(s,RX+0.2+2*(aw+0.2)+aw/2,ay+ah+0.03,RX+0.2+2*(aw+0.2)+aw/2,ly,RES,1.25,head=False,dash=True)
line(s,RX+0.2+2*(aw+0.2)+aw/2,ly,RX+0.2+aw/2,ly,RES,1.25,head=False,dash=True)
line(s,RX+0.2+aw/2,ly,RX+0.2+aw/2,ay+ah+0.05,RES,1.25,dash=True)
tb(s,RX,ly+0.02,RW,0.35,"initial review + 3 rounds",size=12,color=RES,align=PP_ALIGN.CENTER)
for i,(t1,t2) in enumerate([("Writer","edits the paper"),("Correcter","notes for next run")]):
    y=WY+0.7+i*1.1
    shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,WX+0.45,y,WW-0.9,0.8,fill=WHITE,line=WRI,lw=2,text=[t1,t2],size=14,bold=True,color=OCHRE_TXT)
line(s,WX+WW/2,WY+1.52,WX+WW/2,WY+1.78,WRI,1.5)
me(s); feedback(s)

# ---------- 4. Detailed loop with gates
s=new('From a research proposal to a paper revision',("The first pass runs through Scout, Researcher, and Auditor. I get a PDF with the proposals and the Auditor’s decisions. At this first gate, I can stop the run or remove proposals the Auditor accepted; I can’t bring back one the Auditor rejected. Any idea I keep goes through three refinement rounds, with its identity carried through each one. At the final gate, I can accept, reject, or veto and leave comments. A veto sends the team through one more guided round. Writer only starts after I accept. It works in an isolated copy and returns a patch; the controller applies that patch, builds both manuscript versions, and publishes. Correcter runs afterward, but can’t change or hold up the published version."),1.5)
xs=[0.9,3.3,5.7,8.1,10.5]; y1=1.9; bw=1.9; bh=0.85
top=[("Scout",RES,True),("Researcher",RES,True),("Auditor",RES,True),("Gate 1",GATE,False),("3 rounds",RES,False)]
for x,(t,c,filled) in zip(xs,top):
    if t.startswith("Gate"):
        shape(s,MSO_SHAPE.OVAL,x+0.35,y1-0.1,1.2,1.05,fill=GATE,text=t,size=15,bold=True,color=WHITE)
    else:
        boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,y1,bw,bh,c,alpha_pct=20 if filled else 8,text=t,size=16,bold=True)
for i in range(4):
    x0=xs[i]+bw+0.08 if i!=3 else xs[i]+1.6
    x1=xs[i+1]-0.08 if i!=2 else xs[i+1]+0.3
    line(s,x0,y1+bh/2,x1,y1+bh/2)
tb(s,xs[3],y1+1.0,bw,0.7,["accept · reject","untick ideas"],size=12,color=GATE,align=PP_ALIGN.CENTER)
tb(s,xs[4],y1+1.0,bw,0.7,["same idea,","guided by Auditor"],size=12,color=RES,align=PP_ALIGN.CENTER)
y2=4.35
line(s,xs[4]+bw/2,y1+1.7,xs[4]+bw/2,y2-0.15)
bot=[("Gate 2",xs[4]),("Writer",xs[3]),("Build ×2 + publish",xs[2]),("Correcter",xs[1])]
for t,x in bot:
    if t.startswith("Gate"):
        shape(s,MSO_SHAPE.OVAL,x+0.35,y2-0.1,1.2,1.05,fill=GATE,text=t,size=15,bold=True,color=WHITE)
    else:
        boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,y2,bw,bh,WRI,text=t,size=15,bold=True,color=OCHRE_TXT)
line(s,xs[4]+0.3,y2+bh/2,xs[3]+bw+0.08,y2+bh/2)
line(s,xs[3]-0.08,y2+bh/2,xs[2]+bw+0.08,y2+bh/2)
line(s,xs[2]-0.08,y2+bh/2,xs[1]+bw+0.08,y2+bh/2)
tb(s,xs[4]-0.1,y2+1.0,bw+0.2,0.7,["accept · reject","veto + comment"],size=12,color=GATE,align=PP_ALIGN.CENTER)
tb(s,xs[3],y2+1.0,bw,0.7,["edits a copy","5 files only"],size=12,color=WRI,align=PP_ALIGN.CENTER)
tb(s,xs[2],y2+1.0,bw,0.7,["normal + highlight","versions V1…V7"],size=12,color=WRI,align=PP_ALIGN.CENTER)
# veto loop: dashed line from gate 2 back up to Scout row (right side)
line(s,xs[4]+1.55,y2+bh/2,12.75,y2+bh/2,GATE,1.25,head=False,dash=True)
line(s,12.75,y2+bh/2,12.75,y1+bh/2,GATE,1.25,head=False,dash=True)
line(s,12.75,y1+bh/2,xs[4]+bw+0.05,y1+bh/2,GATE,1.25,dash=True)
tb(s,9.5,6.0,3.3,0.4,"veto → one more round",size=12,color=GATE,align=PP_ALIGN.RIGHT)

# ---------- 4b. One slide: problems, fixes, verification for every agent
def hanging(p,indent_in=0.14):
    pPr=p._p.get_or_add_pPr(); pPr.set("marL",str(int(Inches(indent_in)))); pPr.set("indent",str(-int(Inches(indent_in))))

def cell_text(s,x,y,w,h,items,size=10,color=INK):
    b=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=b.text_frame; tf.word_wrap=True
    tf.margin_left=tf.margin_right=Inches(0.04); tf.margin_top=tf.margin_bottom=Inches(0.02)
    tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    for i,t in enumerate(items):
        caveat=t.startswith(("Not checked","Gap:","Open:"))
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        r=p.add_run(); r.text=t if caveat else "\u2022 "+t
        r.font.size=Pt(size); r.font.name=FONT_B; r.font.italic=caveat
        r.font.color.rgb=GATE if caveat else color; r.font.bold=False
        if not caveat: hanging(p)
        p.space_after=Pt(1)
    return b

s=new('Problems, fixes, and verification by agent',
 ("This is the one slide about what went wrong and how I check each agent now. "
  "Scout: retrieval was the least reliable part. Its fields were nested in an envelope, it wrote result instead of outcome, and one round made 63 near-duplicate searches and timed out. The controller now stamps the handoff, search and download are cached scripts, and each stage is capped at eight searches. Downloads must match the PDF header and title, and the controller checks metadata and hashes. What isn't checked is whether a source is relevant. "
  "Researcher: mostly contract problems. An idea had no impact map, a current Scout source was reported as already read, locators named sections rather than pages, and the notation drifted. Now every idea needs an impact map, source IDs are checked against the registry, main-file locators need a page or equation number, and it reads the whole Paper folder with a notation skill. A locator proves a page is named, not that it supports the claim. "
  "Auditor: blank improvement text killed a run that had finished its analysis. Now there's a non-inventive fallback and resume reuses the saved reply, so nothing is billed twice. Its checks are structural: every idea decided once, exactly one research idea chosen, and then my review at the gate. It shares a model family with Researcher. "
  "Writer: a good result was lost to a LaTeX failure, so there's a build-only resume. Edits inside macro bodies weren't marked, so the prompt now says how. A patch is rejected whole if any match is ambiguous, protected text must be unchanged, and both builds must pass. The gap is that no human reads the final diff. "
  "Correcter: it began as a manual tool that rewrote a copy and judged novelty. It's now advisory after every Writer version, and a failure never undoes a version. Its output is checked for structure and sources; the three-search limit is only in its prompt."),2.0)
cols=[("Agent",0.6,1.25),("Problems we encountered",1.9,3.75),("How we fixed them",5.7,3.35),("How we verify its output now",9.1,3.65)]
for name,x,w in cols:
    tb(s,x,1.3,w,0.3,name.upper() if name!="Agent" else "",size=11,bold=True,color=GATE if "Problems" in name else (RES if "fixed" in name else NAVY))
rows=[
 ("Scout",RES,RES,
  ["Fields nested in `envelope`; `result` instead of `outcome`","Shell search fragile; one round made 63 near-duplicate searches and timed out","Empty authors; one unverified paper sank a bundle"],
  ["Controller stamps the handoff; legacy field accepted","Cached search/download scripts; hard cap of 8 searches per stage","Self-audit of metadata; bad record dropped if enough remain"],
  ["PDF header and first-page title must match metadata","Controller checks metadata, paths, hashes","Under 5 verified sources \u2192 status \u201cpartial\u201d","Not checked: relevance of a source"],
  "TASK-27, 38, 44, 65, 85"),
 ("Researcher",RES,RES,
  ["Idea without an impact map","Current Scout source reported as \u201calready read\u201d","Section-only locators; notation drifted from the paper"],
  ["Impact map required inside every idea; error names the idea","IDs checked against registry; external work labelled","Page/equation locator for main-file edits; reads all of Paper/ + notation skill"],
  ["Schema, categories, idea-ID lineage validated","Source IDs vs registry; locators; Lean offline compile","One repair retry, contract errors only","Not checked: a locator does not prove support"],
  "TASK-56, 58, 66, 75, 91"),
 ("Auditor",RES,RES,
  ["Blank `improvement` killed a finished run","Excerpts only, no web: weak, off-notation audit","Review PDF showed raw formulas"],
  ["Non-inventive fallback; resume reuses saved reply, no re-billing","Whole Paper/, notation skill, \u2264 4 public searches","Equations typeset with the paper\u2019s macros"],
  ["Every idea decided exactly once; exactly one research idea selected","Rationale + improvement non-empty; same ID in refinement","Then my gate: I can untick accepted ideas","Not checked: same model family as Researcher"],
  "TASK-60, 88, 91, 92"),
 ("Writer",WRI,OCHRE_TXT,
  ["Valid result lost to a LaTeX build failure","Edits inside Catechism macro bodies left unmarked","Approved proofs still had gaps"],
  ["Build-only resume reuses the Writer result","Prompt: marker goes inside the macro argument","Repaired in run snapshot, rebuilt before publication"],
  ["Patch rejected whole if a match is ambiguous; 5 files only","Pre-abstract text + Appendix Notation unchanged","Normal and highlight-disabled builds both pass","Gap: no human reads the final diff"],
  "TASK-49, 62, 86"),
 ("Correcter",WRI,OCHRE_TXT,
  ["First version was manual: rewrote a copy, judged novelty","A failure could hide or undo a finished version"],
  ["Replaced by advisory feedback after every Writer version","Failure only records \u201cunavailable\u201d; version stands"],
  ["Unique IDs, bounded counts; DOI or HTTPS source per technique","No write access; cannot gate publication","Open: 3-search limit is prompt-only"],
  "TASK-32, 47"),
]
ry0=1.62; rh=1.0
for i,(nm,col,tcol,prob,fix,ver,tasks) in enumerate(rows):
    y=ry0+i*rh
    boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,0.55,y+0.03,12.25,rh-0.06,col,alpha_pct=7,lw=1.25)
    shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,0.65,y+0.2,1.15,0.4,fill=col,text=nm,size=12,bold=True,color=WHITE).text_frame.word_wrap=False
    tb(s,0.62,y+0.62,1.25,0.3,tasks.replace("TASK-","T"),size=8,color=GREY,align=PP_ALIGN.CENTER)
    cell_text(s,1.9,y+0.04,3.75,rh-0.08,prob)
    cell_text(s,5.7,y+0.04,3.35,rh-0.08,fix,color=INK)
    cell_text(s,9.1,y+0.04,3.65,rh-0.08,ver)
tb(s,0.6,6.68,10,0.3,"T = Backlog task. Red italic text names what a check does not cover.",size=10,color=GREY)

# ---------- 5. Access matrix
s=new('Access by agent',("This grid shows the access limits Nono enforces for each role. Researcher and Auditor now have bounded, public-only web access: Researcher gets up to six search calls and Auditor up to four, for focused topic lookups and public metadata or abstract pages. Private and local hosts are blocked, and these roles cannot download PDFs or write files. Scout and Correcter also have public-web access under their own role-specific limits; Scout is the only role that retrieves papers. Writer stays offline and returns a patch, and the controller applies changes only to approved manuscript files. Nono routes the Parley credential, so it isn’t sitting in the worker’s project directory."),1.5)
cols=["Reads manuscript","Public web","Shell","Writes files","Lean references"]
rows=[("Scout",RES,["yes","yes","yes","papers/","no"]),
      ("Researcher",RES,["yes","yes","maybe","no","yes"]),
      ("Auditor",RES,["yes","yes","no","no","yes"]),
      ("Writer",WRI,["copy","no","no","patch","no"]),
      ("Correcter",WRI,["yes","yes","yes","no","no"])]
cx0=3.2; cw=1.6; ch=0.78; ry0=2.15
for j,c in enumerate(cols):
    tb(s,cx0+j*cw,1.45,cw,0.65,c,size=13,bold=True,color=NAVY,align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.BOTTOM)
for i,(name,col,vals) in enumerate(rows):
    y=ry0+i*ch
    if i in (0,4):
        boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,0.75,y+0.04,cx0+5*cw-0.6,ch-0.08,GATE,alpha_pct=12,lw=2.5)
    boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,0.9,y+0.14,2.0,ch-0.28,col,alpha_pct=22,lw=2.5,text=name,size=15,bold=True,color=col if col==RES else OCHRE_TXT)
    for j,v in enumerate(vals):
        cx=cx0+j*cw+cw/2; cy=y+ch/2; r=0.19
        if v=="no":
            shape(s,MSO_SHAPE.OVAL,cx-r,cy-r,2*r,2*r,line=LIMIT,lw=1.5)
        elif v=="maybe":
            shape(s,MSO_SHAPE.OVAL,cx-r,cy-r,2*r,2*r,fill=MAYBE)
        elif v=="yes":
            shape(s,MSO_SHAPE.OVAL,cx-r,cy-r,2*r,2*r,fill=YES)
        else:
            shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,cx-0.55,cy-0.2,1.1,0.4,fill=YES,text=v,size=12,bold=True,color=WHITE)
# side panel
boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,11.55,2.2,1.4,3.75,NAVY,alpha_pct=10,
      text=["Nono","sandbox per role","","API key","stays outside"],size=16,bold=True)
# legend
for k,(lab,kind) in enumerate([("yes","y"),("only with prior feedback","m"),("no","n")]):
    x=0.9+k*2.6
    if kind=="n": shape(s,MSO_SHAPE.OVAL,x,6.43,0.24,0.24,line=LIMIT,lw=1.25)
    else: shape(s,MSO_SHAPE.OVAL,x,6.43,0.24,0.24,fill=YES if kind=="y" else MAYBE)
    tb(s,x+0.32,6.36,2.3,0.4,lab,size=12,color=GREY)

# ---------- 6. Tools and skills
s=new('Tools, skills, and limits by agent',("These cards separate instructions, tools, and limits. The writing and citation skills are guidance loaded for the relevant tasks, not tools the agents can run. Scout searches Crossref, OpenAlex, and arXiv, then downloads DOI-linked papers and checks the PDFs; Ghostscript extracts text for review. Researcher and Auditor also have bounded public-web lookup for short topic searches and public metadata or abstract pages: six calls for Researcher and four for Auditor. They cannot download papers, and private and local hosts are blocked. The controller sets these role-specific limits. Along the bottom are the controller’s own jobs: launch workers in Nono, validate schemas and hashes, check Lean certificates offline, build the paper, and make review PDFs. That’s all regular code. I try to use agents where research or judgment is needed, and scripts where the work can be done reliably by fixed rules."),1.25)
cards=[("Scout",RES,RES_BG,[("search-topic","t"),("Crossref · OpenAlex · arXiv","t"),("download-doi + title check","t"),("Ghostscript text","t"),("≤ 8 searches","l")]),
       ("Researcher",RES,RES_BG,[("Scout records","t"),("public web search","t"),("Lean certificate","t"),("≤ 6 searches","l"),("≥ 2 research ideas","l")]),
       ("Auditor",RES,RES_BG,[("evidence packets","t"),("public web · ≤4 searches","t"),("Lean check report","t"),("one research idea","l"),("≤ 16 tool calls","l")]),
       ("Writer",WRI,WRI_BG,[("paper-writing","s"),("paper-citation","s"),("BetterBibTeX prefs","s"),("exact-text patch","t"),("5 files only","l")]),
       ("Correcter",WRI,WRI_BG,[("search-topic","t"),("paper-writing","s"),("paper-citation","s"),("≤ 3 searches","l"),("advisory only","l")])]
cw=2.3; gap=0.17; x0=0.6
for i,(name,col,bg,chips) in enumerate(cards):
    x=x0+i*(cw+gap)
    boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,1.45,cw,3.95,col,alpha_pct=12)
    shape(s,MSO_SHAPE.OVAL,x+cw/2-0.17,1.6,0.34,0.34,fill=col)
    tb(s,x,1.95,cw,0.45,name,size=17,bold=True,color=col if col==RES else OCHRE_TXT,align=PP_ALIGN.CENTER)
    for k,(label,kind) in enumerate(chips):
        y=2.5+k*0.56
        if kind=="l":
            shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,x+0.15,y,cw-0.3,0.44,line=LIMIT,lw=1.25,text=label,size=11,bold=True,color=GREY)
        else:
            boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,x+0.15,y,cw-0.3,0.44,SKILL if kind=="s" else TOOL,alpha_pct=22,lw=1.75,text=label,size=11,bold=True)
boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,0.6,5.62,12.1,0.82,CTRL,alpha_pct=14,
      text=["Controller · plain Python, no model","Nono launcher  ·  schema + hash checks  ·  Lean 4.19 offline  ·  LaTeX ×2 offline  ·  review PDFs  ·  Research Desk"],
      size=15,bold=True)
for k,(lab,kind) in enumerate([("skill","s"),("tool","t"),("limit","l")]):
    x=0.6+k*1.4
    if kind=="l": shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,6.62,1.15,0.34,line=LIMIT,lw=1.25,text=lab,size=11,bold=True,color=GREY)
    else: boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,6.62,1.15,0.34,SKILL if kind=="s" else TOOL,alpha_pct=22,lw=1.75,text=lab,size=11,bold=True)

# ---------- 7. Project folder map
s=new('Where files live in Project/',('Here’s the quick map of the project. The role-specific instructions live in `agents/prompts/`, with shared writing and citation guidance in `skills/`. Most of the code is in `paper_workflow/`: the runner coordinates the stages, retrieval code checks papers, and Nono starts workers in sandboxes. The dashboard and review-PDF tools are there to support my decisions. `Paper/` holds the manuscript, and `formalization/` holds the Lean work. Run artifacts, published versions, and task history are kept separately.'),0.75)
root_x,root_y,root_w=5.65,1.42,2.0
shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,root_x,root_y,root_w,0.55,fill=NAVY,text='Project/',size=18,bold=True,color=WHITE)
card_x=[0.55,3.72,6.89,10.06]; card_y=2.38; card_w=2.72; card_h=3.9
centers=[x+card_w/2 for x in card_x]
line(s,root_x+root_w/2,root_y+0.55,root_x+root_w/2,2.12,GREY,1.25,head=False)
line(s,centers[0],2.12,centers[-1],2.12,GREY,1.25,head=False)
for x,cx in zip(card_x,centers):
    line(s,cx,2.12,cx,card_y,GREY,1.25)
sections=[
    ('Prompts & rules',SKILL,[('agents/prompts/','role-specific instructions'),('skills/','writing + citation guidance'),('agent-workflow.json','models, limits, paths')]),
    ('Tools & control',RES,[('paper_workflow/','main code and tests'),('runner.py','stage orchestration'),('scout_retrieval.py','search + DOI/PDF checks'),('nono_launcher.py','sandbox launcher'),('dashboard.py + review_pdf.py','review UI + approval PDFs')]),
    ('Paper & checks',WRI,[('Paper/','manuscript + LaTeX'),('formalization/','Lean definitions + proofs'),('Agent-Outputs/runs/','handoffs, logs, checkpoints'),('AI-Versions/','published snapshots')]),
    ('Planning & records',GATE,[('backlog/tasks/','task plans + history'),('runs/','development/test records'),('presentation/','slides + talk script')]),
]
for x,(heading,col,items) in zip(card_x,sections):
    boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,card_y,card_w,card_h,col,alpha_pct=8,lw=2.5)
    tb(s,x+0.16,card_y+0.18,card_w-0.32,0.42,heading,size=17,bold=True,color=col,align=PP_ALIGN.CENTER)
    shape(s,MSO_SHAPE.RECTANGLE,x+0.18,card_y+0.68,0.55,0.045,fill=col)
    start=card_y+0.88
    step=0.58 if len(items)==5 else (0.72 if len(items)==4 else 0.88)
    for i,(path,desc) in enumerate(items):
        yy=start+i*step
        tb(s,x+0.16,yy,card_w-0.32,0.31,path,size=13,bold=True,color=col)
        tb(s,x+0.16,yy+0.3,card_w-0.32,0.36,desc,size=11,color=INK)
tb(s,0.65,6.48,11.95,0.36,'Quick map: tools → paper_workflow/  ·  skills → skills/  ·  role instructions → agents/prompts/',size=13,bold=True,color=NAVY,align=PP_ALIGN.CENTER)

# ---------- 7b. Folder tree
s=new('Folder structure: where each part lives',("This is the same project as a folder tree, colour-coded by what each part does. Instructions are in coral: the config file with models and limits, and one prompt file per role in `agents/prompts/`. Skills are in purple: the shared writing and citation guidance, plus the BetterBibTeX preferences. Tools are in teal: everything in `paper_workflow/`, including the runner, the retrieval code, the Nono launcher, the dashboard, and the tests. Outputs are in ochre: every run gets its own folder with jobs, checkpoints, logs, and builds, and the versions I publish are saved under `AI-Versions/`. The manuscript and the Lean work sit alongside these as inputs."),1)
MONO="Menlo"
INSTR=GATE; SKL=SKILL; TLS=RES; OUT=WRI
tree=[
 (0,"Project/","",None),
 (1,"agent-workflow.json","models, limits, paths","i"),
 (1,"agents/prompts/","one instruction file per role","i"),
 (2,"A-Scout.md  A-Researcher.md  A-Auditor.md","","i"),
 (2,"A-Writer.md  A-Correcter.md","","i"),
 (1,"skills/","shared guidance, loaded when relevant","s"),
 (2,"skills-paper_writing.md","writing rules","s"),
 (2,"skills-paper_citation.md","citation rules","s"),
 (2,"BetterBibTeX-preferences.json","citation key format","s"),
 (1,"paper_workflow/","code that runs the workflow","t"),
 (2,"runner.py","stages, gates, budgets","t"),
 (2,"scout_retrieval.py","search, DOI and PDF checks","t"),
 (2,"nono_launcher.py","one sandbox per role","t"),
 (2,"dashboard.py  review_pdf.py","Research Desk, approval PDFs","t"),
 (2,"tests/","offline tests","t"),
 (1,"Agent-Outputs/runs/run-NNNNNN/","one folder per run","o"),
 (2,"jobs/  checkpoints/  logs/  build/","handoffs, resume points, builds","o"),
 (1,"AI-Versions/V1 … V7","published manuscript versions","o"),
 (1,"Paper/  formalization/","manuscript and Lean files (inputs)",None),
]
catcol={"i":INSTR,"s":SKL,"t":TLS,"o":OUT}
rh=0.285; ty=1.45; tx=0.6; tw=8.75
# group bands
i=0
while i<len(tree):
    c=tree[i][3]; j=i
    while j+1<len(tree) and tree[j+1][3]==c: j+=1
    if c:
        boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,tx,ty+i*rh+0.02,tw,(j-i+1)*rh-0.04,catcol[c],alpha_pct=10,lw=1.5)
        shape(s,MSO_SHAPE.RECTANGLE,tx,ty+i*rh+0.06,0.07,(j-i+1)*rh-0.12,fill=catcol[c])
    i=j+1
for k,(lvl,name,desc,c) in enumerate(tree):
    y=ty+k*rh; col=catcol.get(c,NAVY)
    prefix="" if lvl==0 else ("├─ " if lvl==1 else "│   └─ ")
    b=tb(s,tx+0.2,y,5.9,rh,prefix+name,size=12,bold=False,color=col if c else NAVY,anchor=MSO_ANCHOR.MIDDLE)
    for p in b.text_frame.paragraphs:
        for r in p.runs: r.font.name=MONO; r.font.bold=(lvl<=1)
        p.space_after=Pt(0)
    b.text_frame.margin_top=b.text_frame.margin_bottom=0
    if desc: tb(s,tx+5.6,y,3.1,rh,desc,size=11,color=INK,anchor=MSO_ANCHOR.MIDDLE).text_frame.margin_top=0
# legend
lx=9.75
tb(s,lx,1.45,3.1,0.4,"What the colours mean",size=14,bold=True,color=NAVY)
for k,(lab,desc,c) in enumerate([("Instructions","what each agent is told to do",INSTR),("Skills","shared guidance, not executable",SKL),("Tools","code that actually runs",TLS),("Outputs","what a run produces",OUT)]):
    y=2.0+k*1.1
    boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,lx,y,3.05,0.9,c,alpha_pct=14,lw=2)
    tb(s,lx+0.15,y+0.08,2.8,0.4,lab,size=16,bold=True,color=OCHRE_TXT if c==WRI else c)
    tb(s,lx+0.15,y+0.46,2.8,0.4,desc,size=12,color=INK)
tb(s,lx,6.45,3.1,0.4,"Paths are relative to Project/",size=11,color=GREY)

# ---------- 8. Timeline (visual)
s=new('Workflow development timeline',('The backlog shows how the design evolved. I started with seven roles, each in its own sandbox. By October 18, that setup had become slow and brittle, so I cut it down to a smaller workflow. Two days later I removed the novelty screen because it could block every candidate before one reached Researcher or Writer. On October 23, I separated proposal review from manuscript editing and added human approval gates. Later, I added Lean checks, the Research Desk, and the option to choose a model for each run.'),0.75)
events=[("5 Oct","7 agents,\nsandboxes"),("18 Oct","cut to\n4 roles"),("20 Oct","removed\nnovelty screen"),
        ("23 Oct","loop +\nhuman gates"),("26 Oct","Lean\nchecks"),("28 Oct","Research Desk\ndashboard"),("29 Oct","model per\nagent")]
shape(s,MSO_SHAPE.RECTANGLE,0.9,3.55,11.6,0.08,fill=NAVY)
for i,(d,t) in enumerate(events):
    x=0.9+i*(11.6/6)
    shape(s,MSO_SHAPE.OVAL,x-0.22,3.37,0.44,0.44,fill=[RES,RES,GATE,GATE,WRI,WRI,WRI][i])
    tb(s,x-0.9,2.65,1.8,0.5,d,size=16,bold=True,color=NAVY,align=PP_ALIGN.CENTER)
    tb(s,x-0.95,4.0,1.9,1.0,t.split("\n"),size=15,color=INK,align=PP_ALIGN.CENTER)
tb(s,0.9,5.6,11.6,0.5,"93 tasks · 83 complete · 7 published versions",size=18,bold=True,color=GREY,align=PP_ALIGN.CENTER)

# ---------- 8. Failures
s=new('Implementation problems and changes',('A few real failures drove these changes. Once, Scout put required fields inside an `envelope` object, but the controller expected them at the top level. In another response, it used `result` instead of the required `outcome`, and the error message didn’t make the mismatch clear. Researcher also reported a source from the current run as if it had come from the existing index, so the controller now checks source IDs against the registry. We also had a raw event stream mistaken for a finished handoff, a scratch calculation that ballooned to about two million candidates, and a run that lost completed work when it hit its budget. I tightened handoff validation, bounded the calculation, and added checkpoints so a run can resume. There are regression tests for these cases now.'),1.5)
pairs=[("Required fields were nested under `envelope`","Validate the expected top-level schema","27"),
       ("Scout returned `result` instead of `outcome`","Report the exact field and record","44"),
       ("Researcher listed a source outside its read index","Validate IDs against the registry","56"),
       ("A raw 16 MB stream was treated as a handoff","Reject non-final streams; validate the handoff","21*"),
       ("Evaluator scratch work grew to ~2M candidates","Bound computation and clean up","24"),
       ("A run stopped after its budget was spent","Save checkpoints and resume at the failed stage","30")]
tb(s,0.9,1.4,5,0.4,"problem",size=13,bold=True,color=GATE)
tb(s,6.9,1.4,5,0.4,"change made",size=13,bold=True,color=RES)
for i,(a_,b_,t) in enumerate(pairs):
    y=1.85+i*0.74
    shape(s,MSO_SHAPE.OVAL,0.6,y+0.15,0.3,0.3,fill=GATE)
    tb(s,1.05,y+0.06,4.9,0.5,a_,size=16,color=INK)
    line(s,5.85,y+0.3,6.55,y+0.3,GREY,1.25)
    boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,6.7,y+0.02,4.7,0.56,RES,alpha_pct=14,lw=2.25,text=b_,size=15,bold=True)
    tb(s,11.55,y+0.12,1.3,0.4,"TASK-"+t,size=12,color=GREY)
tb(s,0.6,6.45,12,0.4,"* The code contains the fix; the Backlog task remains In Progress.",size=12,color=GREY)

# ---------- 9. Course match
s=new('Course practices in the workflow',("Here I’ve mapped six of the course practices onto what I’ve built. The roles and prompts are configuration; Nono provides containment; and schema checks, the Auditor, and optional Lean certificates help with verification. Job files, hashes, checkpoints, and version snapshots make runs easier to reproduce. There are also cost and token limits, and the approval gates mark where I hand work to the agents and where I take responsibility. One important caveat: Lean can verify the formal statement I encoded, but it can’t tell me whether that statement captures what the manuscript actually claims."),1)
items=[("Configure","5 roles, each with a prompt, model, tools"),("Contain","Nono sandbox per role"),
       ("Verify","Auditor · checks · Lean*"),("Reproduce","job files · hashes · versions"),
       ("Budget","$20 cap · cost per agent"),("Delegate","2 human gates; Writer waits")]
for i,(h,t) in enumerate(items):
    x=0.6+(i%3)*4.1; y=1.5+(i//3)*2.35
    fg=[RES,WRI,GATE][i%3]
    boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,y,3.9,2.05,fg,alpha_pct=14)
    shape(s,MSO_SHAPE.OVAL,x+0.25,y+0.3,0.5,0.5,fill=fg,text="✓",size=16,bold=True,color=WHITE)
    tb(s,x+0.9,y+0.3,2.9,0.5,h,size=22,bold=True,color=OCHRE_TXT if fg==WRI else fg)
    tb(s,x+0.3,y+1.05,3.4,0.9,t,size=15,color=INK)
tb(s,0.6,6.35,12,0.4,"* Lean proves the encoded statement, not that it matches the paper",size=13,color=GREY)

# ---------- 10. Gaps
s=new('Current limitations',('The web-exposure risk is shared by Scout, Researcher, Auditor, and Correcter, although their scopes differ. Researcher and Auditor can make a small, bounded number of public searches and read public metadata or abstracts; they cannot download PDFs. Scout handles source retrieval, and Correcter has its own limited access. Nono blocks private and local hosts, but agents still process untrusted web content while reading project material. I also have some gaps in the review process. No one checks the manuscript diff before publication, and a rejection doesn’t have to include a reason. The locator check confirms that a page or equation is named, not that it supports the claim. Worked examples aren’t recalculated independently. Finally, all roles default to one model family. I can select another model, but I haven’t tested whether that would reduce shared errors.'),1.5)
from pptx.oxml.ns import qn as _qn
def alpha(sh,val):
    sf=sh.fill._xPr.find(_qn("a:solidFill")); clr=sf[0]
    e=etree.SubElement(clr,_qn("a:alpha")); e.set("val",str(val))
circ=[(1.0,1.45,RES,"private\nmanuscript",(0.2,0.6)),(2.9,1.45,WRI,"untrusted\nweb text",(0.85,0.6)),(1.95,3.05,GATE,"sends\nqueries out",(0.5,1.5))]
for x,y,c,lab,(dx,dy) in circ:
    o=shape(s,MSO_SHAPE.OVAL,x,y,2.6,2.6,fill=c); alpha(o,45000)
    tb(s,x+dx,y+dy,1.6 if dx<0.5 or dx>0.9 else 1.6,0.9,lab.split("\n"),size=14,bold=True,color=NAVY,align=PP_ALIGN.CENTER)
shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,2.75,3.05,1.3,0.45,fill=NAVY,text="Web roles",size=12,bold=True,color=WHITE)
tb(s,0.8,5.95,5.4,0.5,"All three risks are present together",size=16,bold=True,color=GATE,align=PP_ALIGN.CENTER)
gaps=[("1","No human reads the Writer's diff"),("2","Reject records no reason"),
      ("3","'p. 7' checked as text, not content"),("4","Examples not recalculated · same model default")]
for i,(ic,t) in enumerate(gaps):
    y=1.7+i*1.1
    shape(s,MSO_SHAPE.OVAL,6.9,y,0.6,0.6,fill=GATE,text=ic,size=16,bold=True,color=WHITE)
    tb(s,7.75,y+0.02,5.2,0.6,t,size=19,color=INK,anchor=MSO_ANCHOR.MIDDLE)

# ---------- 11. Features
s=new('Possible next steps',("The first thing I’d like to add is a review step for Scout’s search queries, before they go out to the web. I’d also like to record why I reject a proposal and ask each one to say what evidence could prove it wrong. A bigger job is linking every approved idea to the exact edits it leads to, and checking that cited pages actually support the linked claims. A small script could recalculate the worked examples. Later, I could compare audits from different model families and generate a short run log from the saved artifacts. These are ideas for next steps, not features I’ve already built."),1.5)
feats=[("1","Approve Scout's queries","network risk","S"),("2","Reject reasons + 'how could this be wrong?'","transparency","S"),
       ("3","Each edit tagged with its idea ID","diff review","M"),("4","Script recomputes examples","numerical checks","M"),
       ("5","Second-model Auditor","model diversity","S"),("6","Dev-log for each run","reproducibility","M")]
for i,(n_,t,g,e) in enumerate(feats):
    x=0.6+(i%3)*4.1; y=1.5+(i//3)*2.4
    boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,y,3.9,2.1,GATE if i<3 else LIMIT,alpha_pct=14 if i<3 else 10,lw=3 if i<3 else 2)
    shape(s,MSO_SHAPE.OVAL,x+0.15,y+0.15,0.6,0.6,fill=GATE if i<3 else LIMIT,text=n_,size=18,bold=True,color=WHITE)
    tb(s,x+0.85,y+0.12,2.9,1.2,t,size=18,bold=True,color=NAVY)
    tb(s,x+0.2,y+1.45,2.6,0.5,"addresses: "+g,size=13,color=GREY)
    shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,x+3.05,y+1.5,0.7,0.42,fill=WHITE,text=e,size=13,bold=True,color=NAVY)
tb(s,0.6,6.45,12,0.4,"Effort estimate: S = small; M = medium.",size=13,color=GREY)

# ---------- 12. Ask
s=new('Limitations and questions',('I’ve tested the workflow itself offline, but I haven’t measured whether its research proposals improve the paper or how often the Auditor rejects a good idea. Lean certificates also don’t tell me whether the theorem I encoded matches the paper. I’d value your advice on three questions: Which gap should I tackle first? Where would a human review of the manuscript diff be most useful? And would an audit from a second model give us genuinely independent evidence? Thanks.'),1)
boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,0.6,1.5,5.8,4.6,NAVY,alpha_pct=8,
      text=["Not yet evaluated",""," Whether proposals improve the paper"," How often the Auditor rejects a sound proposal"," Whether Lean matches the manuscript"],
      size=18,bold=True,anchor=MSO_ANCHOR.MIDDLE)
for i,q in enumerate(["Which gap should I address first?","Where would human diff review help most?","Would a second-model audit help?"]):
    c_=[RES,WRI,GATE][i]; boxed(s,MSO_SHAPE.ROUNDED_RECTANGLE,7.0,1.5+i*1.6,5.8,1.3,c_,text=q,size=19,bold=True,color=OCHRE_TXT if c_==WRI else c_)

# ---------- Reference appendix: each skill and tool gets a dedicated slide
REFERENCE_START = len(SCRIPT) + 1

REFERENCE_ITEMS = [
    ("SKILL", "Paper-writing", SKILL,
     "Compact scholarly prose, proof structure, paper organization, notation policy, and two-generation revision markup.",
     "When A-Writer integrates approved proposals, and when A-Correcter reviews a published revision for future opportunities.",
     "A-Writer and A-Correcter; mounted read-only as shared Markdown guidance.",
     "skills/skills-paper_writing.md is instructions only: it does not edit or compile files. The controller independently applies the Writer's validated patch and runs builds.",
     "Paper-writing guidance shapes Writer revisions and Correcter feedback, but is not itself executable. It asks for concise proofs, structured contributions, paper-consistent notation, and clear revision colors. It is loaded when writing or reviewing manuscript prose."),
    ("SKILL", "Paper-citation", SKILL,
     "Select the appropriate publication version and generate a correctly formatted BibTeX entry before citing.",
     "When an approved proposal needs a new reference or A-Writer incorporates relevant prior work.",
     "A-Writer and A-Correcter; A-Researcher instead cites Scout findings and external leads in its proposal handoff.",
     "skills/skills-paper_citation.md is paired with skills/BetterBibTeX-preferences.json. Entries are added to Paper/Work-In-Progress/LatexInclusion/Local-Temp.bib.",
     "The citation skill prefers a peer-reviewed journal version when one exists and directs BetterBibTeX to create the entry. It is read-only guidance; the actual bibliography entry is a manuscript patch applied by the controller."),
    ("SKILL", "Notation", SKILL,
     "Keep mathematical prose consistent with the paper's established symbols, definitions, and compact proof style.",
     "Before Researcher formulates a mathematical proposal or Auditor writes rationales, limitations, and guidance.",
     "A-Researcher and A-Auditor; both receive the manuscript and this skill read-only.",
     "skills/skills-notation.md directs agents to reuse QneX/WINS commands and the manuscript's local definitions; it prohibits common notation drift such as raw Phi or \u005cge.",
     "Notation guidance is read before mathematical claims are drafted. It directs both research roles to existing macros and concise proofs; controller validation checks schema and locators, not the mathematical truth of every statement."),
    ("SKILL", "Analytic plotting", SKILL,
     "Standardize plots of data, numerical results, and functions: boxed axes, clear labels, consistent fonts, and 7:5 height-to-width ratio.",
     "Only when a task creates or revises a quantitative plot; it does not apply to conceptual diagrams.",
     "Available in the project skill library; no standard workflow role is currently granted this file automatically.",
     "skills/skills-analytic_plot.md is a Markdown checklist. Plot assets belong under Paper/Work-In-Progress/Figures; the skill itself runs no plotting code.",
     "The analytic-plot file is a reusable style specification, not an active agent capability. Use it for data or function plots, with a visible box, appropriately scaled axes, and matching label sizes."),
    ("SKILL", "Conceptual-figure design", SKILL,
     "Guide clean conceptual diagrams with a strong reading order, concise labels, aligned groups, and accessible color roles.",
     "When designing workflow diagrams or other conceptual illustrations, not charts of measured data.",
     "Available in the project skill library; no standard workflow role is currently granted this file automatically.",
     "skills/skills-concept_plot.md specifies a project palette and favors editable vector output. It is a Markdown checklist, not a renderer.",
     "The concept-plot rules are separate from analytic plotting: they govern hierarchy, arrows, palette, and accessibility. They should be loaded explicitly for a conceptual-figure task."),
    ("SKILL", "Skill template (inactive)", SKILL,
     "This file is only a scaffold with placeholder name, description, and sections; it currently defines no usable skill behavior.",
     "Only when an author replaces the placeholders and registers a real skill; do not treat it as active guidance today.",
     "No workflow agent is assigned this placeholder file.",
     "skills/skills-template.md contains template prose. It is intentionally distinguished from the four functioning project skill guides.",
     "The repository includes a generic skill template, but its description and body remain placeholders. No agent mounts it, so it has no operational effect on paper runs."),
    ("AGENT TOOL", "read", TOOL,
     "Open permitted text files and images so an agent can inspect its manuscript, handoffs, PDFs, or run artifacts.",
     "At the point an agent needs source context or must verify a referenced file; Auditor evidence packets are read under a one-pass policy.",
     "Scout, Researcher, Auditor, Writer, and Correcter, each only within that job's declared read scope.",
     "The Pi read tool reads files from the disposable Nono workspace. Nono mounts declared inputs read-only; it does not grant access to arbitrary project paths.",
     "Read is the basic observation tool in the agent sandbox. File availability comes from the workflow job allowlist, not from a global project mount, and reference packets remain subject to per-file size constraints."),
    ("AGENT TOOL", "grep", TOOL,
     "Search permitted text for symbols, definitions, citations, or exact source context without editing the manuscript.",
     "During targeted inspection, such as checking a definition or locating a paper equation before drafting a proposal.",
     "All five agents have grep in their role tool grants, subject to their read-only files and the Auditor's call ceiling.",
     "The sandbox exposes text search through the agent tool runtime. Search results do not confer read access to files outside the job's declared inputs.",
     "Grep supports focused lookup but is not evidence verification by itself. Researcher and Auditor must still inspect the relevant source; the controller later validates handoff structure and manuscript locators."),
    ("AGENT TOOL", "bash", TOOL,
     "Run bounded shell commands needed to call the approved retrieval CLI or inspect local text and metadata.",
     "For Scout retrieval, Researcher/Auditor public lookup, and Correcter's advisory searches; not for Writer manuscript edits.",
     "Scout, Researcher, Auditor, and Correcter receive bash. Writer does not; it submits one JSON patch instead.",
     "Commands run inside a role-specific disposable Nono profile. Network filters, tool-call/search budgets, timeouts, and filesystem scopes still apply.",
     "Bash is a capability, not unrestricted host access. The runner sets role policy and budgets; Nono enforces filesystem and network boundaries. Writer is kept out of shell editing loops."),
    ("AGENT TOOL", "find", TOOL,
     "Discover filenames and directory structure inside the files a role is permitted to see.",
     "When Scout or Writer needs to locate a declared file before reading it.",
     "A-Scout and A-Writer; it is not granted to Researcher, Auditor, or Correcter in the standard profile.",
     "The Nono launcher stages the executable into the tool environment; the file permissions remain those in the job.",
     "Find helps discover files but cannot expand a role's allowed paths. It is available to Scout and Writer for bounded workspace navigation."),
    ("AGENT TOOL", "ls", TOOL,
     "List permitted workspace contents to understand available handoffs, papers, or patch destinations.",
     "During setup and bounded file discovery; not as a substitute for reading and validating a file.",
     "A-Scout and A-Writer in the standard role policy.",
     "The Nono launcher stages a minimal listing utility and applies the job's read/write grants separately.",
     "Ls shows only the disposable workspace view. It does not grant access to other project folders, and output imports remain controller-limited."),
    ("AGENT TOOL", "write", TOOL,
     "Create a file only in an explicitly allowed output area; it does not directly publish manuscript changes.",
     "Scout saves verified PDFs; Writer writes a structured patch sidecar after final human approval.",
     "A-Scout may write under its papers folder. A-Writer may write only its patch sidecar. Other roles do not get write.",
     "Nono checks the declared write paths and the launcher imports only permitted outputs. The Writer's Paper tree is read-only.",
     "The same write tool has different scoped targets per role: Scout's paper store and Writer's patch JSON. The trusted controller validates the patch before changing Paper."),
    ("RETRIEVAL TOOL", "Topic search", TOOL,
     "Find candidate papers from metadata using focused topics; it returns records, not downloaded full text.",
     "Scout discovers literature; Researcher and Auditor may do limited public lookups; Correcter searches for named techniques after publication.",
     "Scout: 8 controller-enforced searches per stage; Researcher: 6; Auditor: 4. Correcter is prompted for at most 3 focused queries.",
     "python3 scout_retrieval.py search-topic queries Crossref, OpenAlex, and arXiv, normalizes and deduplicates metadata, and uses a per-stage guard where configured. Public/local host filtering is enforced by Nono.",
     "Topic search is the one permitted lookup route: Scout uses it before verified downloads, while Researcher/Auditor can read public metadata and abstracts but cannot download. Correcter's prompt says up to three searches; that limit is prompt-guided rather than represented in ROLE_SEARCH_CALL_BUDGETS."),
    ("RETRIEVAL TOOL", "DOI download and PDF verification", TOOL,
     "Resolve a selected DOI, fetch the paper, and check that the saved file is a valid PDF with a title matching the metadata.",
     "After Scout chooses a relevant candidate; never used by Researcher, Auditor, or Correcter.",
     "A-Scout only; downloads are saved within Agent-Outputs/A-Scout/papers/ and retained with stable provenance.",
     "python3 scout_retrieval.py download-doi uses DOI metadata, bounded downloads, temporary files, PDF-header checks, first-page text, and title matching before promoting a verified file.",
     "Scout first searches, then explicitly selects a DOI for download. The script caps file sizes and download counts and returns verified metadata and a local path; other roles are barred from downloading."),
    ("RETRIEVAL TOOL", "Ghostscript PDF text extraction", TOOL,
     "Extract readable text from chosen PDF pages so Scout can inspect a theorem or relevant section without altering the source PDF.",
     "After a DOI download passes verification and Scout needs primary-source support for a finding.",
     "A-Scout; excerpts are emitted to stdout for immediate analysis.",
     "Scout calls Ghostscript txtwrite on the verified local PDF with bounded page ranges; the workflow checks declared PDF reads and keeps the extraction inside the sandbox.",
     "Ghostscript is the local PDF text-extraction tool. Scout targets relevant pages and reads the output; it does not rewrite PDFs or leave scratch text files."),
    ("CONTROLLER SERVICE", "Workflow runner", CTRL,
     "Coordinate Scout, Researcher, Auditor, approval gates, refinement rounds, Writer, builds, publication, and Correcter feedback.",
     "On every workflow run and each human accept/reject/veto or failed-stage resume.",
     "Trusted controller code; it calls model agents but runs the deterministic transitions itself.",
     "paper_workflow/runner.py is plain Python. It validates state transitions, caps, schemas, checkpoints, stable idea lineage, and stage sequencing.",
     "The runner is the state-machine controller, not an LLM. It calls Scout through Auditor before human approval and only releases accepted proposals to Writer after the final gate."),
    ("CONTROLLER SERVICE", "Nono sandbox launcher", CTRL,
     "Run each model worker in a disposable workspace with only its declared files, tools, writes, network rules, and credentials.",
     "Every agent call, offline Lean verification, and isolated build.",
     "Controller infrastructure for all agents; it is not a separate research agent.",
     "paper_workflow/nono_launcher.py constructs a per-job profile, routes the Parley credential, filters public domains, bounds tools, and imports only authorized outputs.",
     "Nono is the containment boundary around model calls and deterministic jobs. Role permissions are copied from the saved job; credentials stay outside the worker-visible project tree."),
    ("CONTROLLER SERVICE", "Schema and provenance validation", CTRL,
     "Reject malformed handoffs, invalid IDs/categories, unsupported file paths, unverified sources, and claims with missing required locators.",
     "Immediately after a stage returns and before its output is used downstream.",
     "Trusted runner/controller; it validates work produced by Scout, Researcher, Auditor, and Writer.",
     "paper_workflow/runner.py checks strict JSON contracts, source registries, idea lineage, exact file allowlists, PDF-page/equation locators, and controller-stamped provenance.",
     "This validation layer turns structured agent output into a checked handoff. It enforces shape and provenance contracts, but it does not prove the scientific correctness of an agent's theorem."),
    ("CONTROLLER SERVICE", "A-Auditor evidence packets", CTRL,
     "Give Auditor a compact, hash-provenanced bundle of proposals, prior decisions, cited Scout findings, Lean reports, manuscript excerpts, and notation context.",
     "Before each Auditor review, including initial review and guided refinement rounds.",
     "Generated by the controller; consumed read-only by A-Auditor.",
     "runner.py partitions labeled one-line JSON packets under 45 KB per file, declares each path in the job, and imposes a 16-tool-call ceiling.",
     "Evidence packets keep Auditor evaluation focused and auditable. The controller prepares and hashes the evidence; Auditor reads the declared pieces and returns decisions and guidance."),
    ("CONTROLLER SERVICE", "Writer patch application", CTRL,
     "Apply A-Writer's approved manuscript edits without granting the model direct manuscript write access.",
     "Only after final human Accept, in controller-defined batches.",
     "A-Writer drafts the patch; the trusted controller validates and applies it.",
     "The Writer emits a JSON sidecar with exact old/new text. The controller checks paths, unique matches, overlap, revision markup, invariants, and applies changes to the disposable run copy.",
     "Patch mode separates scholarly drafting from filesystem mutation. Writer cannot directly edit Paper; controller application is rejected atomically if any source match is ambiguous or unsafe."),
    ("CONTROLLER SERVICE", "Lean certificate verifier", CTRL,
     "Compile optional Researcher-proposed formal certificates and check theorem types and transitive axioms under the pinned formalization.",
     "When Researcher submits a quantitative policy-loss certificate; before the Auditor consumes the verification report.",
     "Researcher supplies candidate Lean source; offline controller verifier runs it; Auditor reviews the resulting report.",
     "Pinned Lean 4.19 and Mathlib run inside an offline Nono workspace. Only approved imports/axioms and declared source bounds are accepted.",
     "A passing check proves only the encoded Lean statement under its assumptions, not that it captures the manuscript's mathematical meaning. The controller verifies it offline and hashes the report."),
    ("CONTROLLER SERVICE", "LaTeX build and publication", CTRL,
     "Build normal and highlight-disabled manuscript PDFs, then publish a version only if both isolated builds and integrity checks pass.",
     "After final acceptance and Writer patch validation; before a version is made live.",
     "Trusted controller/build job; Writer does not run the final build or publish files.",
     "Nono isolates the two offline LaTeX builds. The controller checks return codes, manuscript allowlists, concurrent changes, and version manifests before atomic publication.",
     "The paper is built twice in isolation so highlight markup cannot hide a failure. Both PDFs must pass before the controller updates the live Paper and saves an AI-Versions snapshot."),
    ("CONTROLLER SERVICE", "Human review PDFs", CTRL,
     "Turn Researcher proposals and Auditor decisions into a readable PDF for the human approval gates.",
     "After the initial Auditor review and after the final refinement review; before Writer can start.",
     "Generated by the controller; read and accepted/rejected/vetoed by the human.",
     "paper_workflow/review_pdf.py typesets safe text and allowlisted mathematics with manuscript notation; outputs are stored in the run's research-loop folder.",
     "These are approval artifacts, not agent-generated documents. They collect linked claims, edits, decisions, locators, caveats, and selected research history to support the human gate."),
    ("CONTROLLER SERVICE", "Checkpoint and resume", CTRL,
     "Preserve verified stage boundaries and retry only a failed agent/round without rerunning completed stages.",
     "After a recoverable agent failure; not for bypassing a pending human approval gate.",
     "Trusted runner records checkpoints; an operator explicitly starts resume through CLI or Research Desk.",
     "Checkpoints bind the stage job, prompt, inputs, and manuscript hashes. Resume preserves run-local caps unless a bounded CLI extension is explicitly supplied.",
     "Resume restores a validated failed stage and keeps earlier outputs intact. It does not accept a review gate or extend budgets by itself; original caps and hash checks remain in force."),
    ("CONTROLLER SERVICE", "Research Desk dashboard", CTRL,
     "Show run state, agent outputs, loop history, logs, PDFs, model selectors, approval controls, stop, and eligible failed-stage resume.",
     "Used by the human to start a run, inspect evidence, and record approval decisions.",
     "Human-facing local UI; agents do not use it as a tool.",
     "paper_workflow/dashboard.py serves the local UI and API; dashboard/app.js and app.css render it, with Research Desk.app as a launcher.",
     "Research Desk is the operator interface for the same controller state machine. It is not a second workflow engine: approvals and resumes still pass through runner validation."),
]

def reference_card(s,x,y,title,text,accent):
    box=shape(s,MSO_SHAPE.ROUNDED_RECTANGLE,x,y,5.95,1.62,fill=WHITE,line=accent,lw=1.4)
    tb(s,x+0.2,y+0.12,5.55,0.32,title.upper(),size=12,bold=True,color=accent)
    tb(s,x+0.2,y+0.48,5.55,1.02,text,size=14,color=INK)
    return box

def add_reference_slide(item):
    kind,title,accent,purpose,when,users,implementation,notes=item
    s=new(title,notes,0)
    tb(s,0.72,1.34,11.8,0.28,kind+" REFERENCE",size=11,bold=True,color=accent)
    reference_card(s,0.72,1.72,"Function",purpose,accent)
    reference_card(s,6.67,1.72,"When it is used",when,accent)
    reference_card(s,0.72,3.58,"Used by",users,accent)
    reference_card(s,6.67,3.58,"Implementation",implementation,accent)
    shape(s,MSO_SHAPE.RECTANGLE,0.72,5.52,0.72,0.055,fill=accent)
    tb(s,1.58,5.37,10.8,0.42,"Reference appendix · consult the linked project file for current policy and limits",size=12,color=GREY)

for item in REFERENCE_ITEMS:
    add_reference_slide(item)

# Current slides use their own fields; hide the master copy to avoid duplicate badges.
# A newly inserted slide keeps master shapes visible and inherits the same live field.
for slide in prs.slides: slide._element.set("showMasterSp","0")
install_master_slide_number(prs)

prs.save("/Users/ufukkeskin/Project/presentation/Workflow-Presentation.pptx")
total=sum(m for *_,m in SCRIPT)
main_count=REFERENCE_START-1; reference_count=len(SCRIPT)-main_count
L=["# Talk script: agent workflow for a research paper","",
   f"{main_count} talk slides, about {total:g} minutes, followed by {reference_count} reference appendix slides.",
   "Reference appendix slides are for lookup and are not included in the live-talk timing.",""]
for n,t,notes,m in SCRIPT: L+= [f"## Slide {n}: {t}  (~{m:g} min)","",notes,""]
open("/Users/ufukkeskin/Project/presentation/Talk-Script.md","w").write("\n".join(L))
print(len(SCRIPT),total)

