# -*- coding: utf-8 -*-
"""OOXML helpers for academic Vietnamese Word report (matching DLA reference format)."""
import re
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.opc.constants import RELATIONSHIP_TYPE as RT

COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_NAVY = RGBColor(0x1F, 0x4E, 0x79)
COLOR_FOREST = RGBColor(0x01, 0x2D, 0x1D)
COLOR_LINK = RGBColor(0x05, 0x63, 0xC1)
COLOR_MUTED = RGBColor(0x47, 0x55, 0x69)

HEX_MINT_HDR = "E8F5EE"
HEX_ALT_ROW = "F8FAFC"
HEX_CALLOUT_BG = "F0FDF4"
HEX_CALLOUT_BORDER = "059669"
HEX_FORM_BG = "FAFDFB"
HEX_BORDER = "94A3B8"
HEX_COVER_BORDER = "1F4E79"

_bm_counter = 100
_TOKEN_RE = re.compile(r"(\{\{ref:\d+\}\}|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def set_run_font(run, name="Times New Roman", size_pt=13, bold=None, italic=None, underline=None, color=COLOR_BLACK):
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)
    rFonts.set(qn("w:eastAsia"), name)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if underline is not None:
        run.underline = underline
    if color is not None:
        run.font.color.rgb = color


def add_internal_hyperlink(paragraph, anchor: str, display_text: str, size_pt=13, bold=False):
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("w:anchor"), anchor)
    hyperlink.set(qn("w:history"), "1")
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(sz)
    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(szCs)
    col = OxmlElement("w:color")
    col.set(qn("w:val"), "0563C1")
    rPr.append(col)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    if bold:
        rPr.append(OxmlElement("w:b"))
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = display_text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def add_external_hyperlink(paragraph, url: str, display_text: str, size_pt=12.5):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(sz)
    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(szCs)
    col = OxmlElement("w:color")
    col.set(qn("w:val"), "0563C1")
    rPr.append(col)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = display_text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _append_rich_text(p, text: str, size_pt=13, color=COLOR_BLACK, base_bold=False, base_italic=False):
    parts = _TOKEN_RE.split(text)
    for part in parts:
        if not part:
            continue
        if part.startswith("{{ref:") and part.endswith("}}"):
            ref_id = part[6:-2]
            add_internal_hyperlink(p, f"Ref_{ref_id}", f"[{ref_id}]", size_pt=size_pt)
        elif part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            set_run_font(r, size_pt=size_pt, bold=True, italic=base_italic, color=color)
        elif part.startswith("*") and part.endswith("*"):
            r = p.add_run(part[1:-1])
            set_run_font(r, size_pt=size_pt, bold=base_bold, italic=True, color=color)
        elif part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1])
            set_run_font(r, name="Consolas", size_pt=max(size_pt - 1.2, 8.5), bold=base_bold, italic=base_italic, color=COLOR_NAVY)
        else:
            r = p.add_run(part)
            set_run_font(r, size_pt=size_pt, bold=base_bold, italic=base_italic, color=color)


def add_para(doc, text: str, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line_cm=1.0, space_before=0, space_after=6, line_spacing=1.5, size_pt=13, bold=False, italic=False, color=COLOR_BLACK):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if first_line_cm:
        pf.first_line_indent = Cm(first_line_cm)
    _append_rich_text(p, text, size_pt=size_pt, color=color, base_bold=bold, base_italic=italic)
    return p


def add_bullet(doc, text: str, indent_cm=0.9, space_after=3.5, size_pt=13, marker="• "):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(indent_cm)
    pf.first_line_indent = Cm(-0.45)
    pf.line_spacing = 1.45
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    rm = p.add_run(marker)
    set_run_font(rm, size_pt=size_pt, bold=True, color=COLOR_NAVY)
    _append_rich_text(p, text, size_pt=size_pt, color=COLOR_BLACK)
    return p


def add_h1(doc, text: str, page_break=True, center=True, size_pt=15.5):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(12)
    pf.line_spacing = 1.3
    pf.keep_with_next = True
    r = p.add_run(text.upper())
    set_run_font(r, size_pt=size_pt, bold=True, color=COLOR_FOREST)
    # Subtle bottom rule under major headings
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="1F4E79"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)
    return p


def add_h2(doc, text: str, space_before=12, space_after=5):
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.35
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=13.5, bold=True, color=COLOR_NAVY)
    return p


def add_h3(doc, text: str, space_before=9, space_after=4):
    p = doc.add_paragraph(style="Heading 3")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.35
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=13, bold=True, color=COLOR_BLACK)
    return p


def add_h4(doc, text: str, space_before=7, space_after=3):
    p = doc.add_paragraph(style="Heading 4")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.35
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=12.5, bold=True, italic=True, color=RGBColor(0x1E, 0x29, 0x3B))
    return p


def add_caption_table(doc, label: str):
    p = doc.add_paragraph(style="CaptionTable")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.2
    pf.keep_with_next = True
    r = p.add_run(label)
    set_run_font(r, size_pt=11.5, bold=True, italic=True, color=RGBColor(0x1E, 0x29, 0x3B))
    return p


def add_figure(doc, img_path: Path, caption: str, width_cm=15.6):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p_img.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.0
    pf.keep_with_next = True
    r_img = p_img.add_run()
    r_img.add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph(style="CaptionFigure")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cpf = p_cap.paragraph_format
    cpf.space_before = Pt(2)
    cpf.space_after = Pt(8)
    cpf.line_spacing = 1.2
    r_cap = p_cap.add_run(caption)
    set_run_font(r_cap, size_pt=11.5, bold=True, italic=True, color=RGBColor(0x1E, 0x29, 0x3B))
    return p_cap


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=75, bottom=75, left=105, right=105):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def set_table_borders(table, color=HEX_BORDER, sz="4"):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_styled_table(doc, headers, rows, col_widths_cm=None, font_size=11.0, hdr_bg=HEX_MINT_HDR, alt_bg=HEX_ALT_ROW, center_cols=None):
    center_cols = set(center_cols or [])
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, HEX_BORDER, "4")

    # Header row
    hdr_trPr = tbl.rows[0]._tr.get_or_add_trPr()
    hdr_trPr.append(OxmlElement("w:tblHeader"))
    hdr_trPr.append(OxmlElement("w:cantSplit"))
    for j, h in enumerate(headers):
        c = tbl.rows[0].cells[j]
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c, hdr_bg)
        set_cell_margins(c, top=85, bottom=85, left=100, right=100)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(str(h))
        set_run_font(r, size_pt=font_size, bold=True, color=COLOR_FOREST)

    # Data rows
    for i, row in enumerate(rows):
        trPr = tbl.rows[i + 1]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        bg = alt_bg if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            c = tbl.rows[i + 1].cells[j]
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(c, bg)
            set_cell_margins(c, top=65, bottom=65, left=95, right=95)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.18
            _append_rich_text(p, str(val), size_pt=font_size, color=COLOR_BLACK)

    if col_widths_cm:
        # Force explicit tblGrid and cell widths for Word & LibreOffice fidelity
        tblPr = tbl._tbl.tblPr
        tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="{int(sum(col_widths_cm)*567)}" w:type="dxa"/>')
        for old in tblPr.findall(qn("w:tblW")):
            tblPr.remove(old)
        tblPr.append(tblW)
        tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
        for old in tblPr.findall(qn("w:tblLayout")):
            tblPr.remove(old)
        tblPr.append(tblLayout)
        tblGrid = tbl._tbl.tblGrid
        if tblGrid is not None:
            for gc in list(tblGrid):
                tblGrid.remove(gc)
            for w in col_widths_cm:
                gc = OxmlElement("w:gridCol")
                gc.set(qn("w:w"), str(int(w * 567)))
                tblGrid.append(gc)
        for row_obj in tbl.rows:
            for j, w in enumerate(col_widths_cm):
                tcPr = row_obj.cells[j]._tc.get_or_add_tcPr()
                for old in tcPr.findall(qn("w:tcW")):
                    tcPr.remove(old)
                tcW = parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(w*567)}" w:type="dxa"/>')
                tcPr.append(tcW)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0
    return tbl


def add_callout_box(doc, title: str, lines: list[str], bg=HEX_CALLOUT_BG, border=HEX_CALLOUT_BORDER):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.cell(0, 0)
    set_cell_shading(c, bg)
    set_cell_margins(c, top=100, bottom=100, left=160, right=140)
    tcPr = c._tc.get_or_add_tcPr()
    tcBdr = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="20" w:space="0" w:color="{border}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBdr)
    p0 = c.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(3)
    p0.paragraph_format.line_spacing = 1.25
    r0 = p0.add_run(title)
    set_run_font(r0, size_pt=12, bold=True, color=COLOR_FOREST)
    for ln in lines:
        p = c.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.3
        _append_rich_text(p, ln, size_pt=11.5, color=COLOR_BLACK)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0


def add_form_box(doc, title: str, fields_rows: list[tuple[str, str]], footer_note: str = ""):
    """Visual form template matching real paper forms used at FitCore Gym."""
    tbl = doc.add_table(rows=1 + len(fields_rows) + (1 if footer_note else 0), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, "1F4E79", "6")
    # Title merged
    c_top = tbl.rows[0].cells[0].merge(tbl.rows[0].cells[1])
    set_cell_shading(c_top, "1F4E79")
    set_cell_margins(c_top, top=85, bottom=85, left=120, right=120)
    pt = c_top.paragraphs[0]
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt.paragraph_format.space_after = Pt(0)
    rt = pt.add_run(title)
    set_run_font(rt, size_pt=11.5, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    tbl.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))

    for i, (left, right) in enumerate(fields_rows):
        row = tbl.rows[i + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j, txt in enumerate((left, right)):
            c = row.cells[j]
            set_cell_shading(c, HEX_FORM_BG if i % 2 == 0 else "FFFFFF")
            set_cell_margins(c, top=60, bottom=60, left=105, right=105)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.2
            _append_rich_text(p, txt, size_pt=11.0)
            tcW = parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(8.0*567)}" w:type="dxa"/>')
            c._tc.get_or_add_tcPr().append(tcW)

    if footer_note:
        cf = tbl.rows[-1].cells[0].merge(tbl.rows[-1].cells[1])
        set_cell_shading(cf, HEX_MINT_HDR)
        set_cell_margins(cf, top=60, bottom=60, left=110, right=110)
        pf = cf.paragraphs[0]
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.paragraph_format.space_after = Pt(0)
        _append_rich_text(pf, footer_note, size_pt=10.5, base_italic=True)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(5)
    sp.paragraph_format.line_spacing = 1.0


def add_toc_field(doc, instr: str, placeholder: str):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    r1 = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r1._r.append(fld_begin)
    r2 = p.add_run()
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = f" {instr} "
    r2._r.append(instrText)
    r3 = p.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r3._r.append(fld_sep)
    r4 = p.add_run(placeholder)
    set_run_font(r4, size_pt=12, italic=True, color=COLOR_MUTED)
    r5 = p.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r5._r.append(fld_end)


def add_page_number_field(paragraph, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=11, color=COLOR_MUTED):
    paragraph.alignment = align
    r1 = paragraph.add_run()
    set_run_font(r1, size_pt=size_pt, color=color)
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    r1._r.append(b)
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = " PAGE "
    r2._r.append(it)
    r3 = paragraph.add_run()
    s = OxmlElement("w:fldChar")
    s.set(qn("w:fldCharType"), "separate")
    r3._r.append(s)
    r4 = paragraph.add_run("1")
    set_run_font(r4, size_pt=size_pt, color=color)
    r5 = paragraph.add_run()
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    r5._r.append(e)


def set_section_page_num(section, fmt="decimal", start=1):
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pgNum = parse_xml(f'<w:pgNumType {nsdecls("w")} w:fmt="{fmt}" w:start="{start}"/>')
    sectPr.append(pgNum)


def set_section_double_border(section, color=HEX_COVER_BORDER, sz="8", space="24"):
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgBorders")):
        sectPr.remove(old)
    bdr = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        f'<w:top w:val="double" w:color="{color}" w:sz="{sz}" w:space="{space}"/>'
        f'<w:left w:val="double" w:color="{color}" w:sz="{sz}" w:space="{space}"/>'
        f'<w:bottom w:val="double" w:color="{color}" w:sz="{sz}" w:space="{space}"/>'
        f'<w:right w:val="double" w:color="{color}" w:sz="{sz}" w:space="{space}"/>'
        f'</w:pgBorders>'
    )
    sectPr.append(bdr)


def clear_section_borders(section):
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgBorders")):
        sectPr.remove(old)


def configure_page_margins(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(1.2)
    section.footer_distance = Cm(1.2)


def add_reference_entry(doc, ref: dict):
    global _bm_counter
    bm_id = str(_bm_counter)
    _bm_counter += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(1.0)
    pf.first_line_indent = Cm(-1.0)
    pf.line_spacing = 1.4
    pf.space_before = Pt(0)
    pf.space_after = Pt(5.5)

    bm_start = OxmlElement("w:bookmarkStart")
    bm_start.set(qn("w:id"), bm_id)
    bm_start.set(qn("w:name"), f"Ref_{ref['id']}")
    p._p.append(bm_start)

    r_idx = p.add_run(f"[{ref['id']}] ")
    set_run_font(r_idx, size_pt=12.5, bold=True, color=COLOR_LINK)

    bm_end = OxmlElement("w:bookmarkEnd")
    bm_end.set(qn("w:id"), bm_id)
    p._p.append(bm_end)

    r_org = p.add_run(f"{ref['org']}, ")
    set_run_font(r_org, size_pt=12.5, bold=False, color=COLOR_BLACK)

    r_title = p.add_run(f"{ref['title']}")
    set_run_font(r_title, size_pt=12.5, italic=True, color=COLOR_BLACK)

    if ref["url"]:
        r_pre = p.add_run(", truy cập tại: ")
        set_run_font(r_pre, size_pt=12.5, color=COLOR_BLACK)
        add_external_hyperlink(p, ref["url"], ref["url"], size_pt=12.0)
    else:
        r_dot = p.add_run(".")
        set_run_font(r_dot, size_pt=12.5, color=COLOR_BLACK)
    return p


def init_document() -> Document:
    doc = Document()
    # Configure Normal and Heading styles
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal.font.color.rgb = COLOR_BLACK
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)

    for st_name, sz in [("Heading 1", 15.5), ("Heading 2", 13.5), ("Heading 3", 13), ("Heading 4", 12.5)]:
        st = doc.styles[st_name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(sz)
        st.font.bold = True

    # Custom caption styles for automatic LOF/LOT
    for cname in ("CaptionFigure", "CaptionTable"):
        if cname not in doc.styles:
            cs = doc.styles.add_style(cname, 1)  # WD_STYLE_TYPE.PARAGRAPH
            cs.base_style = doc.styles["Normal"]
            cs.font.name = "Times New Roman"
            cs.font.size = Pt(11.5)
            cs.font.bold = True
            cs.font.italic = True

    # Enable updateFields on open
    settings = doc.settings.element
    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    settings.append(uf)

    # Configure Section 0 (Cover)
    s0 = doc.sections[0]
    configure_page_margins(s0)
    set_section_double_border(s0, HEX_COVER_BORDER, "8", "24")
    return doc


def setup_main_header_footer(section):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    # Header: left title | right student
    hp = section.header.paragraphs[0]
    hp.text = ""
    hp.paragraph_format.space_after = Pt(2)
    r_left = hp.add_run("Phân tích và thiết kế hệ thống quản lý phòng gym")
    set_run_font(r_left, size_pt=10, italic=True, color=COLOR_MUTED)
    # Right tab stop at 16.0 cm (21 - 3 - 2 = 16cm)
    tabs = parse_xml(f'<w:tabs {nsdecls("w")}><w:tab w:val="right" w:pos="{int(16.0*567)}"/></w:tabs>')
    hp._p.get_or_add_pPr().append(tabs)
    r_tab = hp.add_run("\t")
    r_right = hp.add_run("Đỗ Phú Phi – 2452010016")
    set_run_font(r_right, size_pt=10, italic=True, color=COLOR_MUTED)
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="3" w:color="94A3B8"/></w:pBdr>')
    hp._p.get_or_add_pPr().append(pBdr)

    # Footer: top border + right page number
    fp = section.footer.paragraphs[0]
    fp.text = ""
    fp.paragraph_format.space_before = Pt(2)
    fBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="3" w:color="94A3B8"/></w:pBdr>')
    fp._p.get_or_add_pPr().append(fBdr)
    r_fl = fp.add_run("FitCore Gym & Fitness — Báo cáo PTTK HTTT\tTrang ")
    set_run_font(r_fl, size_pt=10, italic=True, color=COLOR_MUTED)
    ftabs = parse_xml(f'<w:tabs {nsdecls("w")}><w:tab w:val="right" w:pos="{int(16.0*567)}"/></w:tabs>')
    fp._p.get_or_add_pPr().append(ftabs)
    add_page_number_field(fp, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=10, color=COLOR_MUTED)
