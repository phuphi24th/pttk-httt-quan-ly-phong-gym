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
MOCKUP_DIR = ROOT / "assets" / "mockups"
SRC_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_v4.docx"
OUT_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_Final_v2.docx"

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

MOCKUP_MAP = {
    "Hình 2.18:": "ui_2_5_1_dang_nhap.png",
    "Hình 2.19:": "ui_2_5_2_trang_chu.png",
    "Hình 2.20:": "ui_2_5_3_quan_ly_goi_tap.png",
    "Hình 2.21:": "ui_2_5_4_quan_ly_hoi_vien.png",
    "Hình 2.22:": "ui_2_5_5_dang_ky_thanh_toan.png",
    "Hình 2.23:": "ui_2_5_6_checkin_diem_danh.png",
    "Hình 2.24:": "ui_2_5_7_gia_han_bao_luu_dat_cho.png",
    "Hình 2.25:": "ui_2_5_8_quan_ly_vi_pham.png",
    "Hình 2.26:": "ui_2_5_9_tra_cuu.png",
    "Hình 2.27:": "ui_2_5_10_thong_ke_bao_cao.png",
    "Hình 2.28:": "ui_2_5_11_tai_khoan_phan_quyen.png",
    "Hình 2.29:": "ui_2_5_12_lop_hoc_hlv.png",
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


def _set_run_black_no_underline(r, bold=False, italic=False, sz="25", preserve_existing_bi=False):
    rPr = r.find(f"{W}rPr")
    if rPr is None:
        rPr = etree.Element(f"{W}rPr")
        r.insert(0, rPr)
    # Remove Hyperlink character style so Word/WPS cannot restore blue/underline
    rStyle = rPr.find(f"{W}rStyle")
    if rStyle is not None and (rStyle.get(f"{W}val") or "").lower() in ("hyperlink", "followedhyperlink"):
        rPr.remove(rStyle)
    rFonts = rPr.find(f"{W}rFonts")
    if rFonts is None:
        rFonts = etree.SubElement(rPr, f"{W}rFonts")
    for fa in ("ascii", "hAnsi", "eastAsia", "cs"):
        rFonts.set(f"{W}{fa}", "Times New Roman")
    if not preserve_existing_bi:
        b_el = rPr.find(f"{W}b")
        if bold and b_el is None:
            etree.SubElement(rPr, f"{W}b")
        elif not bold and b_el is not None:
            rPr.remove(b_el)
        i_el = rPr.find(f"{W}i")
        if italic and i_el is None:
            etree.SubElement(rPr, f"{W}i")
        elif not italic and i_el is not None:
            rPr.remove(i_el)
    col = rPr.find(f"{W}color")
    if col is None:
        col = etree.SubElement(rPr, f"{W}color")
    col.set(f"{W}val", "000000")
    u = rPr.find(f"{W}u")
    if u is None:
        u = etree.SubElement(rPr, f"{W}u")
    u.set(f"{W}val", "none")
    if sz is not None:
        sz_el = rPr.find(f"{W}sz")
        if sz_el is None:
            sz_el = etree.SubElement(rPr, f"{W}sz")
        sz_el.set(f"{W}val", sz)
        szCs_el = rPr.find(f"{W}szCs")
        if szCs_el is None:
            szCs_el = etree.SubElement(rPr, f"{W}szCs")
        szCs_el.set(f"{W}val", sz)


def remove_ch1_intro_paragraph(doc_xml) -> int:
    """Remove the intro paragraph immediately under CHƯƠNG 1. CƠ SỞ LÝ THUYẾT (Image 1)."""
    body = doc_xml.find(f"{W}body")
    removed = 0
    for p in list(body.findall(f"{W}p")):
        txt = "".join(t.text or "" for t in p.iter(f"{W}t")).strip()
        if txt.startswith("Trước khi đi vào phân tích bài toán cụ thể của phòng tập FitCore Gym & Fitness"):
            body.remove(p)
            removed += 1
            print(f"  Removed Ch1 intro paragraph: {txt[:65]}...")
    assert removed == 1, f"Expected to remove 1 Ch1 intro paragraph, removed {removed}"
    return removed


def style_body_internal_ref_links_black(doc_xml) -> int:
    """Keep all body [k] -> Ref_k internal hyperlinks active, black (#000000), and non-underlined."""
    styled_links = 0
    for p in doc_xml.iter(f"{W}p"):
        # Skip bibliography definition paragraphs themselves
        if any(re.fullmatch(r"Ref_\d+", bm.get(f"{W}name", "")) for bm in p.iter(f"{W}bookmarkStart")):
            continue

        # 1. Native <w:hyperlink w:anchor="Ref_k">
        for h in p.iter(f"{W}hyperlink"):
            anc = h.get(f"{W}anchor", "")
            if re.fullmatch(r"Ref_\d+", anc):
                for r in h.findall(f"{W}r"):
                    _set_run_black_no_underline(r, sz=None, preserve_existing_bi=True)
                styled_links += 1

        # 2. Field-code HYPERLINK \l "Ref_k"
        children = list(p)
        in_field = False
        is_ref_field = False
        in_display = False
        instr_buf = []
        for ch in children:
            if ch.tag != f"{W}r":
                continue
            fc = ch.find(f"{W}fldChar")
            if fc is not None:
                ftype = fc.get(f"{W}fldCharType")
                if ftype == "begin":
                    in_field = True
                    is_ref_field = False
                    in_display = False
                    instr_buf = []
                elif ftype == "separate" and in_field:
                    joined = "".join(instr_buf)
                    if re.search(r'HYPERLINK\s+\\l\s+"Ref_\d+"', joined):
                        is_ref_field = True
                        in_display = True
                elif ftype == "end" and in_field:
                    if is_ref_field:
                        _set_run_black_no_underline(ch, sz=None, preserve_existing_bi=True)
                        styled_links += 1
                    in_field = False
                    is_ref_field = False
                    in_display = False
                    instr_buf = []
                continue
            if in_field and not in_display:
                for it in ch.findall(f"{W}instrText"):
                    if it.text:
                        instr_buf.append(it.text)
            elif in_field and in_display and is_ref_field:
                _set_run_black_no_underline(ch, sz=None, preserve_existing_bi=True)

    print(f"  Styled {styled_links} body internal [k] -> Ref_k links (black #000000, no underline)")
    return styled_links


def embed_reference_links_in_text(doc_xml, rels_xml) -> int:
    """Wrap the ENTIRE line of Ref_2..Ref_15 in a single external black non-underlined hyperlink,
    sync Ref_1 to black non-underlined, left-align Ref_1..Ref_15, and update the intro note.
    """
    # Update intro paragraph right under TÀI LIỆU THAM KHẢO
    intro_updated = 0
    new_intro = (
        "Tất cả các tài liệu tham khảo dưới đây đều đã được trích dẫn tương ứng ngay trong thân bài "
        "bằng ký hiệu liên kết nội bộ [k] (nhấn Ctrl + Click vào [k] để nhảy xuống mục nguồn, "
        "nhấn trực tiếp vào dòng tài liệu tham khảo để mở trang gốc):"
    )
    for p in doc_xml.iter(f"{W}p"):
        txt = "".join(t.text or "" for t in p.iter(f"{W}t")).strip()
        if txt.startswith("Tất cả các tài liệu tham khảo dưới đây"):
            pPr = p.find(f"{W}pPr")
            for ch in list(p):
                if ch is not pPr:
                    p.remove(ch)
            rr = etree.SubElement(p, f"{W}r")
            _set_run_black_no_underline(rr, bold=False, italic=True, sz="25")
            tt = etree.SubElement(rr, f"{W}t")
            tt.text = new_intro
            intro_updated += 1
    print(f"  Updated TÀI LIỆU THAM KHẢO intro paragraph: {intro_updated}")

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
        ref_bm_el = None
        for bm in p.iter(f"{W}bookmarkStart"):
            if re.fullmatch(r"Ref_\d+", bm.get(f"{W}name", "")):
                ref_bm_el = bm
                break
        if ref_bm_el is None:
            continue
        bm_name = ref_bm_el.get(f"{W}name")
        bm_id = ref_bm_el.get(f"{W}id")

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
            # Internal reference (Ref_1): sync all runs to black #000000, no underline
            for r in p.findall(f"{W}r"):
                _set_run_black_no_underline(r, sz="25", preserve_existing_bi=True)
            print(f"  Synced internal {bm_name:6s} -> black #000000, no underline")
            continue

        # Parse [k] prefix, author/org text, and italic title from v4.docx runs
        num_text = ""
        author_text = ""
        title_text = ""
        stage = 0  # 0=num, 1=author, 2=title
        for ch in list(p):
            if ch.tag != f"{W}r":
                continue
            if ch.find(f"{W}fldChar") is not None or ch.find(f"{W}instrText") is not None:
                break
            rPr = ch.find(f"{W}rPr")
            t_txt = "".join(t.text or "" for t in ch.findall(f"{W}t"))
            if not t_txt:
                continue
            is_italic = rPr is not None and rPr.find(f"{W}i") is not None
            if stage == 0:
                num_text = t_txt
                stage = 1
            elif stage == 1 and not is_italic:
                author_text += t_txt
            elif is_italic:
                title_text += t_txt
                stage = 2
            elif stage == 2:
                # Hit ", truy cập tại: "
                break

        title_text = title_text.strip()
        assert num_text and author_text and title_text, (
            f"Incomplete parse for {bm_name}: num={num_text!r}, author={author_text!r}, title={title_text!r}"
        )

        # Clear all children except pPr
        for ch in list(p):
            if ch is not pPr:
                p.remove(ch)

        # Register external hyperlink relationship
        rid = f"rId{next_id}"
        next_id += 1
        rel_el = etree.SubElement(rels_xml, rel_tag)
        rel_el.set("Id", rid)
        rel_el.set("Type", HYP_REL_TYPE)
        rel_el.set("Target", url)
        rel_el.set("TargetMode", "External")

        # Bookmark wrapping entire hyperlinked reference line
        bm_s = etree.SubElement(p, f"{W}bookmarkStart")
        bm_s.set(f"{W}id", bm_id)
        bm_s.set(f"{W}name", bm_name)

        hyp = etree.SubElement(p, f"{W}hyperlink")
        hyp.set(f"{R}id", rid)
        hyp.set(f"{W}history", "1")

        # 4 styled black non-underlined runs inside ONE full-line hyperlink
        for txt_val, is_b, is_i, preserve_sp in (
            (num_text, True, False, True),
            (author_text, False, False, True),
            (title_text, False, True, False),
            (".", False, False, False),
        ):
            rr = etree.SubElement(hyp, f"{W}r")
            _set_run_black_no_underline(rr, bold=is_b, italic=is_i, sz="25")
            tt = etree.SubElement(rr, f"{W}t")
            if preserve_sp:
                tt.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            tt.text = txt_val

        bm_e = etree.SubElement(p, f"{W}bookmarkEnd")
        bm_e.set(f"{W}id", bm_id)

        converted += 1
        print(f"  Full-line black link {bm_name:6s} -> {num_text}{author_text[:30]}... | {title_text[:38]}...")

    assert converted == 14, f"Expected 14 full-line external links, got {converted}"
    return converted


def main():
    assert SRC_DOCX.exists(), f"Missing source: {SRC_DOCX}"
    for k, fn in DIAGRAM_MAP.items():
        fp = PNG_DIR / fn
        assert fp.exists(), f"Missing Draw.io PNG: {fp}"
    for k, fn in MOCKUP_MAP.items():
        fp = MOCKUP_DIR / fn
        assert fp.exists(), f"Missing UI mockup PNG: {fp}"

    with zipfile.ZipFile(SRC_DOCX, "r") as zin:
        doc_xml = etree.fromstring(zin.read("word/document.xml"))
        rels_xml = etree.fromstring(zin.read("word/_rels/document.xml.rels"))
        rel_map = {el.get("Id"): el.get("Target") for el in rels_xml}

        # 1. Unwrap the 2 green callout boxes
        n_unwrapped = unwrap_green_callouts(doc_xml)
        assert n_unwrapped == 2, f"Expected 2 green callout boxes, unwrapped {n_unwrapped}"

        # 1b. Remove Ch1 intro paragraph (Image 1)
        remove_ch1_intro_paragraph(doc_xml)

        # 2. Swap all 17 Draw.io PNGs + 12 fixed UI mockup PNGs
        ps = doc_xml.xpath("//w:body/w:p", namespaces=NS)
        media_replacements = {}  # zip_path -> bytes
        swapped_diagrams = 0
        swapped_mockups = 0
        all_maps = [(DIAGRAM_MAP, PNG_DIR, "diag"), (MOCKUP_MAP, MOCKUP_DIR, "ui")]
        for i in range(1, len(ps)):
            cap_text = "".join(ps[i].xpath(".//w:t/text()", namespaces=NS)).strip()
            matched = None
            for mp, fdir, kind in all_maps:
                mk = next((k for k in mp if cap_text.startswith(k)), None)
                if mk:
                    matched = (mk, mp[mk], fdir, kind)
                    break
            if not matched:
                continue
            matched_key, fname, fdir, kind = matched
            prev = ps[i - 1]
            blips = prev.xpath(".//*[local-name()='blip']/@*[local-name()='embed']")
            exts = prev.xpath(".//*[local-name()='extent']")
            if not blips or not exts:
                continue
            rid = blips[0]
            target = rel_map.get(rid)
            if not target:
                continue
            png_path = fdir / fname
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
            if kind == "diag":
                swapped_diagrams += 1
            else:
                swapped_mockups += 1
            print(f"  OK [{kind:4s}] {matched_key:11s} -> {fname:36s} | {pw}x{ph} -> {cx/360000:.2f}x{cy/360000:.2f} cm | {len(png_bytes):,} B")

        assert swapped_diagrams == 17, f"Expected 17 swapped diagrams, got {swapped_diagrams}"
        assert swapped_mockups == 12, f"Expected 12 swapped UI mockups, got {swapped_mockups}"

        # 3. Harmonize all remaining green fills/text/borders in document.xml to academic Navy/Pale-Blue
        n_recolored = recolor_xml_element(doc_xml)
        print(f"  Recolored {n_recolored} XML color attributes (green -> Navy/Ice-Blue)")

        # 3b. Style body internal [k] -> Ref_k links as black #000000, no underline
        style_body_internal_ref_links_black(doc_xml)

        # 3c. Wrap entire Ref_2..Ref_15 lines in external black non-underlined hyperlinks & left-align Ref_1..Ref_15
        n_refs = embed_reference_links_in_text(doc_xml, rels_xml)
        print(f"  Embedded {n_refs} full-line black non-underlined external reference links (left-aligned Ref_1..Ref_15)")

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
