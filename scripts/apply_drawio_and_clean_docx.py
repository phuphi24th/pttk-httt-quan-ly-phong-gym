# -*- coding: utf-8 -*-
"""Clean green styling from the Word report, fix header/footer tab alignment,
and embed all 17 crisp Draw.io exported PNG diagrams (Hình 2.1 – Hình 2.17).

Keeps Portrait A4, 1 DLA logo, 12 UI mockups (Hình 2.18–2.29), user edits
(ThS. Ngô Văn Linh, Tây Ninh), 3 TOC/LOF/LOT fields, and 15/15 Ref_k two-tier hyperlinks.
"""
import copy
import re
import zipfile
from pathlib import Path
from lxml import etree
from PIL import Image

ROOT = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym")
PNG_DIR = ROOT / "assets" / "diagrams_drawio"
SRC_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_v4.docx"
OUT_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_Final.docx"

DIAGRAM_MAP = {
    "Hình 2.1:": "hinh_2_1_bfd.png",
    "Hình 2.2:": "hinh_2_2_dfd_context.png",
    "Hình 2.3:": "hinh_2_3_dfd_level0.png",
    "Hình 2.4:": "hinh_2_4_dfd_level1_dangky.png",
    "Hình 2.5:": "hinh_2_5_dfd_level1_checkin.png",
    "Hình 2.6:": "hinh_2_6_dfd_level1_datlop.png",
    "Hình 2.7:": "hinh_2_7_erd.png",
    "Hình 2.8:": "hinh_2_8_uc_overview.png",
    "Hình 2.9:": "hinh_2_9_uc_goitap.png",
    "Hình 2.10:": "hinh_2_10_uc_vanhanh.png",
    "Hình 2.11:": "hinh_2_11_uc_quantri.png",
    "Hình 2.12:": "hinh_2_12_activity_checkin.png",
    "Hình 2.13:": "hinh_2_13_activity_giahan.png",
    "Hình 2.14:": "hinh_2_14_sequence_datlop.png",
    "Hình 2.15:": "hinh_2_15_class_diagram.png",
    "Hình 2.16:": "hinh_2_16_state_goitap.png",
    "Hình 2.17:": "hinh_2_17_db_schema.png",
}

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
HYP_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
W = f"{{{W_NS}}}"
A = f"{{{A_NS}}}"
WP = f"{{{WP_NS}}}"
R = f"{{{R_NS}}}"
NS = {"w": W_NS, "a": A_NS, "wp": WP_NS}

COLOR_MAP = {
    "E8F5EE": "EBF3FA",  # Table header green tint -> academic pale navy-blue
    "FAFDFB": "F8FAFC",  # Subtle green-white -> clean slate
    "F0FDF4": "F8FAFC",  # Callout green bg -> clean slate (callouts themselves unwrapped!)
    "ECFDF5": "EBF3FA",
    "D1FAE5": "EBF3FA",
    "012D1D": "1E3A5F",  # Dark green text -> academic navy
    "059669": "1E3A5F",  # Emerald accent/border -> academic navy
}

MAX_W_EMU = int(15.8 * 360000)   # 15.8 cm (fits cleanly inside 16.0 cm Portrait A4 text width)
MAX_H_EMU = int(20.0 * 360000)   # 20.0 cm max height so diagram + caption stay on 1 page


def recolor_xml_element(root):
    changed = 0
    for el in root.iter():
        for attr in (f"{W}fill", f"{W}val", f"{W}color"):
            val = el.get(attr)
            if val and val.upper() in COLOR_MAP:
                el.set(attr, COLOR_MAP[val.upper()])
                changed += 1
    return changed


def unwrap_green_callouts(doc_xml) -> int:
    """Convert 1x1 #F0FDF4 callout box tables into clean normal body paragraphs."""
    body = doc_xml.find(f"{W}body")
    removed = 0
    for tbl in list(body.findall(f"{W}tbl")):
        rows = tbl.findall(f"{W}tr")
        if len(rows) != 1:
            continue
        cells = rows[0].findall(f"{W}tc")
        if len(cells) != 1:
            continue
        shds = {s.get(f"{W}fill", "").upper() for s in tbl.xpath(".//w:shd", namespaces=NS)}
        if not shds.intersection({"F0FDF4", "ECFDF5", "E8F5EE", "D1FAE5"}):
            continue

        ps = cells[0].findall(f"{W}p")
        new_ps = []
        for idx, p in enumerate(ps):
            np = etree.Element(f"{W}p")
            pPr = etree.SubElement(np, f"{W}pPr")
            sp = etree.SubElement(pPr, f"{W}spacing")
            if idx == 0:
                sp.set(f"{W}before", "120")
                sp.set(f"{W}after", "60")
                sp.set(f"{W}line", "320")
                sp.set(f"{W}lineRule", "auto")
                etree.SubElement(pPr, f"{W}keepNext")
                jc = etree.SubElement(pPr, f"{W}jc")
                jc.set(f"{W}val", "left")
            else:
                sp.set(f"{W}before", "0")
                sp.set(f"{W}after", "120")
                sp.set(f"{W}line", "360")
                sp.set(f"{W}lineRule", "auto")
                ind = etree.SubElement(pPr, f"{W}ind")
                ind.set(f"{W}firstLine", "567")  # 1.0 cm academic paragraph indent
                jc = etree.SubElement(pPr, f"{W}jc")
                jc.set(f"{W}val", "both")

            # Copy all inline runs cleanly, enforcing Times New Roman 13pt (26 half-pt)
            for child in p:
                if child.tag == f"{W}pPr":
                    continue
                c_copy = copy.deepcopy(child)
                if c_copy.tag == f"{W}r":
                    rPr = c_copy.find(f"{W}rPr")
                    if rPr is None:
                        rPr = etree.Element(f"{W}rPr")
                        c_copy.insert(0, rPr)
                    rFonts = rPr.find(f"{W}rFonts")
                    if rFonts is None:
                        rFonts = etree.SubElement(rPr, f"{W}rFonts")
                    for fa in ("ascii", "hAnsi", "cs", "eastAsia"):
                        # Preserve Consolas / Courier New for inline code identifiers like ma_dk
                        cur_ascii = rFonts.get(f"{W}ascii", "")
                        if cur_ascii.lower() not in ("consolas", "courier new"):
                            rFonts.set(f"{W}{fa}", "Times New Roman")
                    if idx == 0:
                        if rPr.find(f"{W}b") is None:
                            etree.SubElement(rPr, f"{W}b")
                        col = rPr.find(f"{W}color")
                        if col is None:
                            col = etree.SubElement(rPr, f"{W}color")
                        col.set(f"{W}val", "1E3A5F")
                    else:
                        col = rPr.find(f"{W}color")
                        if col is not None and col.get(f"{W}val", "").upper() in ("012D1D", "059669"):
                            col.set(f"{W}val", "1E3A5F")
                    sz = rPr.find(f"{W}sz")
                    if sz is None:
                        sz = etree.SubElement(rPr, f"{W}sz")
                    sz_val = "24" if (rFonts.get(f"{W}ascii", "").lower() in ("consolas", "courier new")) else "26"
                    sz.set(f"{W}val", sz_val)
                    szCs = rPr.find(f"{W}szCs")
                    if szCs is None:
                        szCs = etree.SubElement(rPr, f"{W}szCs")
                    szCs.set(f"{W}val", sz_val)
                np.append(c_copy)
            new_ps.append(np)

        # Replace table with clean paragraphs in-place
        pos = list(body).index(tbl)
        body.remove(tbl)
        for off, np in enumerate(new_ps):
            body.insert(pos + off, np)
        removed += 1
        title_txt = "".join(ps[0].xpath(".//w:t/text()", namespaces=NS)) if ps else ""
        print(f"  Unwrapped green callout box -> clean paragraphs: {title_txt!r}")
    return removed


def fix_header_footer_tabs(xml_root, is_header: bool):
    """Replace fragile single-tab alignment with a clean 1x2 borderless full-width table (9072 twips)."""
    for p in xml_root.findall(f"{W}p"):
        runs = p.findall(f"{W}r")
        tab_idx = None
        for i, r in enumerate(runs):
            if r.find(f"{W}tab") is not None:
                tab_idx = i
                break
        if tab_idx is None:
            continue
        left_runs = [copy.deepcopy(r) for r in runs[:tab_idx]]
        right_runs = [copy.deepcopy(r) for r in runs[tab_idx + 1:]]

        tbl = etree.Element(f"{W}tbl")
        tblPr = etree.SubElement(tbl, f"{W}tblPr")
        tblW = etree.SubElement(tblPr, f"{W}tblW")
        tblW.set(f"{W}w", "9072"); tblW.set(f"{W}type", "dxa")
        tblBorders = etree.SubElement(tblPr, f"{W}tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            b = etree.SubElement(tblBorders, f"{W}{side}")
            if (is_header and side == "bottom") or (not is_header and side == "top"):
                b.set(f"{W}val", "single"); b.set(f"{W}sz", "4"); b.set(f"{W}space", "0"); b.set(f"{W}color", "94A3B8")
            else:
                b.set(f"{W}val", "none")
        tblCellMar = etree.SubElement(tblPr, f"{W}tblCellMar")
        for side, v in (("top", "20"), ("bottom", "40" if is_header else "20"), ("left", "0"), ("right", "0")):
            m = etree.SubElement(tblCellMar, f"{W}{side}")
            m.set(f"{W}w", v); m.set(f"{W}type", "dxa")
        tblLayout = etree.SubElement(tblPr, f"{W}tblLayout")
        tblLayout.set(f"{W}type", "fixed")

        tblGrid = etree.SubElement(tbl, f"{W}tblGrid")
        for cw in ("6072", "3000"):
            gc = etree.SubElement(tblGrid, f"{W}gridCol")
            gc.set(f"{W}w", cw)

        tr = etree.SubElement(tbl, f"{W}tr")
        for cw, jc_val, rlist in (("6072", "left", left_runs), ("3000", "right", right_runs)):
            tc = etree.SubElement(tr, f"{W}tc")
            tcPr = etree.SubElement(tc, f"{W}tcPr")
            tcW = etree.SubElement(tcPr, f"{W}tcW")
            tcW.set(f"{W}w", cw); tcW.set(f"{W}type", "dxa")
            np = etree.SubElement(tc, f"{W}p")
            npPr = etree.SubElement(np, f"{W}pPr")
            sp = etree.SubElement(npPr, f"{W}spacing")
            sp.set(f"{W}before", "0"); sp.set(f"{W}after", "40" if is_header else "0")
            jc = etree.SubElement(npPr, f"{W}jc")
            jc.set(f"{W}val", jc_val)
            for rr in rlist:
                np.append(rr)

        pos = list(xml_root).index(p)
        xml_root.remove(p)
        xml_root.insert(pos, tbl)
        print(f"  Converted {'header' if is_header else 'footer'} to clean 2-col table (9072 dxa)")


def embed_reference_links_in_text(doc_xml, rels_xml) -> int:
    """Embed external URLs directly onto italic reference titles and left-align Ref_1..Ref_15."""
    max_id = 0
    for rel in rels_xml:
        rid = rel.get("Id", "")
        m = re.fullmatch(r"rId(\d+)", rid)
        if m:
            max_id = max(max_id, int(m.group(1)))
    next_id = max_id + 1

    rel_tag = f"{{{REL_NS}}}Relationship" if rels_xml.tag.startswith(f"{{{REL_NS}}}") else "Relationship"
    converted = 0

    for p in doc_xml.iter(f"{W}p"):
        bms = [bm.get(f"{W}name", "") for bm in p.iter(f"{W}bookmarkStart")]
        ref_bms = [name for name in bms if re.fullmatch(r"Ref_\d+", name)]
        if not ref_bms:
            continue

        # Left-align all reference paragraphs to eliminate justified stretching
        pPr = p.find(f"{W}pPr")
        if pPr is None:
            pPr = etree.Element(f"{W}pPr")
            p.insert(0, pPr)
        jc = pPr.find(f"{W}jc")
        if jc is None:
            jc = etree.SubElement(pPr, f"{W}jc")
        jc.set(f"{W}val", "left")

        # Extract external HYPERLINK field URL if present (Ref_2..Ref_15)
        url = None
        for it in p.iter(f"{W}instrText"):
            m = re.search(r'HYPERLINK\s+"(https?://[^"]+)"', it.text or "")
            if m:
                url = m.group(1)
                break
        if not url:
            continue

        children = list(p)
        title_idx = None
        title_text = ""
        for idx, ch in enumerate(children):
            if ch.tag != f"{W}r":
                continue
            rPr = ch.find(f"{W}rPr")
            if rPr is not None and rPr.find(f"{W}i") is not None:
                txt = "".join(t.text or "" for t in ch.findall(f"{W}t")).strip()
                if txt:
                    title_idx = idx
                    title_text = txt
                    break
        assert title_idx is not None, f"Could not find italic title run in {ref_bms[0]}"

        # Remove italic title, ', truy cập tại: ', and field-code URL runs
        for ch in children[title_idx:]:
            p.remove(ch)

        # Register external hyperlink relationship
        rid = f"rId{next_id}"
        next_id += 1
        rel_el = etree.SubElement(rels_xml, rel_tag)
        rel_el.set("Id", rid)
        rel_el.set("Type", HYP_REL_TYPE)
        rel_el.set("Target", url)
        rel_el.set("TargetMode", "External")

        # Build blue underlined italic clickable title hyperlink
        hyp = etree.SubElement(p, f"{W}hyperlink")
        hyp.set(f"{R}id", rid)
        hyp.set(f"{W}history", "1")
        hr = etree.SubElement(hyp, f"{W}r")
        hrPr = etree.SubElement(hr, f"{W}rPr")
        hrFonts = etree.SubElement(hrPr, f"{W}rFonts")
        for fa in ("ascii", "hAnsi", "eastAsia", "cs"):
            hrFonts.set(f"{W}{fa}", "Times New Roman")
        etree.SubElement(hrPr, f"{W}i")
        hcol = etree.SubElement(hrPr, f"{W}color")
        hcol.set(f"{W}val", "0563C1")
        hsz = etree.SubElement(hrPr, f"{W}sz")
        hsz.set(f"{W}val", "25")
        hszCs = etree.SubElement(hrPr, f"{W}szCs")
        hszCs.set(f"{W}val", "25")
        hu = etree.SubElement(hrPr, f"{W}u")
        hu.set(f"{W}val", "single")
        ht = etree.SubElement(hr, f"{W}t")
        ht.text = title_text

        # Trailing black period outside hyperlink
        pr = etree.SubElement(p, f"{W}r")
        prPr = etree.SubElement(pr, f"{W}rPr")
        prFonts = etree.SubElement(prPr, f"{W}rFonts")
        for fa in ("ascii", "hAnsi", "eastAsia", "cs"):
            prFonts.set(f"{W}{fa}", "Times New Roman")
        psz = etree.SubElement(prPr, f"{W}sz")
        psz.set(f"{W}val", "25")
        pszCs = etree.SubElement(prPr, f"{W}szCs")
        pszCs.set(f"{W}val", "25")
        pt = etree.SubElement(pr, f"{W}t")
        pt.text = "."

        converted += 1
        print(f"  Embedded link {ref_bms[0]:6s} -> {title_text[:55]}...")

    assert converted == 14, f"Expected 14 embedded external links, got {converted}"
    return converted


def main():
    assert SRC_DOCX.exists(), f"Missing source: {SRC_DOCX}"
    for k, fn in DIAGRAM_MAP.items():
        fp = PNG_DIR / fn
        assert fp.exists(), f"Missing Draw.io PNG: {fp}"

    with zipfile.ZipFile(SRC_DOCX, "r") as zin:
        doc_xml = etree.fromstring(zin.read("word/document.xml"))
        rels_xml = etree.fromstring(zin.read("word/_rels/document.xml.rels"))
        rel_map = {el.get("Id"): el.get("Target") for el in rels_xml}

        # 1. Unwrap the 2 green callout boxes
        n_unwrapped = unwrap_green_callouts(doc_xml)
        assert n_unwrapped == 2, f"Expected 2 green callout boxes, unwrapped {n_unwrapped}"

        # 2. Swap all 17 diagram PNGs + resize extents proportionally
        ps = doc_xml.xpath("//w:body/w:p", namespaces=NS)
        media_replacements = {}  # zip_path -> bytes
        swapped = 0
        for i in range(1, len(ps)):
            cap_text = "".join(ps[i].xpath(".//w:t/text()", namespaces=NS)).strip()
            matched_key = next((k for k in DIAGRAM_MAP if cap_text.startswith(k)), None)
            if not matched_key:
                continue
            prev = ps[i - 1]
            blips = prev.xpath(".//*[local-name()='blip']/@*[local-name()='embed']")
            exts = prev.xpath(".//*[local-name()='extent']")
            if not blips or not exts:
                continue
            rid = blips[0]
            target = rel_map.get(rid)
            if not target:
                continue
            png_path = PNG_DIR / DIAGRAM_MAP[matched_key]
            png_bytes = png_path.read_bytes()
            with Image.open(png_path) as im:
                pw, ph = im.size
            cx = MAX_W_EMU
            cy = int(round(cx * ph / pw))
            if cy > MAX_H_EMU:
                cy = MAX_H_EMU
                cx = int(round(cy * pw / ph))

            for ex in prev.xpath(".//wp:extent", namespaces=NS):
                ex.set("cx", str(cx)); ex.set("cy", str(cy))
            for ex in prev.xpath(".//a:xfrm/a:ext", namespaces=NS):
                ex.set("cx", str(cx)); ex.set("cy", str(cy))

            zip_media_path = "word/" + target.lstrip("/")
            media_replacements[zip_media_path] = png_bytes
            swapped += 1
            print(f"  OK {matched_key:11s} -> {DIAGRAM_MAP[matched_key]:32s} | {pw}x{ph} -> {cx/360000:.2f}x{cy/360000:.2f} cm | {len(png_bytes):,} B")

        assert swapped == 17, f"Expected 17 swapped diagrams, got {swapped}"

        # 3. Harmonize all remaining green fills/text/borders in document.xml to academic Navy/Pale-Blue
        n_recolored = recolor_xml_element(doc_xml)
        print(f"  Recolored {n_recolored} XML color attributes (green -> Navy/Ice-Blue)")

        # 3b. Embed all 14 external reference URLs directly into italic titles & left-align Ref_1..Ref_15
        n_refs = embed_reference_links_in_text(doc_xml, rels_xml)
        print(f"  Embedded {n_refs} external reference links into anchor text (left-aligned Ref_1..Ref_15)")

        # 4. Build updated XML parts (including rels, header3.xml, footer3.xml, styles.xml)
        override_parts = {
            "word/document.xml": etree.tostring(doc_xml, xml_declaration=True, encoding="UTF-8", standalone=True),
            "word/_rels/document.xml.rels": etree.tostring(rels_xml, xml_declaration=True, encoding="UTF-8", standalone=True),
        }
        for part_name in zin.namelist():
            if re.match(r"word/(header|footer)\d+\.xml$", part_name) or part_name == "word/styles.xml":
                px = etree.fromstring(zin.read(part_name))
                rc = recolor_xml_element(px)
                if part_name == "word/header3.xml":
                    fix_header_footer_tabs(px, is_header=True)
                elif part_name == "word/footer3.xml":
                    fix_header_footer_tabs(px, is_header=False)
                override_parts[part_name] = etree.tostring(px, xml_declaration=True, encoding="UTF-8", standalone=True)
                if rc:
                    print(f"  Recolored {rc} attrs in {part_name}")

        # 5. Write final DOCX
        with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename in media_replacements:
                    zout.writestr(item, media_replacements[item.filename])
                elif item.filename in override_parts:
                    zout.writestr(item, override_parts[item.filename])
                else:
                    zout.writestr(item, zin.read(item.filename))

    print(f"\nSaved: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
