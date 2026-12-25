# -*- coding: utf-8 -*-
"""Generate 17 textbook-grade, modern academic minimalist Draw.io (.drawio) diagrams
for FitCore Gym & Fitness (Hình 2.1 – Hình 2.17).

Palette: Pure white background, crisp Navy (#1E3A5F) & Slate (#475569) strokes,
soft pale blue header tints (#EBF3FA / #F0F7FF / #F8FAFC), muted amber (#FEF3C7/#D97706)
for decisions/warnings, soft rose (#FEE2E2/#DC2626) for reject/violation paths.
Zero green blocks. Every connector is glued (source + target attributes).
"""
import html
from pathlib import Path
from lxml import etree

ROOT = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym")
OUT_DIR = ROOT / "assets" / "drawio"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Academic Minimalist Navy/Slate Palette
NAVY = "#1E3A5F"
BLUE = "#2563EB"
SKY = "#0284C7"
SLATE = "#475569"
DARK = "#0F172A"
MUTED = "#64748B"
BORDER_LT = "#CBD5E1"

ICE = "#EBF3FA"
PALE_SKY = "#F0F7FF"
WHISPER = "#F8FAFC"
WHITE = "#FFFFFF"

AMBER_BG = "#FEF3C7"
AMBER_BD = "#D97706"
AMBER_TX = "#92400E"

ROSE_BG = "#FEE2E2"
ROSE_BD = "#DC2626"
ROSE_TX = "#991B1B"


class DrawioDoc:
    def __init__(self, name: str, w: int, h: int, title: str = ""):
        self.name = name
        self.w = w
        self.h = h
        self._id = 1
        self.mxfile = etree.Element("mxfile", host="app.diagrams.net", modified="2026-12-24T00:00:00.000Z", version="24.7.0", type="device")
        self.diagram = etree.SubElement(self.mxfile, "diagram", id=name, name=name)
        self.model = etree.SubElement(
            self.diagram,
            "mxGraphModel",
            dx="0", dy="0", grid="0", gridSize="10", guides="1", tooltips="1",
            connect="1", arrows="1", fold="1", page="1", pageScale="1",
            pageWidth=str(w), pageHeight=str(h), background="#FFFFFF", math="0", shadow="0",
        )
        self.root = etree.SubElement(self.model, "root")
        etree.SubElement(self.root, "mxCell", id="0")
        etree.SubElement(self.root, "mxCell", id="1", parent="0")

        # Crisp subtle outer border + pure white backdrop (ensures consistent export margin)
        self.vertex(
            8, 8, w - 16, h - 16, "",
            f"rounded=1;arcSize=2;whiteSpace=wrap;html=1;fillColor={WHITE};strokeColor=#E2E8F0;strokeWidth=1;",
            parent="1",
        )
        if title:
            self.vertex(
                24, 16, w - 48, 32, title,
                f"text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;"
                f"fontFamily=Segoe UI;fontSize=16;fontStyle=1;fontColor={NAVY};",
            )

    def nid(self, prefix: str = "c") -> str:
        self._id += 1
        return f"{prefix}_{self._id}"

    def vertex(self, x, y, w, h, value: str, style: str, parent: str = "1", cid: str | None = None) -> str:
        cid = cid or self.nid("v")
        cell = etree.SubElement(self.root, "mxCell", id=cid, value=value, style=style, vertex="1", parent=parent)
        geom = etree.SubElement(cell, "mxGeometry", x=str(round(x, 1)), y=str(round(y, 1)), width=str(round(w, 1)), height=str(round(h, 1)))
        geom.set("as", "geometry")
        return cid

    def edge(
        self, src: str, dst: str, label: str = "", style: str = "",
        points: list[tuple[float, float]] | None = None,
        exit_xy: tuple[float, float] | None = None,
        entry_xy: tuple[float, float] | None = None,
        label_pos: float | None = None,
        label_offset: tuple[float, float] | None = None,
        parent: str = "1",
    ) -> str:
        cid = self.nid("e")
        parts = []
        if exit_xy is not None:
            parts.append(f"exitX={exit_xy[0]};exitY={exit_xy[1]};exitDx=0;exitDy=0;")
        if entry_xy is not None:
            parts.append(f"entryX={entry_xy[0]};entryY={entry_xy[1]};entryDx=0;entryDy=0;")
        full_style = style + "".join(parts)
        cell = etree.SubElement(self.root, "mxCell", id=cid, value=label, style=full_style, edge="1", parent=parent, source=src, target=dst)
        geom = etree.SubElement(cell, "mxGeometry", relative="1")
        geom.set("as", "geometry")
        if label_pos is not None:
            geom.set("x", str(label_pos))
        if label_offset is not None:
            pt = etree.SubElement(geom, "mxPoint", x=str(label_offset[0]), y=str(label_offset[1]))
            pt.set("as", "offset")
        if points:
            arr = etree.SubElement(geom, "Array")
            arr.set("as", "points")
            for px, py in points:
                etree.SubElement(arr, "mxPoint", x=str(round(px, 1)), y=str(round(py, 1)))
        return cid

    def save(self) -> Path:
        out = OUT_DIR / f"{self.name}.drawio"
        data = etree.tostring(self.mxfile, xml_declaration=True, encoding="UTF-8", pretty_print=True)
        out.write_bytes(data)
        return out


# ---------------- Shared Node Builders ----------------

def esc(s: str) -> str:
    return html.escape(s)


def dfd_entity(d: DrawioDoc, x, y, w, h, lines: list[str]) -> str:
    txt = "<br>".join(f"<b>{esc(ln)}</b>" for ln in lines)
    return d.vertex(
        x, y, w, h, txt,
        f"rounded=0;whiteSpace=wrap;html=1;fillColor={ICE};strokeColor={NAVY};strokeWidth=1.8;"
        f"fontFamily=Segoe UI;fontSize=12;fontColor={NAVY};align=center;verticalAlign=middle;",
    )


def dfd_process(d: DrawioDoc, x, y, w, h, pid: str, lines: list[str], hdr_fill=ICE, stroke=NAVY, hdr_tx=NAVY) -> str:
    body = "<br>".join(esc(ln) for ln in lines)
    style = (
        f"swimlane;startSize=24;rounded=1;arcSize=12;whiteSpace=wrap;html=1;"
        f"fillColor={WHITE};swimlaneFillColor={WHITE};strokeColor={stroke};strokeWidth=1.6;"
        f"headerFillColor={hdr_fill};"
        f"fontFamily=Segoe UI;fontSize=11.5;fontStyle=1;fontColor={hdr_tx};"
    )
    # Draw.io swimlane uses fillColor for header band and swimlaneFillColor for body
    sw_style = (
        f"swimlane;startSize=24;rounded=1;arcSize=10;collapsible=0;whiteSpace=wrap;html=1;"
        f"fillColor={hdr_fill};swimlaneFillColor={WHITE};strokeColor={stroke};strokeWidth=1.5;"
        f"fontFamily=Segoe UI;fontSize=11.5;fontStyle=1;fontColor={hdr_tx};"
    )
    cid = d.vertex(x, y, w, h, esc(pid), sw_style)
    d.vertex(
        0, 24, w, h - 24, body,
        f"text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;"
        f"fontFamily=Segoe UI;fontSize=11.5;fontStyle=0;fontColor={DARK};spacing=4;",
        parent=cid,
    )
    return cid


def dfd_store(d: DrawioDoc, x, y, w, h, sid: str, name: str) -> str:
    # Classic open-right DFD data store
    lbl = (
        f"<div style='display:flex;align-items:center;height:100%;font-family:Segoe UI;'>"
        f"<b style='color:{NAVY};padding:0 8px;border-right:1.5px solid {NAVY};'>{esc(sid)}</b>"
        f"<span style='color:{DARK};padding-left:8px;font-size:11px;font-weight:600;'>{esc(name)}</span></div>"
    )
    return d.vertex(
        x, y, w, h, lbl,
        f"shape=partialRectangle;right=0;top=1;bottom=1;left=1;whiteSpace=wrap;html=1;"
        f"fillColor={WHISPER};strokeColor={NAVY};strokeWidth=1.5;align=left;verticalAlign=middle;"
        f"spacingLeft=0;spacingRight=4;fontFamily=Segoe UI;fontSize=11;fontColor={DARK};",
    )


def flow_style(color=NAVY, dashed=False, curved=False, arrow="block", fill_arrow=True, width=1.4, fs=10.5) -> str:
    es = "curved=1;" if curved else "edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;"
    da = "dashed=1;dashPattern=6 4;" if dashed else ""
    ef = "1" if fill_arrow else "0"
    return (
        f"{es}html=1;strokeColor={color};strokeWidth={width};{da}"
        f"endArrow={arrow};endFill={ef};endSize=7;"
        f"fontFamily=Segoe UI;fontSize={fs};fontStyle=1;fontColor={color};"
        f"labelBackgroundColor={WHITE};labelBorderColor=none;"
    )


def uml_actor(d: DrawioDoc, x, y, label: str, w=42, h=70) -> str:
    return d.vertex(
        x, y, w, h, f"<b>{esc(label)}</b>",
        f"shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;"
        f"fillColor={ICE};strokeColor={NAVY};strokeWidth=1.7;"
        f"fontFamily=Segoe UI;fontSize=11.5;fontColor={NAVY};labelBackgroundColor={WHITE};",
    )


def uc_node(d: DrawioDoc, cx, cy, w, h, lines: list[str], fill=WHITE, stroke=NAVY, tx=DARK) -> str:
    txt = "<br>".join(esc(ln) for ln in lines)
    return d.vertex(
        cx - w / 2, cy - h / 2, w, h, txt,
        f"ellipse;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;"
        f"fontFamily=Segoe UI;fontSize=11;fontStyle=0;fontColor={tx};spacing=4;",
    )


def table_card(d: DrawioDoc, x, y, w, title: str, rows: list[str], hdr_fill=ICE, stroke=NAVY, hdr_tx=NAVY) -> tuple[str, float]:
    """Unified crisp ERD / DB Schema table card using Draw.io swimlane + single HTML body."""
    row_h = 16.5
    hh = 25
    body_h = len(rows) * row_h + 10
    h = hh + body_h
    html_rows = []
    for r in rows:
        is_pk = r.startswith("*")
        is_fk = r.startswith("#")
        txt = esc(r.lstrip("*#"))
        if is_pk:
            html_rows.append(f"<div style='line-height:1.35;color:{NAVY};font-weight:700;'><u>PK {txt}</u></div>")
        elif is_fk:
            html_rows.append(f"<div style='line-height:1.35;color:{SKY};font-style:italic;'>FK {txt}</div>")
        else:
            html_rows.append(f"<div style='line-height:1.35;color:#334155;'>{txt}</div>")
    sw_style = (
        f"swimlane;startSize={hh};rounded=1;arcSize=6;collapsible=0;whiteSpace=wrap;html=1;"
        f"fillColor={hdr_fill};swimlaneFillColor={WHITE};strokeColor={stroke};strokeWidth=1.5;"
        f"fontFamily=Segoe UI;fontSize=11.5;fontStyle=1;fontColor={hdr_tx};"
    )
    cid = d.vertex(x, y, w, h, esc(title), sw_style)
    d.vertex(
        0, hh, w, body_h, "".join(html_rows),
        f"text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;align=left;verticalAlign=top;"
        f"spacingLeft=8;spacingRight=4;spacingTop=4;spacingBottom=4;fontFamily=Segoe UI;fontSize=10.3;overflow=hidden;",
        parent=cid,
    )
    return cid, h


def uml_class_card(d: DrawioDoc, x, y, w, name: str, attrs: list[str], methods: list[str], hdr_fill=ICE, stroke=NAVY) -> tuple[str, float]:
    hh = 25
    row_h = 15.5
    ah = len(attrs) * row_h + 8
    mh = len(methods) * row_h + 8
    h = hh + ah + mh
    sw_style = (
        f"swimlane;startSize={hh};rounded=1;arcSize=5;collapsible=0;whiteSpace=wrap;html=1;"
        f"fillColor={hdr_fill};swimlaneFillColor={WHITE};strokeColor={stroke};strokeWidth=1.5;"
        f"fontFamily=Segoe UI;fontSize=11.5;fontStyle=1;fontColor={NAVY};"
    )
    cid = d.vertex(x, y, w, h, esc(name), sw_style)
    a_html = "".join(f"<div style='line-height:1.35;color:#334155;'>{esc(a)}</div>" for a in attrs)
    m_html = "".join(f"<div style='line-height:1.35;color:{DARK};font-weight:600;'>{esc(m)}</div>" for m in methods)
    d.vertex(
        0, hh, w, ah, a_html,
        f"text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;align=left;verticalAlign=top;"
        f"spacingLeft=7;spacingRight=4;spacingTop=3;fontFamily=Segoe UI;fontSize=10.2;",
        parent=cid,
    )
    d.vertex(
        0, hh + ah, w, mh, m_html,
        f"text;html=1;whiteSpace=wrap;strokeColor={BORDER_LT};strokeWidth=1;fillColor=none;"
        f"shape=partialRectangle;left=0;right=0;bottom=0;top=1;"
        f"align=left;verticalAlign=top;spacingLeft=7;spacingRight=4;spacingTop=3;fontFamily=Segoe UI;fontSize=10.2;",
        parent=cid,
    )
    return cid, h


def legend_bar(d: DrawioDoc, x, y, w, h, text_html: str, fill=WHISPER, stroke=BORDER_LT, tx=SLATE):
    return d.vertex(
        x, y, w, h, text_html,
        f"rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;"
        f"fontFamily=Segoe UI;fontSize=11;fontColor={tx};align=center;verticalAlign=middle;spacingLeft=12;spacingRight=12;",
    )


def act_box(d: DrawioDoc, cx, cy, w, h, lines: list[str], fill=PALE_SKY, stroke=NAVY, tx=DARK) -> str:
    txt = "<br>".join(esc(ln) for ln in lines)
    return d.vertex(
        cx - w / 2, cy - h / 2, w, h, txt,
        f"rounded=1;arcSize=26;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;"
        f"fontFamily=Segoe UI;fontSize=11;fontStyle=0;fontColor={tx};spacing=4;",
    )


def uml_end_node(d: DrawioDoc, cx, cy, color=NAVY) -> str:
    """True UML bullseye Final State (white outer ring + solid inner dot)."""
    outer = d.vertex(cx - 14, cy - 14, 28, 28, "", f"ellipse;fillColor={WHITE};strokeColor={color};strokeWidth=1.8;")
    d.vertex(cx - 7, cy - 7, 14, 14, "", f"ellipse;fillColor={color};strokeColor={color};")
    return outer


def diamond_node(d: DrawioDoc, cx, cy, w, h, lines: list[str]) -> str:
    txt = "<br>".join(esc(ln) for ln in lines)
    return d.vertex(
        cx - w / 2, cy - h / 2, w, h, txt,
        f"rhombus;whiteSpace=wrap;html=1;fillColor={AMBER_BG};strokeColor={AMBER_BD};strokeWidth=1.5;"
        f"fontFamily=Segoe UI;fontSize=10.5;fontStyle=1;fontColor={DARK};spacing=2;",
    )


# ============================================================
# 1. HINH 2.1: BFD
# ============================================================
def gen_bfd():
    W, H = 1320, 690
    d = DrawioDoc("hinh_2_1_bfd", W, H, "SƠ ĐỒ PHÂN CẤP CHỨC NĂNG (BFD) – HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE")
    root = d.vertex(
        (W - 380) / 2, 62, 380, 58,
        "<b>HỆ THỐNG QUẢN LÝ PHÒNG GYM</b><br>FITCORE GYM &amp; FITNESS",
        f"rounded=1;arcSize=14;whiteSpace=wrap;html=1;fillColor={NAVY};strokeColor={NAVY};strokeWidth=1.5;"
        f"fontFamily=Segoe UI;fontSize=13.5;fontColor={WHITE};",
    )
    groups = [
        ("1. Quản lý hệ thống<br>&amp; Phân quyền", [
            "1.1. Đăng nhập &amp;<br>Đổi mật khẩu",
            "1.2. Quản lý tài khoản<br>người dùng",
            "1.3. Phân quyền vai trò<br>(RBAC 4 nhóm)",
            "1.4. Cấu hình tham số<br>&amp; Sao lưu dữ liệu",
        ]),
        ("2. Quản lý hội viên<br>&amp; Gói tập", [
            "2.1. Quản lý danh mục<br>gói tập",
            "2.2. Quản lý hồ sơ<br>hội viên",
            "2.3. Đăng ký gói tập<br>&amp; Thanh toán",
            "2.4. Gia hạn, bảo lưu,<br>nâng cấp, chuyển nhượng",
        ]),
        ("3. Vận hành<br>Check-in &amp; Điểm danh", [
            "3.1. Quét mã QR / Thẻ<br>Check-in &amp; Check-out",
            "3.2. Kiểm tra gói hợp lệ<br>(nhiều gói song song)",
            "3.3. Tự động trừ buổi<br>&amp; Ghi nhật ký tập",
            "3.4. Điểm danh lớp nhóm<br>&amp; Buổi tập PT 1-1",
        ]),
        ("4. Lớp học, Đặt chỗ<br>&amp; Vi phạm", [
            "4.1. Quản lý lịch lớp<br>(chống trùng phòng/HLV)",
            "4.2. Đặt lớp &amp; Hàng chờ<br>tự động",
            "4.3. Hủy lớp &amp; Đôn người<br>từ hàng chờ",
            "4.4. Quản lý vi phạm<br>&amp; Khóa quyền đặt lớp",
        ]),
        ("5. Huấn luyện viên<br>&amp; Chấm công", [
            "5.1. Quản lý hồ sơ<br>huấn luyện viên",
            "5.2. Phân công lớp học<br>&amp; Lịch dạy PT",
            "5.3. Chấm công buổi dạy<br>của HLV",
            "5.4. Tính hoa hồng &amp;<br>Thưởng vượt KPI",
        ]),
        ("6. Tra cứu &amp;<br>Báo cáo thống kê", [
            "6.1. Tra cứu gói tập,<br>lớp học, lịch sử tập",
            "6.2. Thống kê doanh thu<br>theo gói &amp; thời gian",
            "6.3. Thống kê hội viên,<br>chuyên cần &amp; tỷ lệ gia hạn",
            "6.4. Xuất báo cáo<br>hoa hồng &amp; lương HLV",
        ]),
    ]
    gw, gh, gap = 196, 60, 16
    sx = (W - (6 * gw + 5 * gap)) / 2
    gy = 164
    tree_st = f"edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor={SLATE};strokeWidth=1.4;endArrow=none;"

    for i, (gname, items) in enumerate(groups):
        gx = sx + i * (gw + gap)
        mod = d.vertex(
            gx, gy, gw, gh, f"<b>{gname}</b>",
            f"rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor={ICE};strokeColor={NAVY};strokeWidth=1.6;"
            f"fontFamily=Segoe UI;fontSize=11.5;fontColor={NAVY};",
        )
        d.edge(root, mod, "", tree_st, points=[(W / 2, 142), (gx + gw / 2, 142)], exit_xy=(0.5, 1), entry_xy=(0.5, 0))
        spine_x = gx + 10
        ch_h, ch_gap = 68, 22
        y0 = gy + gh + 32
        for j, item in enumerate(items):
            cy = y0 + j * (ch_h + ch_gap)
            lf = d.vertex(
                gx + 22, cy, gw - 22, ch_h, item,
                f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor={WHITE};strokeColor=#94A3B8;strokeWidth=1.2;"
                f"fontFamily=Segoe UI;fontSize=11;fontColor={DARK};spacing=4;",
            )
            d.edge(
                mod, lf, "",
                f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor={NAVY};strokeWidth=1.2;endArrow=none;",
                points=[(spine_x, gy + gh), (spine_x, cy + ch_h / 2)],
                exit_xy=(0.05, 1), entry_xy=(0, 0.5),
            )
    legend_bar(d, 190, 628, W - 380, 36, "<b>Ghi chú:</b> Mức 0 (Hệ thống chính) &nbsp;•&nbsp; Mức 1 (6 phân hệ nghiệp vụ cốt lõi) &nbsp;•&nbsp; Mức 2 (24 chức năng chi tiết)")
    return d.save()


# ============================================================
# 2. HINH 2.2: DFD Context
# ============================================================
def gen_dfd_context():
    W, H = 1140, 610
    d = DrawioDoc("hinh_2_2_dfd_context", W, H, "SƠ ĐỒ LUỒNG DỮ LIỆU MỨC NGỮ CẢNH (DFD CONTEXT)")
    sys_p = dfd_process(d, 415, 225, 310, 145, "0", ["HỆ THỐNG QUẢN LÝ", "PHÒNG GYM FITCORE", "(FitCore Gym & Fitness)"], hdr_fill=NAVY, stroke=NAVY, hdr_tx=WHITE)
    hv = dfd_entity(d, 55, 92, 185, 68, ["HỘI VIÊN"])
    hlv = dfd_entity(d, 55, 422, 185, 68, ["HUẤN LUYỆN VIÊN", "(PT / GV lớp nhóm)"])
    lt = dfd_entity(d, 900, 92, 185, 68, ["NHÂN VIÊN", "LỄ TÂN"])
    ql = dfd_entity(d, 900, 422, 185, 68, ["QUẢN LÝ /", "CHỦ PHÒNG GYM"])

    in_st = flow_style(NAVY, curved=True, width=1.6, fs=10.5)
    out_st = flow_style(SKY, curved=True, width=1.6, fs=10.5)

    d.edge(hv, sys_p, "Thông tin đăng ký, yêu cầu<br>đặt/hủy lớp, bảo lưu, gia hạn", in_st, points=[(365, 118)], exit_xy=(1, 0.35), entry_xy=(0.25, 0))
    d.edge(sys_p, hv, "Thẻ/QR, phiếu thu, lịch lớp,<br>thông báo hàng chờ &amp; vi phạm", out_st, points=[(245, 260)], exit_xy=(0, 0.35), entry_xy=(0.55, 1))

    d.edge(hlv, sys_p, "Điểm danh lớp/PT,<br>đề nghị lịch rảnh", in_st, points=[(370, 448)], exit_xy=(1, 0.35), entry_xy=(0.25, 1))
    d.edge(sys_p, hlv, "Lịch dạy, danh sách học viên,<br>bảng chấm công &amp; hoa hồng", out_st, points=[(245, 338)], exit_xy=(0, 0.72), entry_xy=(0.55, 0))

    d.edge(lt, sys_p, "Hồ sơ hội viên, thu phí,<br>quét check-in, xử lý bảo lưu", in_st, points=[(775, 118)], exit_xy=(0, 0.35), entry_xy=(0.75, 0))
    d.edge(sys_p, lt, "Trạng thái gói hợp lệ, phiếu thu,<br>cảnh báo vi phạm / bảo lưu", out_st, points=[(895, 260)], exit_xy=(1, 0.35), entry_xy=(0.45, 1))

    d.edge(ql, sys_p, "Cấu hình gói tập, lịch lớp,<br>phân quyền &amp; tham số nghiệp vụ", in_st, points=[(770, 448)], exit_xy=(0, 0.35), entry_xy=(0.75, 1))
    d.edge(sys_p, ql, "Báo cáo doanh thu, hội viên,<br>tỷ lệ gia hạn &amp; hoa hồng HLV", out_st, points=[(895, 338)], exit_xy=(1, 0.72), entry_xy=(0.45, 0))

    legend_bar(
        d, 290, 540, 560, 38,
        f"<b style='color:{NAVY};'>━━▶</b>&nbsp; Luồng dữ liệu đầu vào &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; "
        f"<b style='color:{SKY};'>━━▶</b>&nbsp; Luồng dữ liệu đầu ra / phản hồi",
    )
    return d.save()


# ============================================================
# 3. HINH 2.3: DFD Level 0
# ============================================================
def gen_dfd_level0():
    W, H = 1360, 840
    d = DrawioDoc("hinh_2_3_dfd_level0", W, H, "SƠ ĐỒ LUỒNG DỮ LIỆU MỨC 0 (DFD LEVEL 0) – TOÀN HỆ THỐNG FITCORE")
    hv = dfd_entity(d, 36, 108, 148, 60, ["HỘI VIÊN"])
    lt = dfd_entity(d, 36, 378, 148, 60, ["NHÂN VIÊN", "LỄ TÂN"])
    hlv = dfd_entity(d, 1172, 228, 152, 60, ["HUẤN LUYỆN", "VIÊN"])
    ql = dfd_entity(d, 1172, 578, 152, 60, ["QUẢN LÝ /", "CHỦ PHÒNG"])

    p1 = dfd_process(d, 286, 98, 210, 82, "1.0", ["Quản lý hội viên &", "Danh mục gói tập"])
    p2 = dfd_process(d, 594, 98, 210, 82, "2.0", ["Đăng ký, gia hạn, bảo lưu", "& Thanh toán"])
    p3 = dfd_process(d, 286, 366, 210, 82, "3.0", ["Check-in, Check-out", "& Điểm danh"])
    p4 = dfd_process(d, 594, 366, 210, 82, "4.0", ["Đặt lớp, hàng chờ", "& Xử lý vi phạm"])
    p5 = dfd_process(d, 286, 616, 210, 82, "5.0", ["Quản lý lớp học, HLV", "& Tính hoa hồng"])
    p6 = dfd_process(d, 594, 616, 210, 82, "6.0", ["Tra cứu, Báo cáo", "& Phân quyền"])

    s1 = dfd_store(d, 916, 86, 200, 38, "D1", "HOI_VIEN")
    s2 = dfd_store(d, 916, 144, 200, 38, "D2", "GOI_TAP & DANG_KY")
    s3 = dfd_store(d, 916, 202, 200, 38, "D3", "THANH_TOAN & BAO_LUU")
    s4 = dfd_store(d, 916, 298, 200, 38, "D4", "DIEM_DANH")
    s5 = dfd_store(d, 916, 376, 200, 38, "D5", "LOP_HOC & DAT_CHO")
    s6 = dfd_store(d, 916, 448, 200, 38, "D6", "VI_PHAM")
    s7 = dfd_store(d, 916, 548, 200, 38, "D7", "HLV & BUOI_PT")
    s8 = dfd_store(d, 916, 638, 200, 38, "D8", "TAI_KHOAN & THAM_SO")

    st_in = flow_style(NAVY, width=1.4, fs=10)
    st_in_d = flow_style(NAVY, dashed=True, width=1.3, fs=10)
    st_out = flow_style(SKY, width=1.4, fs=10)
    st_out_d = flow_style(SKY, dashed=True, width=1.3, fs=10)
    st_db = flow_style(SLATE, width=1.2, fs=9.5)

    # Actors <-> Processes
    d.edge(hv, p1, "Hồ sơ ĐK", st_in, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(hv, p4, "Yêu cầu đặt/hủy lớp", st_in_d, points=[(236, 155), (236, 276), (650, 276)], exit_xy=(1, 0.8), entry_xy=(0.27, 0))
    d.edge(hv, lt, "Trình thẻ<br>đến tập", st_out_d, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(lt, p3, "Quét QR/<br>Thẻ HV", st_in, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(lt, p2, "Thu phí /<br>Bảo lưu", st_in_d, points=[(236, 386), (236, 250), (636, 250)], exit_xy=(1, 0.2), entry_xy=(0.2, 1))

    d.edge(hlv, p3, "Điểm danh lớp/PT", st_in, points=[(856, 248), (856, 326), (455, 326)], exit_xy=(0, 0.35), entry_xy=(0.8, 0))
    d.edge(hlv, p5, "Lịch dạy &amp; hoa hồng", st_out, points=[(1142, 272), (1142, 514), (446, 514)], exit_xy=(0, 0.72), entry_xy=(0.76, 0))

    d.edge(ql, p6, "Yêu cầu thống kê &amp; cấu hình", st_in, points=[(1142, 620), (1142, 730), (748, 730)], exit_xy=(0, 0.72), entry_xy=(0.74, 1))
    d.edge(p6, ql, "Báo cáo tổng hợp", st_out, points=[(856, 688), (1035, 688), (1142, 600)], exit_xy=(1, 0.88), entry_xy=(0, 0.35))

    # Process <-> Process
    d.edge(p1, p2, "Mã HV &amp;<br>gói tập", st_out, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(p3, p4, "DS có mặt /<br>vắng mặt", st_out, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(p5, p3, "Lịch lớp &amp; PT", st_out, exit_xy=(0.5, 0), entry_xy=(0.5, 1))
    d.edge(p2, p4, "Gói hợp lệ", st_out, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(p4, p6, "Dữ liệu<br>vi phạm/lớp", st_out, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(p5, p6, "Công &amp;<br>hoa hồng", st_out, exit_xy=(1, 0.5), entry_xy=(0, 0.5))

    # Process -> Stores
    d.edge(p1, s1, "", st_db, points=[(391, 68), (1016, 68)], exit_xy=(0.5, 0), entry_xy=(0.5, 0))
    d.edge(p2, s2, "", st_db, exit_xy=(1, 0.4), entry_xy=(0, 0.5))
    d.edge(p2, s3, "", st_db, points=[(860, 162), (860, 221)], exit_xy=(1, 0.78), entry_xy=(0, 0.5))
    d.edge(p3, s4, "", st_db, points=[(542, 390), (542, 317)], exit_xy=(1, 0.3), entry_xy=(0, 0.5))
    d.edge(p4, s5, "", st_db, exit_xy=(1, 0.35), entry_xy=(0, 0.5))
    d.edge(p4, s6, "", st_db, points=[(860, 422), (860, 467)], exit_xy=(1, 0.68), entry_xy=(0, 0.5))
    d.edge(p5, s7, "", st_db, points=[(542, 640), (542, 567)], exit_xy=(1, 0.3), entry_xy=(0, 0.5))
    d.edge(p6, s8, "", st_db, exit_xy=(1, 0.5), entry_xy=(0, 0.5))

    legend_bar(d, 220, 768, 920, 42, "<b>Chú giải:</b> Hộp vuông = Tác nhân ngoài &nbsp;•&nbsp; Hộp bo góc có mã = Tiến trình (1.0–6.0) &nbsp;•&nbsp; Khung mở D1–D8 = Kho dữ liệu &nbsp;•&nbsp; Nét đứt = Điều phối gián tiếp")
    return d.save()


# ============================================================
# 4. HINH 2.4: DFD Level 1 - 2.0
# ============================================================
def gen_dfd_l1_dangky():
    W, H = 1260, 680
    d = DrawioDoc("hinh_2_4_dfd_level1_dangky", W, H, "DFD MỨC 1 – TIẾN TRÌNH 2.0: ĐĂNG KÝ GÓI TẬP, GIA HẠN, BẢO LƯU & THANH TOÁN")
    hv = dfd_entity(d, 38, 165, 152, 62, ["HỘI VIÊN"])
    lt = dfd_entity(d, 38, 412, 152, 62, ["NHÂN VIÊN", "LỄ TÂN"])

    p21 = dfd_process(d, 290, 118, 210, 82, "2.1", ["Tiếp nhận đăng ký &", "Kiểm tra điều kiện gói"])
    p22 = dfd_process(d, 290, 316, 210, 82, "2.2", ["Xử lý gia hạn, bảo lưu,", "nâng cấp, chuyển nhượng"])
    p23 = dfd_process(d, 608, 214, 210, 82, "2.3", ["Tính phí, ưu đãi &", "Ghi nhận thanh toán"])
    p24 = dfd_process(d, 608, 418, 210, 82, "2.4", ["Cập nhật trạng thái gói", "& Ngày hết hạn mới"])
    p25 = dfd_process(d, 932, 316, 210, 82, "2.5", ["Xuất hợp đồng,", "phiếu thu & mã thẻ QR"])

    s1 = dfd_store(d, 945, 96, 250, 38, "D1", "HOI_VIEN")
    s2 = dfd_store(d, 945, 160, 250, 38, "D2", "GOI_TAP & DANG_KY")
    s3 = dfd_store(d, 945, 518, 250, 38, "D3", "THANH_TOAN & BAO_LUU")
    s8 = dfd_store(d, 945, 576, 250, 38, "D8", "THAM_SO (giảm giá, phí)")

    st_in = flow_style(NAVY, width=1.4, fs=10)
    st_out = flow_style(SKY, width=1.4, fs=10)
    st_out_d = flow_style(SKY, dashed=True, width=1.4, fs=10)
    st_db = flow_style(SLATE, width=1.2, fs=9.5)

    d.edge(hv, p21, "Chọn gói mới", st_in, exit_xy=(1, 0.35), entry_xy=(0, 0.5))
    d.edge(hv, p22, "Yêu cầu gia hạn/<br>bảo lưu/chuyển", st_in, points=[(236, 208), (236, 342)], exit_xy=(1, 0.72), entry_xy=(0, 0.32))
    d.edge(lt, p22, "", st_in, points=[(236, 428), (236, 372)], exit_xy=(1, 0.25), entry_xy=(0, 0.68))
    d.edge(lt, p23, "Xác nhận tiền mặt /<br>Chuyển khoản / Thẻ", st_in, points=[(552, 444), (552, 275)], exit_xy=(1, 0.55), entry_xy=(0, 0.74))

    d.edge(p21, p23, "Thông tin gói", st_out, points=[(552, 159), (552, 236)], exit_xy=(1, 0.5), entry_xy=(0, 0.28))
    d.edge(p22, p23, "Phí chênh / phí CN", st_out, exit_xy=(1, 0.45), entry_xy=(0, 0.52))
    d.edge(p23, p24, "Đã thanh toán", st_out, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(p24, p25, "Hồ sơ đã duyệt", st_out, points=[(876, 459), (876, 372)], exit_xy=(1, 0.5), entry_xy=(0, 0.68))
    d.edge(p25, hv, "Hợp đồng, phiếu thu, ngày hết hạn mới &amp; mã QR hội viên", st_out_d, points=[(1222, 357), (1222, 640), (20, 640), (20, 196)], exit_xy=(1, 0.5), entry_xy=(0, 0.5))

    d.edge(p21, s1, "", st_db, points=[(720, 115), (945, 115)], exit_xy=(1, 0.2), entry_xy=(0, 0.5))
    d.edge(p24, s2, "", st_db, points=[(876, 434), (876, 179)], exit_xy=(1, 0.2), entry_xy=(0, 0.5))
    d.edge(p24, s3, "", st_db, points=[(876, 480), (876, 537)], exit_xy=(1, 0.75), entry_xy=(0, 0.5))
    d.edge(s8, p23, "Quy tắc phí/giảm giá", flow_style(SLATE, dashed=True, width=1.2, fs=9.5), points=[(848, 595), (848, 268)], exit_xy=(0, 0.5), entry_xy=(1, 0.66))
    return d.save()


# ============================================================
# 5. HINH 2.5: DFD Level 1 - 3.0
# ============================================================
def gen_dfd_l1_checkin():
    W, H = 1260, 640
    d = DrawioDoc("hinh_2_5_dfd_level1_checkin", W, H, "DFD MỨC 1 – TIẾN TRÌNH 3.0: CHECK-IN, CHECK-OUT & ĐIỂM DANH")
    hv = dfd_entity(d, 38, 176, 148, 62, ["HỘI VIÊN"])
    lt = dfd_entity(d, 38, 376, 148, 62, ["NHÂN VIÊN", "LỄ TÂN"])
    hlv = dfd_entity(d, 1072, 432, 148, 62, ["HUẤN LUYỆN", "VIÊN"])

    p31 = dfd_process(d, 286, 176, 205, 84, "3.1", ["Tiếp nhận mã QR /", "Thẻ hội viên"])
    p32 = dfd_process(d, 588, 176, 212, 84, "3.2", ["Kiểm tra & chọn gói hợp lệ", "(trong nhiều gói song song)"])
    p33 = dfd_process(d, 588, 366, 212, 84, "3.3", ["Trừ 1 buổi (nếu gói buổi)", "& Kiểm tra hạn tối đa"])
    p34 = dfd_process(d, 286, 366, 205, 84, "3.4", ["Ghi nhận Check-in /", "Check-out & Điểm danh"])

    s1 = dfd_store(d, 922, 92, 224, 38, "D1", "HOI_VIEN")
    s2 = dfd_store(d, 922, 172, 224, 38, "D2", "DANG_KY_GOI")
    s4 = dfd_store(d, 922, 252, 224, 38, "D4", "DIEM_DANH")
    s5 = dfd_store(d, 922, 332, 224, 38, "D5", "DAT_CHO & BUOI_HOC")

    st_in = flow_style(NAVY, width=1.4, fs=10)
    st_out = flow_style(SKY, width=1.4, fs=10)
    st_err = flow_style(ROSE_BD, dashed=True, width=1.4, fs=10)
    st_db = flow_style(SLATE, width=1.2, fs=9.5)

    d.edge(hv, p31, "Mã QR/Thẻ", st_in, exit_xy=(1, 0.5), entry_xy=(0, 0.4))
    d.edge(lt, p31, "Quét thẻ /<br>Chọn gói", st_in, points=[(236, 392), (236, 232)], exit_xy=(1, 0.25), entry_xy=(0, 0.68))
    d.edge(p31, p32, "Mã HV", st_out, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(p32, p33, "Gói được chọn<br>(Hợp lệ)", st_out, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(p33, p34, "Cho phép vào", st_out, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(p34, lt, "Cảnh báo /<br>Xác nhận vào", st_out, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(hlv, p34, "Điểm danh học viên lớp nhóm / buổi PT", st_in, points=[(1146, 514), (388, 514)], exit_xy=(0.5, 1), entry_xy=(0.5, 1))
    d.edge(p32, lt, "Từ chối: Đang bảo lưu / Hết hạn / Hết buổi", st_err, points=[(694, 102), (20, 102), (20, 407)], exit_xy=(0.5, 0), entry_xy=(0, 0.5))

    d.edge(p32, s1, "", st_db, points=[(860, 198), (860, 111)], exit_xy=(1, 0.26), entry_xy=(0, 0.5))
    d.edge(p32, s2, "", st_db, exit_xy=(1, 0.48), entry_xy=(0, 0.5))
    d.edge(p33, s2, "", st_db, points=[(872, 392), (872, 191)], exit_xy=(1, 0.3), entry_xy=(0, 0.5))
    d.edge(p34, s4, "", st_db, points=[(538, 386), (538, 271)], exit_xy=(1, 0.24), entry_xy=(0, 0.5))
    d.edge(p34, s5, "", st_db, points=[(538, 434), (538, 476), (888, 476), (888, 351)], exit_xy=(1, 0.8), entry_xy=(0, 0.5))

    legend_bar(d, 220, 556, 820, 44, "<b>Lưu ý nghiệp vụ:</b> Khi hội viên có đồng thời gói tập tự do &amp; gói PT, lễ tân/hệ thống bắt buộc chọn đúng gói để không trừ nhầm buổi.", fill=ROSE_BG, stroke="#FCA5A5", tx=ROSE_TX)
    return d.save()


# ============================================================
# 6. HINH 2.6: DFD Level 1 - 4.0
# ============================================================
def gen_dfd_l1_datlop():
    W, H = 1300, 680
    d = DrawioDoc("hinh_2_6_dfd_level1_datlop", W, H, "DFD MỨC 1 – TIẾN TRÌNH 4.0: ĐẶT LỚP, HỦY LỚP, HÀNG CHỜ & XỬ LÝ VI PHẠM")
    hv = dfd_entity(d, 38, 162, 150, 62, ["HỘI VIÊN"])
    hlv = dfd_entity(d, 38, 422, 150, 62, ["HUẤN LUYỆN", "VIÊN / LỄ TÂN"])

    p41 = dfd_process(d, 286, 112, 206, 82, "4.1", ["Kiểm tra quyền đặt lớp", "(gói hợp lệ & khóa VP)"])
    p42 = dfd_process(d, 594, 112, 206, 82, "4.2", ["Kiểm tra sĩ số &", "Xếp chỗ / Hàng chờ"])
    p43 = dfd_process(d, 594, 298, 206, 82, "4.3", ["Xử lý hủy lớp &", "Tự động đôn hàng chờ"])
    p44 = dfd_process(d, 286, 392, 206, 82, "4.4", ["Ghi nhận vi phạm", "(hủy muộn / vắng mặt)"])
    p45 = dfd_process(d, 594, 492, 206, 82, "4.5", ["Đếm vi phạm tháng &", "Tạm khóa đặt lớp 7 ngày"])

    s2 = dfd_store(d, 956, 108, 256, 38, "D2", "DANG_KY_GOI")
    s5 = dfd_store(d, 956, 214, 256, 38, "D5", "BUOI_HOC & DAT_CHO")
    s6 = dfd_store(d, 956, 398, 256, 38, "D6", "VI_PHAM")
    s8 = dfd_store(d, 956, 506, 256, 38, "D8", "THAM_SO (4h, 3 VP, 7 ngày)")

    st_in = flow_style(NAVY, width=1.4, fs=10)
    st_out = flow_style(SKY, width=1.4, fs=10)
    st_out_d = flow_style(SKY, dashed=True, width=1.4, fs=10)
    st_err = flow_style(ROSE_BD, width=1.4, fs=10)
    st_err_d = flow_style(ROSE_BD, dashed=True, width=1.4, fs=10)
    st_db = flow_style(SLATE, width=1.2, fs=9.5)

    d.edge(hv, p41, "Đặt chỗ", st_in, exit_xy=(1, 0.35), entry_xy=(0, 0.5))
    d.edge(hv, p43, "Yêu cầu hủy chỗ", st_in, points=[(236, 208), (236, 330)], exit_xy=(1, 0.72), entry_xy=(0, 0.38))
    d.edge(hlv, p44, "Báo vắng /<br>Không đến", st_in, exit_xy=(1, 0.5), entry_xy=(0, 0.55))

    d.edge(p41, p42, "Hợp lệ", st_out, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(p43, p44, "Hủy sát giờ (&lt;4h)", st_err, points=[(542, 362), (542, 418)], exit_xy=(0, 0.78), entry_xy=(1, 0.32))
    d.edge(p44, p45, "Tích lũy VP", st_err, points=[(542, 456), (542, 532)], exit_xy=(1, 0.78), entry_xy=(0, 0.48))

    d.edge(p42, hv, "Xác nhận chỗ / Số thứ tự hàng chờ", st_out_d, points=[(697, 68), (113, 68)], exit_xy=(0.5, 0), entry_xy=(0.5, 0))
    d.edge(p45, hv, "Thông báo vi phạm &amp; tạm khóa đặt lớp 7 ngày", st_err_d, points=[(697, 622), (20, 622), (20, 192)], exit_xy=(0.5, 1), entry_xy=(0, 0.48))

    d.edge(p41, s2, "", st_db, points=[(389, 88), (888, 88), (888, 127)], exit_xy=(0.5, 0), entry_xy=(0, 0.5))
    d.edge(p42, s5, "", st_db, points=[(888, 152), (888, 233)], exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(p43, s5, "", st_db, points=[(888, 326), (888, 240)], exit_xy=(1, 0.34), entry_xy=(0, 0.65))
    d.edge(p44, s6, "", st_db, points=[(888, 416)], exit_xy=(1, 0.55), entry_xy=(0, 0.4))
    d.edge(p45, s6, "", st_db, points=[(888, 514), (888, 424)], exit_xy=(1, 0.28), entry_xy=(0, 0.7))
    d.edge(p45, s8, "", st_db, exit_xy=(1, 0.5), entry_xy=(0, 0.5))

    legend_bar(
        d, 932, 294, 326, 68,
        "<b>Cơ chế tự động đôn hàng chờ:</b><br>Khi có người hủy chỗ, hệ thống lấy người<br>có STT nhỏ nhất &amp; chuyển → <b>Đã đặt</b>",
        fill=ICE, stroke=NAVY, tx=NAVY,
    )
    return d.save()


# ============================================================
# 7. HINH 2.7: ERD (16 entities + THAM_SO, wide clean corridors)
# ============================================================
def gen_erd():
    W, H = 1560, 1050
    d = DrawioDoc("hinh_2_7_erd", W, H, "SƠ ĐỒ THỰC THỂ – LIÊN KẾT (ERD) – HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE (16 BẢNG + THAM SỐ)")

    cols = [64, 386, 708, 1030]
    rows = [92, 316, 540, 764]
    bw = 216

    specs = [
        ("HOI_VIEN", cols[0], rows[0], ["*ma_hv", "ho_ten, sdt, ngay_sinh", "muc_tieu, ma_qr", "trang_thai, so_lan_vp"], ICE),
        ("DANG_KY_GOI", cols[1], rows[0], ["*ma_dk", "#ma_hv, ma_goi", "ngay_bd, ngay_kt", "so_buoi_con_lai", "trang_thai"], ICE),
        ("GOI_TAP", cols[2], rows[0], ["*ma_goi", "ten_goi, loai_goi", "gia_ban, so_ngay", "so_buoi, bao_luu_max", "dang_mo_ban"], ICE),
        ("THANH_TOAN", cols[3], rows[0], ["*ma_tt", "#ma_dk, ma_nv", "so_tien, hinh_thuc", "ngay_tt, giam_gia", "loai_phieu"], ICE),

        ("BAO_LUU", cols[0], rows[1], ["*ma_bl", "#ma_dk", "tu_ngay, den_ngay", "so_ngay_bl, ly_do", "trang_thai"], AMBER_BG),
        ("CHUYEN_NHUONG", cols[1], rows[1], ["*ma_cn", "#ma_dk_cu, ma_hv_nhan", "loai_gd (CN/NC)", "phi_thu, ngay_gd", "#ma_nv_xu_ly"], AMBER_BG),
        ("DIEM_DANH", cols[2], rows[1], ["*ma_dd", "#ma_hv, ma_dk", "thoi_gian_vao/ra", "hinh_thuc (QR/Thẻ)"], ICE),
        ("VI_PHAM", cols[3], rows[1], ["*ma_vp", "#ma_hv, ma_dat", "loai_vp, ngay_vp", "bi_khoa_den_ngay", "ghi_chu"], ROSE_BG),

        ("LOP_HOC", cols[0], rows[2], ["*ma_lop", "ten_lop, bo_mon", "#ma_hlv_chinh", "si_so_toi_da", "thoi_luong_phut"], ICE),
        ("BUOI_HOC", cols[1], rows[2], ["*ma_buoi", "#ma_lop, ma_phong", "#ma_hlv, ngay_hoc", "gio_bd, gio_kt", "trang_thai"], ICE),
        ("DAT_CHO", cols[2], rows[2], ["*ma_dat", "#ma_hv, ma_buoi", "thoi_diem_dat", "thu_tu_hang_cho", "trang_thai"], ICE),
        ("PHONG_TAP", cols[3], rows[2], ["*ma_phong", "ten_phong, khu_vuc", "suc_chua", "trang_thai"], ICE),

        ("HUAN_LUYEN_VIEN", cols[0], rows[3], ["*ma_hlv", "#ma_nv", "chuyen_mon", "muc_hh_lop, muc_hh_pt", "chi_tieu_thang"], WHISPER),
        ("BUOI_PT", cols[1], rows[3], ["*ma_pt", "#ma_hlv, ma_hv", "#ma_dk", "ngay_gio", "trang_thai"], WHISPER),
        ("NHAN_VIEN", cols[2], rows[3], ["*ma_nv", "ho_ten, sdt, email", "chuc_vu, ngay_vao", "trang_thai"], WHISPER),
        ("TAI_KHOAN", cols[3], rows[3], ["*ma_tk", "ten_dang_nhap", "mat_khau_hash", "#ma_nv, ma_hv", "vai_tro, trang_thai"], WHISPER),
    ]
    ids = {}
    for nm, x, y, attrs, hdr in specs:
        s_col = AMBER_BD if hdr == AMBER_BG else (ROSE_BD if hdr == ROSE_BG else NAVY)
        t_col = AMBER_TX if hdr == AMBER_BG else (ROSE_TX if hdr == ROSE_BG else NAVY)
        ids[nm], _ = table_card(d, x, y, bw, nm, attrs, hdr_fill=hdr, stroke=s_col, hdr_tx=t_col)

    table_card(d, 1312, 396, 206, "THAM_SO", ["*ten_tham_so", "gia_tri", "don_vi", "mo_ta"], hdr_fill=WHISPER, stroke=SLATE, hdr_tx=SLATE)

    st_rel = lambda col=NAVY: (
        f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;"
        f"strokeColor={col};strokeWidth=1.5;endArrow=none;startArrow=none;"
        f"fontFamily=Segoe UI;fontSize=10;fontStyle=1;fontColor={col};labelBackgroundColor={WHITE};"
    )
    # Row 1
    d.edge(ids["HOI_VIEN"], ids["DANG_KY_GOI"], "1 — 0..n<br>đăng ký nhiều gói", st_rel(NAVY), exit_xy=(1, 0.5), entry_xy=(0, 0.45))
    d.edge(ids["GOI_TAP"], ids["DANG_KY_GOI"], "0..n — 1<br>được đăng ký", st_rel(SKY), exit_xy=(0, 0.45), entry_xy=(1, 0.45))
    d.edge(ids["DANG_KY_GOI"], ids["THANH_TOAN"], "1 — 1..n  phát sinh thanh toán", st_rel(SKY), points=[(494, 68), (1138, 68)], exit_xy=(0.5, 0), entry_xy=(0.5, 0))

    # Row 1 -> Row 2 (routed strictly inside y=248..274 corridor)
    d.edge(ids["HOI_VIEN"], ids["BAO_LUU"], "1 — 0..n", st_rel(AMBER_BD), exit_xy=(0.35, 1), entry_xy=(0.35, 0))
    d.edge(ids["DANG_KY_GOI"], ids["BAO_LUU"], "được bảo lưu (1–0..n)", st_rel(AMBER_BD), points=[(426, 260), (218, 260)], exit_xy=(0.18, 1), entry_xy=(0.72, 0))
    d.edge(ids["DANG_KY_GOI"], ids["CHUYEN_NHUONG"], "1 — 0..n<br>CN / nâng cấp", st_rel(AMBER_BD), exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(ids["DANG_KY_GOI"], ids["DIEM_DANH"], "check-in (1–0..n)", st_rel(SKY), points=[(558, 260), (816, 260)], exit_xy=(0.8, 1), entry_xy=(0.5, 0))
    d.edge(ids["DIEM_DANH"], ids["VI_PHAM"], "0..1 — 0..n", st_rel(ROSE_BD), exit_xy=(1, 0.5), entry_xy=(0, 0.42))

    # Row 3
    d.edge(ids["LOP_HOC"], ids["BUOI_HOC"], "1 — 0..n<br>mở lịch", st_rel(NAVY), exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(ids["BUOI_HOC"], ids["DAT_CHO"], "1 — 0..n<br>gồm chỗ/HC", st_rel(SKY), exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(ids["PHONG_TAP"], ids["BUOI_HOC"], "xếp tại phòng (chống trùng lịch: 1 – 0..n)", st_rel(NAVY), points=[(1138, 492), (494, 492)], exit_xy=(0.5, 0), entry_xy=(0.5, 0))
    d.edge(ids["DAT_CHO"], ids["VI_PHAM"], "vi phạm", st_rel(ROSE_BD), points=[(976, 566), (976, 396)], exit_xy=(1, 0.25), entry_xy=(0, 0.72))

    # Row 3 & Row 4 (outside left margin x=32 & bottom corridor y=916)
    d.edge(ids["HUAN_LUYEN_VIEN"], ids["LOP_HOC"], "1–n", st_rel(SLATE), points=[(32, 816), (32, 596)], exit_xy=(0, 0.45), entry_xy=(0, 0.48))
    d.edge(ids["HUAN_LUYEN_VIEN"], ids["BUOI_PT"], "1 — 0..n<br>huấn luyện", st_rel(NAVY), exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(ids["NHAN_VIEN"], ids["TAI_KHOAN"], "1 — 0..1<br>có TK", st_rel(SLATE), exit_xy=(1, 0.5), entry_xy=(0, 0.42))
    d.edge(ids["NHAN_VIEN"], ids["HUAN_LUYEN_VIEN"], "là hồ sơ HLV (1 – 0..1)", st_rel(SLATE), points=[(816, 916), (172, 916)], exit_xy=(0.5, 1), entry_xy=(0.5, 1))

    legend_bar(
        d, 64, 954, 1454, 58,
        "<b>Ghi chú thiết kế cốt lõi:</b> Một hội viên (<b>HOI_VIEN</b>) có thể sở hữu đồng thời nhiều gói tập (<b>DANG_KY_GOI</b>) — ví dụ gói tập tự do + gói PT 1-1 — nên quan hệ là <b>1 – 0..n</b>.<br>"
        f"<b>Ký hiệu:</b> <u style='color:{NAVY};'><b>PK</b></u> = Khóa chính &nbsp;•&nbsp; <i style='color:{SKY};'>FK</i> = Khóa ngoại &nbsp;•&nbsp; <b>THAM_SO</b> lưu ngưỡng quy tắc nghiệp vụ động (bảo lưu, giảm giá gia hạn, khóa vi phạm).",
        fill=WHISPER, stroke=BORDER_LT, tx=SLATE,
    )
    return d.save()


# ============================================================
# 8. HINH 2.8: Use Case Overview
# ============================================================
def gen_uc_overview():
    W, H = 1280, 760
    d = DrawioDoc("hinh_2_8_uc_overview", W, H, "BIỂU ĐỒ USE CASE TỔNG QUÁT – HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE")
    d.vertex(235, 58, 810, 668, "", f"rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor={WHISPER};strokeColor={NAVY};strokeWidth=1.8;")
    d.vertex(235, 64, 810, 26, "<b>HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE</b>", f"text;html=1;strokeColor=none;fillColor=none;align=center;fontFamily=Segoe UI;fontSize=13;fontColor={NAVY};")

    hv = uml_actor(d, 92, 185, "Hội viên")
    lt = uml_actor(d, 92, 470, "Lễ tân")
    hlv = uml_actor(d, 1146, 185, "Huấn luyện viên")
    ql = uml_actor(d, 1146, 470, "Quản lý")

    ucs = {
        "login": uc_node(d, 855, 134, 190, 52, ["Đăng nhập &", "Đổi mật khẩu"], AMBER_BG, AMBER_BD, AMBER_TX),
        "u1": uc_node(d, 445, 134, 224, 52, ["Tra cứu gói tập,", "lịch lớp & lịch sử"]),
        "u2": uc_node(d, 445, 206, 224, 52, ["Đặt lớp, hủy lớp", "& Hàng chờ"]),
        "u3": uc_node(d, 445, 278, 224, 52, ["Xem gói tập &", "mã QR cá nhân"]),
        "u4": uc_node(d, 445, 366, 232, 52, ["Quản lý hội viên", "& hồ sơ"]),
        "u5": uc_node(d, 445, 438, 232, 52, ["Đăng ký gói &", "Thanh toán"]),
        "u6": uc_node(d, 445, 510, 232, 52, ["Check-in, Check-out", "& Điểm danh"]),
        "u7": uc_node(d, 445, 582, 232, 52, ["Gia hạn, bảo lưu,", "chuyển nhượng gói"]),
        "u8": uc_node(d, 800, 258, 232, 52, ["Điểm danh lớp &", "buổi dạy PT"]),
        "u9": uc_node(d, 800, 336, 232, 52, ["Xem lịch dạy &", "hoa hồng cá nhân"]),
        "u10": uc_node(d, 800, 438, 232, 52, ["Quản lý vi phạm", "& khóa đặt lớp"], ROSE_BG, ROSE_BD, ROSE_TX),
        "u11": uc_node(d, 800, 516, 232, 52, ["Quản lý gói tập,", "lớp học & HLV"]),
        "u12": uc_node(d, 800, 594, 232, 52, ["Thống kê, báo cáo", "& tính hoa hồng"]),
        "u13": uc_node(d, 800, 668, 232, 48, ["Quản lý tài khoản", "& phân quyền"]),
    }
    st_a = f"html=1;strokeColor={SLATE};strokeWidth=1.3;endArrow=none;"
    st_inc = f"html=1;strokeColor={SKY};strokeWidth=1.2;dashed=1;dashPattern=5 4;endArrow=open;endSize=7;fontFamily=Segoe UI;fontSize=10;fontStyle=1;fontColor={SKY};labelBackgroundColor={WHITE};"

    for k in ("u1", "u2", "u3"):
        d.edge(hv, ucs[k], "", st_a, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    for k in ("u4", "u5", "u6", "u7"):
        d.edge(lt, ucs[k], "", st_a, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(lt, ucs["u10"], "", st_a, exit_xy=(1, 0.35), entry_xy=(0, 0.5))
    for k in ("u1", "u8", "u9"):
        d.edge(hlv, ucs[k], "", st_a, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    for k in ("u10", "u11", "u12", "u13"):
        d.edge(ql, ucs[k], "", st_a, exit_xy=(0, 0.5), entry_xy=(1, 0.5))

    for k in ("u2", "u5", "u8", "u12"):
        d.edge(ucs[k], ucs["login"], "«include»" if k == "u2" else "", st_inc, exit_xy=(0.8, 0.1), entry_xy=(0.15, 0.9))
    return d.save()


# ============================================================
# 9. HINH 2.9: Use Case Detail - Goi tap
# ============================================================
def gen_uc_goitap():
    W, H = 1160, 620
    d = DrawioDoc("hinh_2_9_uc_goitap", W, H, "BIỂU ĐỒ USE CASE CHI TIẾT – PHÂN HỆ GÓI TẬP, BẢO LƯU, GIA HẠN & THANH TOÁN")
    d.vertex(230, 58, 700, 524, "", f"rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor={WHISPER};strokeColor={NAVY};strokeWidth=1.8;")
    d.vertex(230, 64, 700, 26, "<b>PHÂN HỆ GÓI TẬP, GIA HẠN, BẢO LƯU &amp; THANH TOÁN</b>", f"text;html=1;strokeColor=none;fillColor=none;align=center;fontFamily=Segoe UI;fontSize=12.5;fontColor={NAVY};")

    hv = uml_actor(d, 92, 185, "Hội viên")
    lt = uml_actor(d, 92, 395, "Lễ tân")
    ql = uml_actor(d, 1028, 285, "Quản lý")

    dk = uc_node(d, 428, 146, 224, 52, ["Đăng ký gói tập", "mới"])
    tt = uc_node(d, 756, 146, 224, 52, ["Thanh toán &", "Xuất phiếu thu"])
    km = uc_node(d, 756, 240, 224, 48, ["Áp dụng giảm giá", "/ Ưu đãi sớm"], PALE_SKY, SKY, NAVY)
    gh = uc_node(d, 428, 256, 224, 52, ["Gia hạn gói tập", "(sớm / trễ)"])
    bl = uc_node(d, 428, 358, 224, 52, ["Bảo lưu gói tập", "(tối đa N ngày)"])
    nc = uc_node(d, 428, 448, 224, 48, ["Nâng cấp gói tập"])
    cn = uc_node(d, 428, 526, 224, 48, ["Chuyển nhượng gói"])
    cfg = uc_node(d, 756, 444, 232, 54, ["Cấu hình gói tập", "& chính sách phí"])

    st_a = f"html=1;strokeColor={SLATE};strokeWidth=1.3;endArrow=none;"
    st_inc = flow_style(SKY, dashed=True, width=1.3, arrow="open", fill_arrow=False, fs=10)
    st_ext = flow_style(AMBER_BD, dashed=True, width=1.3, arrow="open", fill_arrow=False, fs=10)

    for u in (dk, gh, bl, nc, cn):
        d.edge(lt, u, "", st_a, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    for u in (dk, gh, bl):
        d.edge(hv, u, "", st_a, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(ql, cfg, "", st_a, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(ql, bl, "", st_a, exit_xy=(0, 0.4), entry_xy=(1, 0.5))

    for u in (dk, gh, nc, cn):
        d.edge(u, tt, "«include»", st_inc, exit_xy=(1, 0.5), entry_xy=(0, 0.5), label_pos=-0.55 if u == dk else 0.0, label_offset=(0, -10) if u == dk else None)
    d.edge(km, tt, "«extend»", st_ext, exit_xy=(0.5, 0), entry_xy=(0.5, 1))
    return d.save()


# ============================================================
# 10. HINH 2.10: Use Case Detail - Van hanh
# ============================================================
def gen_uc_vanhanh():
    W, H = 1160, 620
    d = DrawioDoc("hinh_2_10_uc_vanhanh", W, H, "BIỂU ĐỒ USE CASE CHI TIẾT – CHECK-IN, ĐẶT LỚP, HÀNG CHỜ & VI PHẠM")
    d.vertex(230, 58, 700, 524, "", f"rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor={WHISPER};strokeColor={NAVY};strokeWidth=1.8;")
    d.vertex(230, 64, 700, 26, "<b>PHÂN HỆ CHECK-IN, ĐẶT LỚP, HÀNG CHỜ &amp; XỬ LÝ VI PHẠM</b>", f"text;html=1;strokeColor=none;fillColor=none;align=center;fontFamily=Segoe UI;fontSize=12.5;fontColor={NAVY};")

    hv = uml_actor(d, 92, 180, "Hội viên")
    lt = uml_actor(d, 92, 405, "Lễ tân")
    hlv = uml_actor(d, 1028, 195, "Huấn luyện viên")
    ql = uml_actor(d, 1028, 420, "Quản lý")

    ci = uc_node(d, 430, 148, 224, 52, ["Check-in /", "Check-out phòng tập"])
    cg = uc_node(d, 756, 148, 224, 52, ["Chọn gói hợp lệ &", "Trừ 1 buổi tự động"])
    dd = uc_node(d, 430, 256, 224, 52, ["Điểm danh lớp nhóm", "/ buổi PT 1-1"])
    dl = uc_node(d, 430, 356, 224, 50, ["Đặt chỗ lớp học"])
    hc = uc_node(d, 756, 316, 224, 52, ["Đăng ký hàng chờ", "& Tự động đôn chỗ"], PALE_SKY, SKY, NAVY)
    hl = uc_node(d, 430, 448, 224, 48, ["Hủy đặt chỗ lớp"])
    vp = uc_node(d, 756, 456, 224, 52, ["Ghi nhận vi phạm", "& Khóa đặt lớp 7 ngày"], ROSE_BG, ROSE_BD, ROSE_TX)
    mk = uc_node(d, 756, 536, 224, 44, ["Mở khóa đặt lớp sớm"], ROSE_BG, ROSE_BD, ROSE_TX)

    st_a = f"html=1;strokeColor={SLATE};strokeWidth=1.3;endArrow=none;"
    st_inc = flow_style(SKY, dashed=True, width=1.3, arrow="open", fill_arrow=False, fs=10)
    st_ext = flow_style(AMBER_BD, dashed=True, width=1.3, arrow="open", fill_arrow=False, fs=10)
    st_err = flow_style(ROSE_BD, dashed=True, width=1.3, arrow="open", fill_arrow=False, fs=9.5)

    for u in (dl, hl, ci):
        d.edge(hv, u, "", st_a, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    for u in (ci, dd, hl):
        d.edge(lt, u, "", st_a, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(hlv, dd, "", st_a, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(ql, vp, "", st_a, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(ql, mk, "", st_a, exit_xy=(0, 0.7), entry_xy=(1, 0.5))

    d.edge(ci, cg, "«include»", st_inc, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(hc, dl, "«extend»", st_ext, exit_xy=(0, 0.35), entry_xy=(1, 0.35), label_pos=-0.1, label_offset=(0, -12))
    d.edge(hl, vp, "«extend» (hủy muộn)", st_err, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(dd, vp, "«extend» (vắng mặt)", st_err, exit_xy=(0.85, 0.85), entry_xy=(0.15, 0.1))
    d.edge(hc, hl, "kích hoạt đôn", st_inc, points=[(616, 360), (616, 424)], exit_xy=(0.15, 0.9), entry_xy=(0.9, 0.12), label_pos=0.1, label_offset=(-42, 0))
    return d.save()


# ============================================================
# 11. HINH 2.11: Use Case Detail - Quan tri
# ============================================================
def gen_uc_quantri():
    W, H = 1160, 600
    d = DrawioDoc("hinh_2_11_uc_quantri", W, H, "BIỂU ĐỒ USE CASE CHI TIẾT – QUẢN LÝ LỚP HỌC, HLV, HOA HỒNG & BÁO CÁO")
    d.vertex(230, 58, 700, 504, "", f"rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor={WHISPER};strokeColor={NAVY};strokeWidth=1.8;")
    d.vertex(230, 64, 700, 26, "<b>PHÂN HỆ LỚP HỌC, HUẤN LUYỆN VIÊN, HOA HỒNG &amp; BÁO CÁO</b>", f"text;html=1;strokeColor=none;fillColor=none;align=center;fontFamily=Segoe UI;fontSize=12.5;fontColor={NAVY};")

    ql = uml_actor(d, 92, 260, "Quản lý")
    hlv = uml_actor(d, 1028, 260, "Huấn luyện viên")

    lh = uc_node(d, 434, 146, 224, 52, ["Quản lý lớp học", "& lịch buổi học"])
    ctl = uc_node(d, 756, 146, 224, 52, ["Kiểm tra chống trùng", "lịch phòng & HLV"], PALE_SKY, SKY, NAVY)
    hnode = uc_node(d, 434, 236, 224, 48, ["Quản lý hồ sơ HLV", "& mức hoa hồng"])
    cc = uc_node(d, 434, 326, 224, 52, ["Chấm công buổi dạy", "lớp nhóm & PT"])
    hh = uc_node(d, 756, 326, 224, 52, ["Tính hoa hồng &", "thưởng vượt KPI"], PALE_SKY, SKY, NAVY)
    bc = uc_node(d, 434, 420, 224, 52, ["Thống kê doanh thu,", "hội viên & tỷ lệ gia hạn"])
    pq = uc_node(d, 434, 506, 224, 48, ["Phân quyền RBAC &", "Cấu hình tham số"])

    st_a = f"html=1;strokeColor={SLATE};strokeWidth=1.3;endArrow=none;"
    st_inc = flow_style(SKY, dashed=True, width=1.3, arrow="open", fill_arrow=False, fs=10)
    for u in (lh, hnode, cc, bc, pq):
        d.edge(ql, u, "", st_a, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(hlv, hh, "", st_a, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(hlv, ctl, "", st_a, exit_xy=(0, 0.35), entry_xy=(1, 0.5))
    d.edge(lh, ctl, "«include»", st_inc, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(cc, hh, "«include»", st_inc, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    return d.save()


# ============================================================
# 12. HINH 2.12: Activity Check-in (UML Swimlanes)
# ============================================================
def gen_activity_checkin():
    W, H = 1220, 860
    d = DrawioDoc("hinh_2_12_activity_checkin", W, H, "BIỂU ĐỒ HOẠT ĐỘNG (ACTIVITY DIAGRAM) – LUỒNG CHECK-IN, TRỪ BUỔI & CHECK-OUT")

    # 3 Swimlane columns (header + alternating clean slate/white)
    for lbl, lx, lw, bg in [("HỘI VIÊN", 40, 290, WHISPER), ("LỄ TÂN", 330, 310, WHITE), ("HỆ THỐNG FITCORE", 640, 540, WHISPER)]:
        d.vertex(lx, 58, lw, 770, "", f"rounded=0;fillColor={bg};strokeColor=#94A3B8;strokeWidth=1.2;")
        d.vertex(lx, 58, lw, 34, f"<b>{lbl}</b>", f"rounded=0;html=1;fillColor={NAVY};strokeColor={NAVY};fontFamily=Segoe UI;fontSize=12;fontColor={WHITE};align=center;verticalAlign=middle;")

    start = d.vertex(173, 110, 24, 24, "", f"ellipse;fillColor={NAVY};strokeColor={NAVY};")
    a1 = act_box(d, 185, 180, 198, 48, ["Đến quầy & trình mã QR", "/ thẻ hội viên"])
    a2 = act_box(d, 485, 180, 198, 48, ["Quét mã QR / nhập", "mã hội viên"])
    a3 = act_box(d, 818, 180, 224, 48, ["Truy vấn hồ sơ & danh sách", "tất cả gói đang sở hữu"])
    d1 = diamond_node(d, 818, 276, 206, 76, ["Có gói hợp lệ?", "(không BL/hết hạn)"])
    a_no = act_box(d, 1068, 355, 180, 56, ["Cảnh báo từ chối:", "Bảo lưu / Hết hạn", "/ Hết buổi"], ROSE_BG, ROSE_BD, ROSE_TX)
    a_no2 = act_box(d, 485, 355, 198, 48, ["Thông báo lý do & tư vấn", "mở bảo lưu / gia hạn"], ROSE_BG, ROSE_BD, ROSE_TX)
    end_no = uml_end_node(d, 185, 355, ROSE_BD)

    d2 = diamond_node(d, 818, 448, 192, 72, ["Có > 1 gói", "song song?"])
    a_pick = act_box(d, 485, 448, 198, 48, ["Chọn đúng gói tập", "(Tự do hoặc PT)"])
    d3 = diamond_node(d, 818, 550, 192, 72, ["Là gói theo", "số buổi?"])
    a_sub = act_box(d, 1068, 624, 180, 48, ["Trừ 1 buổi còn lại", "& kiểm tra hạn tối đa"], AMBER_BG, AMBER_BD, AMBER_TX)
    a_rec = act_box(d, 818, 654, 218, 50, ["Ghi nhận bản ghi DIEM_DANH", "(thời gian vào, hình thức)"])
    obj = d.vertex(1002, 704, 134, 42, f"<u><b>DiemDanh</b></u><br>[Đang tập]", f"rounded=0;whiteSpace=wrap;html=1;fillColor={ICE};strokeColor={NAVY};strokeWidth=1.3;fontFamily=Segoe UI;fontSize=10;fontColor={NAVY};")
    a_in = act_box(d, 185, 654, 198, 48, ["Vào tập luyện &", "quét Check-out khi về"])
    a_done = act_box(d, 185, 748, 198, 44, ["Hoàn tất buổi tập"])
    a_co = act_box(d, 818, 748, 218, 44, ["Cập nhật giờ ra (Check-out)"])
    end_ok = uml_end_node(d, 1056, 796, NAVY)

    s_b = flow_style(NAVY, width=1.5, fs=10)
    s_o = flow_style(SKY, width=1.5, fs=10)
    s_r = flow_style(ROSE_BD, width=1.5, fs=10)
    s_w = flow_style(AMBER_BD, width=1.5, fs=10)

    d.edge(start, a1, "", s_b, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(a1, a2, "", s_b, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(a2, a3, "", s_b, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(a3, d1, "", s_b, exit_xy=(0.5, 1), entry_xy=(0.5, 0))

    d.edge(d1, a_no, "[Không]", s_r, exit_xy=(1, 0.5), entry_xy=(0.5, 0))
    d.edge(a_no, a_no2, "", s_r, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(a_no2, end_no, "", s_r, exit_xy=(0, 0.5), entry_xy=(1, 0.5))

    d.edge(d1, d2, "[Có]", s_o, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(d2, a_pick, "[Có]", s_b, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(a_pick, d3, "", s_b, points=[(485, 550)], exit_xy=(0.5, 1), entry_xy=(0, 0.5))
    d.edge(d2, d3, "[Không]", s_o, exit_xy=(0.5, 1), entry_xy=(0.5, 0))

    d.edge(d3, a_sub, "[Có]", s_w, exit_xy=(1, 0.5), entry_xy=(0.5, 0))
    d.edge(a_sub, a_rec, "", s_w, points=[(1068, 666)], exit_xy=(0.5, 1), entry_xy=(1, 0.72))
    d.edge(d3, a_rec, "[Không]", s_o, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(a_rec, obj, "", flow_style(SLATE, dashed=True, width=1.2, arrow="open", fill_arrow=False), exit_xy=(1, 0.8), entry_xy=(0, 0.35))
    d.edge(a_rec, a_in, "", s_o, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(a_in, a_done, "", s_b, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(a_done, a_co, "", s_b, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(a_co, end_ok, "", s_b, points=[(818, 796)], exit_xy=(0.5, 1), entry_xy=(0, 0.5))
    return d.save()


# ============================================================
# 13. HINH 2.13: Activity Gia han (UML Swimlanes)
# ============================================================
def gen_activity_giahan():
    W, H = 1180, 780
    d = DrawioDoc("hinh_2_13_activity_giahan", W, H, "BIỂU ĐỒ HOẠT ĐỘNG (ACTIVITY DIAGRAM) – LUỒNG GIA HẠN GÓI TẬP (SỚM VS. TRỄ HẠN)")

    for lbl, lx, lw, bg in [("HỘI VIÊN", 40, 290, WHISPER), ("LỄ TÂN", 330, 310, WHITE), ("HỆ THỐNG FITCORE", 640, 500, WHISPER)]:
        d.vertex(lx, 58, lw, 690, "", f"rounded=0;fillColor={bg};strokeColor=#94A3B8;strokeWidth=1.2;")
        d.vertex(lx, 58, lw, 34, f"<b>{lbl}</b>", f"rounded=0;html=1;fillColor={NAVY};strokeColor={NAVY};fontFamily=Segoe UI;fontSize=12;fontColor={WHITE};align=center;verticalAlign=middle;")

    start = d.vertex(173, 110, 24, 24, "", f"ellipse;fillColor={NAVY};strokeColor={NAVY};")
    a1 = act_box(d, 185, 180, 194, 48, ["Yêu cầu gia hạn", "gói tập hiện tại"])
    a2 = act_box(d, 485, 180, 194, 48, ["Tra cứu hội viên &", "chọn gói muốn gia hạn"])
    d1 = diamond_node(d, 875, 180, 212, 78, ["Gia hạn trước", "ngày hết hạn cũ?"])
    a_early = act_box(d, 760, 326, 206, 66, ["Cộng dồn từ ngày hết hạn cũ", "+ Áp dụng giảm giá sớm 5%", "(theo bảng THAM_SO)"], ICE, NAVY, NAVY)
    a_late = act_box(d, 1014, 326, 200, 66, ["Tính hạn mới từ ngày", "đóng tiền hiện tại", "(không giảm giá sớm)"], AMBER_BG, AMBER_BD, AMBER_TX)
    a_show = act_box(d, 886, 456, 232, 50, ["Hiển thị tổng tiền, mức giảm", "& ngày hết hạn dự kiến"])
    a_ask = act_box(d, 485, 456, 194, 48, ["Xác nhận chi phí với", "hội viên & thu tiền"])
    a_pay = act_box(d, 185, 456, 194, 48, ["Thanh toán tiền mặt", "/ chuyển khoản / thẻ"])
    a_prt = act_box(d, 485, 552, 194, 48, ["Bấm Xác nhận &", "In phiếu thu gia hạn"])
    a_sav = act_box(d, 886, 552, 236, 52, ["Lưu THANH_TOAN, cập nhật", "DANG_KY_GOI → Đang hoạt động"])
    obj = d.vertex(1002, 628, 126, 42, f"<u><b>DangKyGoi</b></u><br>[Đã gia hạn]", f"rounded=0;whiteSpace=wrap;html=1;fillColor={ICE};strokeColor={NAVY};strokeWidth=1.3;fontFamily=Segoe UI;fontSize=10;fontColor={NAVY};")
    a_recv = act_box(d, 185, 650, 194, 48, ["Nhận phiếu thu &", "ngày hết hạn mới"])
    end_ok = uml_end_node(d, 185, 720, NAVY)

    s_b = flow_style(NAVY, width=1.5, fs=10)
    s_o = flow_style(SKY, width=1.5, fs=10)
    s_w = flow_style(AMBER_BD, width=1.5, fs=10)

    d.edge(start, a1, "", s_b, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(a1, a2, "", s_b, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(a2, d1, "", s_b, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(d1, a_early, "[Trước hạn]", s_o, points=[(875, 256), (760, 256)], exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(d1, a_late, "[Trễ hạn]", s_w, points=[(1014, 180)], exit_xy=(1, 0.5), entry_xy=(0.5, 0))
    d.edge(a_early, a_show, "", s_b, points=[(760, 404), (886, 404)], exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(a_late, a_show, "", s_b, points=[(1014, 404), (886, 404)], exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(a_show, a_ask, "", s_b, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(a_ask, a_pay, "", s_b, exit_xy=(0, 0.5), entry_xy=(1, 0.5))
    d.edge(a_pay, a_prt, "", s_o, points=[(185, 552)], exit_xy=(0.5, 1), entry_xy=(0, 0.5))
    d.edge(a_prt, a_sav, "", s_o, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(a_sav, obj, "", flow_style(SLATE, dashed=True, width=1.2, arrow="open", fill_arrow=False), exit_xy=(0.9, 1), entry_xy=(0.45, 0))
    d.edge(a_sav, a_recv, "", s_o, points=[(886, 650)], exit_xy=(0.5, 1), entry_xy=(1, 0.5))
    d.edge(a_recv, end_ok, "", s_b, exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    return d.save()


# ============================================================
# 14. HINH 2.14: Sequence Diagram (BCE)
# ============================================================
def gen_sequence_datlop():
    W, H = 1340, 1240
    d = DrawioDoc(
        "hinh_2_14_sequence_datlop", W, H,
        "BIỂU ĐỒ TUẦN TỰ (SEQUENCE DIAGRAM) – ĐẶT LỚP CÓ HÀNG CHỜ & TỰ ĐỘNG ĐÔN NGƯỜI",
    )

    def seq_frame(x, y, w, h, tag: str):
        d.vertex(x, y, w, h, "", f"rounded=1;arcSize=1.5;fillColor={WHITE};strokeColor={NAVY};strokeWidth=1.5;")
        d.vertex(
            x, y, 56, 26, f"<b>{tag}</b>",
            f"rounded=0;html=1;fillColor={NAVY};strokeColor={NAVY};fontFamily=Segoe UI;fontSize=12;fontColor={WHITE};align=center;verticalAlign=middle;",
        )

    # 1. Combined fragments drawn FIRST (behind lifelines, bars, and messages)
    # Single flat 3-branch alt frame (replaces cluttered nested alt-inside-alt)
    seq_frame(36, 354, 1268, 434, "alt")
    d.vertex(36, 478, 1268, 1, "", "line;strokeColor=#94A3B8;dashed=1;dashPattern=6 5;strokeWidth=1.2;")
    d.vertex(36, 612, 1268, 1, "", "line;strokeColor=#94A3B8;dashed=1;dashPattern=6 5;strokeWidth=1.2;")

    # Generous 38px gap separating Phase 1 (Đặt lớp) from Phase 2 (Hủy chỗ & Đôn người)
    seq_frame(36, 826, 1268, 338, "opt")

    # 2. Six well-spaced UML lifelines
    objs = [
        ("HV", 115, "«Actor»", ":Hội viên", "#F1F5F9", "#334155"),
        ("GD", 345, "«Boundary»", ":GiaoDienDatLop", "#EFF6FF", NAVY),
        ("DK", 585, "«Control»", ":DieuKhienDatLop", ICE, SKY),
        ("BH", 815, "«Entity»", ":BuoiHoc", "#FFFBEB", AMBER_BD),
        ("DC", 1030, "«Entity»", ":DatCho", "#FFFBEB", AMBER_BD),
        ("TB", 1230, "«Control»", ":DichVuThongBao", ICE, SKY),
    ]
    col_x = {k: cx for k, cx, _, _, _, _ in objs}
    col_style = {k: (fill, bd) for k, _, _, _, fill, bd in objs}

    hdr_ids, bot_ids = {}, {}
    for key, cx, stereo, nm, fill, bd in objs:
        hdr_ids[key] = d.vertex(
            cx - 86, 64, 172, 56,
            f"<i style='font-size:10.5px;color:{SLATE};'>{stereo}</i><br><u><b>{esc(nm)}</b></u>",
            f"rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={bd};strokeWidth=1.7;"
            f"fontFamily=Segoe UI;fontSize=12.5;fontColor={DARK};",
        )
        bot_ids[key] = d.vertex(cx - 12, 1182, 24, 7, "", f"rounded=0;fillColor={bd};strokeColor={bd};")
        d.edge(
            hdr_ids[key], bot_ids[key], "",
            "html=1;strokeColor=#94A3B8;strokeWidth=1.3;dashed=1;dashPattern=6 5;endArrow=none;",
            exit_xy=(0.5, 1), entry_xy=(0.5, 0),
        )

    # 3. Continuous slim UML activation bars (14px wide, glued endpoints)
    bar_specs = [
        ("HV1", "HV", 156, 772),
        ("GD1", "GD", 156, 772),
        ("DK1", "DK", 200, 732),
        ("BH1", "BH", 252, 326),
        ("DC1", "DC", 524, 596),
        ("DC2", "DC", 654, 692),
        ("TB1", "TB", 696, 736),
        ("HV2", "HV", 874, 1150),
        ("GD2", "GD", 874, 956),
        ("DK2", "DK", 924, 1108),
        ("DC3", "DC", 978, 1052),
        ("TB2", "TB", 1076, 1150),
    ]
    bars = {}
    for bkey, col_key, y1, y2 in bar_specs:
        cx = col_x[col_key]
        fill, bd = col_style[col_key]
        cid = d.vertex(
            cx - 7, y1, 14, y2 - y1, "",
            f"rounded=1;arcSize=8;fillColor={fill};strokeColor={bd};strokeWidth=1.25;",
        )
        bars[bkey] = (cid, cx, y1, y2 - y1)

    # 3b. Guard condition pills drawn IN FRONT of activation bars so text is 100% unobstructed
    for gx, gy, gw, gtxt, pbg, pbd, ptx in (
        (104, 359, 444, "[Không đủ điều kiện: Đang khóa vi phạm / Gói không hợp lệ]", "#FEF2F2", "#FCA5A5", ROSE_TX),
        (56, 486, 466, "[Đủ điều kiện & Còn chỗ trống (siSoHienTai < siSoToiDa)]", ICE, "#93C5FD", NAVY),
        (56, 620, 404, "[Đủ điều kiện & Lớp đã đầy → Xếp vào hàng chờ]", AMBER_BG, "#FCD34D", AMBER_TX),
        (104, 831, 380, "[Khi có hội viên khác hủy chỗ trước giờ học]", "#EFF6FF", "#93C5FD", NAVY),
    ):
        d.vertex(
            gx, gy, gw, 24, f"<b>{esc(gtxt)}</b>",
            f"rounded=1;arcSize=40;html=1;fillColor={pbg};strokeColor={pbd};strokeWidth=1.1;"
            f"align=center;verticalAlign=middle;fontFamily=Segoe UI;fontSize=11;fontColor={ptx};spacingLeft=10;spacingRight=10;",
        )

    # 4. All 17 messages (steps 1–13) with opaque white label halos & exact horizontal anchoring
    msgs = [
        ("HV1", "GD1", 172, "1. Chọn buổi học &amp; bấm Đặt chỗ", False, NAVY, (0, -12)),
        ("GD1", "DK1", 218, "2. yeuCauDatLop(maHV, maBuoi)", False, NAVY, (0, -12)),
        ("DK1", "BH1", 266, "3. kiemTraDieuKien(maHV, maBuoi)", False, NAVY, (0, -12)),
        ("BH1", "DK1", 312, "4. ketQua(hopLe, siSoConLai)", True, BLUE, (0, -12)),
        # Branch 1: invalid
        ("DK1", "GD1", 414, "5a. baoLoi('Không đủ điều kiện đặt lớp')", True, ROSE_BD, (0, -12)),
        ("GD1", "HV1", 456, "5b. Hiển thị lý do từ chối", True, ROSE_BD, (0, -12)),
        # Branch 2: seat available
        ("DK1", "DC1", 540, "6a. taoDatCho(trangThai = 'Đã đặt')", False, NAVY, (0, -12)),
        ("DC1", "GD1", 584, "6b. xacNhanDatCho(maDat)", True, BLUE, (0, -12)),
        # Branch 3: class full -> waitlist
        ("DK1", "DC2", 672, "7a. taoHangCho(trangThai = 'Hàng chờ', stt)", False, "#B45309", (0, -12)),
        ("DK1", "TB1", 714, "7b. guiThongBao(maHV, 'Đã vào hàng chờ #N')", False, "#B45309", (0, -12)),
        ("GD1", "HV1", 758, "7c. Hiển thị số thứ tự hàng chờ", True, "#B45309", (0, -12)),
        # Opt: cancellation & automatic waitlist promotion
        ("HV2", "GD2", 892, "8. Hủy đặt chỗ buổi học", False, NAVY, (0, -12)),
        ("GD2", "DK2", 944, "9. huyDatCho(maDat)<br>→ donHangCho(maBuoi)", False, NAVY, (0, -19)),
        ("DK2", "DC3", 994, "10. layNguoiDauHangCho() &amp; doiTrangThai('Đã đặt')", False, NAVY, (0, -12)),
        ("DC3", "DK2", 1040, "11. maHVDuocDon", True, BLUE, (0, -12)),
        ("DK2", "TB2", 1090, "12. guiThongBao('Bạn đã được đôn lên lớp!')", False, NAVY, (0, -12)),
        ("TB2", "HV2", 1136, "13. Thông báo xác nhận tự động", True, BLUE, (0, -12)),
    ]
    for src_k, dst_k, y, lbl, dashed, col, off in msgs:
        sid, sx, sy, sh = bars[src_k]
        did, dx, dy, dh = bars[dst_k]
        ex = (1, round((y - sy) / sh, 4)) if dx > sx else (0, round((y - sy) / sh, 4))
        en = (0, round((y - dy) / dh, 4)) if dx > sx else (1, round((y - dy) / dh, 4))
        dash_css = "dashed=1;dashPattern=6 4;" if dashed else ""
        arrow_css = "endArrow=open;endSize=8;" if dashed else "endArrow=block;endFill=1;endSize=8;"
        st = (
            f"html=1;strokeColor={col};strokeWidth=1.6;{dash_css}{arrow_css}"
            f"fontFamily=Segoe UI;fontSize=12;fontColor={col};fontStyle=0;"
            f"labelBackgroundColor={WHITE};labelBorderColor=none;labelPadding=2;"
            f"align=center;verticalAlign=middle;"
        )
        d.edge(sid, did, lbl, st, exit_xy=ex, entry_xy=en, label_offset=off)

    # 5. Clean legend bar
    d.vertex(
        40, 1198, 1260, 26,
        "<b>Chú giải:</b> &nbsp; Mũi tên nét liền = Gọi đồng bộ &nbsp;•&nbsp; Mũi tên nét đứt = Phản hồi / Thông báo "
        "&nbsp;•&nbsp; Khung <b>alt</b> = Rẽ nhánh điều kiện &nbsp;•&nbsp; Khung <b>opt</b> = Tự động kích hoạt khi có hủy chỗ",
        f"text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;"
        f"fontFamily=Segoe UI;fontSize=11;fontColor={SLATE};",
    )
    return d.save()


# ============================================================
# 15. HINH 2.15: Class Diagram (12 core classes)
# ============================================================
def gen_class_diagram():
    W, H = 1480, 960
    d = DrawioDoc("hinh_2_15_class_diagram", W, H, "BIỂU ĐỒ LỚP (CLASS DIAGRAM) – HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE")

    cols = [54, 392, 742, 1082]
    rows = [92, 336, 578]
    cw = 258
    specs = [
        ("HoiVien", cols[0], rows[0], ["- maHV: String", "- hoTen: String", "- sdt: String", "- maQR: String", "- trangThai: String"], ["+ dangKyGoi(): DangKyGoi", "+ datLop(maBuoi): DatCho", "+ xemLichSu(): List"], ICE),
        ("DangKyGoi", cols[1], rows[0], ["- maDK: String", "- ngayBatDau: Date", "- ngayHetHan: Date", "- soBuoiConLai: int", "- trangThai: String"], ["+ kichHoat()", "+ truBuoi()", "+ giaHan(goiMoi, som)", "+ baoLuu(tu, den, lyDo)"], ICE),
        ("GoiTap", cols[2], rows[0], ["- maGoi: String", "- tenGoi: String", "- loaiGoi: String", "- giaBan: Decimal", "- soNgayBaoLuuMax: int"], ["+ capNhatGia(giaMoi)", "+ kiemTraMoBan(): bool"], ICE),
        ("ThanhToan", cols[3], rows[0], ["- maTT: String", "- soTien: Decimal", "- hinhThuc: String", "- ngayTT: DateTime", "- giamGia: Decimal"], ["+ tinhTien(): Decimal", "+ xuatPhieuThu(): PDF"], ICE),

        ("BaoLuu", cols[0], rows[1], ["- maBL: String", "- tuNgay: Date", "- denNgay: Date", "- lyDo: String"], ["+ kiemTraHanMuc(): bool", "+ ketThucBaoLuu()"], AMBER_BG),
        ("DiemDanh", cols[1], rows[1], ["- maDD: String", "- thoiGianVao: DateTime", "- thoiGianRa: DateTime", "- hinhThuc: String"], ["+ checkIn(maHV, maDK)", "+ checkOut(maDD)"], ICE),
        ("DatCho", cols[2], rows[1], ["- maDat: String", "- thoiDiemDat: DateTime", "- thuTuHangCho: int", "- trangThai: String"], ["+ xepHangCho()", "+ huyCho(): bool", "+ donLenLop()"], ICE),
        ("ViPham", cols[3], rows[1], ["- maVP: String", "- loaiVP: String", "- ngayVP: Date", "- biKhoaDenNgay: Date"], ["+ demViPhamThang(): int", "+ khoaDatLop(7)", "+ moKhoaSom(lyDo)"], ROSE_BG),

        ("BuoiHoc", cols[0], rows[2], ["- maBuoi: String", "- ngayHoc: Date", "- gioBD, gioKT: Time", "- siSoToiDa: int", "- trangThai: String"], ["+ kiemTraTrungLich(): bool", "+ conChoTrong(): bool"], WHISPER),
        ("LopHoc", cols[1], rows[2], ["- maLop: String", "- tenLop: String", "- boMon: String", "- siSoToiDa: int"], ["+ moBuoiHoc(ngay, gio)", "+ thongKeChuyenCan()"], WHISPER),
        ("HuanLuyenVien", cols[2], rows[2], ["- maHLV: String", "- chuyenMon: String", "- mucHoaHongLop: Decimal", "- mucHoaHongPT: Decimal"], ["+ diemDanhBuoi()", "+ tinhHoaHong(thang)"], WHISPER),
        ("NhanVien", cols[3], rows[2], ["- maNV: String", "- hoTen: String", "- chucVu: String", "- email: String"], ["+ dangNhap(tk, mk)", "+ xuLyNghiepVu()"], WHISPER),
    ]
    ids = {}
    for nm, x, y, attrs, meths, hdr in specs:
        bd = AMBER_BD if hdr == AMBER_BG else (ROSE_BD if hdr == ROSE_BG else NAVY)
        ids[nm], _ = uml_class_card(d, x, y, cw, nm, attrs, meths, hdr_fill=hdr, stroke=bd)

    st_rel = lambda col=NAVY: (
        f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;"
        f"strokeColor={col};strokeWidth=1.5;endArrow=none;fontFamily=Segoe UI;fontSize=10;fontStyle=1;fontColor={col};labelBackgroundColor={WHITE};"
    )
    d.edge(ids["HoiVien"], ids["DangKyGoi"], "1 — 0..*<br>sở hữu", st_rel(NAVY), exit_xy=(1, 0.42), entry_xy=(0, 0.42))
    d.edge(ids["DangKyGoi"], ids["GoiTap"], "0..* — 1<br>thuộc", st_rel(SKY), exit_xy=(1, 0.42), entry_xy=(0, 0.42))
    d.edge(ids["DangKyGoi"], ids["ThanhToan"], "1 — 1..*  thanh toán", st_rel(SKY), points=[(521, 68), (1211, 68)], exit_xy=(0.5, 0), entry_xy=(0.5, 0))
    d.edge(ids["DangKyGoi"], ids["DiemDanh"], "1 — 0..* check-in", st_rel(SKY), exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(ids["DangKyGoi"], ids["BaoLuu"], "1 — 0..* bảo lưu", st_rel(AMBER_BD), points=[(344, 224), (344, 282), (183, 282)], exit_xy=(0, 0.85), entry_xy=(0.5, 0))
    d.edge(ids["DatCho"], ids["ViPham"], "1 — 0..1<br>phát sinh", st_rel(ROSE_BD), exit_xy=(1, 0.45), entry_xy=(0, 0.45))
    d.edge(ids["BuoiHoc"], ids["DatCho"], "1 — 0..* gồm lượt đặt &amp; hàng chờ", st_rel(SKY), points=[(183, 526), (871, 526)], exit_xy=(0.5, 0), entry_xy=(0.5, 1))
    d.edge(ids["BuoiHoc"], ids["LopHoc"], "0..* — 1<br>thuộc lớp", st_rel(NAVY), exit_xy=(1, 0.48), entry_xy=(0, 0.48))
    d.edge(ids["LopHoc"], ids["HuanLuyenVien"], "0..* — 1<br>phụ trách", st_rel(SLATE), exit_xy=(1, 0.48), entry_xy=(0, 0.48))
    d.edge(
        ids["HuanLuyenVien"], ids["NhanVien"], "kế thừa (is-a)",
        flow_style(NAVY, arrow="block", fill_arrow=False, width=1.7, fs=10),
        exit_xy=(1, 0.48), entry_xy=(0, 0.48),
    )

    legend_bar(
        d, 54, 808, 1286, 108,
        f"<div style='text-align:left;line-height:1.6;'><b style='color:{NAVY};font-size:12px;'>Chú giải các lớp chính &amp; kiến trúc 3 tầng đề xuất:</b><br>"
        "• <b>Tầng Thực thể (Domain/Entity):</b> HoiVien, DangKyGoi, GoiTap, ThanhToan, BaoLuu, DiemDanh, DatCho, ViPham, BuoiHoc, LopHoc, HuanLuyenVien, NhanVien.<br>"
        "• <b>Quan hệ kế thừa (Generalization):</b> HuanLuyenVien kế thừa NhanVien để dùng chung xác thực tài khoản và chấm công cơ bản.<br>"
        "• <b>Phạm vi thuộc tính:</b>  <code>-</code> (private) &nbsp;|&nbsp; <code>+</code> (public) &nbsp;|&nbsp; <b>Bội số:</b> 1 (một), 0..1 (không hoặc một), 0..* (nhiều), 1..* (ít nhất một).</div>",
        fill=WHISPER, stroke=BORDER_LT, tx=SLATE,
    )
    return d.save()


# ============================================================
# 16. HINH 2.16: State Machine - Vong doi Goi tap
# ============================================================
def gen_state_goitap():
    W, H = 1280, 640
    d = DrawioDoc("hinh_2_16_state_goitap", W, H, "BIỂU ĐỒ TRẠNG THÁI (STATE MACHINE) – VÒNG ĐỜI GÓI TẬP HỘI VIÊN")

    def st_box(x, y, w, h, title, desc: list[str], hdr=ICE, stroke=NAVY, tx=NAVY):
        body = "<br>".join(esc(ln) for ln in desc)
        sw = (
            f"swimlane;startSize=28;rounded=1;arcSize=12;collapsible=0;whiteSpace=wrap;html=1;"
            f"fillColor={hdr};swimlaneFillColor={WHITE};strokeColor={stroke};strokeWidth=1.6;"
            f"fontFamily=Segoe UI;fontSize=12;fontStyle=1;fontColor={tx};"
        )
        cid = d.vertex(x, y, w, h, esc(title), sw)
        d.vertex(
            0, 28, w, h - 28, body,
            f"text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;"
            f"fontFamily=Segoe UI;fontSize=10.5;fontColor=#334155;spacing=4;",
            parent=cid,
        )
        return cid

    start = d.vertex(44, 240, 24, 24, "", f"ellipse;fillColor={NAVY};strokeColor={NAVY};")
    s_init = st_box(112, 206, 184, 92, "Chưa kích hoạt", ["Đã đăng ký & tạo đơn", "Chờ ngày bắt đầu"], WHISPER, SLATE, SLATE)
    s_act = st_box(406, 200, 214, 104, "Đang hoạt động", ["Được phép Check-in,", "đặt lớp & tập PT", "Tự trừ buổi (nếu gói buổi)"], ICE, NAVY, NAVY)
    s_bl = st_box(406, 434, 214, 96, "Tạm bảo lưu", ["Tạm dừng đếm ngày", "KHÔNG được check-in", "Tối đa N ngày/gói"], AMBER_BG, AMBER_BD, AMBER_TX)
    s_exp = st_box(752, 200, 192, 104, "Hết hạn", ["Quá ngày kết thúc", "hoặc hết số buổi", "Tạm khóa quyền tập"], ROSE_BG, ROSE_BD, ROSE_TX)
    s_ren = st_box(1042, 200, 190, 104, "Đã gia hạn", ["Cộng dồn (nếu sớm)", "hoặc tạo kỳ hạn mới", "Chuyển về Đang hoạt động"], PALE_SKY, SKY, NAVY)
    s_upg = st_box(752, 434, 192, 96, "Đã nâng cấp", ["Chuyển đổi sang gói cao", "hơn (bù tiền chênh lệch)"], WHISPER, SLATE, DARK)
    s_trf = st_box(1042, 434, 190, 96, "Đã chuyển nhượng", ["Chuyển chủ sở hữu", "sang hội viên mới (thu phí)"], WHISPER, SLATE, DARK)

    e_cancel = uml_end_node(d, 204, 380, SLATE)
    e_upg = uml_end_node(d, 848, 588, NAVY)
    e_trf = uml_end_node(d, 1137, 588, NAVY)

    d.edge(start, s_init, "", flow_style(NAVY, width=1.6), exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    d.edge(s_init, s_act, "Thanh toán &amp;<br>Đến ngày BĐ", flow_style(SKY, width=1.7, fs=10), exit_xy=(1, 0.5), entry_xy=(0, 0.5), label_offset=(0, -18))
    d.edge(s_act, s_bl, "Yêu cầu bảo lưu<br>[còn hạn mức N ngày]", flow_style(AMBER_BD, width=1.6, fs=9.5), exit_xy=(0.28, 1), entry_xy=(0.28, 0), label_offset=(-58, 0))
    d.edge(s_bl, s_act, "Mở lại / Hết hạn BL<br>[dời ngày hết hạn]", flow_style(SKY, width=1.6, fs=9.5), exit_xy=(0.72, 0), entry_xy=(0.72, 1), label_offset=(60, 0))
    d.edge(s_act, s_exp, "Hết ngày /<br>Hết buổi = 0", flow_style(ROSE_BD, width=1.7, fs=9.8), exit_xy=(1, 0.5), entry_xy=(0, 0.5), label_offset=(0, -18))
    d.edge(s_exp, s_ren, "Gia hạn trễ<br>(tính từ hôm nay)", flow_style(NAVY, width=1.7, fs=9.5), exit_xy=(1, 0.5), entry_xy=(0, 0.5), label_offset=(0, -18))

    d.edge(s_act, s_ren, "Gia hạn trước hạn [cộng dồn ngày hết hạn cũ &amp; giảm giá 5%]", flow_style(NAVY, curved=True, width=1.6, fs=10.5), points=[(825, 108)], exit_xy=(0.5, 0), entry_xy=(0.5, 0))
    d.edge(s_ren, s_act, "Kích hoạt kỳ hạn mới", flow_style(SKY, dashed=True, curved=True, width=1.5, fs=10), points=[(860, 344)], exit_xy=(0.5, 1), entry_xy=(0.88, 1), label_pos=-0.05, label_offset=(0, -6))

    d.edge(s_act, s_upg, "Nâng cấp gói", flow_style(SLATE, width=1.5, fs=9.8), points=[(694, 482)], exit_xy=(0.9, 1), entry_xy=(0, 0.5))
    d.edge(s_act, s_trf, "Chuyển nhượng", flow_style(SLATE, curved=True, width=1.4, fs=9.8), points=[(880, 396)], exit_xy=(1, 0.9), entry_xy=(0.25, 0), label_pos=0.45, label_offset=(28, 10))
    d.edge(s_init, e_cancel, "Hủy trước khi KT", flow_style(SLATE, width=1.4, fs=9.5), exit_xy=(0.5, 1), entry_xy=(0.5, 0), label_offset=(48, 0))
    d.edge(s_upg, e_upg, "", flow_style(NAVY, width=1.4), exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(s_trf, e_trf, "", flow_style(NAVY, width=1.4), exit_xy=(0.5, 1), entry_xy=(0.5, 0))

    legend_bar(d, 44, 560, 710, 44, "<b>Chu trình chính:</b> Chưa kích hoạt → Đang hoạt động ↔ Tạm bảo lưu → Hết hạn → Đã gia hạn → Đang hoạt động")
    return d.save()


# ============================================================
# 17. HINH 2.17: Relational DB Schema (3NF)
# ============================================================
def gen_db_schema():
    W, H = 1560, 1050
    d = DrawioDoc("hinh_2_17_db_schema", W, H, "SƠ ĐỒ CƠ SỞ DỮ LIỆU QUAN HỆ – FITCORE GYM & FITNESS (CHUẨN 3NF)")

    cols = [42, 366, 706, 1036]
    rows = [92, 316, 544, 774]
    specs = [
        ("HOI_VIEN", cols[0], rows[0], 228, ["*ma_hv VARCHAR(12)", "ho_ten NVARCHAR(100)", "sdt VARCHAR(15) UQ", "ngay_sinh DATE", "ma_qr VARCHAR(40) UQ", "trang_thai VARCHAR(20)"], ICE),
        ("DANG_KY_GOI", cols[1], rows[0], 242, ["*ma_dk VARCHAR(14)", "#ma_hv VARCHAR(12)", "#ma_goi VARCHAR(12)", "ngay_bd, ngay_kt DATE", "so_buoi_con INT", "trang_thai VARCHAR(20)"], ICE),
        ("GOI_TAP", cols[2], rows[0], 232, ["*ma_goi VARCHAR(12)", "ten_goi NVARCHAR(80)", "loai_goi VARCHAR(20)", "gia_ban DECIMAL(12,0)", "so_ngay_bl_max INT", "dang_mo_ban BIT"], ICE),
        ("THANH_TOAN", cols[3], rows[0], 240, ["*ma_tt VARCHAR(14)", "#ma_dk VARCHAR(14)", "#ma_nv VARCHAR(12)", "so_tien DECIMAL(12,0)", "hinh_thuc VARCHAR(20)", "ngay_tt DATETIME"], ICE),

        ("BAO_LUU", cols[0], rows[1], 228, ["*ma_bl VARCHAR(14)", "#ma_dk VARCHAR(14)", "tu_ngay, den_ngay DATE", "so_ngay_bl INT", "ly_do NVARCHAR(200)", "trang_thai VARCHAR(20)"], AMBER_BG),
        ("CHUYEN_NHUONG", cols[1], rows[1], 242, ["*ma_cn VARCHAR(14)", "#ma_dk_cu VARCHAR(14)", "#ma_hv_nhan VARCHAR(12)", "loai_gd VARCHAR(15)", "phi_thu DECIMAL(12,0)", "#ma_nv VARCHAR(12)"], AMBER_BG),
        ("DIEM_DANH", cols[2], rows[1], 232, ["*ma_dd VARCHAR(16)", "#ma_hv VARCHAR(12)", "#ma_dk VARCHAR(14)", "gio_vao DATETIME", "gio_ra DATETIME NULL", "hinh_thuc VARCHAR(15)"], ICE),
        ("VI_PHAM", cols[3], rows[1], 240, ["*ma_vp VARCHAR(14)", "#ma_hv VARCHAR(12)", "#ma_dat VARCHAR(14) NULL", "loai_vp VARCHAR(25)", "ngay_vp DATE", "khoa_den_ngay DATE"], ROSE_BG),

        ("LOP_HOC", cols[0], rows[2], 228, ["*ma_lop VARCHAR(12)", "ten_lop NVARCHAR(80)", "bo_mon VARCHAR(30)", "#ma_hlv VARCHAR(12)", "si_so_max INT", "thoi_luong INT"], ICE),
        ("BUOI_HOC", cols[1], rows[2], 242, ["*ma_buoi VARCHAR(14)", "#ma_lop VARCHAR(12)", "#ma_phong VARCHAR(12)", "#ma_hlv VARCHAR(12)", "ngay DATE, gio_bd TIME", "trang_thai VARCHAR(20)"], ICE),
        ("DAT_CHO", cols[2], rows[2], 232, ["*ma_dat VARCHAR(14)", "#ma_hv VARCHAR(12)", "#ma_buoi VARCHAR(14)", "luc_dat DATETIME", "stt_hang_cho INT", "trang_thai VARCHAR(20)"], ICE),
        ("PHONG_TAP", cols[3], rows[2], 240, ["*ma_phong VARCHAR(12)", "ten_phong NVARCHAR(60)", "suc_chua INT", "trang_thai VARCHAR(20)"], ICE),

        ("HUAN_LUYEN_VIEN", cols[0], rows[3], 228, ["*ma_hlv VARCHAR(12)", "#ma_nv VARCHAR(12) UQ", "chuyen_mon NVARCHAR(80)", "hh_lop DECIMAL(10,0)", "hh_pt DECIMAL(5,2)", "chi_tieu_thang INT"], WHISPER),
        ("BUOI_PT", cols[1], rows[3], 242, ["*ma_pt VARCHAR(14)", "#ma_hlv VARCHAR(12)", "#ma_hv VARCHAR(12)", "#ma_dk VARCHAR(14)", "ngay_gio DATETIME", "trang_thai VARCHAR(20)"], WHISPER),
        ("NHAN_VIEN", cols[2], rows[3], 232, ["*ma_nv VARCHAR(12)", "ho_ten NVARCHAR(100)", "sdt VARCHAR(15)", "chuc_vu NVARCHAR(40)", "trang_thai VARCHAR(20)"], WHISPER),
        ("TAI_KHOAN", cols[3], rows[3], 240, ["*ma_tk VARCHAR(12)", "ten_dn VARCHAR(50) UQ", "mat_khau_hash CHAR(60)", "vai_tro VARCHAR(20)", "#ma_nv VARCHAR(12) NULL", "#ma_hv VARCHAR(12) NULL"], WHISPER),
    ]
    ids = {}
    for nm, x, y, w, attrs, hdr in specs:
        s_col = AMBER_BD if hdr == AMBER_BG else (ROSE_BD if hdr == ROSE_BG else NAVY)
        t_col = AMBER_TX if hdr == AMBER_BG else (ROSE_TX if hdr == ROSE_BG else NAVY)
        ids[nm], _ = table_card(d, x, y, w, nm, attrs, hdr_fill=hdr, stroke=s_col, hdr_tx=t_col)

    table_card(d, 1318, 404, 204, "THAM_SO", ["*ten_tham_so", "gia_tri VARCHAR(50)", "mo_ta NVARCHAR(100)"], hdr_fill=WHISPER, stroke=SLATE, hdr_tx=SLATE)

    st_fk = lambda col=NAVY: flow_style(col, width=1.4, arrow="block", fill_arrow=True, fs=9.5)
    d.edge(ids["HOI_VIEN"], ids["DANG_KY_GOI"], "", st_fk(NAVY), exit_xy=(1, 0.45), entry_xy=(0, 0.45))
    d.edge(ids["GOI_TAP"], ids["DANG_KY_GOI"], "", st_fk(SKY), exit_xy=(0, 0.45), entry_xy=(1, 0.45))
    d.edge(ids["DANG_KY_GOI"], ids["THANH_TOAN"], "", st_fk(SKY), points=[(487, 68), (1156, 68)], exit_xy=(0.5, 0), entry_xy=(0.5, 0))
    d.edge(ids["DANG_KY_GOI"], ids["BAO_LUU"], "", st_fk(AMBER_BD), points=[(406, 268), (156, 268)], exit_xy=(0.16, 1), entry_xy=(0.5, 0))
    d.edge(ids["DANG_KY_GOI"], ids["CHUYEN_NHUONG"], "", st_fk(AMBER_BD), exit_xy=(0.5, 1), entry_xy=(0.5, 0))
    d.edge(ids["DANG_KY_GOI"], ids["DIEM_DANH"], "", st_fk(SKY), points=[(568, 268), (822, 268)], exit_xy=(0.83, 1), entry_xy=(0.5, 0))
    d.edge(ids["LOP_HOC"], ids["BUOI_HOC"], "", st_fk(NAVY), exit_xy=(1, 0.45), entry_xy=(0, 0.45))
    d.edge(ids["BUOI_HOC"], ids["DAT_CHO"], "", st_fk(SKY), exit_xy=(1, 0.45), entry_xy=(0, 0.45))
    d.edge(ids["PHONG_TAP"], ids["BUOI_HOC"], "", st_fk(NAVY), points=[(1156, 502), (487, 502)], exit_xy=(0.5, 0), entry_xy=(0.5, 0))
    d.edge(ids["DAT_CHO"], ids["VI_PHAM"], "", st_fk(ROSE_BD), points=[(986, 594), (986, 396)], exit_xy=(1, 0.35), entry_xy=(0, 0.58))
    d.edge(ids["HUAN_LUYEN_VIEN"], ids["BUOI_PT"], "", st_fk(SLATE), exit_xy=(1, 0.45), entry_xy=(0, 0.45))
    d.edge(ids["NHAN_VIEN"], ids["TAI_KHOAN"], "", st_fk(SLATE), exit_xy=(1, 0.45), entry_xy=(0, 0.45))
    d.edge(ids["NHAN_VIEN"], ids["HUAN_LUYEN_VIEN"], "", st_fk(SLATE), points=[(822, 932), (156, 932)], exit_xy=(0.5, 1), entry_xy=(0.5, 1))

    legend_bar(
        d, 42, 962, 1480, 50,
        f"<b>Lược đồ vật lý đã chuẩn hóa 3NF</b> (16 bảng nghiệp vụ + bảng cấu hình <b>THAM_SO</b>) &nbsp;•&nbsp; "
        f"<u style='color:{NAVY};'><b>PK</b></u>: Khóa chính gạch chân &nbsp;•&nbsp; <i style='color:{SKY};'>FK</i>: Khóa ngoại in nghiêng &nbsp;•&nbsp; <b>UQ</b>: Duy nhất (UNIQUE)",
    )
    return d.save()


def main():
    gens = [
        gen_bfd, gen_dfd_context, gen_dfd_level0,
        gen_dfd_l1_dangky, gen_dfd_l1_checkin, gen_dfd_l1_datlop,
        gen_erd,
        gen_uc_overview, gen_uc_goitap, gen_uc_vanhanh, gen_uc_quantri,
        gen_activity_checkin, gen_activity_giahan,
        gen_sequence_datlop, gen_class_diagram, gen_state_goitap, gen_db_schema,
    ]
    total_edges = 0
    for fn in gens:
        out = fn()
        root = etree.parse(str(out)).getroot()
        edges = root.xpath(".//mxCell[@edge='1']")
        unglued = [e.get("id") for e in edges if not e.get("source") or not e.get("target")]
        assert not unglued, f"Unglued edges in {out.name}: {unglued}"
        total_edges += len(edges)
        print(f"OK  {out.name:36s} | {out.stat().st_size:>6,d} B | edges={len(edges):2d} (100% glued)")
    print(f"\nDONE: {len(gens)}/17 .drawio files generated | total glued edges = {total_edges}")


if __name__ == "__main__":
    main()
