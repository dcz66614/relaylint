"""Build the two editable Word documents from their canonical Markdown sources.

Requires python-docx. Rendering and page inspection are separate release gates.
This is an original lightweight converter for the Markdown used in this package.
"""
from pathlib import Path
import re
import sys

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

PACKAGE = Path(__file__).resolve().parents[1]
FONT = 'Noto Sans CJK SC'


def font_for(run, size=None, bold=None, mono=False):
    run.font.name = 'DejaVu Sans Mono' if mono else FONT
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.insert(0, fonts)
    fonts.set(qn('w:eastAsia'), FONT)
    fonts.set(qn('w:ascii'), 'DejaVu Sans Mono' if mono else FONT)
    fonts.set(qn('w:hAnsi'), 'DejaVu Sans Mono' if mono else FONT)


def hyperlink(p, label, target, size=10.5):
    link = OxmlElement('w:hyperlink')
    link.set(qn('r:id'), p.part.relate_to(target, RT.HYPERLINK, is_external=True))
    r = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    fonts = OxmlElement('w:rFonts')
    for key in ('ascii', 'hAnsi', 'eastAsia'):
        fonts.set(qn('w:'+key), FONT)
    props.append(fonts)
    color = OxmlElement('w:color'); color.set(qn('w:val'), '1F4E79'); props.append(color)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(round(size*2))); props.append(sz)
    r.append(props)
    text = OxmlElement('w:t'); text.text = label; r.append(text)
    link.append(r); p._p.append(link)


def inline(p, value, size=11, bold=False):
    # Handles only the explicitly used inline forms, preserving all text.
    pieces = re.split(r'(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^\)]+\))', value)
    for bit in pieces:
        if not bit:
            continue
        if bit.startswith('[') and '](' in bit:
            m = re.fullmatch(r'\[([^\]]+)\]\(([^)]+)\)', bit)
            hyperlink(p, m[1], m[2], size)
        elif bit.startswith('**'):
            run = p.add_run(bit[2:-2]); font_for(run, size, True)
        elif bit.startswith('`'):
            run = p.add_run(bit[1:-1]); font_for(run, max(9.3, size-.5), bold, True)
        else:
            run = p.add_run(bit); font_for(run, size, bold)


def setup(doc):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    sec.top_margin = sec.bottom_margin = Inches(.7)
    sec.left_margin = sec.right_margin = Inches(.8)
    sec.footer_distance = Inches(.3)
    normal = doc.styles['Normal']
    normal.font.name = FONT; normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0,0,0)
    normal.paragraph_format.line_spacing = 1.22
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.widow_control = True
    for name, size in [('Title',23),('Subtitle',11),('Heading 1',16),('Heading 2',12.5),('Heading 3',11.5)]:
        style = doc.styles[name]
        style.font.name = FONT; style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0,0,0)
        style.font.bold = name != 'Subtitle'
        style.paragraph_format.space_before = Pt(14 if name!='Title' else 0)
        style.paragraph_format.space_after = Pt(7 if name!='Title' else 12)
        style.paragraph_format.keep_with_next = True
        rpr = style.element.get_or_add_rPr()
        fonts = rpr.find(qn('w:rFonts'))
        if fonts is None: fonts=OxmlElement('w:rFonts'); rpr.append(fonts)
        for key in ('ascii','hAnsi','eastAsia'): fonts.set(qn('w:'+key),FONT)
        ppr=style.element.find(qn('w:pPr'))
        if ppr is not None:
            for border in list(ppr.findall(qn('w:pBdr'))): ppr.remove(border)
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run=footer.add_run('RelayLint  |  '); font_for(run,8.5)
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)
    doc.core_properties.author = 'RelayLint project research'
    doc.core_properties.subject = 'Project design and execution handoff for Muse'


def table(doc, rows):
    n=len(rows[0]); t=doc.add_table(rows=1, cols=n)
    t.autofit=False
    total=6.9
    widths=({2:[2.25,4.65],3:[1.25,2.75,2.9],4:[.65,1.9,2.65,1.7]}.get(n,[total/n]*n))
    for col,w in zip(t.columns,widths): col.width=Inches(w)
    props=t._tbl.tblPr
    borders=OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        elem=OxmlElement('w:'+edge); elem.set(qn('w:val'),'single'); elem.set(qn('w:sz'),'4'); elem.set(qn('w:color'),'D9D9D9'); borders.append(elem)
    props.append(borders)
    for rowno, values in enumerate(rows):
        cells=t.rows[0].cells if rowno==0 else t.add_row().cells
        trpr=t.rows[rowno]._tr.get_or_add_trPr()
        no_split=OxmlElement('w:cantSplit'); trpr.append(no_split)
        if rowno==0:
            repeat=OxmlElement('w:tblHeader'); repeat.set(qn('w:val'),'true'); trpr.append(repeat)
        for idx,(cell,value) in enumerate(zip(cells,values)):
            cell.width=Inches(widths[idx]); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=cell._tc.get_or_add_tcPr()
            margin=OxmlElement('w:tcMar')
            for side, val in [('top','85'),('bottom','85'),('left','100'),('right','100')]:
                e=OxmlElement('w:'+side); e.set(qn('w:w'),val); e.set(qn('w:type'),'dxa'); margin.append(e)
            tcpr.append(margin)
            if rowno==0:
                shade=OxmlElement('w:shd'); shade.set(qn('w:fill'),'DBE5F1'); tcpr.append(shade)
            p=cell.paragraphs[0]; p.paragraph_format.line_spacing=1.15
            p.paragraph_format.space_before=Pt(0); p.paragraph_format.space_after=Pt(0)
            if n==4 and idx==0: p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            inline(p,value,9.8,rowno==0)
    after=doc.add_paragraph(); after.paragraph_format.space_after=Pt(2); after.paragraph_format.space_before=Pt(0)


def build(path):
    lines=path.read_text(encoding='utf-8').splitlines()
    doc=Document(); setup(doc)
    i=0; in_code=False
    while i<len(lines):
        line=lines[i]
        if line.startswith('```'):
            i+=1
            while i<len(lines) and not lines[i].startswith('```'):
                p=doc.add_paragraph()
                p.paragraph_format.space_after=Pt(1)
                p.paragraph_format.line_spacing=1.1
                p.paragraph_format.left_indent=Inches(.12)
                font_for(p.add_run(lines[i]),9,False,True)
                i+=1
            i+=1; continue
        if not line.strip(): i+=1; continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                cells=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',c.replace(' ','')) for c in cells): rows.append(cells)
                i+=1
            table(doc,rows); continue
        m=re.match(r'^(#{1,4})\s+(.+)',line)
        if m:
            depth=len(m[1]); title=m[2]
            # Heading labels retain the original numbering, with space separators.
            title=re.sub(r'(?<=\d)\.(?=\d)', ' ', title)
            title=title.replace('：',' ').replace(':',' ').replace('与','与')
            style='Title' if depth==1 else f'Heading {depth-1}'
            p=doc.add_paragraph(style=style)
            font_for(p.add_run(title), {1:23,2:16,3:12.5,4:11.5}[depth],True)
            if depth==1: doc.core_properties.title=title
            i+=1; continue
        m=re.match(r'^\s*(\d+\.|[-*])\s+(.+)',line)
        if m:
            p=doc.add_paragraph()
            p.paragraph_format.left_indent=Inches(.18)
            p.paragraph_format.first_line_indent=Inches(-.18)
            prefix=(m[1]+' ') if m[1][0].isdigit() else '• '
            inline(p,prefix+m[2]); i+=1; continue
        if line.strip() in ('---','***'): i+=1; continue
        paragraph=[line]
        i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||```|\s*(?:\d+\.|[-*])\s+)',lines[i]):
            paragraph.append(lines[i]); i+=1
        p=doc.add_paragraph(); inline(p,' '.join(paragraph))
    target=path.with_suffix('.docx')
    doc.save(target)
    print(f'{target}: {len(doc.paragraphs)} paragraphs, {len(doc.tables)} tables')


if __name__=='__main__':
    names=sys.argv[1:] or ['PROJECT_PROPOSAL','IMPLEMENTATION_PLAN']
    for name in names:
        build(PACKAGE/'docs'/f'{name}.md')
