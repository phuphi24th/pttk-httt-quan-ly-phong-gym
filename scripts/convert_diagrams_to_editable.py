# -*- coding: utf-8 -*-
"""Convert all 17 diagram PNGs (Hình 2.1 – Hình 2.17) inside the cleaned Word report
into 100% native editable Microsoft Word Inline Drawing Canvases (<wpc:wpc>) containing
native Word shapes (<wps:wsp>), directional connectors/arrows, and editable textboxes (<wps:txbx>).

Keeps DLA logo (image1.png), all 12 UI mockup PNGs (Hình 2.18–2.29), user edits
(ThS. Ngô Văn Linh, Tây Ninh), TOC/LOF/LOT fields, and two-tier Ref_k hyperlinks intact.
"""
import math
import re
import zipfile
from pathlib import Path
from lxml import etree

ROOT = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym")
HTML_DIR = ROOT / "assets" / "html_tmp"
SRC_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_v4.docx"
OUT_DOCX = ROOT / "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym_Editable.docx"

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
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
SVG_NS = "http://www.w3.org/2000/svg"

W = f"{{{W_NS}}}"
A = f"{{{A_NS}}}"
WP = f"{{{WP_NS}}}"
WPC = f"{{{WPC_NS}}}"
WPS = f"{{{WPS_NS}}}"
MC = f"{{{MC_NS}}}"
R = f"{{{R_NS}}}"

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
    # Fix any accidental double-escaped entity inside SVG source text (e.g. Hình 2.6)
    return s.replace("&amp;", "&")


def parse_path_tokens(d: str) -> list[str]:
    return re.findall(r"[MLQTCSHVZmlqtcshvz]|[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", d)


def parse_svg_path(d: str, ox: float = 0.0, oy: float = 0.0):
    """Return (commands, is_closed) where commands is list of tuples:
    ('M', x, y), ('L', x, y), ('Q', cx, cy, x, y), ('C', c1x, c1y, c2x, c2y, x, y), ('Z',)
    """
    toks = parse_path_tokens(d)
    i = 0
    cmds = []
    cur_x = cur_y = 0.0
    start_x = start_y = 0.0
    closed = False
    active = None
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
            # Convert quadratic Bezier (P0, C, P2) -> exact cubic Bezier (P0, C1, C2, P2)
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
            cmds.append(("C", c1x + ox, c1y + oy, c2x + ox, c2y + oy, x + ox, y + oy))
            cur_x, cur_y = x, y
        elif active in ("Z", "z"):
            cmds.append(("Z",))
            closed = True
            cur_x, cur_y = start_x, start_y
            active = None
        else:
            # Skip unexpected token defensively
            i += 1
    return cmds, closed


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


def make_txbx_content(lines: list[dict], sx: float, sy: float, jc="center", exact_line_svg: float | None = None, line_mult: float = 1.0):
    txbx = etree.Element(f"{WPS}txbx")
    content = etree.SubElement(txbx, f"{W}txbxContent")
    for info in lines:
        p = etree.SubElement(content, f"{W}p")
        pPr = etree.SubElement(p, f"{W}pPr")
        sp = etree.SubElement(pPr, f"{W}spacing")
        sp.set(f"{W}before", "0")
        sp.set(f"{W}after", "0")
        if exact_line_svg is not None:
            twips = max(int(round(exact_line_svg * sy / 12700.0 * 20.0)), 60)
            sp.set(f"{W}line", str(twips))
            sp.set(f"{W}lineRule", "exact")
        else:
            sp.set(f"{W}line", str(int(round(240 * line_mult))))
            sp.set(f"{W}lineRule", "auto")
        jc_el = etree.SubElement(pPr, f"{W}jc")
        jc_el.set(f"{W}val", jc)
        pt = info["fs"] * sx / 12700.0
        sz_hp = max(int(round(pt * 2.0)), 6)
        p.append(make_run_el(info["text"], sz_hp, info["color"], info["bold"], info["italic"], info["underline"]))
    return txbx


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


def make_ln_el(parent, stroke_hex: str | None, stroke_w_emu: int = 12700, dashed=False, tail_end: tuple[str, str, str] | None = None):
    ln = etree.SubElement(parent, f"{A}ln")
    if stroke_hex:
        ln.set("w", str(max(stroke_w_emu, 6350)))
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


def make_wsp_prst(
    name: str,
    prst: str,
    off_x: int,
    off_y: int,
    ext_cx: int,
    ext_cy: int,
    fill_hex: str | None,
    stroke_hex: str | None,
    stroke_w_emu: int = 12700,
    fill_opacity: float = 1.0,
    dashed: bool = False,
    adj_list: list[tuple[str, str]] | None = None,
    txbx_el=None,
    body_ins: tuple[int, int, int, int] = (20000, 10000, 20000, 10000),
    body_anchor: str = "ctr",
    body_wrap: str = "square",
    vert: str | None = None,
):
    wsp = etree.Element(f"{WPS}wsp")
    cNvPr = etree.SubElement(wsp, f"{WPS}cNvPr")
    cNvPr.set("id", next_id())
    cNvPr.set("name", name)
    cNvSpPr = etree.SubElement(wsp, f"{WPS}cNvSpPr")
    if txbx_el is not None:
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
    make_ln_el(spPr, stroke_hex, stroke_w_emu, dashed=dashed)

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
    return wsp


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
    tail_end=None,
    is_connector: bool = False,
):
    min_x, min_y, max_x, max_y = sample_bbox(cmds)
    emu_min_x = int(round(min_x * sx))
    emu_min_y = int(round(min_y * sy))
    emu_cx = max(int(round((max_x - min_x) * sx)), 12700)
    emu_cy = max(int(round((max_y - min_y) * sy)), 12700)

    wsp = etree.Element(f"{WPS}wsp")
    cNvPr = etree.SubElement(wsp, f"{WPS}cNvPr")
    cNvPr.set("id", next_id())
    cNvPr.set("name", name)
    if is_connector:
        etree.SubElement(wsp, f"{WPS}cNvCnPr")
    else:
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
    rect.set("l", "l")
    rect.set("t", "t")
    rect.set("r", "r")
    rect.set("b", "b")
    pathLst = etree.SubElement(cg, f"{A}pathLst")
    path_el = etree.SubElement(pathLst, f"{A}path")
    path_el.set("w", str(emu_cx))
    path_el.set("h", str(emu_cy))

    for c in cmds:
        op = c[0]
        if op == "M":
            mt = etree.SubElement(path_el, f"{A}moveTo")
            pt = etree.SubElement(mt, f"{A}pt")
            pt.set("x", str(int(round(c[1] * sx)) - emu_min_x))
            pt.set("y", str(int(round(c[2] * sy)) - emu_min_y))
        elif op == "L":
            lt = etree.SubElement(path_el, f"{A}lnTo")
            pt = etree.SubElement(lt, f"{A}pt")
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
    make_ln_el(spPr, stroke_hex, stroke_w_emu, dashed=dashed, tail_end=tail_end)
    etree.SubElement(wsp, f"{WPS}bodyPr")
    return wsp


def emit_standalone_textbox(lines: list[dict], sx: float, sy: float, canvas_cx: int, canvas_cy: int):
    if not lines:
        return None
    first = lines[0]
    has_halo = "halo" in first["cls"]
    max_chars = max(len(ln["text"]) for ln in lines)
    fs = first["fs"]
    n_lines = len(lines)

    if first["rot90"]:
        # Vertical rotated label (-90 deg)
        char_w_svg = fs * 0.62
        box_h_svg = max_chars * char_w_svg + 12
        box_w_svg = fs * 1.45 * n_lines + 6
        box_w_emu = int(round(box_w_svg * sx))
        box_h_emu = int(round(box_h_svg * sy))
        off_x = int(round(first["x"] * sx - box_w_emu / 2))
        off_y = int(round(first["y"] * sy - box_h_emu / 2))
        off_x = max(0, min(off_x, canvas_cx - box_w_emu))
        off_y = max(0, min(off_y, canvas_cy - box_h_emu))
        return make_wsp_prst(
            "LabelRot", "rect", off_x, off_y, box_w_emu, box_h_emu,
            "FFFFFF" if has_halo else None, None,
            fill_opacity=0.88 if has_halo else 1.0,
            txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.05),
            body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none", vert="vert270"
        )

    if has_halo:
        box_w_svg = max_chars * fs * 0.56 + 10
    else:
        box_w_svg = max_chars * fs * 0.66 + 18
    # Estimate height from line vertical span or font size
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

    return make_wsp_prst(
        "TextLabel", "rect", off_x, off_y, box_w_emu, box_h_emu,
        "FFFFFF" if has_halo else None, None,
        fill_opacity=0.88 if has_halo else 1.0,
        txbx_el=make_txbx_content(lines, sx, sy, jc=jc, exact_line_svg=line_svg if n_lines > 1 else None),
        body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none"
    )


def stroke_emu(el, sx: float, default: float = 1.4) -> int:
    sw = fnum(el.get("stroke-width"), default)
    return max(int(round(sw * sx * 1.1)), 9525)


def round_adj(rx: float, w: float, h: float) -> list[tuple[str, str]]:
    m = min(w, h)
    if m <= 0 or rx <= 0:
        return []
    val = int(round(min(rx / m, 0.5) * 100000))
    return [("adj", f"val {val}")]


def try_convert_group_pattern(g, ox: float, oy: float, sx: float, sy: float, canvas_cx: int, canvas_cy: int):
    """Detect structured SVG <g> patterns and emit smart Word shapes with text merged inside."""
    tx, ty = parse_translate(g.get("transform"))
    gx, gy = ox + tx, oy + ty
    children = [c for c in g if isinstance(c.tag, str)]
    tags = [local_tag(c) for c in children]
    if not tags:
        return []

    # 1. uc_ellipse: [ellipse, text+]
    if tags[0] == "ellipse" and all(t == "text" for t in tags[1:]) and len(tags) >= 2:
        el = children[0]
        cx, cy = fnum(el.get("cx")) + gx, fnum(el.get("cy")) + gy
        rx, ry = fnum(el.get("rx")), fnum(el.get("ry"))
        fill = norm_hex(el.get("fill"), "FFFFFF")
        stroke = norm_hex(el.get("stroke"), "1F4E79")
        lines = [extract_text_info(t, gx, gy) for t in children[1:]]
        return [make_wsp_prst(
            "UseCaseOval", "ellipse",
            (cx - rx) * sx, (cy - ry) * sy, 2 * rx * sx, 2 * ry * sy,
            fill, stroke, stroke_emu(el, sx),
            txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.08),
            body_ins=(14000, 6000, 14000, 6000), body_anchor="ctr"
        )]

    # 2. act_node: [rect, text+]
    if tags[0] == "rect" and all(t == "text" for t in tags[1:]) and len(tags) >= 2:
        el = children[0]
        x, y = fnum(el.get("x")) + gx, fnum(el.get("y")) + gy
        w, h = fnum(el.get("width")), fnum(el.get("height"))
        rx = fnum(el.get("rx"), 0)
        fill = norm_hex(el.get("fill"), "FFFFFF")
        stroke = norm_hex(el.get("stroke"), "059669")
        lines = [extract_text_info(t, gx, gy) for t in children[1:]]
        # Check if obj_state (blue underline first line)
        is_obj = len(lines) == 2 and lines[0]["underline"]
        prst = "roundRect" if rx > 2 else "rect"
        adj = round_adj(rx, w, h) if prst == "roundRect" else None
        return [make_wsp_prst(
            "ObjState" if is_obj else "ActNode", prst,
            x * sx, y * sy, w * sx, h * sy,
            fill, stroke, stroke_emu(el, sx),
            adj_list=adj,
            txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.06),
            body_ins=(12000, 6000, 12000, 6000), body_anchor="ctr"
        )]

    # 3. diamond: [polygon, text+]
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
            return [make_wsp_prst(
                "DecisionDiamond", "diamond",
                x * sx, y * sy, w * sx, h * sy,
                fill, stroke, stroke_emu(el, sx),
                txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.02),
                body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none"
            )]

    # 4. dfd_entity: [rect(outer), rect(accent 6px), text+]
    if len(tags) >= 3 and tags[0] == "rect" and tags[1] == "rect" and all(t == "text" for t in tags[2:]):
        r0, r1 = children[0], children[1]
        if fnum(r1.get("width")) <= 10:
            x, y = fnum(r0.get("x")) + gx, fnum(r0.get("y")) + gy
            w, h = fnum(r0.get("width")), fnum(r0.get("height"))
            fill0 = norm_hex(r0.get("fill"), "EEF4FA")
            stroke0 = norm_hex(r0.get("stroke"), "1F4E79")
            rx = fnum(r0.get("rx"), 4)
            ax, ay = fnum(r1.get("x")) + gx, fnum(r1.get("y")) + gy
            aw, ah = fnum(r1.get("width")), fnum(r1.get("height"))
            fill1 = norm_hex(r1.get("fill"), "1F4E79")
            lines = [extract_text_info(t, gx, gy) for t in children[2:]]
            return [
                make_wsp_prst(
                    "DFDEntity", "roundRect" if rx > 0 else "rect",
                    x * sx, y * sy, w * sx, h * sy, fill0, stroke0, stroke_emu(r0, sx),
                    adj_list=round_adj(rx, w, h) if rx > 0 else None,
                    txbx_el=make_txbx_content(lines, sx, sy, jc="center", line_mult=1.08),
                    body_ins=(int(round(8 * sx)), 8000, 10000, 8000), body_anchor="ctr"
                ),
                make_wsp_prst(
                    "DFDEntityAccent", "rect",
                    ax * sx, ay * sy, aw * sx, ah * sy, fill1, None
                ),
            ]

    # 5. dfd_store: [rect, line, line, line, line, text(id), text(name)]
    if tags == ["rect", "line", "line", "line", "line", "text", "text"]:
        r0 = children[0]
        x, y = fnum(r0.get("x")) + gx, fnum(r0.get("y")) + gy
        w, h = fnum(r0.get("width")), fnum(r0.get("height"))
        fill0 = norm_hex(r0.get("fill"), "E8F5EE")
        id_w = 34.0
        l_id = [extract_text_info(children[5], gx, gy)]
        l_nm = [extract_text_info(children[6], gx, gy)]
        border_col = "012D1D"
        bw = max(int(round(1.6 * sx * 1.1)), 11430)
        return [
            make_wsp_prst(
                "DFDStoreID", "rect",
                x * sx, y * sy, id_w * sx, h * sy, fill0, border_col, bw,
                txbx_el=make_txbx_content(l_id, sx, sy, jc="center"),
                body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none"
            ),
            make_wsp_prst(
                "DFDStoreName", "rect",
                (x + id_w) * sx, y * sy, (w - id_w) * sx, h * sy, fill0, None,
                txbx_el=make_txbx_content(l_nm, sx, sy, jc="left"),
                body_ins=(int(round(6 * sx)), 0, 4000, 0), body_anchor="ctr", body_wrap="none"
            ),
            make_wsp_cust_path(
                "DFDStoreTop", [("M", x + id_w, y), ("L", x + w, y)],
                sx, sy, None, border_col, bw, is_connector=True
            ),
            make_wsp_cust_path(
                "DFDStoreBot", [("M", x + id_w, y + h), ("L", x + w, y + h)],
                sx, sy, None, border_col, bw, is_connector=True
            ),
        ]

    # 6. uml_class_box: [rect(body), path(hdr), text(title), text(attr)+, line(sep), text(method)+]
    if len(tags) >= 5 and tags[0] == "rect" and tags[1] == "path" and tags[2] == "text" and "line" in tags[3:]:
        sep_idx = tags.index("line", 3)
        r0 = children[0]
        x, y = fnum(r0.get("x")) + gx, fnum(r0.get("y")) + gy
        w, h = fnum(r0.get("width")), fnum(r0.get("height"))
        hdr_hex = norm_hex(children[1].get("fill"), "1F4E79")
        stroke_hex = norm_hex(r0.get("stroke"), hdr_hex)
        title_line = [extract_text_info(children[2], gx, gy)]
        hdr_h = 25.0
        sep_y = fnum(children[sep_idx].get("y1")) + gy
        attr_lines = [extract_text_info(c, gx, gy) for c in children[3:sep_idx] if local_tag(c) == "text"]
        meth_lines = [extract_text_info(c, gx, gy) for c in children[sep_idx + 1:] if local_tag(c) == "text"]
        sw = stroke_emu(r0, sx)
        return [
            make_wsp_prst(
                "UMLClassHdr", "round2SameRect",
                x * sx, y * sy, w * sx, hdr_h * sy, hdr_hex, stroke_hex, sw,
                adj_list=[("adj1", "val 16000"), ("adj2", "val 0")],
                txbx_el=make_txbx_content(title_line, sx, sy, jc="center"),
                body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none"
            ),
            make_wsp_prst(
                "UMLClassAttrs", "rect",
                x * sx, (y + hdr_h) * sy, w * sx, (sep_y - (y + hdr_h)) * sy, "FFFFFF", stroke_hex, sw,
                txbx_el=make_txbx_content(attr_lines, sx, sy, jc="left", exact_line_svg=15.0),
                body_ins=(int(round(6 * sx)), int(round(3 * sy)), 4000, 2000), body_anchor="t", body_wrap="none"
            ),
            make_wsp_prst(
                "UMLClassMethods", "rect",
                x * sx, sep_y * sy, w * sx, ((y + h) - sep_y) * sy, "FFFFFF", stroke_hex, sw,
                txbx_el=make_txbx_content(meth_lines, sx, sy, jc="left", exact_line_svg=15.0),
                body_ins=(int(round(6 * sx)), int(round(3 * sy)), 4000, 2000), body_anchor="t", body_wrap="none"
            ),
        ]

    # 7. erd_box / dfd_process / state_box: [rect(body), path(hdr), text(hdr_title), text(body_rows)+]
    if len(tags) >= 4 and tags[0] == "rect" and tags[1] == "path" and tags[2] == "text" and all(t == "text" for t in tags[3:]):
        r0 = children[0]
        p1 = children[1]
        x, y = fnum(r0.get("x")) + gx, fnum(r0.get("y")) + gy
        w, h = fnum(r0.get("width")), fnum(r0.get("height"))
        rx = fnum(r0.get("rx"), 6)
        fill_body = norm_hex(r0.get("fill"), "FFFFFF")
        stroke_body = norm_hex(r0.get("stroke"), "1F4E79")
        hdr_hex = norm_hex(p1.get("fill"), stroke_body)
        # Extract header height from path's first L coordinate
        cmds, _ = parse_svg_path(p1.get("d") or "", gx, gy)
        hdr_h = 24.0
        if len(cmds) >= 2 and cmds[0][0] == "M":
            hdr_h = max(18.0, cmds[0][2] - y)
        hdr_line = [extract_text_info(children[2], gx, gy)]
        body_lines = [extract_text_info(c, gx, gy) for c in children[3:]]
        is_erd = any(ln["anchor"] == "start" for ln in body_lines)
        sw = stroke_emu(r0, sx)
        if is_erd:
            # ERD / DB Schema table box
            return [
                make_wsp_prst(
                    "ERDTableBody", "roundRect" if rx > 0 else "rect",
                    x * sx, y * sy, w * sx, h * sy, fill_body, stroke_body, sw,
                    adj_list=round_adj(rx, w, h) if rx > 0 else None,
                    txbx_el=make_txbx_content(body_lines, sx, sy, jc="left", exact_line_svg=16.0),
                    body_ins=(int(round(7 * sx)), int(round((hdr_h + 3) * sy)), 4000, 3000),
                    body_anchor="t", body_wrap="none"
                ),
                make_wsp_prst(
                    "ERDTableHdr", "round2SameRect",
                    x * sx, y * sy, w * sx, hdr_h * sy, hdr_hex, stroke_body, sw,
                    adj_list=[("adj1", "val 18000"), ("adj2", "val 0")],
                    txbx_el=make_txbx_content(hdr_line, sx, sy, jc="center"),
                    body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none"
                ),
            ]
        else:
            # DFD Process / State Machine box
            return [
                make_wsp_prst(
                    "ProcessBody", "roundRect" if rx > 0 else "rect",
                    x * sx, y * sy, w * sx, h * sy, fill_body, stroke_body, sw,
                    adj_list=round_adj(rx, w, h) if rx > 0 else None,
                    txbx_el=make_txbx_content(body_lines, sx, sy, jc="center", line_mult=1.08),
                    body_ins=(12000, int(round(hdr_h * sy)), 12000, 6000),
                    body_anchor="ctr", body_wrap="square"
                ),
                make_wsp_prst(
                    "ProcessHdr", "round2SameRect",
                    x * sx, y * sy, w * sx, hdr_h * sy, hdr_hex, stroke_body, sw,
                    adj_list=[("adj1", "val 25000"), ("adj2", "val 0")],
                    txbx_el=make_txbx_content(hdr_line, sx, sy, jc="center"),
                    body_ins=(0, 0, 0, 0), body_anchor="ctr", body_wrap="none"
                ),
            ]

    return None


def convert_elements(children, ox: float, oy: float, sx: float, sy: float, canvas_w: float, canvas_h: float, canvas_cx: int, canvas_cy: int, out_shapes: list):
    i = 0
    n = len(children)
    while i < n:
        el = children[i]
        tag = local_tag(el)
        if tag in ("defs", "title", "style", ""):
            i += 1
            continue

        if tag == "g":
            merged = try_convert_group_pattern(el, ox, oy, sx, sy, canvas_cx, canvas_cy)
            if merged is not None:
                out_shapes.extend(merged)
            else:
                tx, ty = parse_translate(el.get("transform"))
                sub = [c for c in el if isinstance(c.tag, str)]
                convert_elements(sub, ox + tx, oy + ty, sx, sy, canvas_w, canvas_h, canvas_cx, canvas_cy, out_shapes)
            i += 1
            continue

        if tag == "rect":
            x = fnum(el.get("x")) + ox
            y = fnum(el.get("y")) + oy
            w = fnum(el.get("width"))
            h = fnum(el.get("height"))
            # Skip SVG full-canvas background rects (handled by <wpc:bg> & <wpc:whole>)
            if (w >= canvas_w - 25 and h >= canvas_h - 25):
                i += 1
                continue
            rx = fnum(el.get("rx"), 0.0)
            fill = norm_hex(el.get("fill"), None)
            fill_op = fnum(el.get("fill-opacity"), 1.0)
            stroke = norm_hex(el.get("stroke"), None)
            sw = stroke_emu(el, sx)
            dashed = bool(el.get("stroke-dasharray"))

            # Check if flat BFD / simple box followed immediately by centered text lines inside it
            attached_lines = []
            j = i + 1
            if w <= 420 and h <= 110 and fill is not None:
                while j < n and local_tag(children[j]) == "text":
                    tinfo = extract_text_info(children[j], ox, oy)
                    if (x - 4 <= tinfo["x"] <= x + w + 4) and (y - 4 <= tinfo["y"] <= y + h + 4) and tinfo["anchor"] == "middle":
                        attached_lines.append(tinfo)
                        j += 1
                    else:
                        break

            prst = "roundRect" if rx > 0 else "rect"
            adj = round_adj(rx, w, h) if prst == "roundRect" else None
            if attached_lines:
                out_shapes.append(make_wsp_prst(
                    "DiagramBox", prst, x * sx, y * sy, w * sx, h * sy,
                    fill, stroke, sw, fill_opacity=fill_op, dashed=dashed, adj_list=adj,
                    txbx_el=make_txbx_content(attached_lines, sx, sy, jc="center", line_mult=1.08),
                    body_ins=(10000, 4000, 10000, 4000), body_anchor="ctr"
                ))
                i = j
            else:
                out_shapes.append(make_wsp_prst(
                    "RectShape", prst, x * sx, y * sy, w * sx, h * sy,
                    fill, stroke, sw, fill_opacity=fill_op, dashed=dashed, adj_list=adj
                ))
                i += 1
            continue

        if tag == "circle":
            cx, cy = fnum(el.get("cx")) + ox, fnum(el.get("cy")) + oy
            r = fnum(el.get("r"))
            fill = norm_hex(el.get("fill"), None)
            stroke = norm_hex(el.get("stroke"), None)
            out_shapes.append(make_wsp_prst(
                "Circle", "ellipse",
                (cx - r) * sx, (cy - r) * sy, 2 * r * sx, 2 * r * sy,
                fill, stroke, stroke_emu(el, sx)
            ))
            i += 1
            continue

        if tag == "ellipse":
            cx, cy = fnum(el.get("cx")) + ox, fnum(el.get("cy")) + oy
            rx, ry = fnum(el.get("rx")), fnum(el.get("ry"))
            fill = norm_hex(el.get("fill"), None)
            stroke = norm_hex(el.get("stroke"), None)
            out_shapes.append(make_wsp_prst(
                "Ellipse", "ellipse",
                (cx - rx) * sx, (cy - ry) * sy, 2 * rx * sx, 2 * ry * sy,
                fill, stroke, stroke_emu(el, sx)
            ))
            i += 1
            continue

        if tag == "line":
            x1, y1 = fnum(el.get("x1")) + ox, fnum(el.get("y1")) + oy
            x2, y2 = fnum(el.get("x2")) + ox, fnum(el.get("y2")) + oy
            stroke = norm_hex(el.get("stroke"), "334155")
            dashed = bool(el.get("stroke-dasharray"))
            tail = marker_to_tail(el.get("marker-end"))
            out_shapes.append(make_wsp_cust_path(
                "Connector", [("M", x1, y1), ("L", x2, y2)],
                sx, sy, None, stroke, stroke_emu(el, sx), dashed=dashed, tail_end=tail, is_connector=True
            ))
            i += 1
            continue

        if tag == "path":
            d = el.get("d") or ""
            cmds, closed = parse_svg_path(d, ox, oy)
            if cmds:
                fill = norm_hex(el.get("fill"), None)
                stroke = norm_hex(el.get("stroke"), None)
                fill_op = fnum(el.get("fill-opacity"), 1.0)
                dashed = bool(el.get("stroke-dasharray"))
                tail = marker_to_tail(el.get("marker-end"))
                out_shapes.append(make_wsp_cust_path(
                    "PathShape" if closed else "ArrowPath",
                    cmds, sx, sy, fill, stroke, stroke_emu(el, sx),
                    fill_opacity=fill_op, dashed=dashed, tail_end=tail, is_connector=(not closed)
                ))
            i += 1
            continue

        if tag == "text":
            group = [extract_text_info(el, ox, oy)]
            j = i + 1
            # Group consecutive multi-line standalone labels sharing x, anchor, color, halo
            while j < n and local_tag(children[j]) == "text":
                nxt = extract_text_info(children[j], ox, oy)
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
            tb = emit_standalone_textbox(group, sx, sy, canvas_cx, canvas_cy)
            if tb is not None:
                out_shapes.append(tb)
            i = j
            continue

        i += 1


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

    shapes = []
    children = [c for c in svg_el if isinstance(c.tag, str)]
    convert_elements(children, 0.0, 0.0, sx, sy, vb_w, vb_h, cx, cy, shapes)

    drawing = etree.Element(f"{W}drawing")
    inline = etree.SubElement(drawing, f"{WP}inline")
    inline.set("distT", "0")
    inline.set("distB", "0")
    inline.set("distL", "0")
    inline.set("distR", "0")

    ext = etree.SubElement(inline, f"{WP}extent")
    ext.set("cx", str(cx))
    ext.set("cy", str(cy))
    eff = etree.SubElement(inline, f"{WP}effectExtent")
    for k in ("l", "t", "r", "b"):
        eff.set(k, "0")
    docPr = etree.SubElement(inline, f"{WP}docPr")
    docPr.set("id", next_id())
    docPr.set("name", canvas_name)
    etree.SubElement(inline, f"{WP}cNvGraphicFramePr")

    graphic = etree.SubElement(inline, f"{A}graphic")
    gd = etree.SubElement(graphic, f"{A}graphicData")
    gd.set("uri", WPC_NS)

    wpc = etree.SubElement(gd, f"{WPC}wpc")
    bg = etree.SubElement(wpc, f"{WPC}bg")
    bg_sf = etree.SubElement(bg, f"{A}solidFill")
    bg_clr = etree.SubElement(bg_sf, f"{A}srgbClr")
    bg_clr.set("val", "FAFCFB")
    whole = etree.SubElement(wpc, f"{WPC}whole")
    w_ln = etree.SubElement(whole, f"{A}ln")
    w_ln.set("w", "9525")
    w_sf = etree.SubElement(w_ln, f"{A}solidFill")
    w_clr = etree.SubElement(w_sf, f"{A}srgbClr")
    w_clr.set("val", "CBD5E1")

    for sh in shapes:
        wpc.append(sh)

    return drawing, len(shapes)


def main():
    assert SRC_DOCX.exists(), f"Missing source docx: {SRC_DOCX}"
    for key, fname in DIAGRAM_MAP.items():
        fp = HTML_DIR / fname
        assert fp.exists(), f"Missing SVG HTML source: {fp}"

    with zipfile.ZipFile(SRC_DOCX, "r") as zin:
        doc_xml = etree.fromstring(zin.read("word/document.xml"))
        rels_xml = etree.fromstring(zin.read("word/_rels/document.xml.rels"))
        rel_map = {el.get("Id"): el.get("Target") for el in rels_xml}

        # Ensure required namespaces are declared on <w:document>
        ns_needed = {"a": A_NS, "wp": WP_NS, "wpc": WPC_NS, "wps": WPS_NS}
        missing_ns = {k: v for k, v in ns_needed.items() if k not in doc_xml.nsmap}
        if missing_ns:
            new_nsmap = dict(doc_xml.nsmap)
            new_nsmap.update(missing_ns)
            new_root = etree.Element(doc_xml.tag, attrib=doc_xml.attrib, nsmap=new_nsmap)
            for ch in doc_xml:
                new_root.append(ch)
            doc_xml = new_root

        # Ensure wpc wps appear in mc:Ignorable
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
        converted = 0
        total_shapes = 0

        for i in range(1, len(ps)):
            cap_text = "".join(ps[i].xpath(".//w:t/text()", namespaces={"w": W_NS})).strip()
            matched_key = None
            for k in DIAGRAM_MAP:
                if cap_text.startswith(k):
                    matched_key = k
                    break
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

            new_drawing, n_shapes = build_canvas_drawing(svg_file, cx, cy, cname)

            # Replace old <w:drawing> inside prev paragraph
            old_drawings = prev.xpath(".//w:drawing", namespaces={"w": W_NS})
            assert len(old_drawings) == 1, f"Expected 1 drawing in {matched_key}, found {len(old_drawings)}"
            old_d = old_drawings[0]
            old_d.getparent().replace(old_d, new_drawing)

            replaced_rids.add(rid)
            if media_target:
                replaced_media.add("word/" + media_target.lstrip("/"))
            converted += 1
            total_shapes += n_shapes
            print(f"  OK {matched_key:11s} -> {DIAGRAM_MAP[matched_key]:34s} | {n_shapes:3d} editable shapes | dropped {media_target}")

        assert converted == 17, f"Expected to convert 17 diagrams, converted {converted}!"
        print(f"\nTOTAL CONVERTED: {converted}/17 diagrams | {total_shapes} native Word editable shapes")

        # Remove unused <Relationship> entries for replaced PNG diagrams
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
