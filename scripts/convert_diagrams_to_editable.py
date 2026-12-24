# -*- coding: utf-8 -*-
"""Convert all 17 diagram PNGs (Hình 2.1 – Hình 2.17) inside the cleaned Word report
into 100% native editable Microsoft Word Inline Drawing Canvases (<wpc:wpc>) with:
  1. Unified single-shape nodes (<wps:wsp>, NO txBox="1" on AutoShapes, NO split headers)
     so dragging any box moves title + body intact and never shrinks header badges in Word 2021.
  2. True glued OOXML dynamic connectors (<wps:cNvCnPr><a:stCxn .../><a:endCxn .../></wps:cNvCnPr>)
     using preset connector geometries (straightConnector1, bentConnector2/3/5, curvedConnector2/3)
     so dragging any box automatically stretches/reroutes all attached lines without detaching.
  3. Proper text wrapping inside legend/note pills so no text overflows in MS Word 2021.

Keeps DLA logo, all 12 UI mockup PNGs (Hình 2.18–2.29), user edits (ThS. Ngô Văn Linh, Tây Ninh),
TOC/LOF/LOT fields, and two-tier Ref_k hyperlinks intact.
"""
import math
import re
import zipfile
from pathlib import Path
from lxml import etree

ROOT = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym")
HTML_DIR = ROOT / "assets" / "html_tmp"
SRC_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_v4.docx"
OUT_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_Connected.docx"

DIAGRAM_MAP = {
    "Hình 2.1:": "hinh_2_1_bfd.html",
    "Hình 2.2:": "hinh_2_2_dfd_context.html",
    "Hình 2.3:": "hinh_2_3_dfd_level0.html",
    "Hình 2.4:": "hinh_2_4_dfd_level1_dangky.html",
    "Hình 2.5:": "hinh_2_5_dfd_level1_checkin.html",
    "Hình 2.6:": "hinh_2_6_dfd_level1_datlop.html",
    "Hình 2.7:": "hinh_2_7_erd.html",
    "Hình 2.8:": "hinh_2_8_uc_overview.html",
    "Hình 2.9:": "hinh_2_9_uc_goitap.html",
    "Hình 2.10:": "hinh_2_10_uc_vanhanh.html",
    "Hình 2.11:": "hinh_2_11_uc_quantri.html",
    "Hình 2.12:": "hinh_2_12_activity_checkin.html",
    "Hình 2.13:": "hinh_2_13_activity_giahan.html",
    "Hình 2.14:": "hinh_2_14_sequence_datlop.html",
    "Hình 2.15:": "hinh_2_15_class_diagram.html",
    "Hình 2.16:": "hinh_2_16_state_goitap.html",
    "Hình 2.17:": "hinh_2_17_db_schema.html",
}

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
WPC_NS = "http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas"
WPS_NS = "http://schemas.microsoft.com/office/word/2010/wordprocessingShape"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
SVG_NS = "http://www.w3.org/2000/svg"

W = f"{{{W_NS}}}"
A = f"{{{A_NS}}}"
WP = f"{{{WP_NS}}}"
WPC = f"{{{WPC_NS}}}"
WPS = f"{{{WPS_NS}}}"
MC = f"{{{MC_NS}}}"

_id_counter = 5000


def next_id() -> str:
    global _id_counter
    _id_counter += 1
    return str(_id_counter)


def local_tag(el) -> str:
    t = el.tag
    if not isinstance(t, str):
        return ""
    return t.split("}")[-1] if "}" in t else t


def norm_hex(color: str | None, default: str | None = None) -> str | None:
    if not color:
        return default
    c = color.strip()
    if c.lower() in ("none", "transparent", ""):
        return None
    if c.startswith("#"):
        h = c[1:]
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        if len(h) == 6:
            return h.upper()
    named = {
        "white": "FFFFFF",
        "black": "000000",
        "red": "DC2626",
        "blue": "1F4E79",
        "green": "059669",
    }
    return named.get(c.lower(), default)


def fnum(val: str | None, default: float = 0.0) -> float:
    if val is None:
        return default
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)", str(val))
    return float(m.group(1)) if m else default


def parse_translate(tr: str | None) -> tuple[float, float]:
    if not tr:
        return 0.0, 0.0
    m = re.search(r"translate\(\s*([+-]?\d+(?:\.\d+)?)\s*(?:,\s*|\s+)([+-]?\d+(?:\.\d+)?)\s*\)", tr)
    if m:
        return float(m.group(1)), float(m.group(2))
    m2 = re.search(r"translate\(\s*([+-]?\d+(?:\.\d+)?)\s*\)", tr)
    if m2:
        return float(m2.group(1)), 0.0
    return 0.0, 0.0


def clean_text(s: str | None) -> str:
    if not s:
        return ""
    return s.replace("&amp;", "&")


def parse_path_tokens(d: str) -> list[str]:
    return re.findall(r"[MLQTCSHVZmlqtcshvz]|[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", d)


def parse_svg_path(d: str, ox: float = 0.0, oy: float = 0.0):
    toks = parse_path_tokens(d)
    i = 0
    cmds = []
    cur_x = cur_y = start_x = start_y = 0.0
    closed = False
    active = None
    has_curve = False
    while i < len(toks):
        tok = toks[i]
        if tok.isalpha():
            active = tok
            i += 1
        if active == "M":
            x, y = float(toks[i]), float(toks[i + 1])
            i += 2
            cur_x, cur_y = x, y
            start_x, start_y = x, y
            cmds.append(("M", cur_x + ox, cur_y + oy))
            active = "L"
        elif active == "L":
            x, y = float(toks[i]), float(toks[i + 1])
            i += 2
            cur_x, cur_y = x, y
            cmds.append(("L", cur_x + ox, cur_y + oy))
        elif active == "H":
            x = float(toks[i])
            i += 1
            cur_x = x
            cmds.append(("L", cur_x + ox, cur_y + oy))
        elif active == "V":
            y = float(toks[i])
            i += 1
            cur_y = y
            cmds.append(("L", cur_x + ox, cur_y + oy))
        elif active == "Q":
            cx, cy = float(toks[i]), float(toks[i + 1])
            x, y = float(toks[i + 2]), float(toks[i + 3])
            i += 4
            has_curve = True
            c1x = cur_x + (2.0 / 3.0) * (cx - cur_x)
            c1y = cur_y + (2.0 / 3.0) * (cy - cur_y)
            c2x = x + (2.0 / 3.0) * (cx - x)
            c2y = y + (2.0 / 3.0) * (cy - y)
            cmds.append(("C", c1x + ox, c1y + oy, c2x + ox, c2y + oy, x + ox, y + oy))
            cur_x, cur_y = x, y
        elif active == "C":
            c1x, c1y = float(toks[i]), float(toks[i + 1])
            c2x, c2y = float(toks[i + 2]), float(toks[i + 3])
            x, y = float(toks[i + 4]), float(toks[i + 5])
            i += 6
            has_curve = True
            cmds.append(("C", c1x + ox, c1y + oy, c2x + ox, c2y + oy, x + ox, y + oy))
            cur_x, cur_y = x, y
        elif active in ("Z", "z"):
            cmds.append(("Z",))
            closed = True
            cur_x, cur_y = start_x, start_y
            active = None
        else:
            i += 1
    return cmds, closed, has_curve


def cmds_points(cmds) -> list[tuple[float, float]]:
    pts = []
    for c in cmds:
        if c[0] in ("M", "L"):
            pts.append((c[1], c[2]))
        elif c[0] == "C":
            pts.append((c[1], c[2]))
            pts.append((c[3], c[4]))
            pts.append((c[5], c[6]))
    return pts


def sample_bbox(cmds):
    xs, ys = [], []
    px = py = 0.0
    for c in cmds:
        op = c[0]
        if op in ("M", "L"):
            px, py = c[1], c[2]
            xs.append(px)
            ys.append(py)
        elif op == "C":
            _, c1x, c1y, c2x, c2y, x3, y3 = c
            for k in range(11):
                t = k / 10.0
                mt = 1.0 - t
                bx = mt**3 * px + 3 * mt**2 * t * c1x + 3 * mt * t**2 * c2x + t**3 * x3
                by = mt**3 * py + 3 * mt**2 * t * c1y + 3 * mt * t**2 * c2y + t**3 * y3
                xs.append(bx)
                ys.append(by)
            px, py = x3, y3
    if not xs:
        return 0.0, 0.0, 1.0, 1.0
    return min(xs), min(ys), max(xs), max(ys)


def extract_text_info(el, ox: float, oy: float) -> dict:
    txt = clean_text("".join(el.itertext()))
    x = fnum(el.get("x"), 0.0) + ox
    y = fnum(el.get("y"), 0.0) + oy
    fs = fnum(el.get("font-size"), 11.0)
    fw_raw = (el.get("font-weight") or "400").strip().lower()
    bold = True if fw_raw == "bold" else (fnum(fw_raw, 400) >= 600)
    italic = (el.get("font-style") or "").lower() == "italic"
    underline = "underline" in (el.get("text-decoration") or "").lower()
    fill = norm_hex(el.get("fill"), "0F172A") or "0F172A"
    anchor = (el.get("text-anchor") or "start").strip().lower()
    cls = el.get("class") or ""
    tr = el.get("transform") or ""
    rot90 = bool(re.search(r"rotate\(\s*-90", tr))
    return {
        "text": txt,
        "x": x,
        "y": y,
        "fs": fs,
        "bold": bold,
        "italic": italic,
        "underline": underline,
        "color": fill,
        "anchor": anchor,
        "cls": cls,
        "rot90": rot90,
    }


def make_run_el(text: str, sz_half_pt: int, color: str, bold=False, italic=False, underline=False, font_name="Segoe UI"):
    r = etree.Element(f"{W}r")
    rPr = etree.SubElement(r, f"{W}rPr")
    rFonts = etree.SubElement(rPr, f"{W}rFonts")
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(f"{W}{attr}", font_name)
    if bold:
        etree.SubElement(rPr, f"{W}b")
        etree.SubElement(rPr, f"{W}bCs")
    if italic:
        etree.SubElement(rPr, f"{W}i")
        etree.SubElement(rPr, f"{W}iCs")
    if underline:
        u = etree.SubElement(rPr, f"{W}u")
        u.set(f"{W}val", "single")
    col = etree.SubElement(rPr, f"{W}color")
    col.set(f"{W}val", color)
    sz = etree.SubElement(rPr, f"{W}sz")
    sz.set(f"{W}val", str(sz_half_pt))
    szCs = etree.SubElement(rPr, f"{W}szCs")
    szCs.set(f"{W}val", str(sz_half_pt))
    t = etree.SubElement(r, f"{W}t")
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return r


def make_rich_txbx_content(paragraphs: list[dict], sx: float, sy: float):
    """Build <wps:txbx> with per-paragraph styling:
    each item: {
      'runs': [(text, fs_svg, color, bold, italic, underline), ...],
      'jc': 'center'|'left'|'right',
      'shd': '059669' | None,
      'bottom_bdr': 'CBD5E1' | None,
      'before': int(twips), 'after': int(twips),
      'line_svg': float | None, 'line_mult': float,
      'ind_left': int(twips), 'ind_right': int(twips),
    }
    """
    txbx = etree.Element(f"{WPS}txbx")
    content = etree.SubElement(txbx, f"{W}txbxContent")
    for pspec in paragraphs:
        p = etree.SubElement(content, f"{W}p")
        pPr = etree.SubElement(p, f"{W}pPr")
        if pspec.get("bottom_bdr"):
            pbdr = etree.SubElement(pPr, f"{W}pBdr")
            bot = etree.SubElement(pbdr, f"{W}bottom")
            bot.set(f"{W}val", "single")
            bot.set(f"{W}sz", "4")
            bot.set(f"{W}space", "2")
            bot.set(f"{W}color", pspec["bottom_bdr"])
        if pspec.get("shd"):
            shd = etree.SubElement(pPr, f"{W}shd")
            shd.set(f"{W}val", "clear")
            shd.set(f"{W}color", "auto")
            shd.set(f"{W}fill", pspec["shd"])
        sp = etree.SubElement(pPr, f"{W}spacing")
        sp.set(f"{W}before", str(pspec.get("before", 0)))
        sp.set(f"{W}after", str(pspec.get("after", 0)))
        if pspec.get("line_svg") is not None:
            twips = max(int(round(pspec["line_svg"] * sy / 12700.0 * 20.0)), 60)
            sp.set(f"{W}line", str(twips))
            sp.set(f"{W}lineRule", "exact")
        else:
            mult = pspec.get("line_mult", 1.05)
            sp.set(f"{W}line", str(int(round(240 * mult))))
            sp.set(f"{W}lineRule", "auto")
        if pspec.get("ind_left") or pspec.get("ind_right"):
            ind = etree.SubElement(pPr, f"{W}ind")
            if pspec.get("ind_left"):
                ind.set(f"{W}left", str(pspec["ind_left"]))
            if pspec.get("ind_right"):
                ind.set(f"{W}right", str(pspec["ind_right"]))
        jc_el = etree.SubElement(pPr, f"{W}jc")
        jc_el.set(f"{W}val", pspec.get("jc", "center"))
        for rtuple in pspec["runs"]:
            txt, fs_svg, color, bold, italic, underline = rtuple
            pt = fs_svg * sx / 12700.0
            sz_hp = max(int(round(pt * 2.0)), 6)
            p.append(make_run_el(txt, sz_hp, color, bold, italic, underline))
    return txbx


def make_txbx_content(lines: list[dict], sx: float, sy: float, jc="center", exact_line_svg: float | None = None, line_mult: float = 1.06):
    paras = []
    for info in lines:
        paras.append({
            "runs": [(info["text"], info["fs"], info["color"], info["bold"], info["italic"], info["underline"])],
            "jc": jc,
            "line_svg": exact_line_svg,
            "line_mult": line_mult,
        })
    return make_rich_txbx_content(paras, sx, sy)


def make_fill_el(parent, fill_hex: str | None, opacity: float = 1.0):
    if not fill_hex:
        etree.SubElement(parent, f"{A}noFill")
    else:
        sf = etree.SubElement(parent, f"{A}solidFill")
        clr = etree.SubElement(sf, f"{A}srgbClr")
        clr.set("val", fill_hex)
        if opacity < 0.999:
            al = etree.SubElement(clr, f"{A}alpha")
            al.set("val", str(int(round(opacity * 100000))))


def make_ln_el(parent, stroke_hex: str | None, stroke_w_emu: int = 12700, dashed=False, tail_end=None, cmpd: str | None = None):
    ln = etree.SubElement(parent, f"{A}ln")
    if stroke_hex:
        ln.set("w", str(max(stroke_w_emu, 6350)))
        if cmpd:
            ln.set("cmpd", cmpd)
        sf = etree.SubElement(ln, f"{A}solidFill")
        clr = etree.SubElement(sf, f"{A}srgbClr")
        clr.set("val", stroke_hex)
        if dashed:
            pd = etree.SubElement(ln, f"{A}prstDash")
            pd.set("val", "dash")
        if tail_end:
            te = etree.SubElement(ln, f"{A}tailEnd")
            te.set("type", tail_end[0])
            te.set("w", tail_end[1])
            te.set("len", tail_end[2])
    else:
        etree.SubElement(ln, f"{A}noFill")
    return ln


def marker_to_tail(marker_url: str | None):
    if not marker_url:
        return None
    if "arrow-open" in marker_url:
        return ("arrow", "med", "med")
    if "arrow-tri" in marker_url:
        return ("triangle", "lg", "lg")
    if "arrow" in marker_url:
        return ("triangle", "med", "med")
    return None


def stroke_emu(el, sx: float, default: float = 1.4) -> int:
    sw = fnum(el.get("stroke-width"), default)
    return max(int(round(sw * sx * 1.1)), 9525)


def round_adj(rx: float, w: float, h: float, max_frac: float = 0.45) -> list[tuple[str, str]]:
    m = min(w, h)
    if m <= 0 or rx <= 0:
        return []
    val = int(round(min(rx / m, max_frac) * 100000))
    return [("adj", f"val {val}")]


def make_wsp_prst(
    name: str,
    prst: str,
    off_x: float,
    off_y: float,
    ext_cx: float,
    ext_cy: float,
    fill_hex: str | None,
    stroke_hex: str | None,
    stroke_w_emu: int = 12700,
    fill_opacity: float = 1.0,
    dashed: bool = False,
    cmpd: str | None = None,
    adj_list: list[tuple[str, str]] | None = None,
    txbx_el=None,
    body_ins: tuple[int, int, int, int] = (18000, 8000, 18000, 8000),
    body_anchor: str = "ctr",
    body_wrap: str = "square",
    vert: str | None = None,
    is_textbox_label: bool = False,
):
    sid = next_id()
    wsp = etree.Element(f"{WPS}wsp")
    cNvPr = etree.SubElement(wsp, f"{WPS}cNvPr")
    cNvPr.set("id", sid)
    cNvPr.set("name", name)
    cNvSpPr = etree.SubElement(wsp, f"{WPS}cNvSpPr")
    # CRITICAL for MS Word 2021: NEVER set txBox="1" on diagram AutoShapes (boxes/headers/nodes)!
    if is_textbox_label:
        cNvSpPr.set("txBox", "1")
    spPr = etree.SubElement(wsp, f"{WPS}spPr")
    xfrm = etree.SubElement(spPr, f"{A}xfrm")
    off = etree.SubElement(xfrm, f"{A}off")
    off.set("x", str(int(round(off_x))))
    off.set("y", str(int(round(off_y))))
    ext = etree.SubElement(xfrm, f"{A}ext")
    ext.set("cx", str(max(int(round(ext_cx)), 6350)))
    ext.set("cy", str(max(int(round(ext_cy)), 6350)))

    pg = etree.SubElement(spPr, f"{A}prstGeom")
    pg.set("prst", prst)
    avLst = etree.SubElement(pg, f"{A}avLst")
    if adj_list:
        for gd_name, gd_fmla in adj_list:
            gd = etree.SubElement(avLst, f"{A}gd")
            gd.set("name", gd_name)
            gd.set("fmla", gd_fmla)

    make_fill_el(spPr, fill_hex, fill_opacity)
    make_ln_el(spPr, stroke_hex, stroke_w_emu, dashed=dashed, cmpd=cmpd)

    if txbx_el is not None:
        wsp.append(txbx_el)
    bodyPr = etree.SubElement(wsp, f"{WPS}bodyPr")
    bodyPr.set("wrap", body_wrap)
    bodyPr.set("lIns", str(int(round(body_ins[0]))))
    bodyPr.set("tIns", str(int(round(body_ins[1]))))
    bodyPr.set("rIns", str(int(round(body_ins[2]))))
    bodyPr.set("bIns", str(int(round(body_ins[3]))))
    bodyPr.set("anchor", body_anchor)
    if vert:
        bodyPr.set("vert", vert)
    etree.SubElement(bodyPr, f"{A}noAutofit")
    return wsp, sid


def make_wsp_cust_path(
    name: str,
    cmds,
    sx: float,
    sy: float,
    fill_hex: str | None,
    stroke_hex: str | None,
    stroke_w_emu: int = 12700,
    fill_opacity: float = 1.0,
    dashed: bool = False,
):
    """Only used for non-connector closed decorative shapes (e.g. Sequence alt/opt pentagon tag)."""
    min_x, min_y, max_x, max_y = sample_bbox(cmds)
    emu_min_x = int(round(min_x * sx))
    emu_min_y = int(round(min_y * sy))
    emu_cx = max(int(round((max_x - min_x) * sx)), 12700)
    emu_cy = max(int(round((max_y - min_y) * sy)), 12700)

    sid = next_id()
    wsp = etree.Element(f"{WPS}wsp")
    cNvPr = etree.SubElement(wsp, f"{WPS}cNvPr")
    cNvPr.set("id", sid)
    cNvPr.set("name", name)
    etree.SubElement(wsp, f"{WPS}cNvSpPr")

    spPr = etree.SubElement(wsp, f"{WPS}spPr")
    xfrm = etree.SubElement(spPr, f"{A}xfrm")
    off = etree.SubElement(xfrm, f"{A}off")
    off.set("x", str(emu_min_x))
    off.set("y", str(emu_min_y))
    ext = etree.SubElement(xfrm, f"{A}ext")
    ext.set("cx", str(emu_cx))
    ext.set("cy", str(emu_cy))

    cg = etree.SubElement(spPr, f"{A}custGeom")
    etree.SubElement(cg, f"{A}avLst")
    etree.SubElement(cg, f"{A}gdLst")
    etree.SubElement(cg, f"{A}ahLst")
    etree.SubElement(cg, f"{A}cxnLst")
    rect = etree.SubElement(cg, f"{A}rect")
    rect.set("l", "l"); rect.set("t", "t"); rect.set("r", "r"); rect.set("b", "b")
    pathLst = etree.SubElement(cg, f"{A}pathLst")
    path_el = etree.SubElement(pathLst, f"{A}path")
    path_el.set("w", str(emu_cx)); path_el.set("h", str(emu_cy))

    for c in cmds:
        op = c[0]
        if op == "M":
            pt = etree.SubElement(etree.SubElement(path_el, f"{A}moveTo"), f"{A}pt")
            pt.set("x", str(int(round(c[1] * sx)) - emu_min_x))
            pt.set("y", str(int(round(c[2] * sy)) - emu_min_y))
        elif op == "L":
            pt = etree.SubElement(etree.SubElement(path_el, f"{A}lnTo"), f"{A}pt")
            pt.set("x", str(int(round(c[1] * sx)) - emu_min_x))
            pt.set("y", str(int(round(c[2] * sy)) - emu_min_y))
        elif op == "C":
            cb = etree.SubElement(path_el, f"{A}cubicBezTo")
            for idx_p in (1, 3, 5):
                pt = etree.SubElement(cb, f"{A}pt")
                pt.set("x", str(int(round(c[idx_p] * sx)) - emu_min_x))
                pt.set("y", str(int(round(c[idx_p + 1] * sy)) - emu_min_y))
        elif op == "Z":
            etree.SubElement(path_el, f"{A}close")

    make_fill_el(spPr, fill_hex, fill_opacity)
    make_ln_el(spPr, stroke_hex, stroke_w_emu, dashed=dashed)
    etree.SubElement(wsp, f"{WPS}bodyPr")
    return wsp, sid


def make_glued_connector(
    name: str,
    prst: str,
    sx1: float,
    sy1: float,
    sx2: float,
    sy2: float,
    sx: float,
    sy: float,
    src_id: str | None,
    src_idx: int | None,
    dst_id: str | None,
    dst_idx: int | None,
    stroke_hex: str,
    sw_emu: int = 12700,
    dashed: bool = False,
    tail_end=None,
    vertical_start: bool = False,
    adjs: list[tuple[str, int]] | None = None,
    u_arch_coord: float | None = None,
):
    """Create a native OOXML dynamic connector (<wps:cNvCnPr><a:stCxn/><a:endCxn/></wps:cNvCnPr>).
    Supports straightConnector1, bentConnector2/3/5, curvedConnector2/3.
    For same-row/same-col U-routes, pass prst='bentConnector5' and u_arch_coord (arch Y or X in SVG px).
    """
    cid = next_id()
    wsp = etree.Element(f"{WPS}wsp")
    cNvPr = etree.SubElement(wsp, f"{WPS}cNvPr")
    cNvPr.set("id", cid)
    cNvPr.set("name", name)
    cNvCnPr = etree.SubElement(wsp, f"{WPS}cNvCnPr")
    if src_id is not None and src_idx is not None:
        st = etree.SubElement(cNvCnPr, f"{A}stCxn")
        st.set("id", src_id)
        st.set("idx", str(src_idx))
    if dst_id is not None and dst_idx is not None:
        en = etree.SubElement(cNvCnPr, f"{A}endCxn")
        en.set("id", dst_id)
        en.set("idx", str(dst_idx))

    spPr = etree.SubElement(wsp, f"{WPS}spPr")
    xfrm = etree.SubElement(spPr, f"{A}xfrm")

    if prst == "bentConnector5" and u_arch_coord is not None:
        # U-arch spanning cleanly outside the aligned edge using bentConnector5
        # Keep the connected edge EXACTLY pinned to sy1/sy2 (or sx1/sx2) so Word/WPS never collapses it!
        if vertical_start:
            going_up = u_arch_coord < sy1
            base_y_emu = sy1 * sy
            target_y_emu = sy2 * sy
            if going_up:
                anchor_emu = min(base_y_emu, target_y_emu)
                arch_emu = min(u_arch_coord * sy, anchor_emu - 110000.0)
                top_emu, bot_emu = arch_emu, max(base_y_emu, target_y_emu)
            else:
                anchor_emu = max(base_y_emu, target_y_emu)
                arch_emu = max(u_arch_coord * sy, anchor_emu + 110000.0)
                top_emu, bot_emu = min(base_y_emu, target_y_emu), arch_emu
            W_emu = abs(sx2 - sx1) * sx
            H_emu = max(bot_emu - top_emu, 110000.0)
            mx = (sx1 + sx2) * sx / 2.0
            my = (top_emu + bot_emu) / 2.0
            xfrm.set("rot", "5400000")
            if sx1 <= sx2:
                xfrm.set("flipV", "1")
            if going_up:
                xfrm.set("flipH", "1")
            off_x = mx - H_emu / 2.0
            off_y = my - W_emu / 2.0
            ext_cx = H_emu
            ext_cy = W_emu
            adjs = [("adj1", 100000), ("adj2", 100000), ("adj3", 0)]
        else:
            going_left = u_arch_coord < sx1
            base_x_emu = sx1 * sx
            target_x_emu = sx2 * sx
            if going_left:
                anchor_emu = min(base_x_emu, target_x_emu)
                arch_emu = min(u_arch_coord * sx, anchor_emu - 95000.0)
                left_emu, right_emu = arch_emu, max(base_x_emu, target_x_emu)
            else:
                anchor_emu = max(base_x_emu, target_x_emu)
                arch_emu = max(u_arch_coord * sx, anchor_emu + 95000.0)
                left_emu, right_emu = min(base_x_emu, target_x_emu), arch_emu
            W_emu = max(right_emu - left_emu, 95000.0)
            H_emu = abs(sy2 - sy1) * sy
            off_x = left_emu
            off_y = min(sy1, sy2) * sy
            ext_cx = W_emu
            ext_cy = H_emu
            if going_left:
                xfrm.set("flipH", "1")
            if sy2 < sy1:
                xfrm.set("flipV", "1")
            adjs = [("adj1", 100000), ("adj2", 100000), ("adj3", 0)]
    elif not vertical_start:
        off_x = min(sx1, sx2) * sx
        off_y = min(sy1, sy2) * sy
        ext_cx = abs(sx2 - sx1) * sx
        ext_cy = abs(sy2 - sy1) * sy
        if sx2 < sx1:
            xfrm.set("flipH", "1")
        if sy2 < sy1:
            xfrm.set("flipV", "1")
    else:
        W_emu = abs(sx2 - sx1) * sx
        H_emu = abs(sy2 - sy1) * sy
        mx = (sx1 + sx2) * sx / 2.0
        my = (sy1 + sy2) * sy / 2.0
        xfrm.set("rot", "5400000")
        if sx1 <= sx2:
            xfrm.set("flipV", "1")
        if sy1 > sy2:
            xfrm.set("flipH", "1")
        off_x = mx - H_emu / 2.0
        off_y = my - W_emu / 2.0
        ext_cx = H_emu
        ext_cy = W_emu

    off = etree.SubElement(xfrm, f"{A}off")
    off.set("x", str(int(round(off_x))))
    off.set("y", str(int(round(off_y))))
    ext = etree.SubElement(xfrm, f"{A}ext")
    ext.set("cx", str(max(int(round(ext_cx)), 6350)))
    ext.set("cy", str(max(int(round(ext_cy)), 6350)))

    pg = etree.SubElement(spPr, f"{A}prstGeom")
    pg.set("prst", prst)
    avLst = etree.SubElement(pg, f"{A}avLst")
    if adjs:
        for gd_name, gd_val in adjs:
            gd = etree.SubElement(avLst, f"{A}gd")
            gd.set("name", gd_name)
            gd.set("fmla", f"val {int(gd_val)}")

    make_fill_el(spPr, None)
    make_ln_el(spPr, stroke_hex, sw_emu, dashed=dashed, tail_end=tail_end)
    etree.SubElement(wsp, f"{WPS}bodyPr")
    return wsp


def node_ports(node: dict) -> dict[int, tuple[float, float]]:
    x, y, w, h = node["x"], node["y"], node["w"], node["h"]
    return {
        0: (x + w / 2.0, y),          # Top
        1: (x, y + h / 2.0),          # Left
        2: (x + w / 2.0, y + h),      # Bottom
        3: (x + w, y + h / 2.0),      # Right
    }


def dist_point_to_box(px: float, py: float, node: dict) -> float:
    x, y, w, h = node["x"], node["y"], node["w"], node["h"]
    dx = max(x - px, 0.0, px - (x + w))
    dy = max(y - py, 0.0, py - (y + h))
    return math.hypot(dx, dy)


def closest_port(px: float, py: float, node: dict) -> tuple[int, tuple[float, float]]:
    x, y, w, h = node["x"], node["y"], node["w"], node["h"]
    ports = node_ports(node)
    # Distance to each edge line segment (clamped inside the span)
    edge_dists = {
        0: abs(py - y) if (x - 8 <= px <= x + w + 8) else math.hypot(px - ports[0][0], py - ports[0][1]),
        2: abs(py - (y + h)) if (x - 8 <= px <= x + w + 8) else math.hypot(px - ports[2][0], py - ports[2][1]),
        1: abs(px - x) if (y - 8 <= py <= y + h + 8) else math.hypot(px - ports[1][0], py - ports[1][1]),
        3: abs(px - (x + w)) if (y - 8 <= py <= y + h + 8) else math.hypot(px - ports[3][0], py - ports[3][1]),
    }
    best_idx = min(edge_dists, key=lambda k: (edge_dists[k], math.hypot(px - ports[k][0], py - ports[k][1])))
    return best_idx, ports[best_idx]


def match_endpoint(px: float, py: float, nodes: list[dict], exclude_id: str | None = None, tol: float = 65.0):
    best = None
    best_d = tol
    for nd in nodes:
        if exclude_id is not None and nd["id"] == exclude_id:
            continue
        d = dist_point_to_box(px, py, nd)
        if d <= best_d:
            # Break ties toward smaller node (e.g., activation bar vs outer box)
            if best is None or d < best_d - 0.5 or (abs(d - best_d) <= 0.5 and nd["w"] * nd["h"] < best["w"] * best["h"]):
                best = nd
                best_d = d
    if best is None:
        return None, None, px, py
    pidx, (sx, sy) = closest_port(px, py, best)
    return best["id"], pidx, sx, sy


def emit_standalone_textbox(lines: list[dict], sx: float, sy: float, canvas_cx: int, canvas_cy: int):
    if not lines:
        return None
    first = lines[0]
    has_halo = "halo" in first["cls"]
    max_chars = max(len(ln["text"]) for ln in lines)
    fs = first["fs"]
    n_lines = len(lines)

    if first["rot90"]:
        char_w_svg = fs * 0.62
        box_h_svg = max_chars * char_w_svg + 12
        box_w_svg = fs * 1.45 * n_lines + 6
        box_w_emu = int(round(box_w_svg * sx))
        box_h_emu = int(round(box_h_svg * sy))
        off_x = max(0, min(int(round(first["x"] * sx - box_w_emu / 2)), canvas_cx - box_w_emu))
        off_y = max(0, min(int(round(first["y"] * sy - box_h_emu / 2)), canvas_cy - box_h_emu))
        wsp, _ = make_wsp_prst(
            "LabelRot", "rect", off_x, off_y, box_w_emu, box_h_emu,
            "FFFFFF" if has_halo else None, None,
            fill_opacity=0.88 if has_halo else 1.0,
            txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.05),
            body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none", vert="vert270",
            is_textbox_label=True,
        )
        return wsp

    box_w_svg = max_chars * fs * (0.56 if has_halo else 0.64) + (12 if has_halo else 22)
    if n_lines > 1:
        span_y = lines[-1]["y"] - lines[0]["y"]
        line_svg = max(span_y / (n_lines - 1), fs * 1.18)
        box_h_svg = span_y + fs * 1.45
        mid_y = (lines[0]["y"] + lines[-1]["y"]) / 2.0
    else:
        line_svg = fs * 1.25
        box_h_svg = fs * 1.55
        mid_y = first["y"]

    box_w_emu = min(int(round(box_w_svg * sx)), canvas_cx)
    box_h_emu = min(int(round(box_h_svg * sy)), canvas_cy)

    if first["anchor"] == "middle":
        off_x = int(round(first["x"] * sx - box_w_emu / 2))
        jc = "center"
    elif first["anchor"] == "end":
        off_x = int(round(first["x"] * sx - box_w_emu))
        jc = "right"
    else:
        off_x = int(round(first["x"] * sx))
        jc = "left"
    off_y = int(round(mid_y * sy - box_h_emu / 2))
    off_x = max(0, min(off_x, max(0, canvas_cx - box_w_emu)))
    off_y = max(0, min(off_y, max(0, canvas_cy - box_h_emu)))

    wsp, _ = make_wsp_prst(
        "TextLabel", "rect", off_x, off_y, box_w_emu, box_h_emu,
        "FFFFFF" if has_halo else None, None,
        fill_opacity=0.88 if has_halo else 1.0,
        txbx_el=make_txbx_content(lines, sx, sy, jc=jc, exact_line_svg=line_svg if n_lines > 1 else None),
        body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none",
        is_textbox_label=True,
    )
    return wsp


def build_bfd_canvas(svg_el, sx: float, sy: float, cx: int, cy: int):
    """Dedicated BFD builder: 31 unified roundRect nodes + 30 glued bentConnector3/bentConnector2 connectors."""
    shapes = []
    children = [c for c in svg_el if isinstance(c.tag, str)]
    i = 0
    n = len(children)
    boxes = []
    labels = []

    while i < n:
        el = children[i]
        tag = local_tag(el)
        if tag == "rect":
            x, y = fnum(el.get("x")), fnum(el.get("y"))
            w, h = fnum(el.get("width")), fnum(el.get("height"))
            if w >= 1300 and h >= 650:
                i += 1
                continue
            rx = fnum(el.get("rx"), 6)
            fill = norm_hex(el.get("fill"), "FFFFFF")
            stroke = norm_hex(el.get("stroke"), fill)
            sw = stroke_emu(el, sx, 1.5)
            attached = []
            j = i + 1
            while j < n and local_tag(children[j]) == "text":
                ti = extract_text_info(children[j], 0.0, 0.0)
                if (x - 4 <= ti["x"] <= x + w + 4) and (y - 4 <= ti["y"] <= y + h + 4):
                    attached.append(ti)
                    j += 1
                else:
                    break
            wsp, bid = make_wsp_prst(
                "BFDBox", "roundRect", x * sx, y * sy, w * sx, h * sy,
                fill, stroke, sw, adj_list=round_adj(rx, w, h, 0.25),
                txbx_el=make_txbx_content(attached, sx, sy, jc="center", line_mult=1.08),
                body_ins=(12000, 6000, 12000, 6000), body_anchor="ctr", body_wrap="square",
            )
            shapes.append(wsp)
            boxes.append({"id": bid, "x": x, "y": y, "w": w, "h": h})
            i = j
            continue
        elif tag == "text":
            labels.append([extract_text_info(el, 0.0, 0.0)])
        i += 1

    # Classify Root (y < 100), Modules (140 <= y < 220), Leaves (y >= 240)
    root = next(b for b in boxes if b["y"] < 100)
    modules = sorted([b for b in boxes if 140 <= b["y"] < 220], key=lambda b: b["x"])
    leaves = [b for b in boxes if b["y"] >= 240]

    # 6 Root (idx=2 Bottom) -> Module (idx=0 Top) bentConnector3 (vert=True, crossbar y=140)
    root_by = root["y"] + root["h"]
    root_cx = root["x"] + root["w"] / 2.0
    glued = 0
    for mod in modules:
        mod_cx = mod["x"] + mod["w"] / 2.0
        mod_ty = mod["y"]
        adj1 = int(round((140.0 - root_by) / max(mod_ty - root_by, 1.0) * 100000))
        adj1 = max(12000, min(88000, adj1))
        shapes.append(make_glued_connector(
            "BFD_RootToMod", "bentConnector3",
            root_cx, root_by, mod_cx, mod_ty, sx, sy,
            root["id"], 2, mod["id"], 0,
            "334155", max(int(round(1.8 * sx * 1.1)), 12700),
            vertical_start=True, adjs=[("adj1", adj1)],
        ))
        glued += 1

        # 4 Leaves directly under this module: Module Left (idx=1) -> Leaf Left (idx=1) bentConnector3 (vert=False, adj1=50000 -> exact vertical trunk!)
        mod_leaves = sorted([lf for lf in leaves if mod["x"] <= lf["x"] <= mod["x"] + mod["w"]], key=lambda b: b["y"])
        mod_lx, mod_ly = mod["x"], mod["y"] + mod["h"] / 2.0
        for lf in mod_leaves:
            lf_lx, lf_ly = lf["x"], lf["y"] + lf["h"] / 2.0
            shapes.append(make_glued_connector(
                "BFD_ModToLeaf", "bentConnector3",
                mod_lx, mod_ly, lf_lx, lf_ly, sx, sy,
                mod["id"], 1, lf["id"], 1,
                "64748B", max(int(round(1.5 * sx * 1.1)), 11430),
                vertical_start=False, adjs=[("adj1", 50000)],
            ))
            glued += 1

    for grp in labels:
        tb = emit_standalone_textbox(grp, sx, sy, cx, cy)
        if tb is not None:
            shapes.append(tb)

    return shapes, {"nodes": len(boxes), "glued": glued, "half": 0, "unglued": 0}


def build_sequence_canvas(svg_el, sx: float, sy: float, cx: int, cy: int):
    """Dedicated Sequence builder:
      - 6 unified Participant Header boxes + 6 bottom lifeline anchor bars
      - 6 dashed vertical lifelines glued header(idx=2) -> anchor(idx=0)
      - Contiguous background activation bars (visual) + per-message slim activation segments (connectable!)
      - 16 horizontal message arrows glued via straightConnector1 to their exact activation segments
      - alt / opt frames, pentagon tags, dashed operand dividers, and labels on top
    """
    shapes = []
    children = [c for c in svg_el if isinstance(c.tag, str)]

    participants = [
        (105, "«Actor»", ":Hội viên", "E8F5EE", "012D1D"),
        (315, "«Boundary»", ":GiaoDienDatLop", "EEF4FA", "1F4E79"),
        (550, "«Control»", ":DieuKhienDatLop", "E8F5EE", "059669"),
        (785, "«Entity»", ":BuoiHoc", "FEF3C7", "B45309"),
        (1005, "«Entity»", ":DatCho", "FEF3C7", "B45309"),
        (1210, "«Control»", ":DichVuThongBao", "E8F5EE", "059669"),
    ]
    col_xs = [p[0] for p in participants]
    hdr_nodes = {}
    bot_nodes = {}
    bar_styles = {}  # col_x -> (fill, stroke, y1, y2)

    # Parse activation bars, frames, dividers, messages, labels from SVG
    frames = []
    pentagons = []
    dividers = []
    messages = []
    labels = []

    for el in children:
        tag = local_tag(el)
        if tag == "rect":
            x, y, w, h = fnum(el.get("x")), fnum(el.get("y")), fnum(el.get("width")), fnum(el.get("height"))
            if w >= 1280 and h >= 800:
                continue
            if w <= 20:
                # Activation bar strip
                bar_cx = round(x + w / 2.0)
                nearest_col = min(col_xs, key=lambda c: abs(c - bar_cx))
                bar_styles[nearest_col] = (
                    norm_hex(el.get("fill"), "DBEAFE"),
                    norm_hex(el.get("stroke"), "334155"),
                    y, y + h,
                )
            else:
                frames.append(el)
        elif tag == "path":
            pentagons.append(el)
        elif tag == "line":
            x1, y1, x2, y2 = fnum(el.get("x1")), fnum(el.get("y1")), fnum(el.get("x2")), fnum(el.get("y2"))
            mk = el.get("marker-end")
            if mk:
                messages.append((x1, y1, x2, y2, el))
            elif abs(y1 - y2) < 1 and abs(x2 - x1) > 400:
                dividers.append(el)
        elif tag == "text":
            ti = extract_text_info(el, 0.0, 0.0)
            # Skip duplicate participant names (already merged into participant headers!)
            if abs(ti["y"] - 130.0) < 3.0 and ti["text"].startswith(":"):
                continue
            labels.append([ti])

    # Layer 1: alt / opt frames + pentagon tags + dashed operand dividers (non-connectable)
    for fr in frames:
        x, y, w, h = fnum(fr.get("x")), fnum(fr.get("y")), fnum(fr.get("width")), fnum(fr.get("height"))
        fill = norm_hex(fr.get("fill"), None)
        fill_op = fnum(fr.get("fill-opacity"), 1.0)
        stroke = norm_hex(fr.get("stroke"), "1F4E79")
        wsp, _ = make_wsp_prst(
            "SeqFrame", "roundRect", x * sx, y * sy, w * sx, h * sy,
            fill, stroke, stroke_emu(fr, sx, 1.4), fill_opacity=fill_op,
            adj_list=round_adj(fnum(fr.get("rx"), 4), w, h),
        )
        shapes.append(wsp)
    for pg in pentagons:
        cmds, _, _ = parse_svg_path(pg.get("d") or "")
        fill = norm_hex(pg.get("fill"), "1F4E79")
        wsp, _ = make_wsp_cust_path("SeqTag", cmds, sx, sy, fill, None)
        shapes.append(wsp)
    for dv in dividers:
        x1, y1, x2, y2 = fnum(dv.get("x1")), fnum(dv.get("y1")), fnum(dv.get("x2")), fnum(dv.get("y2"))
        # Plain horizontal dashed divider line inside frame (not an inter-node connector)
        wsp, _ = make_wsp_prst(
            "SeqDivider", "rect", x1 * sx, y1 * sy, (x2 - x1) * sx, 6350,
            None, norm_hex(dv.get("stroke"), "1F4E79"),
            stroke_emu(dv, sx, 1.1), dashed=True,
        )
        shapes.append(wsp)

    # Layer 2: 6 unified Participant Header boxes + 6 small bottom lifeline anchor bars
    for col_x, stereo, pname, fill_h, stroke_h in participants:
        bw, bh, by = 158.0, 62.0, 64.0
        txbx = make_rich_txbx_content([
            {"runs": [(stereo, 9.5, stroke_h, False, True, False)], "jc": "center", "line_mult": 1.05},
            {"runs": [(pname, 11.2, "0F172A", True, False, True)], "jc": "center", "line_mult": 1.1},
        ], sx, sy)
        wsp, hid = make_wsp_prst(
            "SeqParticipant", "roundRect", (col_x - bw / 2) * sx, by * sy, bw * sx, bh * sy,
            fill_h, stroke_h, max(int(round(1.8 * sx * 1.1)), 15240),
            adj_list=[("adj", "val 16000")],
            txbx_el=txbx, body_ins=(10000, 6000, 10000, 6000), body_anchor="ctr", body_wrap="square",
        )
        shapes.append(wsp)
        hdr_nodes[col_x] = (hid, col_x, by + bh)

        wsp_b, bid = make_wsp_prst(
            "SeqAnchor", "rect", (col_x - 10.0) * sx, 814.0 * sy, 20.0 * sx, 8.0 * sy,
            stroke_h, stroke_h, 9525,
        )
        shapes.append(wsp_b)
        bot_nodes[col_x] = (bid, col_x, 814.0)

    # Layer 3: 6 vertical dashed lifeline glued connectors (Header Bottom idx=2 -> Anchor Top idx=0)
    glued_cnt = 0
    for col_x in col_xs:
        hid, hx, hy = hdr_nodes[col_x]
        bid, bx, by = bot_nodes[col_x]
        shapes.append(make_glued_connector(
            "SeqLifeline", "straightConnector1", hx, hy, bx, by, sx, sy,
            hid, 2, bid, 0, "64748B", max(int(round(1.2 * sx * 1.1)), 9525), dashed=True,
        ))
        glued_cnt += 1

    # Layer 4: Visual activation strip behind + slim per-message activation anchor segments!
    for col_x, (bfill, bstroke, by1, by2) in bar_styles.items():
        wsp, _ = make_wsp_prst(
            "SeqActBarBg", "rect", (col_x - 6.0) * sx, by1 * sy, 12.0 * sx, (by2 - by1) * sy,
            bfill, bstroke, 9525, fill_opacity=0.65,
        )
        shapes.append(wsp)

    # Create a dedicated slim anchor node for each (col_x, msg_y) endpoint so every horizontal message stays strictly horizontal!
    seg_nodes = {}  # (col_x, round(msg_y)) -> (id, col_x, msg_y)
    for x1, y1, x2, y2, _ in messages:
        for px, py in ((x1, y1), (x2, y2)):
            c_x = min(col_xs, key=lambda c: abs(c - px))
            key = (c_x, round(py))
            if key not in seg_nodes:
                bfill, bstroke, _, _ = bar_styles.get(c_x, ("E2E8F0", "334155", 0, 0))
                sh = 14.0
                wsp, sid = make_wsp_prst(
                    "SeqActNode", "rect", (c_x - 6.0) * sx, (py - sh / 2.0) * sy, 12.0 * sx, sh * sy,
                    bfill, bstroke, 11430,
                )
                shapes.append(wsp)
                seg_nodes[key] = (sid, c_x, py)

    # Layer 5: 16 horizontal glued message arrows (straightConnector1, idx 3->1 or 1->3)
    for x1, y1, x2, y2, mel in messages:
        c1 = min(col_xs, key=lambda c: abs(c - x1))
        c2 = min(col_xs, key=lambda c: abs(c - x2))
        s_id, _, _ = seg_nodes[(c1, round(y1))]
        d_id, _, _ = seg_nodes[(c2, round(y2))]
        if c2 > c1:
            sx1, sx2, si, di = c1 + 6.0, c2 - 6.0, 3, 1
        else:
            sx1, sx2, si, di = c1 - 6.0, c2 + 6.0, 1, 3
        stroke = norm_hex(mel.get("stroke"), "1F4E79")
        dashed = bool(mel.get("stroke-dasharray"))
        tail = marker_to_tail(mel.get("marker-end"))
        shapes.append(make_glued_connector(
            "SeqMessage", "straightConnector1", sx1, y1, sx2, y2, sx, sy,
            s_id, si, d_id, di, stroke, stroke_emu(mel, sx, 1.5),
            dashed=dashed, tail_end=tail,
        ))
        glued_cnt += 1

    # Layer 6: Labels on top
    for grp in labels:
        tb = emit_standalone_textbox(grp, sx, sy, cx, cy)
        if tb is not None:
            shapes.append(tb)

    total_nodes = len(hdr_nodes) + len(bot_nodes) + len(seg_nodes)
    return shapes, {"nodes": total_nodes, "glued": glued_cnt, "half": 0, "unglued": 0}


def build_rich_boxed_txbx(hdr_line: dict, hdr_hex: str, body_lines: list[dict], sx: float, sy: float, jc="left", exact_line_svg: float | None = None, sep_after_idx: int | None = None, body_fs_scale: float = 1.0):
    """Build single-shape unified box content: shaded header paragraph + formatted body paragraphs."""
    paras = [{
        "runs": [(hdr_line["text"], hdr_line["fs"], "FFFFFF", True, False, False)],
        "jc": "center",
        "shd": hdr_hex,
        "before": 0,
        "after": 35 if jc == "center" else 20,
        "line_svg": max(hdr_line["fs"] * 1.45, 16.0),
    }]
    for idx, bl in enumerate(body_lines):
        paras.append({
            "runs": [(bl["text"], bl["fs"] * body_fs_scale, bl["color"], bl["bold"], bl["italic"], bl["underline"])],
            "jc": jc,
            "ind_left": 18 if jc == "left" else 30,
            "ind_right": 8 if jc == "left" else 30,
            "line_svg": exact_line_svg,
            "line_mult": 1.04,
            "bottom_bdr": "CBD5E1" if (sep_after_idx is not None and idx == sep_after_idx) else None,
            "after": 28 if (sep_after_idx is not None and idx == sep_after_idx) else 0,
            "before": 22 if (sep_after_idx is not None and idx == sep_after_idx + 1) else 0,
        })
    return make_rich_txbx_content(paras, sx, sy)


def try_convert_group_pattern(g, ox: float, oy: float, sx: float, sy: float):
    """Convert structured SVG <g> into ONE unified Word shape + node metadata."""
    tx, ty = parse_translate(g.get("transform"))
    gx, gy = ox + tx, oy + ty
    children = [c for c in g if isinstance(c.tag, str)]
    tags = [local_tag(c) for c in children]
    if not tags:
        return None

    # 1. Use Case Actor stick figure -> ONE unified roundRect Actor card
    if tags == ["circle", "line", "line", "line", "line", "text"]:
        role_txt = extract_text_info(children[5], gx, gy)
        bw, bh = 114.0, 66.0
        bx, by = gx - bw / 2.0, gy - 24.0
        txbx = make_rich_txbx_content([
            {"runs": [("«Actor»", 9.0, "1F4E79", False, True, False)], "jc": "center", "line_mult": 1.05},
            {"runs": [(role_txt["text"], max(role_txt["fs"], 10.8), "0F172A", True, False, False)], "jc": "center", "line_mult": 1.08},
        ], sx, sy)
        wsp, bid = make_wsp_prst(
            "UCActor", "roundRect", bx * sx, by * sy, bw * sx, bh * sy,
            "EEF4FA", "1F4E79", max(int(round(1.8 * sx * 1.1)), 17145),
            adj_list=[("adj", "val 16000")],
            txbx_el=txbx, body_ins=(12000, 6000, 12000, 6000), body_anchor="ctr", body_wrap="square",
        )
        return wsp, {"id": bid, "x": bx, "y": by, "w": bw, "h": bh, "prst": "roundRect"}

    # 2. Use Case Oval
    if tags[0] == "ellipse" and all(t == "text" for t in tags[1:]) and len(tags) >= 2:
        el = children[0]
        ecx, ecy = fnum(el.get("cx")) + gx, fnum(el.get("cy")) + gy
        rx, ry = fnum(el.get("rx")), fnum(el.get("ry"))
        x, y, w, h = ecx - rx, ecy - ry, 2 * rx, 2 * ry
        fill = norm_hex(el.get("fill"), "FFFFFF")
        stroke = norm_hex(el.get("stroke"), "1F4E79")
        lines = [extract_text_info(t, gx, gy) for t in children[1:]]
        wsp, bid = make_wsp_prst(
            "UseCaseOval", "ellipse", x * sx, y * sy, w * sx, h * sy,
            fill, stroke, stroke_emu(el, sx),
            txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.08),
            body_ins=(14000, 6000, 14000, 6000), body_anchor="ctr", body_wrap="square",
        )
        return wsp, {"id": bid, "x": x, "y": y, "w": w, "h": h, "prst": "ellipse"}

    # 3. Activity Node / ObjState
    if tags[0] == "rect" and all(t == "text" for t in tags[1:]) and len(tags) >= 2:
        el = children[0]
        x, y = fnum(el.get("x")) + gx, fnum(el.get("y")) + gy
        w, h = fnum(el.get("width")), fnum(el.get("height"))
        rx = fnum(el.get("rx"), 0)
        fill = norm_hex(el.get("fill"), "FFFFFF")
        stroke = norm_hex(el.get("stroke"), "059669")
        lines = [extract_text_info(t, gx, gy) for t in children[1:]]
        is_obj = len(lines) == 2 and lines[0]["underline"]
        prst = "roundRect" if rx > 2 else "rect"
        adj = round_adj(rx, w, h, 0.35) if prst == "roundRect" else None
        wsp, bid = make_wsp_prst(
            "ObjState" if is_obj else "ActNode", prst, x * sx, y * sy, w * sx, h * sy,
            fill, stroke, stroke_emu(el, sx), adj_list=adj,
            txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.06),
            body_ins=(12000, 6000, 12000, 6000), body_anchor="ctr", body_wrap="square",
        )
        return wsp, {"id": bid, "x": x, "y": y, "w": w, "h": h, "prst": prst}

    # 4. Decision Diamond
    if tags[0] == "polygon" and all(t == "text" for t in tags[1:]) and len(tags) >= 2:
        el = children[0]
        pts_raw = re.findall(r"([+-]?\d+(?:\.\d+)?),([+-]?\d+(?:\.\d+)?)", el.get("points") or "")
        if pts_raw:
            xs = [float(a) + gx for a, _ in pts_raw]
            ys = [float(b) + gy for _, b in pts_raw]
            x, y, w, h = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
            fill = norm_hex(el.get("fill"), "FEF3C7")
            stroke = norm_hex(el.get("stroke"), "D97706")
            lines = [extract_text_info(t, gx, gy) for t in children[1:]]
            wsp, bid = make_wsp_prst(
                "DecisionDiamond", "diamond", x * sx, y * sy, w * sx, h * sy,
                fill, stroke, stroke_emu(el, sx),
                txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.02),
                body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none",
            )
            return wsp, {"id": bid, "x": x, "y": y, "w": w, "h": h, "prst": "diamond"}

    # 5. DFD Entity -> ONE unified roundRect (thick blue border, NO separate accent strip!)
    if len(tags) >= 3 and tags[0] == "rect" and tags[1] == "rect" and all(t == "text" for t in tags[2:]):
        r0, r1 = children[0], children[1]
        if fnum(r1.get("width")) <= 10:
            x, y = fnum(r0.get("x")) + gx, fnum(r0.get("y")) + gy
            w, h = fnum(r0.get("width")), fnum(r0.get("height"))
            fill0 = norm_hex(r0.get("fill"), "EEF4FA")
            stroke0 = norm_hex(r0.get("stroke"), "1F4E79")
            rx = fnum(r0.get("rx"), 4)
            lines = [extract_text_info(t, gx, gy) for t in children[2:]]
            prst = "roundRect" if rx > 0 else "rect"
            wsp, bid = make_wsp_prst(
                "DFDEntity", prst, x * sx, y * sy, w * sx, h * sy,
                fill0, stroke0, max(stroke_emu(r0, sx), 22860),
                adj_list=round_adj(rx, w, h, 0.25) if prst == "roundRect" else None,
                txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.08),
                body_ins=(16000, 8000, 16000, 8000), body_anchor="ctr", body_wrap="square",
            )
            return wsp, {"id": bid, "x": x, "y": y, "w": w, "h": h, "prst": prst}

    # 6. DFD Store -> ONE unified rect with bold [D1] + store name!
    if tags == ["rect", "line", "line", "line", "line", "text", "text"]:
        r0 = children[0]
        x, y = fnum(r0.get("x")) + gx, fnum(r0.get("y")) + gy
        w, h = fnum(r0.get("width")), fnum(r0.get("height"))
        fill0 = norm_hex(r0.get("fill"), "E8F5EE")
        t_id = extract_text_info(children[5], gx, gy)
        t_nm = extract_text_info(children[6], gx, gy)
        txbx = make_rich_txbx_content([{
            "runs": [
                (f"[{t_id['text']}]  ", t_id["fs"], "012D1D", True, False, False),
                (t_nm["text"], t_nm["fs"], "0F172A", False, False, False),
            ],
            "jc": "left", "line_mult": 1.05,
        }], sx, sy)
        wsp, bid = make_wsp_prst(
            "DFDStore", "rect", x * sx, y * sy, w * sx, h * sy,
            fill0, "012D1D", max(int(round(1.6 * sx * 1.1)), 14288),
            txbx_el=txbx, body_ins=(42000, 8000, 26000, 8000), body_anchor="ctr", body_wrap="square",
        )
        return wsp, {"id": bid, "x": x, "y": y, "w": w, "h": h, "prst": "rect"}

    # 7. UML Class Box -> ONE unified roundRect with shaded title + bottom-bordered attribute separator!
    if len(tags) >= 5 and tags[0] == "rect" and tags[1] == "path" and tags[2] == "text" and "line" in tags[3:]:
        sep_idx = tags.index("line", 3)
        r0 = children[0]
        x, y = fnum(r0.get("x")) + gx, fnum(r0.get("y")) + gy
        w, h = fnum(r0.get("width")), fnum(r0.get("height"))
        hdr_hex = norm_hex(children[1].get("fill"), "1F4E79")
        stroke_hex = norm_hex(r0.get("stroke"), hdr_hex)
        title_line = extract_text_info(children[2], gx, gy)
        attr_lines = [extract_text_info(c, gx, gy) for c in children[3:sep_idx] if local_tag(c) == "text"]
        meth_lines = [extract_text_info(c, gx, gy) for c in children[sep_idx + 1:] if local_tag(c) == "text"]
        body_lines = attr_lines + meth_lines
        sep_after = len(attr_lines) - 1 if attr_lines else None
        txbx = build_rich_boxed_txbx(title_line, hdr_hex, body_lines, sx, sy, jc="left", exact_line_svg=14.0, sep_after_idx=sep_after, body_fs_scale=0.92)
        wsp, bid = make_wsp_prst(
            "UMLClass", "roundRect", x * sx, y * sy, w * sx, h * sy,
            "FFFFFF", stroke_hex, stroke_emu(r0, sx, 1.5),
            adj_list=[("adj", "val 5000")],
            txbx_el=txbx, body_ins=(10000, 9000, 8000, 6000), body_anchor="t", body_wrap="square",
        )
        return wsp, {"id": bid, "x": x, "y": y, "w": w, "h": h, "prst": "roundRect"}

    # 8. ERD / DB Schema / DFD Process / State Box -> ONE unified roundRect!
    if len(tags) >= 4 and tags[0] == "rect" and tags[1] == "path" and tags[2] == "text" and all(t == "text" for t in tags[3:]):
        r0 = children[0]
        p1 = children[1]
        x, y = fnum(r0.get("x")) + gx, fnum(r0.get("y")) + gy
        w, h = fnum(r0.get("width")), fnum(r0.get("height"))
        fill_body = norm_hex(r0.get("fill"), "FFFFFF")
        stroke_body = norm_hex(r0.get("stroke"), "1F4E79")
        hdr_hex = norm_hex(p1.get("fill"), stroke_body)
        hdr_line = extract_text_info(children[2], gx, gy)
        body_lines = [extract_text_info(c, gx, gy) for c in children[3:]]
        is_erd = any(ln["anchor"] == "start" for ln in body_lines)
        sw = stroke_emu(r0, sx, 1.6)
        if is_erd:
            txbx = build_rich_boxed_txbx(hdr_line, hdr_hex, body_lines, sx, sy, jc="left", exact_line_svg=14.4 if len(body_lines) >= 5 else 15.4, body_fs_scale=0.92)
            wsp, bid = make_wsp_prst(
                "ERDTable", "roundRect", x * sx, y * sy, w * sx, h * sy,
                fill_body, stroke_body, sw, adj_list=[("adj", "val 5000")],
                txbx_el=txbx, body_ins=(10000, 9000, 8000, 6000), body_anchor="t", body_wrap="square",
            )
        else:
            txbx = build_rich_boxed_txbx(hdr_line, hdr_hex, body_lines, sx, sy, jc="center")
            wsp, bid = make_wsp_prst(
                "ProcessOrState", "roundRect", x * sx, y * sy, w * sx, h * sy,
                fill_body, stroke_body, sw, adj_list=[("adj", "val 9000")],
                txbx_el=txbx, body_ins=(18000, 14000, 18000, 10000), body_anchor="t", body_wrap="square",
            )
        return wsp, {"id": bid, "x": x, "y": y, "w": w, "h": h, "prst": "roundRect"}

    return None


def merge_chained_connectors(conns: list[dict], nodes: list[dict]) -> list[dict]:
    """Merge multi-segment open SVG lines/paths that meet at non-node junction points
    (e.g., Activity diamond elbow lines [22]+[25] or merge trunks [26]+[28] & [27]+[28]).
    """
    def near_node(px, py):
        return any(dist_point_to_box(px, py, nd) <= 13.0 for nd in nodes)

    def pt_close(p1, p2):
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1]) <= 4.5

    result = list(conns)
    changed = True
    iters = 0
    while changed and iters < 10:
        changed = False
        iters += 1
        # First handle fan-in trunks: an un-arrowed connector ending at a non-node point J
        # where an arrowed/continuation connector starts at J!
        out_map = {}
        for idx, c in enumerate(result):
            if not near_node(c["pts"][0][0], c["pts"][0][1]):
                out_map.setdefault(idx, c)
        used_tails = set()
        new_list = []
        for idx, c in enumerate(result):
            end_p = c["pts"][-1]
            if not near_node(end_p[0], end_p[1]) and not c["has_curve"]:
                matches = [
                    (j, o) for j, o in enumerate(result)
                    if j != idx and pt_close(end_p, o["pts"][0])
                ]
                if len(matches) == 1:
                    j, o = matches[0]
                    merged = dict(c)
                    merged["pts"] = c["pts"] + o["pts"][1:]
                    merged["has_curve"] = c["has_curve"] or o["has_curve"]
                    if o["tail_end"] is not None:
                        merged["tail_end"] = o["tail_end"]
                    if o["stroke"] and not c["stroke"]:
                        merged["stroke"] = o["stroke"]
                    used_tails.add(j)
                    new_list.append(merged)
                    changed = True
                    continue
            new_list.append(c)
        # Drop tail segments that were absorbed (unless they themselves started at a node — never true here)
        result = [c for idx, c in enumerate(new_list) if idx not in used_tails]
    return result


def build_general_canvas(svg_el, fname: str, sx: float, sy: float, vb_w: float, vb_h: float, cx: int, cy: int):
    shapes = []
    nodes = []
    pending_conns = []
    pending_labels = []
    legend_rects = []  # (x, y, w, h, el, is_swimlane_hdr)

    children = [c for c in svg_el if isinstance(c.tag, str)]
    # Pre-scan to detect legend/note pills & swimlane headers so we absorb their inside text & drop tiny legend lines!
    consumed_indices = set()
    for i, el in enumerate(children):
        if local_tag(el) != "rect":
            continue
        x, y, w, h = fnum(el.get("x")), fnum(el.get("y")), fnum(el.get("width")), fnum(el.get("height"))
        if w >= vb_w - 25 and h >= vb_h - 25:
            consumed_indices.add(i)
            continue
        fill = norm_hex(el.get("fill"), None)
        is_swim_hdr = (y <= 62 and h <= 40 and fill == "012D1D")
        is_legend_or_note = (fill is not None and h <= 125 and w >= 220 and w < vb_w - 30 and not is_swim_hdr)
        if is_swim_hdr or is_legend_or_note:
            legend_rects.append((i, x, y, w, h, el, is_swim_hdr))
            consumed_indices.add(i)

    # First emit background containers (swimlanes, UC boundary) so they sit BEHIND nodes & connectors!
    for i, el in enumerate(children):
        if i in consumed_indices or local_tag(el) != "rect":
            continue
        x, y, w, h = fnum(el.get("x")), fnum(el.get("y")), fnum(el.get("width")), fnum(el.get("height"))
        if h > 250:
            fill = norm_hex(el.get("fill"), None)
            stroke = norm_hex(el.get("stroke"), None)
            rx = fnum(el.get("rx"), 0.0)
            prst = "roundRect" if rx > 0 else "rect"
            wsp, _ = make_wsp_prst(
                "ContainerBg", prst, x * sx, y * sy, w * sx, h * sy,
                fill, stroke, stroke_emu(el, sx), fill_opacity=fnum(el.get("fill-opacity"), 1.0),
                dashed=bool(el.get("stroke-dasharray")),
                adj_list=round_adj(rx, w, h) if prst == "roundRect" else None,
            )
            shapes.append(wsp)
            consumed_indices.add(i)

    # Emit legend / note pills & swimlane headers with ALL inside text merged & wrapped cleanly!
    for rect_idx, x, y, w, h, el, is_swim_hdr in legend_rects:
        inside_texts = []
        for j, cel in enumerate(children):
            if j in consumed_indices:
                continue
            ctag = local_tag(cel)
            if ctag == "text":
                ti = extract_text_info(cel, 0.0, 0.0)
                if (x - 4 <= ti["x"] <= x + w + 4) and (y - 4 <= ti["y"] <= y + h + 4):
                    inside_texts.append(ti)
                    consumed_indices.add(j)
            elif ctag == "line" and fname == "hinh_2_2_dfd_context.html":
                y1, y2 = fnum(cel.get("y1")), fnum(cel.get("y2"))
                if y <= y1 <= y + h and y <= y2 <= y + h:
                    consumed_indices.add(j)
        if fname == "hinh_2_2_dfd_context.html" and not is_swim_hdr:
            txbx = make_rich_txbx_content([{
                "runs": [
                    ("━━▶ ", 10.5, "1F4E79", True, False, False),
                    ("Luồng dữ liệu đầu vào       ", 10.8, "334155", False, False, False),
                    ("━━▶ ", 10.5, "059669", True, False, False),
                    ("Luồng dữ liệu đầu ra / phản hồi", 10.8, "334155", False, False, False),
                ],
                "jc": "center", "line_mult": 1.1,
            }], sx, sy)
        else:
            jc = "center" if is_swim_hdr or all(t["anchor"] == "middle" for t in inside_texts) else "left"
            txbx = make_txbx_content(inside_texts, sx, sy, jc=jc, line_mult=1.12)
        fill = norm_hex(el.get("fill"), "F1F5F9")
        stroke = norm_hex(el.get("stroke"), None)
        rx = fnum(el.get("rx"), 0.0)
        prst = "roundRect" if rx > 0 else "rect"
        wsp, _ = make_wsp_prst(
            "SwimlaneHdr" if is_swim_hdr else "LegendPill", prst,
            x * sx, y * sy, w * sx, h * sy, fill, stroke, stroke_emu(el, sx),
            adj_list=round_adj(rx, w, h, 0.25) if prst == "roundRect" else None,
            txbx_el=txbx,
            body_ins=(42000, 14000, 42000, 14000) if not is_swim_hdr else (12000, 6000, 12000, 6000),
            body_anchor="ctr", body_wrap="square",
        )
        shapes.append(wsp)

    # Pass 1: Emit nodes (groups, circles, concentric end bullseyes) & queue connectors/labels
    i = 0
    n = len(children)
    while i < n:
        if i in consumed_indices:
            i += 1
            continue
        el = children[i]
        tag = local_tag(el)
        if tag in ("defs", "title", "style", ""):
            i += 1
            continue

        if tag == "g":
            res = try_convert_group_pattern(el, 0.0, 0.0, sx, sy)
            if res is not None:
                wsp, meta = res
                shapes.append(wsp)
                nodes.append(meta)
            i += 1
            continue

        if tag == "circle":
            cx0, cy0, r0 = fnum(el.get("cx")), fnum(el.get("cy")), fnum(el.get("r"))
            # Detect concentric End bullseye (outer unfilled circle + inner filled circle)
            if i + 1 < n and local_tag(children[i + 1]) == "circle":
                nxt = children[i + 1]
                cx1, cy1, r1 = fnum(nxt.get("cx")), fnum(nxt.get("cy")), fnum(nxt.get("r"))
                if abs(cx0 - cx1) < 2.0 and abs(cy0 - cy1) < 2.0:
                    outer_r = max(r0, r1)
                    inner_fill = norm_hex(nxt.get("fill"), "012D1D")
                    outer_stroke = norm_hex(el.get("stroke"), "012D1D")
                    wsp, cid = make_wsp_prst(
                        "EndBullseye", "ellipse",
                        (cx0 - outer_r) * sx, (cy0 - outer_r) * sy, 2 * outer_r * sx, 2 * outer_r * sy,
                        inner_fill, outer_stroke, max(int(round(4.0 * sx * 1.1)), 38100), cmpd="dbl",
                    )
                    shapes.append(wsp)
                    nodes.append({"id": cid, "x": cx0 - outer_r, "y": cy0 - outer_r, "w": 2 * outer_r, "h": 2 * outer_r, "prst": "ellipse"})
                    i += 2
                    continue
            fill = norm_hex(el.get("fill"), None)
            stroke = norm_hex(el.get("stroke"), None)
            wsp, cid = make_wsp_prst(
                "StartNode", "ellipse",
                (cx0 - r0) * sx, (cy0 - r0) * sy, 2 * r0 * sx, 2 * r0 * sy,
                fill, stroke, stroke_emu(el, sx),
            )
            shapes.append(wsp)
            nodes.append({"id": cid, "x": cx0 - r0, "y": cy0 - r0, "w": 2 * r0, "h": 2 * r0, "prst": "ellipse"})
            i += 1
            continue

        if tag == "line":
            x1, y1 = fnum(el.get("x1")), fnum(el.get("y1"))
            x2, y2 = fnum(el.get("x2")), fnum(el.get("y2"))
            pending_conns.append({
                "pts": [(x1, y1), (x2, y2)],
                "has_curve": False,
                "stroke": norm_hex(el.get("stroke"), "334155"),
                "sw": stroke_emu(el, sx, 1.5),
                "dashed": bool(el.get("stroke-dasharray")),
                "tail_end": marker_to_tail(el.get("marker-end")),
            })
            i += 1
            continue

        if tag == "path":
            d = el.get("d") or ""
            cmds, closed, has_curve = parse_svg_path(d)
            if cmds and not closed:
                pts = cmds_points(cmds)
                # Drop redundant hidden straight duplicate in ERD (HUAN_LUYEN_VIEN -> LOP_HOC straight behind BAO_LUU!)
                if fname == "hinh_2_7_erd.html" and len(pts) == 2 and abs(pts[0][0] - 132.5) < 1 and abs(pts[1][0] - 132.5) < 1 and abs(pts[0][1] - 860) < 2:
                    i += 1
                    continue
                pending_conns.append({
                    "pts": pts,
                    "has_curve": has_curve,
                    "stroke": norm_hex(el.get("stroke"), "334155"),
                    "sw": stroke_emu(el, sx, 1.5),
                    "dashed": bool(el.get("stroke-dasharray")),
                    "tail_end": marker_to_tail(el.get("marker-end")),
                })
            elif cmds and closed:
                wsp, _ = make_wsp_cust_path(
                    "ClosedPath", cmds, sx, sy,
                    norm_hex(el.get("fill"), None), norm_hex(el.get("stroke"), None),
                    stroke_emu(el, sx), fnum(el.get("fill-opacity"), 1.0),
                )
                shapes.append(wsp)
            i += 1
            continue

        if tag == "text":
            group = [extract_text_info(el, 0.0, 0.0)]
            j = i + 1
            while j < n and j not in consumed_indices and local_tag(children[j]) == "text":
                nxt = extract_text_info(children[j], 0.0, 0.0)
                prev = group[-1]
                dy = nxt["y"] - prev["y"]
                if (
                    abs(nxt["x"] - prev["x"]) < 1.5
                    and nxt["anchor"] == prev["anchor"]
                    and nxt["rot90"] == prev["rot90"]
                    and not prev["rot90"]
                    and 9.0 <= dy <= 24.0
                    and abs(nxt["fs"] - prev["fs"]) < 0.8
                    and ("halo" in nxt["cls"]) == ("halo" in prev["cls"])
                ):
                    group.append(nxt)
                    j += 1
                else:
                    break
            pending_labels.append(group)
            i = j
            continue

        i += 1

    # Merge chained open segments at non-node junction points (e.g. Activity elbows & merge trunks)
    pending_conns = merge_chained_connectors(pending_conns, nodes)

    # Pass 2: Emit true glued OOXML dynamic connectors!
    glued = half = unglued = 0
    is_uc = fname.startswith(("hinh_2_8_", "hinh_2_9_", "hinh_2_10_", "hinh_2_11_"))
    for c in pending_conns:
        pts = c["pts"]
        p_start, p_end = pts[0], pts[-1]
        src_id, src_idx, sx1, sy1 = match_endpoint(p_start[0], p_start[1], nodes, tol=65.0)
        dst_id, dst_idx, sx2, sy2 = match_endpoint(p_end[0], p_end[1], nodes, exclude_id=src_id, tol=65.0)

        if src_id and dst_id:
            glued += 1
        elif src_id or dst_id:
            half += 1
        else:
            unglued += 1

        src_horiz = src_idx in (1, 3) if src_idx is not None else False
        dst_horiz = dst_idx in (1, 3) if dst_idx is not None else False
        u_arch_coord = None
        adjs = None
        vert = False

        if is_uc or (len(pts) == 2 and not c["has_curve"] and (src_idx in (0, 2, 1, 3)) and (abs(sx2 - sx1) < 12 or abs(sy2 - sy1) < 12 or fname.startswith(("hinh_2_3_", "hinh_2_4_", "hinh_2_5_", "hinh_2_6_", "hinh_2_7_", "hinh_2_12_", "hinh_2_13_", "hinh_2_15_", "hinh_2_16_", "hinh_2_17_")))):
            # Straight arrow when direct 2-point line (unless opposite sides with big curve)
            if len(pts) == 2 and not c["has_curve"]:
                prst = "straightConnector1"
                vert = False
            else:
                prst = "bentConnector2" if src_horiz != dst_horiz else "bentConnector3"
                vert = not src_horiz
        elif c["has_curve"]:
            if src_idx == dst_idx and src_idx in (0, 2) and abs(sy2 - sy1) < 24:
                # Curved same-row arch (e.g., State Machine top/bottom loops)
                prst = "bentConnector5"
                vert = True
                if src_idx == 0:
                    u_arch_coord = min(p[1] for p in pts)
                else:
                    u_arch_coord = max(p[1] for p in pts)
            elif src_horiz != dst_horiz:
                prst = "curvedConnector2"
                vert = not src_horiz
            else:
                prst = "curvedConnector3"
                vert = not src_horiz
        else:
            # Multi-segment orthogonal polyline
            if src_idx == dst_idx and src_idx in (0, 2) and abs(sy2 - sy1) < 24:
                prst = "bentConnector5"
                vert = True
                u_arch_coord = min(p[1] for p in pts) if src_idx == 0 else max(p[1] for p in pts)
            elif src_idx == dst_idx and src_idx in (1, 3) and abs(sx2 - sx1) < 24:
                prst = "bentConnector5"
                vert = False
                u_arch_coord = min(p[0] for p in pts) if src_idx == 1 else max(p[0] for p in pts)
            elif src_horiz != dst_horiz:
                prst = "bentConnector2"
                vert = not src_horiz
            else:
                prst = "bentConnector3"
                vert = not src_horiz
                if len(pts) >= 4:
                    if not vert and abs(sx2 - sx1) > 8:
                        elbow_x = pts[1][0]
                        val = int(round((elbow_x - sx1) / (sx2 - sx1) * 100000))
                        adjs = [("adj1", max(10000, min(90000, val)))]
                    elif vert and abs(sy2 - sy1) > 8:
                        elbow_y = pts[1][1]
                        val = int(round((elbow_y - sy1) / (sy2 - sy1) * 100000))
                        adjs = [("adj1", max(10000, min(90000, val)))]

        shapes.append(make_glued_connector(
            f"Conn_{prst}", prst,
            sx1, sy1, sx2, sy2, sx, sy,
            src_id, src_idx, dst_id, dst_idx,
            c["stroke"] or "334155", c["sw"],
            dashed=c["dashed"], tail_end=c["tail_end"],
            vertical_start=vert, adjs=adjs, u_arch_coord=u_arch_coord,
        ))

    # Pass 3: Standalone labels ON TOP of connectors so text stays crisp & readable
    for grp in pending_labels:
        tb = emit_standalone_textbox(grp, sx, sy, cx, cy)
        if tb is not None:
            shapes.append(tb)

    return shapes, {"nodes": len(nodes), "glued": glued, "half": half, "unglued": unglued}


def build_canvas_drawing(svg_path: Path, cx: int, cy: int, canvas_name: str):
    parser = etree.XMLParser(recover=True)
    html_tree = etree.parse(str(svg_path), parser)
    svg_el = html_tree.getroot().find(f".//{{{SVG_NS}}}svg")
    if svg_el is None:
        svg_el = html_tree.getroot().find(".//svg")
    if svg_el is None:
        raise RuntimeError(f"No <svg> element found inside {svg_path}")

    vb = svg_el.get("viewBox") or f"0 0 {svg_el.get('width', '1200')} {svg_el.get('height', '600')}"
    _, _, vb_w, vb_h = [float(v) for v in re.split(r"[\s,]+", vb.strip())[:4]]
    sx = cx / vb_w
    sy = cy / vb_h

    fname = svg_path.name
    if fname == "hinh_2_1_bfd.html":
        shapes, stats = build_bfd_canvas(svg_el, sx, sy, cx, cy)
    elif fname == "hinh_2_14_sequence_datlop.html":
        shapes, stats = build_sequence_canvas(svg_el, sx, sy, cx, cy)
    else:
        shapes, stats = build_general_canvas(svg_el, fname, sx, sy, vb_w, vb_h, cx, cy)

    drawing = etree.Element(f"{W}drawing")
    inline = etree.SubElement(drawing, f"{WP}inline")
    inline.set("distT", "0"); inline.set("distB", "0"); inline.set("distL", "0"); inline.set("distR", "0")

    ext = etree.SubElement(inline, f"{WP}extent")
    ext.set("cx", str(cx)); ext.set("cy", str(cy))
    eff = etree.SubElement(inline, f"{WP}effectExtent")
    for k in ("l", "t", "r", "b"):
        eff.set(k, "0")
    docPr = etree.SubElement(inline, f"{WP}docPr")
    docPr.set("id", next_id()); docPr.set("name", canvas_name)
    etree.SubElement(inline, f"{WP}cNvGraphicFramePr")

    graphic = etree.SubElement(inline, f"{A}graphic")
    gd = etree.SubElement(graphic, f"{A}graphicData")
    gd.set("uri", WPC_NS)

    wpc = etree.SubElement(gd, f"{WPC}wpc")
    bg = etree.SubElement(wpc, f"{WPC}bg")
    bg_clr = etree.SubElement(etree.SubElement(bg, f"{A}solidFill"), f"{A}srgbClr")
    bg_clr.set("val", "FAFCFB")
    whole = etree.SubElement(wpc, f"{WPC}whole")
    w_ln = etree.SubElement(whole, f"{A}ln")
    w_ln.set("w", "9525")
    w_clr = etree.SubElement(etree.SubElement(w_ln, f"{A}solidFill"), f"{A}srgbClr")
    w_clr.set("val", "CBD5E1")

    for sh in shapes:
        wpc.append(sh)

    return drawing, len(shapes), stats


def main():
    assert SRC_DOCX.exists(), f"Missing source docx: {SRC_DOCX}"
    for key, fname in DIAGRAM_MAP.items():
        fp = HTML_DIR / fname
        assert fp.exists(), f"Missing SVG HTML source: {fp}"

    with zipfile.ZipFile(SRC_DOCX, "r") as zin:
        doc_xml = etree.fromstring(zin.read("word/document.xml"))
        rels_xml = etree.fromstring(zin.read("word/_rels/document.xml.rels"))
        rel_map = {el.get("Id"): el.get("Target") for el in rels_xml}

        ns_needed = {"a": A_NS, "wp": WP_NS, "wpc": WPC_NS, "wps": WPS_NS}
        missing_ns = {k: v for k, v in ns_needed.items() if k not in doc_xml.nsmap}
        if missing_ns:
            new_nsmap = dict(doc_xml.nsmap)
            new_nsmap.update(missing_ns)
            new_root = etree.Element(doc_xml.tag, attrib=doc_xml.attrib, nsmap=new_nsmap)
            for ch in doc_xml:
                new_root.append(ch)
            doc_xml = new_root

        ign = doc_xml.get(f"{MC}Ignorable")
        if ign is not None:
            parts = ign.split()
            for pfx in ("wpc", "wps"):
                if pfx not in parts:
                    parts.append(pfx)
            doc_xml.set(f"{MC}Ignorable", " ".join(parts))

        ps = doc_xml.xpath("//w:body/w:p", namespaces={"w": W_NS})
        replaced_media = set()
        replaced_rids = set()
        converted = total_shapes = total_nodes = total_glued = total_half = total_unglued = 0

        for i in range(1, len(ps)):
            cap_text = "".join(ps[i].xpath(".//w:t/text()", namespaces={"w": W_NS})).strip()
            matched_key = next((k for k in DIAGRAM_MAP if cap_text.startswith(k)), None)
            if not matched_key:
                continue

            prev = ps[i - 1]
            blips = prev.xpath(".//*[local-name()='blip']/@*[local-name()='embed']")
            exts = prev.xpath(".//*[local-name()='extent']")
            if not blips or not exts:
                continue

            rid = blips[0]
            media_target = rel_map.get(rid)
            cx = int(exts[0].get("cx"))
            cy = int(exts[0].get("cy"))
            svg_file = HTML_DIR / DIAGRAM_MAP[matched_key]
            cname = f"Canvas_{matched_key.replace(' ', '_').replace(':', '').replace('.', '_')}"

            new_drawing, n_shapes, st = build_canvas_drawing(svg_file, cx, cy, cname)
            old_drawings = prev.xpath(".//w:drawing", namespaces={"w": W_NS})
            assert len(old_drawings) == 1, f"Expected 1 drawing in {matched_key}, found {len(old_drawings)}"
            old_drawings[0].getparent().replace(old_drawings[0], new_drawing)

            replaced_rids.add(rid)
            if media_target:
                replaced_media.add("word/" + media_target.lstrip("/"))
            converted += 1
            total_shapes += n_shapes
            total_nodes += st["nodes"]
            total_glued += st["glued"]
            total_half += st["half"]
            total_unglued += st["unglued"]
            print(
                f"  OK {matched_key:11s} -> {DIAGRAM_MAP[matched_key]:34s} | "
                f"shapes={n_shapes:3d} nodes={st['nodes']:2d} glued={st['glued']:2d} "
                f"half={st['half']} unglued={st['unglued']}"
            )

        assert converted == 17, f"Expected 17 diagrams, converted {converted}!"
        print(
            f"\nTOTAL: {converted}/17 canvases | shapes={total_shapes} | "
            f"unified_nodes={total_nodes} | glued_connectors={total_glued} | "
            f"half={total_half} | unglued={total_unglued}"
        )

        for el in list(rels_xml):
            if el.get("Id") in replaced_rids:
                rels_xml.remove(el)

        new_doc_bytes = etree.tostring(doc_xml, xml_declaration=True, encoding="UTF-8", standalone=True)
        new_rels_bytes = etree.tostring(rels_xml, xml_declaration=True, encoding="UTF-8", standalone=True)

        with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename in replaced_media:
                    continue
                if item.filename == "word/document.xml":
                    zout.writestr(item, new_doc_bytes)
                elif item.filename == "word/_rels/document.xml.rels":
                    zout.writestr(item, new_rels_bytes)
                else:
                    zout.writestr(item, zin.read(item.filename))

    print(f"Saved: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
