# -*- coding: utf-8 -*-
"""Surgically add the 5 front-matter sections into MỤC LỤC (TOC1 bold + dot leader)
inside the user's edited .docx without overwriting any of the user's manual edits.
Also fixes header tab alignment if 'gym' and 'Đỗ' touch without a right tab stop.
"""
import shutil
import zipfile
from pathlib import Path
from lxml import etree

SRC_DOCX = Path(r"C:\Users\Admin\.gemini\antigravity\brain\70611ae1-d716-48a4-a17e-5772927807e5\.user_uploaded\media_1798119644627_7c862460.docx")
OUT_DOCX = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym\2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_v4.docx")
TMP_DOCX = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym\2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.tmp.docx")

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"

FRONT_TITLES = {
    "LỜI CẢM ƠN",
    "NHẬN XÉT CỦA GIẢNG VIÊN",
    "DANH MỤC HÌNH ẢNH",
    "DANH MỤC BẢNG BIỂU",
    "DANH MỤC TỪ VIẾT TẮT",
}


def ensure_child(parent, tag):
    el = parent.find(f"{W}{tag}")
    if el is None:
        el = etree.SubElement(parent, f"{W}{tag}")
    return el


def patch_document_xml(xml_bytes: bytes) -> bytes:
    root = etree.fromstring(xml_bytes)
    found = []
    # Scan only top-level body paragraphs before the main body
    for p in root.xpath("//w:body/w:p", namespaces={"w": W_NS}):
        txt = "".join(p.xpath(".//w:t/text()", namespaces={"w": W_NS})).strip()
        if txt in FRONT_TITLES:
            pPr = p.find(f"{W}pPr")
            if pPr is None:
                pPr = etree.Element(f"{W}pPr")
                p.insert(0, pPr)
            # Remove any existing outlineLvl, set to 0 (Level 1 in TOC)
            for old in pPr.findall(f"{W}outlineLvl"):
                pPr.remove(old)
            ol = etree.SubElement(pPr, f"{W}outlineLvl")
            ol.set(f"{W}val", "0")
            found.append(txt)
    print("Added outlineLvl=0 to front-matter titles:", found)
    assert set(found) == FRONT_TITLES, f"Missing front-matter titles: {FRONT_TITLES - set(found)}"

    # Convert standalone hard page-break paragraphs into pageBreakBefore on the next paragraph
    # and strip empty spacer paragraphs immediately preceding them to eliminate blank pages.
    body = root.find(f"{W}body")
    children = list(body)
    removed_breaks = 0
    removed_spacers = 0

    def is_empty_spacer(el):
        if el.tag != f"{W}p":
            return False
        if el.xpath(".//w:t[string-length(normalize-space(.))>0]", namespaces={"w": W_NS}):
            return False
        if el.xpath(".//w:drawing | .//w:pict | .//w:object | .//w:sectPr | .//w:bookmarkStart | .//w:br | .//w:fldChar | .//w:instrText", namespaces={"w": W_NS}):
            return False
        return True

    def is_standalone_page_break(el):
        if el.tag != f"{W}p":
            return False
        if not el.xpath(".//w:br[@w:type='page']", namespaces={"w": W_NS}):
            return False
        if el.xpath(".//w:t[string-length(normalize-space(.))>0]", namespaces={"w": W_NS}):
            return False
        if el.xpath(".//w:drawing | .//w:pict | .//w:object | .//w:sectPr | .//w:bookmarkStart | .//w:fldChar | .//w:instrText", namespaces={"w": W_NS}):
            return False
        return True

    for idx, el in enumerate(children):
        if el.getparent() is None:
            continue
        if is_standalone_page_break(el):
            # Find next paragraph sibling
            nxt = el.getnext()
            while nxt is not None and nxt.tag == f"{W}p" and is_empty_spacer(nxt):
                to_del = nxt
                nxt = nxt.getnext()
                body.remove(to_del)
                removed_spacers += 1
            if nxt is not None and nxt.tag == f"{W}p":
                pPr = ensure_child(nxt, "pPr")
                ensure_child(pPr, "pageBreakBefore")
                # Remove empty spacer immediately before the break (e.g., after a table/callout)
                prev = el.getprevious()
                while prev is not None and is_empty_spacer(prev):
                    p_del = prev
                    prev = prev.getprevious()
                    body.remove(p_del)
                    removed_spacers += 1
                body.remove(el)
                removed_breaks += 1
    print(f"Converted {removed_breaks} standalone hard page breaks to pageBreakBefore; removed {removed_spacers} empty spacers.")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def patch_styles_xml(xml_bytes: bytes) -> bytes:
    root = etree.fromstring(xml_bytes)
    toc1 = None
    for s in root.xpath("//w:style[@w:styleId='TOC1']", namespaces={"w": W_NS}):
        toc1 = s
        break
    if toc1 is None:
        raise RuntimeError("Style TOC1 not found in word/styles.xml")

    # Configure TOC1 paragraph properties: spacing + right-aligned dot-leader tab at 16.0 cm (9072 dxa)
    pPr = ensure_child(toc1, "pPr")
    spacing = ensure_child(pPr, "spacing")
    spacing.set(f"{W}before", "100")
    spacing.set(f"{W}after", "80")
    spacing.set(f"{W}line", "300")
    spacing.set(f"{W}lineRule", "auto")

    for old in pPr.findall(f"{W}tabs"):
        pPr.remove(old)
    tabs = etree.SubElement(pPr, f"{W}tabs")
    tab = etree.SubElement(tabs, f"{W}tab")
    tab.set(f"{W}val", "right")
    tab.set(f"{W}leader", "dot")
    tab.set(f"{W}pos", "9072")

    # Configure TOC1 run properties: Times New Roman 13pt Bold Black
    rPr = ensure_child(toc1, "rPr")
    rFonts = ensure_child(rPr, "rFonts")
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(f"{W}{attr}", "Times New Roman")
    # Remove theme font overrides if present
    for attr in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
        if f"{W}{attr}" in rFonts.attrib:
            del rFonts.attrib[f"{W}{attr}"]

    ensure_child(rPr, "b")
    ensure_child(rPr, "bCs")
    sz = ensure_child(rPr, "sz")
    sz.set(f"{W}val", "26")  # 13pt
    szCs = ensure_child(rPr, "szCs")
    szCs.set(f"{W}val", "26")
    color = ensure_child(rPr, "color")
    color.set(f"{W}val", "000000")

    print("Patched TOC1 style: Times New Roman 13pt Bold Black, dot-leader tab at 9072 dxa (16.0 cm)")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def patch_header_xml(name: str, xml_bytes: bytes) -> bytes:
    root = etree.fromstring(xml_bytes)
    changed = False
    for p in root.xpath("//w:p", namespaces={"w": W_NS}):
        full = "".join(p.xpath(".//w:t/text()", namespaces={"w": W_NS}))
        if "phòng gym" in full and "Đỗ Phú Phi" in full:
            pPr = ensure_child(p, "pPr")
            for old in pPr.findall(f"{W}tabs"):
                pPr.remove(old)
            tabs = etree.SubElement(pPr, f"{W}tabs")
            tab = etree.SubElement(tabs, f"{W}tab")
            tab.set(f"{W}val", "right")
            tab.set(f"{W}pos", "9072")

            # Ensure there is a <w:tab/> run between left text and right text
            has_run_tab = bool(p.xpath("./w:r/w:tab", namespaces={"w": W_NS}))
            if not has_run_tab:
                for r in p.findall(f"{W}r"):
                    rt = "".join(r.xpath(".//w:t/text()", namespaces={"w": W_NS}))
                    if "Đỗ Phú Phi" in rt:
                        idx = list(p).index(r)
                        tab_r = etree.Element(f"{W}r")
                        etree.SubElement(tab_r, f"{W}tab")
                        p.insert(idx, tab_r)
                        changed = True
                        break
            else:
                changed = True
            print(f"Ensured right-aligned tab stop in {name} (has_run_tab={has_run_tab}, changed={changed})")
    if changed:
        return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    return xml_bytes


def main():
    assert SRC_DOCX.exists(), f"Source docx not found: {SRC_DOCX}"
    with zipfile.ZipFile(SRC_DOCX, "r") as zin, zipfile.ZipFile(TMP_DOCX, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                data = patch_document_xml(data)
            elif item.filename == "word/styles.xml":
                data = patch_styles_xml(data)
            elif item.filename.startswith("word/header") and item.filename.endswith(".xml"):
                data = patch_header_xml(item.filename, data)
            zout.writestr(item, data)
    shutil.move(str(TMP_DOCX), str(OUT_DOCX))
    print(f"Saved patched DOCX: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
