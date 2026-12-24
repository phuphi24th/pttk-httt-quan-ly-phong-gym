# -*- coding: utf-8 -*-
"""Generate 17 crisp HTML/SVG technical diagrams for FitCore Gym & Fitness report."""
import os
import subprocess
import html
from pathlib import Path

ROOT = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym")
HTML_DIR = ROOT / "assets" / "html_tmp"
OUT_DIR = ROOT / "assets" / "diagrams"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

HTML_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)


def esc(s: str) -> str:
    return html.escape(s)


def render_svg_page(name: str, width: int, height: int, svg_body: str, title: str = "", extra_defs: str = "") -> Path:
    html_path = HTML_DIR / f"{name}.html"
    png_path = OUT_DIR / f"{name}.png"
    title_block = ""
    if title:
        title_block = f'<text x="{width/2}" y="30" text-anchor="middle" font-size="18" font-weight="700" fill="#012d1d">{esc(title)}</text>'
    content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {width}px; height: {height}px; overflow: hidden;
    background: #ffffff;
    font-family: 'Segoe UI', Arial, sans-serif;
  }}
  svg {{ display: block; width: {width}px; height: {height}px; }}
  .halo {{ paint-order: stroke; stroke: #ffffff; stroke-width: 5px; stroke-linejoin: round; }}
  .halo-sm {{ paint-order: stroke; stroke: #ffffff; stroke-width: 4px; stroke-linejoin: round; }}
</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1F4E79"/>
    </marker>
    <marker id="arrow-green" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/>
    </marker>
    <marker id="arrow-dark" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="arrow-open" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
      <path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#1F4E79" stroke-width="1.5"/>
    </marker>
    <marker id="arrow-open-green" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
      <path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#059669" stroke-width="1.5"/>
    </marker>
    <marker id="arrow-tri" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto">
      <path d="M 1 1 L 11 6 L 1 11 z" fill="#ffffff" stroke="#1F4E79" stroke-width="1.5"/>
    </marker>
    <marker id="arrow-orange" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
    </marker>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/>
    </marker>
    <filter id="shadow" x="-5%" y="-5%" width="112%" height="115%">
      <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
    {extra_defs}
  </defs>
  <rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>
  <rect x="8" y="8" width="{width-16}" height="{height-16}" rx="10" fill="#fafcfb" stroke="#e2e8f0" stroke-width="1.2"/>
  {title_block}
  {svg_body}
</svg>
</body>
</html>"""
    html_path.write_text(content, encoding="utf-8")
    url = "file:///" + str(html_path).replace("\\", "/")
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        f"--window-size={width},{height}",
        f"--screenshot={png_path}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0 or not png_path.exists():
        raise RuntimeError(f"Failed rendering {name}: {res.stderr}")
    return png_path


def multiline_text(x: float, y: float, lines: list[str], size=12, weight=600, fill="#0f172a", anchor="middle", line_h=15, cls=""):
    start_y = y - (len(lines) - 1) * line_h / 2
    out = []
    for i, ln in enumerate(lines):
        c_attr = f' class="{cls}"' if cls else ""
        out.append(f'<text x="{x}" y="{start_y + i*line_h}" text-anchor="{anchor}" dominant-baseline="central" font-size="{size}" font-weight="{weight}" fill="{fill}"{c_attr}>{esc(ln)}</text>')
    return "\n".join(out)


def dfd_entity(x, y, w, h, lines):
    return f"""<g filter="url(#shadow)">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#eef4fa" stroke="#1F4E79" stroke-width="2"/>
      <rect x="{x}" y="{y}" width="6" height="{h}" fill="#1F4E79"/>
      {multiline_text(x + w/2 + 2, y + h/2, lines, size=12.5, weight=700, fill="#0f172a", line_h=16)}
    </g>"""


def dfd_process(x, y, w, h, pid, lines, fill="#ffffff", hdr="#059669"):
    return f"""<g filter="url(#shadow)">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{hdr}" stroke-width="2"/>
      <path d="M {x} {y+24} L {x+w} {y+24} L {x+w} {y+12} Q {x+w} {y} {x+w-12} {y} L {x+12} {y} Q {x} {y} {x} {y+12} Z" fill="{hdr}"/>
      <text x="{x+w/2}" y="{y+12}" text-anchor="middle" dominant-baseline="central" font-size="11.5" font-weight="700" fill="#ffffff">{esc(pid)}</text>
      {multiline_text(x + w/2, y + 24 + (h-24)/2, lines, size=12, weight=600, fill="#0f172a", line_h=15.5)}
    </g>"""


def dfd_store(x, y, w, h, sid, name):
    return f"""<g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#e8f5ee" stroke="none"/>
      <line x1="{x}" y1="{y}" x2="{x+w}" y2="{y}" stroke="#012d1d" stroke-width="1.8"/>
      <line x1="{x}" y1="{y+h}" x2="{x+w}" y2="{y+h}" stroke="#012d1d" stroke-width="1.8"/>
      <line x1="{x}" y1="{y}" x2="{x}" y2="{y+h}" stroke="#012d1d" stroke-width="1.8"/>
      <line x1="{x+34}" y1="{y}" x2="{x+34}" y2="{y+h}" stroke="#012d1d" stroke-width="1.5"/>
      <text x="{x+17}" y="{y+h/2}" text-anchor="middle" dominant-baseline="central" font-size="11" font-weight="700" fill="#012d1d">{esc(sid)}</text>
      <text x="{x+42}" y="{y+h/2}" text-anchor="start" dominant-baseline="central" font-size="11" font-weight="600" fill="#0f172a">{esc(name)}</text>
    </g>"""


def edge_label(x, y, text, color="#1F4E79", size=10.5, anchor="middle"):
    lines = text.split("\n")
    return multiline_text(x, y, lines, size=size, weight=600, fill=color, anchor=anchor, line_h=13, cls="halo-sm")


def uml_actor(cx, cy, label, scale=1.0):
    s = scale
    return f"""<g transform="translate({cx},{cy})">
      <circle cx="0" cy="{-22*s}" r="{10*s}" fill="#e8f5ee" stroke="#012d1d" stroke-width="2"/>
      <line x1="0" y1="{-12*s}" x2="0" y2="{14*s}" stroke="#012d1d" stroke-width="2"/>
      <line x1="{-16*s}" y1="{-4*s}" x2="{16*s}" y2="{-4*s}" stroke="#012d1d" stroke-width="2"/>
      <line x1="0" y1="{14*s}" x2="{-13*s}" y2="{32*s}" stroke="#012d1d" stroke-width="2"/>
      <line x1="0" y1="{14*s}" x2="{13*s}" y2="{32*s}" stroke="#012d1d" stroke-width="2"/>
      <text x="0" y="{48*s}" text-anchor="middle" font-size="12" font-weight="700" fill="#012d1d" class="halo">{esc(label)}</text>
    </g>"""


def uc_ellipse(cx, cy, rx, ry, lines, fill="#ffffff", stroke="#1F4E79"):
    return f"""<g filter="url(#shadow)">
      <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
      {multiline_text(cx, cy, lines, size=11, weight=600, fill="#0f172a", line_h=14)}
    </g>"""


# ============================================================
# 1. HINH 2.1: BFD (3 levels, 6 modules)
# ============================================================
def gen_bfd():
    W, H = 1360, 700
    p = []
    # Root
    rx, ry, rw, rh = 500, 58, 360, 58
    p.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="10" fill="#012d1d" filter="url(#shadow)"/>')
    p.append(multiline_text(rx + rw/2, ry + rh/2, ["HỆ THỐNG QUẢN LÝ PHÒNG GYM", "FITCORE GYM & FITNESS"], size=14.5, weight=700, fill="#ffffff", line_h=19))

    groups = [
        ("1. Quản lý hệ thống\n& Phân quyền", "#1F4E79", "#eef4fa", [
            "1.1. Đăng nhập &\nĐổi mật khẩu",
            "1.2. Quản lý tài khoản\nngười dùng",
            "1.3. Phân quyền vai trò\n(RBAC 4 nhóm)",
            "1.4. Cấu hình tham số\n& Sao lưu dữ liệu",
        ]),
        ("2. Quản lý hội viên\n& Gói tập", "#059669", "#e8f5ee", [
            "2.1. Quản lý danh mục\ngói tập",
            "2.2. Quản lý hồ sơ\nhội viên",
            "2.3. Đăng ký gói tập\n& Thanh toán",
            "2.4. Gia hạn, bảo lưu,\nnâng cấp, chuyển nhượng",
        ]),
        ("3. Vận hành\nCheck-in & Điểm danh", "#0f766e", "#f0fdfa", [
            "3.1. Quét mã QR / Thẻ\nCheck-in & Check-out",
            "3.2. Kiểm tra gói hợp lệ\n(nhiều gói song song)",
            "3.3. Tự động trừ buổi\n& Ghi nhật ký tập",
            "3.4. Điểm danh lớp nhóm\n& Buổi tập PT 1-1",
        ]),
        ("4. Lớp học, Đặt chỗ\n& Vi phạm", "#b45309", "#fffbeb", [
            "4.1. Quản lý lịch lớp\n(chống trùng phòng/HLV)",
            "4.2. Đặt lớp & Hàng chờ\ntự động",
            "4.3. Hủy lớp & Đôn người\ntừ hàng chờ",
            "4.4. Quản lý vi phạm\n& Khóa quyền đặt lớp",
        ]),
        ("5. Huấn luyện viên\n& Chấm công", "#6d28d9", "#f5f3ff", [
            "5.1. Quản lý hồ sơ\nhuấn luyện viên",
            "5.2. Phân công lớp học\n& Lịch dạy PT",
            "5.3. Chấm công buổi dạy\ncủa HLV",
            "5.4. Tính hoa hồng &\nThưởng vượt KPI",
        ]),
        ("6. Tra cứu &\nBáo cáo thống kê", "#be123c", "#fff1f2", [
            "6.1. Tra cứu gói tập,\nlớp học, lịch sử tập",
            "6.2. Thống kê doanh thu\ntheo gói & thời gian",
            "6.3. Thống kê hội viên,\nchuyên cần & tỷ lệ gia hạn",
            "6.4. Xuất báo cáo\nhoa hồng & lương HLV",
        ]),
    ]

    gw, gh = 200, 62
    gap = 20
    start_x = (W - (6 * gw + 5 * gap)) / 2
    gy = 166
    p.append(f'<line x1="{W/2}" y1="{ry+rh}" x2="{W/2}" y2="{gy-26}" stroke="#334155" stroke-width="2"/>')
    p.append(f'<line x1="{start_x+gw/2}" y1="{gy-26}" x2="{start_x+5*(gw+gap)+gw/2}" y2="{gy-26}" stroke="#334155" stroke-width="2"/>')

    for i, (gname, col, bg, items) in enumerate(groups):
        gx = start_x + i * (gw + gap)
        cx = gx + gw / 2
        p.append(f'<line x1="{cx}" y1="{gy-26}" x2="{cx}" y2="{gy}" stroke="#334155" stroke-width="2"/>')
        p.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="8" fill="{col}" filter="url(#shadow)"/>')
        p.append(multiline_text(cx, gy + gh/2, gname.split("\n"), size=12.5, weight=700, fill="#ffffff", line_h=17))

        # Spine to children
        spine_x = gx + 14
        ch_h, ch_gap = 72, 22
        ch_y0 = gy + gh + 32
        last_cy = ch_y0 + (len(items) - 1) * (ch_h + ch_gap) + ch_h / 2
        p.append(f'<line x1="{spine_x}" y1="{gy+gh}" x2="{spine_x}" y2="{last_cy}" stroke="{col}" stroke-width="1.8"/>')

        for j, item in enumerate(items):
            cy = ch_y0 + j * (ch_h + ch_gap)
            ix = gx + 28
            iw = gw - 28
            p.append(f'<line x1="{spine_x}" y1="{cy+ch_h/2}" x2="{ix}" y2="{cy+ch_h/2}" stroke="{col}" stroke-width="1.8"/>')
            p.append(f'<rect x="{ix}" y="{cy}" width="{iw}" height="{ch_h}" rx="6" fill="{bg}" stroke="{col}" stroke-width="1.4" filter="url(#shadow)"/>')
            p.append(multiline_text(ix + iw/2, cy + ch_h/2, item.split("\n"), size=11, weight=600, fill="#0f172a", line_h=15))

    # Level legend
    p.append('<text x="40" y="660" font-size="11.5" font-weight="600" fill="#475569">Ghi chú: Mức 0 (Hệ thống chính)  •  Mức 1 (6 Phân hệ nghiệp vụ cốt lõi)  •  Mức 2 (24 Chức năng chi tiết)</text>')
    return render_svg_page("hinh_2_1_bfd", W, H, "\n".join(p), "SƠ ĐỒ PHÂN CẤP CHỨC NĂNG (BFD) – HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE")


# ============================================================
# 2. HINH 2.2: DFD Context
# ============================================================
def gen_dfd_context():
    W, H = 1200, 620
    p = []
    # Central process
    cx, cy, cw, ch = 440, 220, 320, 170
    p.append(dfd_process(cx, cy, cw, ch, "0", ["HỆ THỐNG QUẢN LÝ", "PHÒNG GYM FITCORE", "(FitCore Gym & Fitness)"], hdr="#012d1d"))

    # 4 External Entities
    p.append(dfd_entity(55, 95, 190, 72, ["HỘI VIÊN"]))
    p.append(dfd_entity(55, 445, 190, 72, ["HUẤN LUYỆN VIÊN", "(PT / GV lớp nhóm)"]))
    p.append(dfd_entity(955, 95, 190, 72, ["NHÂN VIÊN", "LỄ TÂN"]))
    p.append(dfd_entity(955, 445, 190, 72, ["QUẢN LÝ /", "CHỦ PHÒNG GYM"]))

    # Hoi vien <-> System
    p.append('<path d="M 245 118 Q 370 118 455 220" fill="none" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(edge_label(365, 130, "Thông tin đăng ký, yêu cầu\nđặt/hủy lớp, bảo lưu, gia hạn"))
    p.append('<path d="M 440 270 Q 280 265 150 167" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(258, 250, "Thẻ/QR, phiếu thu, lịch lớp,\nthông báo hàng chờ & vi phạm", "#059669"))

    # HLV <-> System
    p.append('<path d="M 245 470 Q 385 450 465 390" fill="none" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(edge_label(395, 446, "Điểm danh lớp/PT,\nđề nghị lịch rảnh"))
    p.append('<path d="M 440 340 Q 260 350 150 445" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(260, 365, "Lịch dạy, danh sách học viên,\nbảng chấm công & hoa hồng", "#059669"))

    # Le tan <-> System
    p.append('<path d="M 955 118 Q 830 118 745 220" fill="none" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(edge_label(835, 128, "Hồ sơ hội viên, thu phí,\nquét check-in, xử lý bảo lưu"))
    p.append('<path d="M 760 270 Q 920 265 1050 167" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(942, 248, "Trạng thái gói hợp lệ, phiếu thu,\ncảnh báo vi phạm / bảo lưu", "#059669"))

    # Quan ly <-> System
    p.append('<path d="M 955 470 Q 815 450 735 390" fill="none" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(edge_label(808, 448, "Cấu hình gói tập, lịch lớp,\nphân quyền & tham số nghiệp vụ"))
    p.append('<path d="M 760 340 Q 940 350 1050 445" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(945, 366, "Báo cáo doanh thu, hội viên,\ntỷ lệ gia hạn & hoa hồng HLV", "#059669"))

    # Legend
    p.append('<rect x="330" y="556" width="540" height="36" rx="6" fill="#f1f5f9" stroke="#cbd5e1"/>')
    p.append('<line x1="355" y1="574" x2="395" y2="574" stroke="#1F4E79" stroke-width="2" marker-end="url(#arrow)"/>')
    p.append('<text x="405" y="578" font-size="11.5" fill="#0f172a">Luồng dữ liệu đầu vào</text>')
    p.append('<line x1="590" y1="574" x2="630" y2="574" stroke="#059669" stroke-width="2" marker-end="url(#arrow-green)"/>')
    p.append('<text x="640" y="578" font-size="11.5" fill="#0f172a">Luồng dữ liệu đầu ra / phản hồi</text>')

    return render_svg_page("hinh_2_2_dfd_context", W, H, "\n".join(p), "SƠ ĐỒ LUỒNG DỮ LIỆU MỨC NGỮ CẢNH (DFD CONTEXT)")


# ============================================================
# 3. HINH 2.3: DFD Level 0
# ============================================================
def gen_dfd_level0():
    W, H = 1360, 860
    p = []
    # External entities on corners / sides
    p.append(dfd_entity(38, 120, 155, 58, ["HỘI VIÊN"]))
    p.append(dfd_entity(38, 410, 155, 58, ["NHÂN VIÊN", "LỄ TÂN"]))
    p.append(dfd_entity(1165, 220, 155, 58, ["HUẤN LUYỆN", "VIÊN"]))
    p.append(dfd_entity(1165, 560, 155, 58, ["QUẢN LÝ /", "CHỦ PHÒNG"]))

    # 6 processes (center 2 columns)
    p.append(dfd_process(300, 95, 210, 82, "1.0", ["Quản lý hội viên &", "Danh mục gói tập"]))
    p.append(dfd_process(600, 95, 210, 82, "2.0", ["Đăng ký, gia hạn, bảo lưu", "& Thanh toán"]))
    p.append(dfd_process(300, 345, 210, 82, "3.0", ["Check-in, Check-out", "& Điểm danh"]))
    p.append(dfd_process(600, 345, 210, 82, "4.0", ["Đặt lớp, hàng chờ", "& Xử lý vi phạm"]))
    p.append(dfd_process(300, 600, 210, 82, "5.0", ["Quản lý lớp học, HLV", "& Tính hoa hồng"]))
    p.append(dfd_process(600, 600, 210, 82, "6.0", ["Tra cứu, Báo cáo", "& Phân quyền"]))

    # 8 Data stores on middle-right column
    stores = [
        ("D1", "HOI_VIEN", 910, 82),
        ("D2", "GOI_TAP & DANG_KY", 910, 140),
        ("D3", "THANH_TOAN & BAO_LUU", 910, 198),
        ("D4", "DIEM_DANH", 910, 290),
        ("D5", "LOP_HOC & DAT_CHO", 910, 370),
        ("D6", "VI_PHAM", 910, 445),
        ("D7", "HLV & BUOI_PT", 910, 540),
        ("D8", "TAI_KHOAN & THAM_SO", 910, 630),
    ]
    for sid, sname, sx, sy in stores:
        p.append(dfd_store(sx, sy, 200, 38, sid, sname))

    # Arrows External -> Processes
    p.append('<path d="M 193 135 L 300 135" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(246, 120, "Hồ sơ ĐK"))
    p.append('<path d="M 193 160 Q 250 265 600 362" fill="none" stroke="#1F4E79" stroke-width="1.4" stroke-dasharray="5,3" marker-end="url(#arrow)"/>')
    p.append(edge_label(375, 258, "Yêu cầu đặt/hủy lớp"))

    p.append('<path d="M 193 422 L 300 386" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(242, 388, "Quét QR/\nThẻ HV"))
    p.append('<path d="M 193 442 Q 300 280 600 165" fill="none" stroke="#1F4E79" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#arrow)"/>')
    p.append(edge_label(520, 224, "Thu phí /\nBảo lưu"))
    p.append('<path d="M 115 178 L 115 410" fill="none" stroke="#059669" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(115, 294, "Trình thẻ\nđến tập", "#059669"))

    p.append('<path d="M 1165 245 Q 920 265 510 370" fill="none" stroke="#1F4E79" stroke-width="1.4" marker-end="url(#arrow)"/>')
    p.append(edge_label(820, 278, "Điểm danh lớp/PT"))
    p.append('<path d="M 1165 268 L 1138 268 L 1138 518 L 445 518 L 445 600" fill="none" stroke="#059669" stroke-width="1.4" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(830, 514, "Lịch dạy & hoa hồng", "#059669"))

    p.append('<path d="M 1165 595 Q 970 725 810 660" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(1000, 712, "Yêu cầu thống kê & cấu hình"))
    p.append('<path d="M 810 638 Q 980 680 1165 605" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(1035, 680, "Báo cáo tổng hợp", "#059669"))

    # Processes <-> Stores
    p.append('<path d="M 405 95 L 405 68 L 910 68 L 910 100" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 132 L 910 156" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 160 L 910 216" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 510 355 Q 690 280 910 308" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 382 L 910 388" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 406 L 910 462" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 510 622 Q 710 558 910 558" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 662 L 910 662" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')

    # Process <-> Process
    p.append('<path d="M 510 136 L 600 136" fill="none" stroke="#059669" stroke-width="1.5" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(555, 122, "Mã HV &\ngói tập", "#059669"))
    p.append('<path d="M 510 386 L 600 386" fill="none" stroke="#059669" stroke-width="1.5" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(555, 370, "DS có mặt /\nvắng mặt", "#059669"))
    p.append('<path d="M 405 600 L 405 427" fill="none" stroke="#059669" stroke-width="1.4" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(405, 514, "Lịch lớp & PT", "#059669"))
    p.append('<path d="M 705 177 L 705 345" fill="none" stroke="#059669" stroke-width="1.4" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(705, 290, "Gói hợp lệ", "#059669"))
    p.append('<path d="M 705 427 L 705 600" fill="none" stroke="#059669" stroke-width="1.4" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(705, 514, "Dữ liệu\nvi phạm/lớp", "#059669"))
    p.append('<path d="M 510 645 L 600 645" fill="none" stroke="#059669" stroke-width="1.4" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(555, 668, "Công &\nhoa hồng", "#059669"))

    p.append('<rect x="300" y="772" width="760" height="44" rx="8" fill="#f1f5f9" stroke="#cbd5e1"/>')
    p.append('<text x="680" y="798" text-anchor="middle" font-size="11.5" fill="#334155">Chú giải: Hộp trái = Tác nhân ngoài  •  Hộp bo góc xanh = Tiến trình (1.0–6.0)  •  Khung mở D1–D8 = Kho dữ liệu  •  Nét đứt = Luồng điều phối gián tiếp</text>')

    return render_svg_page("hinh_2_3_dfd_level0", W, H, "\n".join(p), "SƠ ĐỒ LUỒNG DỮ LIỆU MỨC 0 (DFD LEVEL 0) – TOÀN HỆ THỐNG FITCORE")


# ============================================================
# 4. HINH 2.4: DFD Level 1 - Dang ky & Thanh toan
# ============================================================
def gen_dfd_l1_dangky():
    W, H = 1280, 680
    p = []
    p.append(dfd_entity(42, 175, 160, 64, ["HỘI VIÊN"]))
    p.append(dfd_entity(42, 415, 160, 64, ["NHÂN VIÊN", "LỄ TÂN"]))

    p.append(dfd_process(300, 120, 210, 82, "2.1", ["Tiếp nhận đăng ký &", "Kiểm tra điều kiện gói"]))
    p.append(dfd_process(300, 320, 210, 82, "2.2", ["Xử lý gia hạn, bảo lưu,", "nâng cấp, chuyển nhượng"]))
    p.append(dfd_process(615, 220, 210, 82, "2.3", ["Tính phí, ưu đãi &", "Ghi nhận thanh toán"]))
    p.append(dfd_process(615, 420, 210, 82, "2.4", ["Cập nhật trạng thái gói", "& Ngày hết hạn mới"]))
    p.append(dfd_process(930, 320, 210, 82, "2.5", ["Xuất hợp đồng,", "phiếu thu & mã thẻ QR"]))

    p.append(dfd_store(955, 100, 230, 38, "D1", "HOI_VIEN"))
    p.append(dfd_store(955, 162, 230, 38, "D2", "GOI_TAP & DANG_KY"))
    p.append(dfd_store(955, 520, 230, 38, "D3", "THANH_TOAN & BAO_LUU"))
    p.append(dfd_store(955, 578, 230, 38, "D8", "THAM_SO (giảm giá, phí)"))

    # Flows
    p.append('<path d="M 202 195 L 300 162" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(248, 160, "Chọn gói mới"))
    p.append('<path d="M 202 222 L 300 345" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(238, 298, "Yêu cầu gia hạn/\nbảo lưu/chuyển"))
    p.append('<path d="M 202 440 Q 450 470 615 278" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(460, 428, "Xác nhận tiền mặt /\nChuyển khoản / Thẻ"))
    p.append('<path d="M 202 458 L 300 375" fill="none" stroke="#1F4E79" stroke-width="1.4" marker-end="url(#arrow)"/>')

    p.append('<path d="M 510 160 L 615 245" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(565, 186, "Thông tin gói", "#059669"))
    p.append('<path d="M 510 356 L 615 274" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(565, 330, "Phí chênh / phí CN", "#059669"))
    p.append('<path d="M 720 302 L 720 420" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(720, 361, "Đã thanh toán", "#059669"))
    p.append('<path d="M 825 460 L 930 378" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(885, 434, "Hồ sơ đã duyệt", "#059669"))
    p.append('<path d="M 1035 402 Q 1035 645 122 645 L 122 239" fill="none" stroke="#059669" stroke-width="1.5" stroke-dasharray="5,3" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(580, 638, "Hợp đồng, phiếu thu, ngày hết hạn mới & mã QR hội viên", "#059669"))

    # Store links
    p.append('<path d="M 510 135 Q 720 118 955 118" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 825 435 Q 890 290 955 184" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 825 478 L 955 538" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 955 596 Q 820 596 765 302" fill="none" stroke="#334155" stroke-width="1.2" stroke-dasharray="4,3" marker-end="url(#arrow-dark)"/>')
    p.append(edge_label(850, 588, "Quy tắc phí/giảm giá", "#334155", 10))

    return render_svg_page("hinh_2_4_dfd_level1_dangky", W, H, "\n".join(p), "DFD MỨC 1 – TIẾN TRÌNH 2.0: ĐĂNG KÝ GÓI TẬP, GIA HẠN, BẢO LƯU & THANH TOÁN")


# ============================================================
# 5. HINH 2.5: DFD Level 1 - Check-in & Diem danh
# ============================================================
def gen_dfd_l1_checkin():
    W, H = 1280, 640
    p = []
    p.append(dfd_entity(42, 165, 155, 64, ["HỘI VIÊN"]))
    p.append(dfd_entity(42, 375, 155, 64, ["NHÂN VIÊN", "LỄ TÂN"]))
    p.append(dfd_entity(1080, 440, 155, 64, ["HUẤN LUYỆN", "VIÊN"]))

    p.append(dfd_process(290, 180, 210, 84, "3.1", ["Tiếp nhận mã QR /", "Thẻ hội viên"]))
    p.append(dfd_process(590, 180, 215, 84, "3.2", ["Kiểm tra & chọn gói hợp lệ", "(trong nhiều gói song song)"]))
    p.append(dfd_process(590, 380, 215, 84, "3.3", ["Trừ 1 buổi (nếu gói buổi)", "& Kiểm tra hạn tối đa"]))
    p.append(dfd_process(290, 380, 210, 84, "3.4", ["Ghi nhận Check-in /", "Check-out & Điểm danh"]))

    p.append(dfd_store(920, 95, 220, 38, "D1", "HOI_VIEN"))
    p.append(dfd_store(920, 175, 220, 38, "D2", "DANG_KY_GOI"))
    p.append(dfd_store(920, 255, 220, 38, "D4", "DIEM_DANH"))
    p.append(dfd_store(920, 335, 220, 38, "D5", "DAT_CHO & BUOI_HOC"))

    p.append('<path d="M 197 195 L 290 212" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(244, 186, "Mã QR/Thẻ"))
    p.append('<path d="M 197 395 L 290 245" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(228, 326, "Quét thẻ\n/ Chọn gói"))
    p.append('<path d="M 500 222 L 590 222" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(545, 206, "Mã HV", "#059669"))

    p.append('<path d="M 698 264 L 698 380" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(698, 322, "Gói được chọn\n(Hợp lệ)", "#059669"))

    p.append('<path d="M 590 422 L 500 422" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(545, 406, "Cho phép vào", "#059669"))

    p.append('<path d="M 290 422 L 197 422" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(244, 452, "Cảnh báo /\nXác nhận vào", "#059669"))

    p.append('<path d="M 1080 472 Q 800 540 500 450" fill="none" stroke="#1F4E79" stroke-width="1.5" marker-end="url(#arrow)"/>')
    p.append(edge_label(830, 520, "Điểm danh học viên lớp nhóm / buổi PT"))

    # Alert branch from 3.2 -> Le Tan if invalid
    p.append('<path d="M 640 180 Q 430 85 150 375" fill="none" stroke="#dc2626" stroke-width="1.4" stroke-dasharray="5,3" marker-end="url(#arrow-red)"/>')
    p.append(edge_label(385, 118, "Từ chối: Đang bảo lưu / Hết hạn / Hết buổi", "#dc2626"))

    # Store links
    p.append('<path d="M 805 198 L 920 116" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 805 215 L 920 194" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 805 405 L 920 205" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 500 400 Q 740 315 920 276" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 500 436 Q 760 470 920 356" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')

    p.append('<rect x="290" y="558" width="700" height="44" rx="8" fill="#fef2f2" stroke="#fecaca"/>')
    p.append('<text x="640" y="584" text-anchor="middle" font-size="11.5" font-weight="600" fill="#991b1b">Lưu ý nghiệp vụ: Khi hội viên có đồng thời gói tập tự do &amp; gói PT, lễ tân/hệ thống bắt buộc chọn đúng gói để không trừ nhầm buổi.</text>')

    return render_svg_page("hinh_2_5_dfd_level1_checkin", W, H, "\n".join(p), "DFD MỨC 1 – TIẾN TRÌNH 3.0: CHECK-IN, CHECK-OUT & ĐIỂM DANH")


# ============================================================
# 6. HINH 2.6: DFD Level 1 - Dat lop, Hang cho & Vi pham
# ============================================================
def gen_dfd_l1_datlop():
    W, H = 1320, 680
    p = []
    p.append(dfd_entity(42, 170, 155, 62, ["HỘI VIÊN"]))
    p.append(dfd_entity(42, 430, 155, 62, ["HUẤN LUYỆN", "VIÊN / LỄ TÂN"]))

    p.append(dfd_process(285, 110, 210, 82, "4.1", ["Kiểm tra quyền đặt lớp", "(gói hợp lệ & khóa VP)"]))
    p.append(dfd_process(600, 110, 210, 82, "4.2", ["Kiểm tra sĩ số &", "Xếp chỗ / Hàng chờ"]))
    p.append(dfd_process(600, 300, 210, 82, "4.3", ["Xử lý hủy lớp &", "Tự động đôn hàng chờ"]))
    p.append(dfd_process(285, 390, 210, 82, "4.4", ["Ghi nhận vi phạm", "(hủy muộn / vắng mặt)"]))
    p.append(dfd_process(600, 490, 210, 82, "4.5", ["Đếm vi phạm tháng &", "Tạm khóa đặt lớp 7 ngày"]))

    p.append(dfd_store(965, 110, 250, 38, "D2", "DANG_KY_GOI"))
    p.append(dfd_store(965, 220, 250, 38, "D5", "BUOI_HOC & DAT_CHO"))
    p.append(dfd_store(965, 395, 250, 38, "D6", "VI_PHAM"))
    p.append(dfd_store(965, 505, 250, 38, "D8", "THAM_SO (4h, 3 VP, 7 ngày)"))

    p.append('<path d="M 197 186 L 285 152" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(240, 152, "Đặt chỗ"))
    p.append('<path d="M 197 215 Q 320 330 600 332" fill="none" stroke="#1F4E79" stroke-width="1.5" marker-end="url(#arrow)"/>')
    p.append(edge_label(390, 286, "Yêu cầu hủy chỗ"))
    p.append('<path d="M 197 458 L 285 432" fill="none" stroke="#1F4E79" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(238, 466, "Báo vắng /\nKhông đến"))

    p.append('<path d="M 495 151 L 600 151" fill="none" stroke="#059669" stroke-width="1.6" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(548, 134, "Hợp lệ", "#059669"))

    p.append('<path d="M 600 356 L 495 415" fill="none" stroke="#dc2626" stroke-width="1.5" marker-end="url(#arrow-red)"/>')
    p.append(edge_label(530, 366, "Hủy sát giờ (<4h)", "#dc2626"))
    p.append('<path d="M 495 445 L 600 520" fill="none" stroke="#dc2626" stroke-width="1.5" marker-end="url(#arrow-red)"/>')
    p.append(edge_label(526, 498, "Tích lũy VP", "#dc2626"))

    # Feedback to Hoi vien
    p.append('<path d="M 705 110 Q 430 48 120 170" fill="none" stroke="#059669" stroke-width="1.4" stroke-dasharray="5,3" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(430, 68, "Xác nhận chỗ / Số thứ tự hàng chờ", "#059669"))
    p.append('<path d="M 600 545 Q 350 618 118 232" fill="none" stroke="#dc2626" stroke-width="1.4" stroke-dasharray="5,3" marker-end="url(#arrow-red)"/>')
    p.append(edge_label(345, 594, "Thông báo vi phạm & tạm khóa đặt lớp 7 ngày", "#dc2626"))

    # Store connections
    p.append('<path d="M 495 128 Q 760 72 965 126" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 154 L 965 232" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 330 L 965 248" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 495 426 L 965 415" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 524 L 965 425" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')
    p.append('<path d="M 810 546 L 965 526" fill="none" stroke="#334155" stroke-width="1.3" marker-end="url(#arrow-dark)"/>')

    p.append('<rect x="860" y="290" width="350" height="62" rx="8" fill="#e8f5ee" stroke="#059669" stroke-width="1.2"/>')
    p.append(multiline_text(1035, 321, ["Cơ chế tự động đôn hàng chờ:", "Khi có người hủy chỗ, hệ thống lấy người", "có STT nhỏ nhất &amp; chuyển → Đã đặt"], size=10.8, weight=600, fill="#012d1d", line_h=15))

    return render_svg_page("hinh_2_6_dfd_level1_datlop", W, H, "\n".join(p), "DFD MỨC 1 – TIẾN TRÌNH 4.0: ĐẶT LỚP, HỦY LỚP, HÀNG CHỜ & XỬ LÝ VI PHẠM")


# ============================================================
# 7. HINH 2.7: ERD (16 entities, Crow's Foot)
# ============================================================
def erd_box(x, y, w, name, attrs, hdr="#1F4E79"):
    row_h = 16
    hh = 24
    h = hh + len(attrs) * row_h + 8
    out = [f'<g filter="url(#shadow)">']
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#ffffff" stroke="{hdr}" stroke-width="1.6"/>')
    out.append(f'<path d="M {x} {y+hh} L {x+w} {y+hh} L {x+w} {y+5} Q {x+w} {y} {x+w-5} {y} L {x+5} {y} Q {x} {y} {x} {y+5} Z" fill="{hdr}"/>')
    out.append(f'<text x="{x+w/2}" y="{y+12}" text-anchor="middle" dominant-baseline="central" font-size="10.5" font-weight="700" fill="#ffffff">{esc(name)}</text>')
    for i, a in enumerate(attrs):
        ay = y + hh + 5 + i * row_h + 8
        is_pk = a.startswith("*")
        is_fk = a.startswith("#")
        txt = a.lstrip("*#")
        dec = ' text-decoration="underline"' if is_pk else ""
        sty = ' font-style="italic"' if is_fk else ""
        col = "#012d1d" if is_pk else ("#1F4E79" if is_fk else "#334155")
        wt = "700" if is_pk else "500"
        prefix = "PK " if is_pk else ("FK " if is_fk else "")
        out.append(f'<text x="{x+8}" y="{ay}" dominant-baseline="central" font-size="9.3" font-weight="{wt}" fill="{col}"{dec}{sty}>{esc(prefix + txt)}</text>')
    out.append('</g>')
    return "\n".join(out), h


def gen_erd():
    W, H = 1540, 1020
    p = []
    # 4x4 balanced grid layout for 16 entities
    boxes = [
        # Row 1: Membership & Billing
        ("HOI_VIEN", 35, 68, 195, ["*ma_hv", "ho_ten, sdt, ngay_sinh", "muc_tieu, ma_qr", "trang_thai, so_lan_vp"], "#012d1d"),
        ("DANG_KY_GOI", 365, 68, 210, ["*ma_dk", "#ma_hv, ma_goi", "ngay_bd, ngay_kt", "so_buoi_con_lai", "trang_thai"], "#059669"),
        ("GOI_TAP", 715, 68, 195, ["*ma_goi", "ten_goi, loai_goi", "gia_ban, so_ngay", "so_buoi, bao_luu_max", "dang_mo_ban"], "#1F4E79"),
        ("THANH_TOAN", 1045, 68, 200, ["*ma_tt", "#ma_dk, ma_nv", "so_tien, hinh_thuc", "ngay_tt, giam_gia", "loai_phieu"], "#059669"),

        # Row 2: Lifecycle & Exceptions
        ("BAO_LUU", 35, 295, 195, ["*ma_bl", "#ma_dk", "tu_ngay, den_ngay", "so_ngay_bl, ly_do", "trang_thai"], "#b45309"),
        ("CHUYEN_NHUONG", 365, 295, 210, ["*ma_cn", "#ma_dk_cu, ma_hv_nhan", "loai_gd (CN/NC)", "phi_thu, ngay_gd", "#ma_nv_xu_ly"], "#b45309"),
        ("DIEM_DANH", 715, 295, 195, ["*ma_dd", "#ma_hv, ma_dk", "thoi_gian_vao/ra", "hinh_thuc (QR/Thẻ)"], "#0f766e"),
        ("VI_PHAM", 1045, 295, 200, ["*ma_vp", "#ma_hv, ma_dat", "loai_vp, ngay_vp", "bi_khoa_den_ngay", "ghi_chu"], "#dc2626"),

        # Row 3: Classes & Booking
        ("LOP_HOC", 35, 520, 195, ["*ma_lop", "ten_lop, bo_mon", "#ma_hlv_chinh", "si_so_toi_da", "thoi_luong_phut"], "#1F4E79"),
        ("BUOI_HOC", 365, 520, 210, ["*ma_buoi", "#ma_lop, ma_phong", "#ma_hlv, ngay_hoc", "gio_bd, gio_kt", "trang_thai"], "#1F4E79"),
        ("DAT_CHO", 715, 520, 195, ["*ma_dat", "#ma_hv, ma_buoi", "thoi_diem_dat", "thu_tu_hang_cho", "trang_thai"], "#059669"),
        ("PHONG_TAP", 1045, 520, 200, ["*ma_phong", "ten_phong, khu_vuc", "suc_chua", "trang_thai"], "#1F4E79"),

        # Row 4: Coaches, Staff, Accounts, Config
        ("HUAN_LUYEN_VIEN", 35, 748, 195, ["*ma_hlv", "#ma_nv", "chuyen_mon", "muc_hh_lop, muc_hh_pt", "chi_tieu_thang"], "#6d28d9"),
        ("BUOI_PT", 365, 748, 210, ["*ma_pt", "#ma_hlv, ma_hv", "#ma_dk", "ngay_gio", "trang_thai"], "#6d28d9"),
        ("NHAN_VIEN", 715, 748, 195, ["*ma_nv", "ho_ten, sdt, email", "chuc_vu, ngay_vao", "trang_thai"], "#334155"),
        ("TAI_KHOAN", 1045, 748, 200, ["*ma_tk", "ten_dang_nhap", "mat_khau_hash", "#ma_nv, ma_hv", "vai_tro, trang_thai"], "#334155"),
    ]
    # Add THAM_SO as a compact 17th helper box on far right!
    tham_so_svg, _ = erd_box(1305, 385, 200, "THAM_SO", ["*ten_tham_so", "gia_tri", "don_vi", "mo_ta"], "#475569")

    heights = {}
    coords = {}
    for name, bx, by, bw, attrs, hdr in boxes:
        s, bh = erd_box(bx, by, bw, name, attrs, hdr)
        p.append(s)
        heights[name] = bh
        coords[name] = (bx, by, bw, bh)
    p.append(tham_so_svg)

    def link(a, b, label, card_a="1", card_b="n", side_a="r", side_b="l", color="#334155", lx_off=0, ly_off=-8):
        ax, ay, aw, ah = coords[a]
        bx, by, bw, bh = coords[b]
        if side_a == "r" and side_b == "l":
            x1, y1 = ax + aw, ay + ah/2
            x2, y2 = bx, by + bh/2
            path = f"M {x1} {y1} L {x2} {y2}"
            ca_x, ca_y = x1 + 14, y1 - 9
            cb_x, cb_y = x2 - 14, y2 - 9
            mx, my = (x1 + x2)/2 + lx_off, (y1 + y2)/2 + ly_off
        elif side_a == "b" and side_b == "t":
            x1, y1 = ax + aw/2, ay + ah
            x2, y2 = bx + bw/2, by
            path = f"M {x1} {y1} L {x2} {y2}"
            ca_x, ca_y = x1 + 12, y1 + 14
            cb_x, cb_y = x2 + 12, y2 - 12
            mx, my = (x1 + x2)/2 + lx_off, (y1 + y2)/2 + ly_off
        elif side_a == "l" and side_b == "r":
            x1, y1 = ax, ay + ah/2
            x2, y2 = bx + bw, by + bh/2
            path = f"M {x1} {y1} L {x2} {y2}"
            ca_x, ca_y = x1 - 14, y1 - 9
            cb_x, cb_y = x2 + 14, y2 - 9
            mx, my = (x1 + x2)/2 + lx_off, (y1 + y2)/2 + ly_off
        else:
            x1, y1 = ax + aw/2, ay + ah
            x2, y2 = bx + bw/2, by
            path = f"M {x1} {y1} L {x2} {y2}"
            ca_x, ca_y, cb_x, cb_y = x1 + 10, y1 + 12, x2 + 10, y2 - 12
            mx, my = (x1 + x2)/2 + lx_off, (y1 + y2)/2 + ly_off
        p.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.6"/>')
        p.append(f'<text x="{ca_x}" y="{ca_y}" text-anchor="middle" font-size="10" font-weight="700" fill="{color}" class="halo-sm">{esc(card_a)}</text>')
        p.append(f'<text x="{cb_x}" y="{cb_y}" text-anchor="middle" font-size="10" font-weight="700" fill="{color}" class="halo-sm">{esc(card_b)}</text>')
        if label:
            p.append(f'<text x="{mx}" y="{my}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#0f172a" class="halo-sm">{esc(label)}</text>')

    # Core highlighted relationship HOI_VIEN 1 - n DANG_KY_GOI
    link("HOI_VIEN", "DANG_KY_GOI", "đăng ký nhiều gói", "1", "0..n", "r", "l", "#059669", 0, -14)
    link("GOI_TAP", "DANG_KY_GOI", "được đăng ký", "1", "0..n", "l", "r", "#1F4E79", 0, -14)
    link("DANG_KY_GOI", "THANH_TOAN", "có phiếu thu", "1", "1..n", "r", "l", "#059669", 0, -14)
    # Wait: DANG_KY_GOI -> THANH_TOAN crosses GOI_TAP! Route cleanly over top!
    p.pop(); p.pop(); p.pop(); p.pop()
    p.append('<path d="M 470 68 L 470 46 L 1145 46 L 1145 68" fill="none" stroke="#059669" stroke-width="1.6"/>')
    p.append('<text x="484" y="59" font-size="10" font-weight="700" fill="#059669" class="halo-sm">1</text>')
    p.append('<text x="1131" y="59" font-size="10" font-weight="700" fill="#059669" class="halo-sm">1..n</text>')
    p.append('<text x="807" y="45" text-anchor="middle" font-size="9.5" font-weight="600" fill="#059669" class="halo-sm">phát sinh thanh toán</text>')

    # Vertical / direct relations
    link("HOI_VIEN", "BAO_LUU", "", "1", "0..n", "b", "t", "#b45309")
    p.append('<path d="M 380 178 L 380 250 L 180 250 L 180 295" fill="none" stroke="#b45309" stroke-width="1.5"/>')
    p.append('<text x="275" y="247" text-anchor="middle" font-size="9.5" font-weight="600" fill="#b45309" class="halo-sm">được bảo lưu (1 – 0..n)</text>')

    link("DANG_KY_GOI", "CHUYEN_NHUONG", "CN / nâng cấp", "1", "0..n", "b", "t", "#b45309", 46, 0)
    link("DANG_KY_GOI", "DIEM_DANH", "", "1", "0..n", "b", "t", "#0f766e")
    p.pop(); p.pop(); p.pop()
    p.append('<path d="M 540 178 L 540 258 L 780 258 L 780 295" fill="none" stroke="#0f766e" stroke-width="1.5"/>')
    p.append('<text x="660" y="255" text-anchor="middle" font-size="9.5" font-weight="600" fill="#0f766e" class="halo-sm">sử dụng khi check-in (1 – 0..n)</text>')

    link("DIEM_DANH", "VI_PHAM", "", "0..1", "0..n", "r", "l", "#dc2626")
    link("LOP_HOC", "BUOI_HOC", "mở lịch", "1", "0..n", "r", "l", "#1F4E79", 0, -12)
    link("BUOI_HOC", "DAT_CHO", "gồm chỗ/HC", "1", "0..n", "r", "l", "#059669", 0, -12)
    link("PHONG_TAP", "BUOI_HOC", "", "1", "0..n", "l", "r", "#1F4E79")
    p.pop(); p.pop(); p.pop()
    p.append('<path d="M 1145 520 L 1145 478 L 470 478 L 470 520" fill="none" stroke="#1F4E79" stroke-width="1.5"/>')
    p.append('<text x="807" y="476" text-anchor="middle" font-size="9.5" font-weight="600" fill="#1F4E79" class="halo-sm">xếp tại phòng (chống trùng lịch: 1 – 0..n)</text>')

    p.append('<path d="M 910 562 L 990 562 L 990 422 L 1045 422" fill="none" stroke="#dc2626" stroke-width="1.5"/>')
    p.append('<text x="985" y="492" text-anchor="middle" font-size="9.5" font-weight="600" fill="#dc2626" class="halo-sm">vi phạm</text>')

    link("HUAN_LUYEN_VIEN", "LOP_HOC", "phụ trách", "1", "0..n", "b", "b", "#6d28d9")
    p.pop(); p.pop(); p.pop()
    p.append('<path d="M 35 810 L 18 810 L 18 575 L 35 575" fill="none" stroke="#6d28d9" stroke-width="1.5"/>')
    p.append('<text x="24" y="692" text-anchor="middle" font-size="9" font-weight="600" fill="#6d28d9" transform="rotate(-90 24 692)" class="halo-sm">phụ trách (1–n)</text>')

    link("HUAN_LUYEN_VIEN", "BUOI_PT", "huấn luyện", "1", "0..n", "r", "l", "#6d28d9", 0, -12)
    link("NHAN_VIEN", "TAI_KHOAN", "có TK", "1", "0..1", "r", "l", "#334155", 0, -12)
    link("NHAN_VIEN", "HUAN_LUYEN_VIEN", "", "1", "0..1", "b", "b", "#6d28d9")
    p.pop(); p.pop(); p.pop()
    p.append('<path d="M 812 856 L 812 886 L 132 886 L 132 864" fill="none" stroke="#6d28d9" stroke-width="1.5"/>')
    p.append('<text x="472" y="883" text-anchor="middle" font-size="9.5" font-weight="600" fill="#6d28d9" class="halo-sm">là hồ sơ HLV (1 – 0..1)</text>')

    # Note bar on bottom
    p.append('<rect x="35" y="925" width="1470" height="62" rx="8" fill="#e8f5ee" stroke="#059669" stroke-width="1.3"/>')
    p.append(multiline_text(770, 956, [
        "Ghi chú thiết kế cốt lõi: Một hội viên (HOI_VIEN) có thể sở hữu đồng thời nhiều gói tập (DANG_KY_GOI) — ví dụ gói tập tự do + gói PT 1-1 — nên quan hệ là 1 – 0..n.",
        "Ký hiệu: PK (gạch chân, đậm) = Khóa chính  •  FK (in nghiêng, xanh dương) = Khóa ngoại  •  THAM_SO lưu ngưỡng quy tắc nghiệp vụ động (bảo lưu, giảm giá gia hạn, khóa vi phạm)."
    ], size=11, weight=600, fill="#012d1d", line_h=19))

    return render_svg_page("hinh_2_7_erd", W, H, "\n".join(p), "SƠ ĐỒ THỰC THỂ – LIÊN KẾT (ERD) – HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE (16 BẢNG + THAM SỐ)")


# ============================================================
# 8. HINH 2.8: Use Case Overview
# ============================================================
def gen_uc_overview():
    W, H = 1280, 760
    p = []
    # System boundary
    p.append('<rect x="240" y="58" width="800" height="660" rx="14" fill="#f8fafc" stroke="#1F4E79" stroke-width="2"/>')
    p.append('<text x="640" y="86" text-anchor="middle" font-size="14" font-weight="700" fill="#1F4E79">HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE</text>')

    # Actors
    p.append(uml_actor(115, 220, "Hội viên"))
    p.append(uml_actor(115, 500, "Lễ tân"))
    p.append(uml_actor(1165, 220, "Huấn luyện viên"))
    p.append(uml_actor(1165, 500, "Quản lý"))

    # Use cases
    ucs = {
        "login": (880, 145, 95, 28, ["Đăng nhập &", "Đổi mật khẩu"], "#fef3c7", "#b45309"),
        "u1": (470, 145, 118, 28, ["Tra cứu gói tập,", "lịch lớp & lịch sử"], "#ffffff", "#1F4E79"),
        "u2": (470, 220, 118, 28, ["Đặt lớp, hủy lớp", "& Hàng chờ"], "#ffffff", "#1F4E79"),
        "u3": (470, 295, 118, 28, ["Xem gói tập &", "mã QR cá nhân"], "#ffffff", "#1F4E79"),
        "u4": (470, 385, 122, 28, ["Quản lý hội viên", "& hồ sơ"], "#ffffff", "#059669"),
        "u5": (470, 460, 122, 28, ["Đăng ký gói &", "Thanh toán"], "#ffffff", "#059669"),
        "u6": (470, 535, 122, 28, ["Check-in, Check-out", "& Điểm danh"], "#ffffff", "#059669"),
        "u7": (470, 610, 122, 28, ["Gia hạn, bảo lưu,", "chuyển nhượng gói"], "#ffffff", "#059669"),
        "u8": (780, 275, 122, 28, ["Điểm danh lớp &", "buổi dạy PT"], "#ffffff", "#6d28d9"),
        "u9": (780, 355, 122, 28, ["Xem lịch dạy &", "hoa hồng cá nhân"], "#ffffff", "#6d28d9"),
        "u10": (780, 455, 122, 28, ["Quản lý vi phạm", "& khóa đặt lớp"], "#ffffff", "#dc2626"),
        "u11": (780, 535, 122, 28, ["Quản lý gói tập,", "lớp học & HLV"], "#ffffff", "#1F4E79"),
        "u12": (780, 615, 122, 28, ["Thống kê, báo cáo", "& tính hoa hồng"], "#ffffff", "#1F4E79"),
        "u13": (780, 680, 122, 26, ["Quản lý tài khoản", "& phân quyền"], "#ffffff", "#334155"),
    }
    for k, (cx, cy, rx, ry, lines, fill, st) in ucs.items():
        p.append(uc_ellipse(cx, cy, rx, ry, lines, fill, st))

    def conn(x1, y1, x2, y2):
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#334155" stroke-width="1.5"/>')

    # Hoi vien links
    for k in ["u1", "u2", "u3"]:
        conn(145, 220, ucs[k][0] - ucs[k][2], ucs[k][1])
    # Le tan links
    for k in ["u4", "u5", "u6", "u7"]:
        conn(145, 500, ucs[k][0] - ucs[k][2], ucs[k][1])
    conn(145, 485, ucs["u10"][0] - ucs["u10"][2], ucs["u10"][1])
    # HLV links
    for k in ["u1", "u8", "u9"]:
        conn(1135, 220, ucs[k][0] + ucs[k][2], ucs[k][1])
    # Quan ly links
    for k in ["u10", "u11", "u12", "u13"]:
        conn(1135, 500, ucs[k][0] + ucs[k][2], ucs[k][1])

    # Include login dashed indicator
    for k in ["u2", "u5", "u8", "u12"]:
        ux, uy, urx, ury = ucs[k][:4]
        p.append(f'<line x1="{ux + urx*0.7}" y1="{uy - ury*0.5}" x2="{ucs["login"][0] - 55}" y2="{ucs["login"][1] + 20}" stroke="#b45309" stroke-width="1.1" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')
    p.append(edge_label(695, 198, "«include» Đăng nhập", "#b45309", 10.5))

    return render_svg_page("hinh_2_8_uc_overview", W, H, "\n".join(p), "BIỂU ĐỒ USE CASE TỔNG QUÁT – HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE")


# ============================================================
# 9. HINH 2.9: Use Case Detail - Goi tap & Thanh toan
# ============================================================
def gen_uc_goitap():
    W, H = 1180, 620
    p = []
    p.append('<rect x="235" y="58" width="710" height="520" rx="14" fill="#f8fafc" stroke="#059669" stroke-width="2"/>')
    p.append('<text x="590" y="86" text-anchor="middle" font-size="13.5" font-weight="700" fill="#059669">PHÂN HỆ GÓI TẬP, GIA HẠN, BẢO LƯU &amp; THANH TOÁN</text>')

    p.append(uml_actor(115, 220, "Hội viên"))
    p.append(uml_actor(115, 420, "Lễ tân"))
    p.append(uml_actor(1065, 310, "Quản lý"))

    ucs = {
        "dk": (440, 150, 115, 28, ["Đăng ký gói tập", "mới"]),
        "tt": (770, 150, 115, 28, ["Thanh toán &", "Xuất phiếu thu"]),
        "km": (770, 240, 115, 26, ["Áp dụng giảm giá", "/ Ưu đãi sớm"]),
        "gh": (440, 260, 115, 28, ["Gia hạn gói tập", "(sớm / trễ)"]),
        "bl": (440, 365, 115, 28, ["Bảo lưu gói tập", "(tối đa N ngày)"]),
        "nc": (440, 455, 115, 26, ["Nâng cấp gói tập"]),
        "cn": (440, 530, 115, 26, ["Chuyển nhượng gói"]),
        "cfg": (770, 445, 120, 30, ["Cấu hình gói tập", "& chính sách phí"]),
    }
    for k, (cx, cy, rx, ry, lines) in ucs.items():
        st = "#059669" if k not in ("cfg",) else "#1F4E79"
        p.append(uc_ellipse(cx, cy, rx, ry, lines, "#ffffff", st))

    def assoc(x1, y1, x2, y2):
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#334155" stroke-width="1.5"/>')

    for k in ["dk", "gh", "bl", "nc", "cn"]:
        assoc(145, 420, ucs[k][0] - ucs[k][2], ucs[k][1])
    for k in ["dk", "gh", "bl"]:
        assoc(145, 220, ucs[k][0] - ucs[k][2], ucs[k][1])
    assoc(1035, 310, ucs["cfg"][0] + ucs["cfg"][2], ucs["cfg"][1])
    assoc(1035, 300, ucs["bl"][0] + ucs["bl"][2], ucs["bl"][1])

    # Include / Extend
    def rel(a, b, label, col="#059669"):
        ax, ay, arx, ary = ucs[a][:4]
        bx, by, brx, bry = ucs[b][:4]
        p.append(f'<line x1="{ax+arx}" y1="{ay}" x2="{bx-brx}" y2="{by}" stroke="{col}" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open-green)"/>')
        p.append(edge_label((ax+arx+bx-brx)/2, (ay+by)/2 - 10, label, col, 10))

    rel("dk", "tt", "«include»")
    rel("gh", "tt", "«include»")
    rel("nc", "tt", "«include»")
    rel("cn", "tt", "«include»")
    p.append('<line x1="770" y1="214" x2="770" y2="178" stroke="#b45309" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')
    p.append(edge_label(818, 196, "«extend»", "#b45309", 10))

    return render_svg_page("hinh_2_9_uc_goitap", W, H, "\n".join(p), "BIỂU ĐỒ USE CASE CHI TIẾT – PHÂN HỆ GÓI TẬP, BẢO LƯU, GIA HẠN & THANH TOÁN")


# ============================================================
# 10. HINH 2.10: Use Case Detail - Check-in, Dat lop & Vi pham
# ============================================================
def gen_uc_vanhanh():
    W, H = 1180, 620
    p = []
    p.append('<rect x="235" y="58" width="710" height="520" rx="14" fill="#f8fafc" stroke="#1F4E79" stroke-width="2"/>')
    p.append('<text x="590" y="86" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1F4E79">PHÂN HỆ CHECK-IN, ĐẶT LỚP, HÀNG CHỜ &amp; XỬ LÝ VI PHẠM</text>')

    p.append(uml_actor(115, 200, "Hội viên"))
    p.append(uml_actor(115, 430, "Lễ tân"))
    p.append(uml_actor(1065, 220, "Huấn luyện viên"))
    p.append(uml_actor(1065, 440, "Quản lý"))

    ucs = {
        "ci": (440, 155, 118, 28, ["Check-in /", "Check-out phòng tập"]),
        "cg": (760, 155, 118, 28, ["Chọn gói hợp lệ &", "Trừ 1 buổi tự động"]),
        "dd": (440, 265, 118, 28, ["Điểm danh lớp nhóm", "/ buổi PT 1-1"]),
        "dl": (440, 365, 118, 28, ["Đặt chỗ lớp học"]),
        "hc": (760, 330, 118, 28, ["Đăng ký hàng chờ", "& Tự động đôn chỗ"]),
        "hl": (440, 455, 118, 26, ["Hủy đặt chỗ lớp"]),
        "vp": (760, 465, 118, 28, ["Ghi nhận vi phạm", "& Khóa đặt lớp 7 ngày"]),
        "mk": (760, 540, 118, 24, ["Mở khóa đặt lớp sớm"]),
    }
    for k, (cx, cy, rx, ry, lines) in ucs.items():
        st = "#dc2626" if k in ("vp", "mk") else "#059669"
        p.append(uc_ellipse(cx, cy, rx, ry, lines, "#ffffff", st))

    def assoc(x1, y1, x2, y2):
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#334155" stroke-width="1.5"/>')

    for k in ["dl", "hl", "ci"]:
        assoc(145, 200, ucs[k][0] - ucs[k][2], ucs[k][1])
    for k in ["ci", "dd", "hl"]:
        assoc(145, 430, ucs[k][0] - ucs[k][2], ucs[k][1])
    assoc(1035, 220, ucs["dd"][0] + ucs["dd"][2], ucs["dd"][1])
    assoc(1035, 440, ucs["vp"][0] + ucs["vp"][2], ucs["vp"][1])
    assoc(1035, 452, ucs["mk"][0] + ucs["mk"][2], ucs["mk"][1])

    p.append('<line x1="558" y1="155" x2="642" y2="155" stroke="#059669" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open-green)"/>')
    p.append(edge_label(600, 141, "«include»", "#059669", 10))
    p.append('<line x1="642" y1="335" x2="558" y2="362" stroke="#b45309" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')
    p.append(edge_label(600, 332, "«extend»", "#b45309", 10))
    p.append('<line x1="558" y1="455" x2="642" y2="465" stroke="#dc2626" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')
    p.append(edge_label(600, 446, "«extend» (hủy muộn)", "#dc2626", 9.5))
    p.append('<line x1="558" y1="265" x2="680" y2="438" stroke="#dc2626" stroke-width="1.3" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')
    p.append(edge_label(638, 396, "«extend» (vắng mặt)", "#dc2626", 9.5))
    p.append('<line x1="642" y1="345" x2="545" y2="442" stroke="#059669" stroke-width="1.3" stroke-dasharray="5,4" marker-end="url(#arrow-open-green)"/>')
    p.append(edge_label(605, 412, "kích hoạt đôn", "#059669", 9.5))

    return render_svg_page("hinh_2_10_uc_vanhanh", W, H, "\n".join(p), "BIỂU ĐỒ USE CASE CHI TIẾT – CHECK-IN, ĐẶT LỚP, HÀNG CHỜ & VI PHẠM")


# ============================================================
# 11. HINH 2.11: Use Case Detail - Lop hoc, HLV, Hoa hong & Bao cao
# ============================================================
def gen_uc_quantri():
    W, H = 1180, 600
    p = []
    p.append('<rect x="235" y="58" width="710" height="500" rx="14" fill="#f8fafc" stroke="#6d28d9" stroke-width="2"/>')
    p.append('<text x="590" y="86" text-anchor="middle" font-size="13.5" font-weight="700" fill="#6d28d9">PHÂN HỆ LỚP HỌC, HUẤN LUYỆN VIÊN, HOA HỒNG &amp; BÁO CÁO</text>')

    p.append(uml_actor(115, 290, "Quản lý"))
    p.append(uml_actor(1065, 290, "Huấn luyện viên"))

    ucs = {
        "lh": (445, 145, 118, 28, ["Quản lý lớp học", "& lịch buổi học"]),
        "ctl": (765, 145, 118, 28, ["Kiểm tra chống trùng", "lịch phòng & HLV"]),
        "hlv": (445, 240, 118, 26, ["Quản lý hồ sơ HLV", "& mức hoa hồng"]),
        "cc": (445, 330, 118, 28, ["Chấm công buổi dạy", "lớp nhóm & PT"]),
        "hh": (765, 330, 118, 28, ["Tính hoa hồng &", "thưởng vượt KPI"]),
        "bc": (445, 425, 118, 28, ["Thống kê doanh thu,", "hội viên & tỷ lệ gia hạn"]),
        "pq": (445, 510, 118, 26, ["Phân quyền RBAC &", "Cấu hình tham số"]),
    }
    for k, (cx, cy, rx, ry, lines) in ucs.items():
        p.append(uc_ellipse(cx, cy, rx, ry, lines, "#ffffff", "#6d28d9" if k in ("lh","hlv","cc","hh","ctl") else "#1F4E79"))

    for k in ["lh", "hlv", "cc", "bc", "pq"]:
        p.append(f'<line x1="145" y1="290" x2="{ucs[k][0]-ucs[k][2]}" y2="{ucs[k][1]}" stroke="#334155" stroke-width="1.5"/>')
    p.append(f'<line x1="1035" y1="290" x2="{ucs["hh"][0]+ucs["hh"][2]}" y2="{ucs["hh"][1]}" stroke="#334155" stroke-width="1.5"/>')
    p.append(f'<line x1="1035" y1="278" x2="{ucs["ctl"][0]+ucs["ctl"][2]}" y2="{ucs["ctl"][1]}" stroke="#334155" stroke-width="1.5"/>')

    p.append('<line x1="563" y1="145" x2="647" y2="145" stroke="#6d28d9" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open)"/>')
    p.append(edge_label(605, 130, "«include»", "#6d28d9", 10))
    p.append('<line x1="563" y1="330" x2="647" y2="330" stroke="#059669" stroke-width="1.4" stroke-dasharray="5,4" marker-end="url(#arrow-open-green)"/>')
    p.append(edge_label(605, 315, "«include»", "#059669", 10))

    return render_svg_page("hinh_2_11_uc_quantri", W, H, "\n".join(p), "BIỂU ĐỒ USE CASE CHI TIẾT – QUẢN LÝ LỚP HỌC, HLV, HOA HỒNG & BÁO CÁO")


# ============================================================
# 12. HINH 2.12: Activity Diagram (Swimlane) - Check-in
# ============================================================
def act_node(x, y, w, h, lines, fill="#e8f5ee", stroke="#059669"):
    return f"""<g filter="url(#shadow)">
      <rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
      {multiline_text(x, y, lines, size=11, weight=600, fill="#0f172a", line_h=14.5)}
    </g>"""


def diamond(cx, cy, rx, ry, lines, fill="#fef3c7", stroke="#d97706"):
    pts = f"{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}"
    return f"""<g filter="url(#shadow)">
      <polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
      {multiline_text(cx, cy, lines, size=10.2, weight=700, fill="#0f172a", line_h=13)}
    </g>"""


def obj_state(x, y, w, h, name, state):
    return f"""<g>
      <rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="2" fill="#dbeafe" stroke="#1F4E79" stroke-width="1.4"/>
      <text x="{x}" y="{y-6}" text-anchor="middle" font-size="9.8" font-weight="700" text-decoration="underline" fill="#1F4E79">{esc(name)}</text>
      <text x="{x}" y="{y+9}" text-anchor="middle" font-size="9.2" font-weight="600" fill="#0f172a">[{esc(state)}]</text>
    </g>"""


def gen_activity_checkin():
    W, H = 1220, 860
    p = []
    # Swimlanes
    lanes = [("HỘI VIÊN", 40, 300, "#f8fafc"), ("LỄ TÂN", 340, 320, "#f0fdf4"), ("HỆ THỐNG FITCORE", 660, 520, "#f8fafc")]
    for title, lx, lw, bg in lanes:
        p.append(f'<rect x="{lx}" y="58" width="{lw}" height="765" fill="{bg}" stroke="#94a3b8" stroke-width="1.4"/>')
        p.append(f'<rect x="{lx}" y="58" width="{lw}" height="34" fill="#012d1d" stroke="#012d1d"/>')
        p.append(f'<text x="{lx+lw/2}" y="75" text-anchor="middle" dominant-baseline="central" font-size="12.5" font-weight="700" fill="#ffffff">{esc(title)}</text>')

    # Initial node
    p.append('<circle cx="190" cy="122" r="11" fill="#012d1d"/>')
    p.append('<line x1="190" y1="133" x2="190" y2="156" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')

    p.append(act_node(190, 180, 190, 48, ["Đến quầy & trình mã QR", "/ thẻ hội viên"]))
    p.append('<line x1="285" y1="180" x2="405" y2="180" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')

    p.append(act_node(500, 180, 190, 48, ["Quét mã QR / nhập", "mã hội viên"]))
    p.append('<line x1="595" y1="180" x2="725" y2="180" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')

    p.append(act_node(835, 180, 220, 48, ["Truy vấn hồ sơ & danh sách", "tất cả gói đang sở hữu"]))
    p.append('<line x1="835" y1="204" x2="835" y2="236" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')

    p.append(diamond(835, 276, 100, 40, ["Có gói hợp lệ?", "(không bảo lưu/hết hạn)"]))
    # No branch
    p.append('<line x1="935" y1="276" x2="1055" y2="276" stroke="#dc2626" stroke-width="1.8" marker-end="url(#arrow-red)"/>')
    p.append(edge_label(992, 260, "[Không]", "#dc2626", 10))
    p.append(act_node(1070, 355, 180, 56, ["Cảnh báo từ chối:", "Bảo lưu / Hết hạn", "/ Hết buổi"], "#fef2f2", "#dc2626"))
    p.append('<line x1="1055" y1="276" x2="1070" y2="327" stroke="#dc2626" stroke-width="1.8" marker-end="url(#arrow-red)"/>')
    p.append('<path d="M 980 355 L 595 355" fill="none" stroke="#dc2626" stroke-width="1.6" marker-end="url(#arrow-red)"/>')
    p.append(act_node(500, 355, 190, 48, ["Thông báo lý do & tư vấn", "mở bảo lưu / gia hạn"], "#fef2f2", "#dc2626"))
    p.append('<line x1="405" y1="355" x2="205" y2="355" stroke="#dc2626" stroke-width="1.6" marker-end="url(#arrow-red)"/>')
    # End node for reject
    p.append('<circle cx="190" cy="355" r="13" fill="#ffffff" stroke="#dc2626" stroke-width="2"/>')
    p.append('<circle cx="190" cy="355" r="7" fill="#dc2626"/>')

    # Yes branch
    p.append('<line x1="835" y1="316" x2="835" y2="412" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(862, 366, "[Có]", "#059669", 10))
    p.append(diamond(835, 448, 95, 36, ["Có > 1 gói", "song song?"]))

    p.append('<line x1="740" y1="448" x2="595" y2="448" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(edge_label(668, 434, "[Có]", "#1F4E79", 10))
    p.append(act_node(500, 448, 190, 48, ["Chọn đúng gói tập", "(Tự do hoặc PT)"]))
    p.append('<path d="M 500 472 L 500 540 L 735 540" fill="none" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')

    p.append('<line x1="835" y1="484" x2="835" y2="516" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(864, 498, "[Không]", "#059669", 10))
    p.append(diamond(835, 552, 95, 36, ["Là gói theo", "số buổi?"]))

    p.append('<line x1="930" y1="552" x2="1070" y2="552" stroke="#d97706" stroke-width="1.8" marker-end="url(#arrow-orange)"/>')
    p.append(edge_label(998, 538, "[Có]", "#d97706", 10))
    p.append(act_node(1070, 626, 175, 48, ["Trừ 1 buổi còn lại", "& kiểm tra hạn tối đa"], "#fffbeb", "#d97706"))
    p.append('<line x1="1070" y1="552" x2="1070" y2="602" stroke="#d97706" stroke-width="1.8" marker-end="url(#arrow-orange)"/>')
    p.append('<path d="M 982 626 L 935 648" fill="none" stroke="#d97706" stroke-width="1.6" marker-end="url(#arrow-orange)"/>')

    p.append('<line x1="835" y1="588" x2="835" y2="626" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(864, 606, "[Không]", "#059669", 10))

    p.append(act_node(835, 654, 210, 50, ["Ghi nhận bản ghi DIEM_DANH", "(thời gian vào, hình thức)"]))
    p.append(obj_state(1070, 725, 130, 38, "DiemDanh", "Đang tập"))
    p.append('<line x1="940" y1="670" x2="1020" y2="706" stroke="#1F4E79" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#arrow-open)"/>')

    p.append('<path d="M 730 654 L 285 654" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(act_node(190, 654, 190, 48, ["Vào tập luyện &\nquét Check-out khi về"]))
    p.append('<line x1="190" y1="678" x2="190" y2="725" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append('<path d="M 285 749 L 730 749" fill="none" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(act_node(835, 749, 210, 44, ["Cập nhật giờ ra (Check-out)"]))
    p.append('<line x1="940" y1="749" x2="1005" y2="749" stroke="#1F4E79" stroke-width="1.5" marker-end="url(#arrow)"/>')
    p.append('<circle cx="1025" cy="796" r="13" fill="#ffffff" stroke="#012d1d" stroke-width="2"/>')
    p.append('<circle cx="1025" cy="796" r="7" fill="#012d1d"/>')
    p.append('<path d="M 835 771 L 835 796 L 1012 796" fill="none" stroke="#012d1d" stroke-width="1.8" marker-end="url(#arrow-dark)"/>')
    p.append(act_node(190, 749, 190, 44, ["Hoàn tất buổi tập"]))

    return render_svg_page("hinh_2_12_activity_checkin", W, H, "\n".join(p), "BIỂU ĐỒ HOẠT ĐỘNG (ACTIVITY DIAGRAM) – LUỒNG CHECK-IN, TRỪ BUỔI & CHECK-OUT")


# ============================================================
# 13. HINH 2.13: Activity Diagram (Swimlane) - Gia han
# ============================================================
def gen_activity_giahan():
    W, H = 1180, 780
    p = []
    lanes = [("HỘI VIÊN", 40, 290, "#f8fafc"), ("LỄ TÂN", 330, 310, "#f0fdf4"), ("HỆ THỐNG FITCORE", 640, 500, "#f8fafc")]
    for title, lx, lw, bg in lanes:
        p.append(f'<rect x="{lx}" y="58" width="{lw}" height="685" fill="{bg}" stroke="#94a3b8" stroke-width="1.4"/>')
        p.append(f'<rect x="{lx}" y="58" width="{lw}" height="34" fill="#012d1d"/>')
        p.append(f'<text x="{lx+lw/2}" y="75" text-anchor="middle" dominant-baseline="central" font-size="12.5" font-weight="700" fill="#ffffff">{esc(title)}</text>')

    p.append('<circle cx="185" cy="122" r="11" fill="#012d1d"/>')
    p.append('<line x1="185" y1="133" x2="185" y2="156" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(act_node(185, 180, 190, 48, ["Yêu cầu gia hạn", "gói tập hiện tại"]))
    p.append('<line x1="280" y1="180" x2="390" y2="180" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(act_node(485, 180, 190, 48, ["Tra cứu hội viên &", "chọn gói muốn gia hạn"]))
    p.append('<line x1="580" y1="180" x2="780" y2="180" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')

    p.append(diamond(885, 180, 105, 40, ["Gia hạn trước", "ngày hết hạn cũ?"]))

    # Early renewal (Yes)
    p.append('<path d="M 885 220 L 885 268 L 765 268 L 765 292" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(815, 255, "[Trước hạn]", "#059669", 10))
    p.append(act_node(765, 326, 200, 68, ["Cộng dồn từ ngày hết hạn cũ", "+ Áp dụng giảm giá sớm 5%", "(theo bảng THAM_SO)"], "#e8f5ee", "#059669"))

    # Late renewal (No)
    p.append('<path d="M 990 180 L 1015 180 L 1015 292" fill="none" stroke="#d97706" stroke-width="1.8" marker-end="url(#arrow-orange)"/>')
    p.append(edge_label(1038, 232, "[Trễ hạn]", "#d97706", 10))
    p.append(act_node(1015, 326, 195, 68, ["Tính hạn mới từ ngày", "đóng tiền hiện tại", "(không giảm giá sớm)"], "#fffbeb", "#d97706"))

    # Merge
    p.append('<path d="M 765 360 L 765 408 L 890 408" fill="none" stroke="#1F4E79" stroke-width="1.6"/>')
    p.append('<path d="M 1015 360 L 1015 408 L 890 408" fill="none" stroke="#1F4E79" stroke-width="1.6"/>')
    p.append('<line x1="890" y1="408" x2="890" y2="432" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')

    p.append(act_node(890, 458, 230, 50, ["Hiển thị tổng tiền, mức giảm", "& ngày hết hạn dự kiến"]))
    p.append('<path d="M 775 458 L 580 458" fill="none" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(act_node(485, 458, 190, 48, ["Xác nhận chi phí với", "hội viên & thu tiền"]))
    p.append('<line x1="390" y1="458" x2="280" y2="458" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(act_node(185, 458, 190, 48, ["Thanh toán tiền mặt", "/ chuyển khoản / thẻ"]))

    p.append('<path d="M 185 482 L 185 552 L 390 552" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(act_node(485, 552, 190, 48, ["Bấm Xác nhận &", "In phiếu thu gia hạn"]))
    p.append('<line x1="580" y1="552" x2="775" y2="552" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(act_node(890, 552, 230, 52, ["Lưu THANH_TOAN, cập nhật", "DANG_KY_GOI → Đang hoạt động"]))

    p.append(obj_state(1065, 632, 130, 38, "DangKyGoi", "Đã gia hạn"))
    p.append('<line x1="990" y1="578" x2="1035" y2="612" stroke="#1F4E79" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#arrow-open)"/>')

    p.append('<path d="M 890 578 L 890 650 L 280 650" fill="none" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow-green)"/>')
    p.append(act_node(185, 650, 190, 48, ["Nhận phiếu thu &\nngày hết hạn mới"]))
    p.append('<line x1="185" y1="674" x2="185" y2="700" stroke="#012d1d" stroke-width="1.8" marker-end="url(#arrow-dark)"/>')
    p.append('<circle cx="185" cy="715" r="13" fill="#ffffff" stroke="#012d1d" stroke-width="2"/>')
    p.append('<circle cx="185" cy="715" r="7" fill="#012d1d"/>')

    return render_svg_page("hinh_2_13_activity_giahan", W, H, "\n".join(p), "BIỂU ĐỒ HOẠT ĐỘNG (ACTIVITY DIAGRAM) – LUỒNG GIA HẠN GÓI TẬP (SỚM VS. TRỄ HẠN)")


# ============================================================
# 14. HINH 2.14: Sequence Diagram (BCE) - Dat lop co hang cho
# ============================================================
def gen_sequence_datlop():
    W, H = 1320, 860
    p = []
    # Lifelines
    objs = [
        ("actor", 105, ":Hội viên"),
        ("boundary", 315, ":GiaoDienDatLop"),
        ("control", 550, ":DieuKhienDatLop"),
        ("entity", 785, ":BuoiHoc"),
        ("entity", 1005, ":DatCho"),
        ("control", 1210, ":DichVuThongBao"),
    ]
    top_y = 112
    bot_y = 820
    for kind, x, lbl in objs:
        if kind == "actor":
            p.append(f'<g transform="translate({x},{top_y-22})"><circle cx="0" cy="-16" r="8" fill="#e8f5ee" stroke="#012d1d" stroke-width="1.8"/><line x1="0" y1="-8" x2="0" y2="10" stroke="#012d1d" stroke-width="1.8"/><line x1="-12" y1="-2" x2="12" y2="-2" stroke="#012d1d" stroke-width="1.8"/><line x1="0" y1="10" x2="-9" y2="23" stroke="#012d1d" stroke-width="1.8"/><line x1="0" y1="10" x2="9" y2="23" stroke="#012d1d" stroke-width="1.8"/></g>')
        elif kind == "boundary":
            p.append(f'<g transform="translate({x},{top_y-16})"><circle cx="4" cy="0" r="14" fill="#eef4fa" stroke="#1F4E79" stroke-width="1.8"/><line x1="-10" y1="0" x2="-19" y2="0" stroke="#1F4E79" stroke-width="1.8"/><line x1="-19" y1="-12" x2="-19" y2="12" stroke="#1F4E79" stroke-width="1.8"/></g>')
        elif kind == "control":
            p.append(f'<g transform="translate({x},{top_y-16})"><circle cx="0" cy="0" r="14" fill="#e8f5ee" stroke="#059669" stroke-width="1.8"/><path d="M -3 -13 L 4 -19 L 4 -9" fill="none" stroke="#059669" stroke-width="1.8"/></g>')
        else:
            p.append(f'<g transform="translate({x},{top_y-16})"><circle cx="0" cy="0" r="14" fill="#fef3c7" stroke="#b45309" stroke-width="1.8"/><line x1="-14" y1="14" x2="14" y2="14" stroke="#b45309" stroke-width="2"/></g>')
        p.append(f'<text x="{x}" y="{top_y+18}" text-anchor="middle" font-size="11.5" font-weight="700" text-decoration="underline" fill="#0f172a">{esc(lbl)}</text>')
        p.append(f'<line x1="{x}" y1="{top_y+28}" x2="{x}" y2="{bot_y}" stroke="#64748b" stroke-width="1.3" stroke-dasharray="6,5"/>')

    # Activation bars
    bars = [
        (105, 165, 620, "#cbd5e1"),
        (315, 165, 610, "#dbeafe"),
        (550, 195, 600, "#d1fae5"),
        (785, 225, 345, "#fef3c7"),
        (1005, 375, 760, "#fef3c7"),
        (1210, 480, 770, "#d1fae5"),
    ]
    for x, y1, y2, fill in bars:
        p.append(f'<rect x="{x-6}" y="{y1}" width="12" height="{y2-y1}" fill="{fill}" stroke="#334155" stroke-width="1.2"/>')

    def msg(x1, x2, y, text, dashed=False, color="#1F4E79"):
        dash = ' stroke-dasharray="6,4"' if dashed else ""
        mk = "arrow-open" if dashed else "arrow"
        p.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-width="1.6"{dash} marker-end="url(#{mk})"/>')
        p.append(edge_label((x1+x2)/2, y - 9, text, color, 10.2))

    msg(111, 309, 178, "1. Chọn buổi học & bấm Đặt chỗ")
    msg(321, 544, 206, "2. yeuCauDatLop(maHV, maBuoi)")
    msg(556, 779, 238, "3. kiemTraDieuKien(maHV, maBuoi)")
    msg(779, 556, 268, "4. ketQua(hopLe, siSoConLai)", True, "#059669")

    # Outer ALT frame: eligibility
    p.append('<rect x="60" y="286" width="1210" height="296" rx="4" fill="none" stroke="#1F4E79" stroke-width="1.5"/>')
    p.append('<path d="M 60 286 L 130 286 L 130 306 L 116 314 L 60 314 Z" fill="#1F4E79"/>')
    p.append('<text x="95" y="301" text-anchor="middle" dominant-baseline="central" font-size="11" font-weight="700" fill="#ffffff">alt</text>')
    p.append('<text x="142" y="301" dominant-baseline="central" font-size="10.5" font-weight="700" fill="#dc2626">[Đang bị khóa vi phạm / Gói không hợp lệ]</text>')
    msg(544, 321, 328, "5a. baoLoi('Không đủ điều kiện đặt lớp')", True, "#dc2626")
    msg(309, 111, 350, "5b. Hiển thị lý do từ chối", True, "#dc2626")

    p.append('<line x1="60" y1="368" x2="1270" y2="368" stroke="#1F4E79" stroke-width="1.2" stroke-dasharray="6,4"/>')
    p.append('<text x="72" y="384" font-size="10.5" font-weight="700" fill="#059669">[Đủ điều kiện đặt lớp]</text>')

    # Inner ALT: seat available vs waitlist
    p.append('<rect x="85" y="394" width="1165" height="174" rx="4" fill="none" stroke="#059669" stroke-width="1.4"/>')
    p.append('<path d="M 85 394 L 148 394 L 148 412 L 136 420 L 85 420 Z" fill="#059669"/>')
    p.append('<text x="116" y="407" text-anchor="middle" dominant-baseline="central" font-size="10.5" font-weight="700" fill="#ffffff">alt</text>')
    p.append('<text x="160" y="407" dominant-baseline="central" font-size="10.2" font-weight="700" fill="#059669">[Còn chỗ trống (siSoHienTai &lt; siSoToiDa)]</text>')
    msg(556, 999, 434, "6a. taoDatCho(trangThai = 'Đã đặt')", False, "#059669")
    msg(999, 321, 458, "6b. xacNhanDatCho(maDat)", True, "#059669")

    p.append('<line x1="85" y1="472" x2="1250" y2="472" stroke="#059669" stroke-width="1.1" stroke-dasharray="5,4"/>')
    p.append('<text x="98" y="488" font-size="10.2" font-weight="700" fill="#b45309">[Lớp đã đầy → Xếp vào hàng chờ]</text>')
    msg(556, 999, 512, "7a. taoHangCho(trangThai = 'Hàng chờ', stt)", False, "#d97706")
    msg(556, 1204, 536, "7b. guiThongBao(maHV, 'Đã vào hàng chờ #N')", False, "#d97706")
    msg(309, 111, 556, "7c. Hiển thị số thứ tự hàng chờ", True, "#d97706")

    # OPT block: when someone cancels -> auto promote
    p.append('<rect x="60" y="600" width="1210" height="190" rx="4" fill="#f0fdf4" fill-opacity="0.45" stroke="#012d1d" stroke-width="1.5"/>')
    p.append('<path d="M 60 600 L 130 600 L 130 620 L 116 628 L 60 628 Z" fill="#012d1d"/>')
    p.append('<text x="95" y="615" text-anchor="middle" dominant-baseline="central" font-size="11" font-weight="700" fill="#ffffff">opt</text>')
    p.append('<text x="142" y="615" dominant-baseline="central" font-size="10.5" font-weight="700" fill="#012d1d">[Khi có hội viên khác hủy chỗ trước giờ học]</text>')

    msg(111, 309, 646, "8. Hủy đặt chỗ buổi học")
    msg(321, 544, 672, "9. huyDatCho(maDat) → donHangCho(maBuoi)")
    msg(556, 999, 702, "10. layNguoiDauHangCho() & doiTrangThai('Đã đặt')", False, "#059669")
    msg(999, 556, 728, "11. maHVDuocDon", True, "#059669")
    msg(556, 1204, 756, "12. guiThongBao('Bạn đã được đôn lên lớp!')", False, "#059669")
    msg(1204, 111, 778, "13. Thông báo xác nhận tự động", True, "#059669")

    return render_svg_page("hinh_2_14_sequence_datlop", W, H, "\n".join(p), "BIỂU ĐỒ TUẦN TỰ (SEQUENCE DIAGRAM) – ĐẶT LỚP CÓ HÀNG CHỜ & TỰ ĐỘNG ĐÔN NGƯỜI")


# ============================================================
# 15. HINH 2.15: Class Diagram (12 core classes)
# ============================================================
def uml_class_box(x, y, w, name, attrs, methods, hdr="#1F4E79"):
    ah, hh = 15, 25
    h = hh + len(attrs)*ah + 8 + len(methods)*ah + 8
    y_sep = y + hh + len(attrs)*ah + 5
    out = [f'<g filter="url(#shadow)">']
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#ffffff" stroke="{hdr}" stroke-width="1.6"/>')
    out.append(f'<path d="M {x} {y+hh} L {x+w} {y+hh} L {x+w} {y+4} Q {x+w} {y} {x+w-4} {y} L {x+4} {y} Q {x} {y} {x} {y+4} Z" fill="{hdr}"/>')
    out.append(f'<text x="{x+w/2}" y="{y+12.5}" text-anchor="middle" dominant-baseline="central" font-size="11" font-weight="700" fill="#ffffff">{esc(name)}</text>')
    for i, a in enumerate(attrs):
        out.append(f'<text x="{x+7}" y="{y+hh+11+i*ah}" font-size="9.4" fill="#334155">{esc(a)}</text>')
    out.append(f'<line x1="{x}" y1="{y_sep}" x2="{x+w}" y2="{y_sep}" stroke="{hdr}" stroke-width="1.1"/>')
    for i, m in enumerate(methods):
        out.append(f'<text x="{x+7}" y="{y_sep+12+i*ah}" font-size="9.4" font-weight="600" fill="#0f172a">{esc(m)}</text>')
    out.append('</g>')
    return "\n".join(out), h


def gen_class_diagram():
    W, H = 1480, 960
    p = []
    classes = [
        ("HoiVien", 40, 68, 225, ["- maHV: String", "- hoTen: String", "- sdt: String", "- maQR: String", "- trangThai: String"], ["+ dangKyGoi(): DangKyGoi", "+ datLop(maBuoi): DatCho", "+ xemLichSu(): List"], "#012d1d"),
        ("DangKyGoi", 370, 68, 235, ["- maDK: String", "- ngayBatDau: Date", "- ngayHetHan: Date", "- soBuoiConLai: int", "- trangThai: String"], ["+ kichHoat()", "+ truBuoi()", "+ giaHan(goiMoi, som)", "+ baoLuu(tu, den, lyDo)"], "#059669"),
        ("GoiTap", 730, 68, 225, ["- maGoi: String", "- tenGoi: String", "- loaiGoi: String", "- giaBan: Decimal", "- soNgayBaoLuuMax: int"], ["+ capNhatGia(giaMoi)", "+ kiemTraMoBan(): bool"], "#1F4E79"),
        ("ThanhToan", 1070, 68, 235, ["- maTT: String", "- soTien: Decimal", "- hinhThuc: String", "- ngayTT: DateTime", "- giamGia: Decimal"], ["+ tinhTien(): Decimal", "+ xuatPhieuThu(): PDF"], "#059669"),

        ("BaoLuu", 40, 315, 225, ["- maBL: String", "- tuNgay: Date", "- denNgay: Date", "- lyDo: String"], ["+ kiemTraHanMuc(): bool", "+ ketThucBaoLuu()"], "#b45309"),
        ("DiemDanh", 370, 315, 235, ["- maDD: String", "- thoiGianVao: DateTime", "- thoiGianRa: DateTime", "- hinhThuc: String"], ["+ checkIn(maHV, maDK)", "+ checkOut(maDD)"], "#0f766e"),
        ("DatCho", 730, 315, 225, ["- maDat: String", "- thoiDiemDat: DateTime", "- thuTuHangCho: int", "- trangThai: String"], ["+ xepHangCho()", "+ huyCho(): bool", "+ donLenLop()"], "#059669"),
        ("ViPham", 1070, 315, 235, ["- maVP: String", "- loaiVP: String", "- ngayVP: Date", "- biKhoaDenNgay: Date"], ["+ demViPhamThang(): int", "+ khoaDatLop(7)", "+ moKhoaSom(lyDo)"], "#dc2626"),

        ("BuoiHoc", 40, 565, 225, ["- maBuoi: String", "- ngayHoc: Date", "- gioBD, gioKT: Time", "- siSoToiDa: int", "- trangThai: String"], ["+ kiemTraTrungLich(): bool", "+ conChoTrong(): bool"], "#1F4E79"),
        ("LopHoc", 370, 565, 235, ["- maLop: String", "- tenLop: String", "- boMon: String", "- siSoToiDa: int"], ["+ moBuoiHoc(ngay, gio)", "+ thongKeChuyenCan()"], "#1F4E79"),
        ("HuanLuyenVien", 730, 565, 225, ["- maHLV: String", "- chuyenMon: String", "- mucHoaHongLop: Decimal", "- mucHoaHongPT: Decimal"], ["+ diemDanhBuoi()", "+ tinhHoaHong(thang)"], "#6d28d9"),
        ("NhanVien", 1070, 565, 235, ["- maNV: String", "- hoTen: String", "- chucVu: String", "- email: String"], ["+ dangNhap(tk, mk)", "+ xuLyNghiepVu()"], "#334155"),
    ]
    coords = {}
    for name, bx, by, bw, attrs, methods, hdr in classes:
        s, bh = uml_class_box(bx, by, bw, name, attrs, methods, hdr)
        p.append(s)
        coords[name] = (bx, by, bw, bh)

    # Relationships
    def rel_line(x1, y1, x2, y2, m1="", m2="", label="", col="#334155"):
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.5"/>')
        if m1:
            p.append(f'<text x="{x1+(14 if x2>x1 else (-14 if x2<x1 else 10))}" y="{y1-8}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{col}" class="halo-sm">{esc(m1)}</text>')
        if m2:
            p.append(f'<text x="{x2-(14 if x2>x1 else (-14 if x2<x1 else -10))}" y="{y2-8}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{col}" class="halo-sm">{esc(m2)}</text>')
        if label:
            p.append(edge_label((x1+x2)/2, (y1+y2)/2 - 9, label, col, 9.5))

    rel_line(265, 130, 370, 130, "1", "0..*", "sở hữu", "#059669")
    rel_line(605, 130, 730, 130, "0..*", "1", "thuộc", "#1F4E79")
    p.append('<path d="M 488 68 L 488 46 L 1188 46 L 1188 68" fill="none" stroke="#059669" stroke-width="1.5"/>')
    p.append(edge_label(838, 44, "1 — 1..* thanh toán", "#059669", 9.5))

    rel_line(488, 224, 488, 315, "1", "0..*", "check-in", "#0f766e")
    p.append('<path d="M 370 205 L 152 205 L 152 315" fill="none" stroke="#b45309" stroke-width="1.5"/>')
    p.append(edge_label(260, 200, "1 — 0..* bảo lưu", "#b45309", 9.5))
    rel_line(955, 385, 1070, 385, "1", "0..1", "phát sinh", "#dc2626")

    # BuoiHoc -> DatCho routed cleanly between rows 2 and 3
    p.append('<path d="M 152 565 L 152 496 L 842 496 L 842 454" fill="none" stroke="#059669" stroke-width="1.5"/>')
    p.append(edge_label(498, 492, "1 — 0..* gồm lượt đặt & hàng chờ", "#059669", 9.5))
    rel_line(265, 635, 370, 635, "0..*", "1", "thuộc lớp", "#1F4E79")
    rel_line(605, 635, 730, 635, "0..*", "1", "phụ trách", "#6d28d9")

    # Inheritance: HuanLuyenVien --|> NhanVien
    p.append('<line x1="955" y1="635" x2="1070" y2="635" stroke="#1F4E79" stroke-width="1.7" marker-end="url(#arrow-tri)"/>')
    p.append(edge_label(1012, 620, "kế thừa (is-a)", "#1F4E79", 9.5))

    p.append('<rect x="40" y="795" width="1265" height="115" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>')
    p.append('<text x="64" y="822" font-size="12" font-weight="700" fill="#012d1d">Chú giải các lớp chính &amp; kiến trúc 3 tầng đề xuất:</text>')
    p.append(multiline_text(64, 862, [
        "•  Tầng Thực thể (Domain/Entity): HoiVien, DangKyGoi, GoiTap, ThanhToan, BaoLuu, DiemDanh, DatCho, ViPham, BuoiHoc, LopHoc, HuanLuyenVien, NhanVien.",
        "•  Quan hệ kế thừa (Generalization): HuanLuyenVien kế thừa NhanVien để dùng chung xác thực tài khoản và chấm công cơ bản.",
        "•  Phạm vi thuộc tính:  - (private)  |  + (public)  |  Bội số: 1 (một), 0..1 (không hoặc một), 0..* (nhiều), 1..* (ít nhất một)."
    ], size=10.8, weight=500, fill="#334155", anchor="start", line_h=20))

    return render_svg_page("hinh_2_15_class_diagram", W, H, "\n".join(p), "BIỂU ĐỒ LỚP (CLASS DIAGRAM) – HỆ THỐNG QUẢN LÝ PHÒNG GYM FITCORE")


# ============================================================
# 16. HINH 2.16: State Machine Diagram - Vong doi Goi tap
# ============================================================
def gen_state_goitap():
    W, H = 1280, 620
    p = []

    def state_box(x, y, w, h, title, desc, fill="#ffffff", stroke="#1F4E79", hdr="#1F4E79"):
        return f"""<g filter="url(#shadow)">
          <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="2"/>
          <path d="M {x} {y+28} L {x+w} {y+28} L {x+w} {y+12} Q {x+w} {y} {x+w-12} {y} L {x+12} {y} Q {x} {y} {x} {y+12} Z" fill="{hdr}"/>
          <text x="{x+w/2}" y="{y+14}" text-anchor="middle" dominant-baseline="central" font-size="12" font-weight="700" fill="#ffffff">{esc(title)}</text>
          {multiline_text(x+w/2, y+28+(h-28)/2, desc, size=10.3, weight=500, fill="#334155", line_h=14.5)}
        </g>"""

    # Start circle
    p.append('<circle cx="62" cy="245" r="12" fill="#012d1d"/>')
    p.append('<line x1="74" y1="245" x2="112" y2="245" stroke="#1F4E79" stroke-width="2" marker-end="url(#arrow)"/>')

    p.append(state_box(115, 200, 180, 90, "Chưa kích hoạt", ["Đã đăng ký & tạo đơn", "Chờ ngày bắt đầu"], "#f8fafc", "#64748b", "#475569"))
    p.append(state_box(405, 195, 210, 100, "Đang hoạt động", ["Được phép Check-in,", "đặt lớp & tập PT", "Tự trừ buổi (nếu gói buổi)"], "#e8f5ee", "#059669", "#059669"))
    p.append(state_box(405, 420, 210, 92, "Bảo lưu", ["Tạm dừng đếm ngày", "KHÔNG được check-in", "Tối đa N ngày/gói"], "#fffbeb", "#d97706", "#d97706"))
    p.append(state_box(745, 195, 190, 100, "Hết hạn", ["Quá ngày kết thúc", "hoặc hết số buổi", "Tạm khóa quyền tập"], "#fef2f2", "#dc2626", "#dc2626"))
    p.append(state_box(1035, 195, 185, 100, "Đã gia hạn", ["Cộng dồn (nếu sớm)", "hoặc tạo kỳ hạn mới", "Chuyển về Đang hoạt động"], "#eef4fa", "#1F4E79", "#1F4E79"))
    p.append(state_box(745, 420, 190, 92, "Đã nâng cấp /", ["Chuyển đổi sang gói cao", "hơn (bù tiền chênh lệch)"], "#f5f3ff", "#6d28d9", "#6d28d9"))
    p.append(state_box(1035, 420, 185, 92, "Đã chuyển nhượng", ["Chuyển chủ sở hữu", "sang hội viên mới (thu phí)"], "#f1f5f9", "#334155", "#334155"))

    # Transitions
    p.append('<line x1="295" y1="245" x2="405" y2="245" stroke="#059669" stroke-width="2" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(350, 224, "Thanh toán &\nĐến ngày BĐ", "#059669", 10))

    # Active <-> Bao luu
    p.append('<path d="M 465 295 L 465 420" fill="none" stroke="#d97706" stroke-width="2" marker-end="url(#arrow-orange)"/>')
    p.append(edge_label(412, 358, "Yêu cầu bảo lưu\n[còn hạn mức N ngày]", "#d97706", 9.6))
    p.append('<path d="M 555 420 L 555 295" fill="none" stroke="#059669" stroke-width="2" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(618, 358, "Mở lại / Hết hạn BL\n[dời ngày hết hạn]", "#059669", 9.6))

    # Active -> Het han
    p.append('<line x1="615" y1="245" x2="745" y2="245" stroke="#dc2626" stroke-width="2" marker-end="url(#arrow-red)"/>')
    p.append(edge_label(680, 222, "Hết ngày /\nHết buổi = 0", "#dc2626", 9.8))

    # Het han -> Gia han
    p.append('<line x1="935" y1="245" x2="1035" y2="245" stroke="#1F4E79" stroke-width="2" marker-end="url(#arrow)"/>')
    p.append(edge_label(985, 224, "Gia hạn trễ\n(tính từ hôm nay)", "#1F4E79", 9.5))

    # Active -> Gia han (early renewal curve over top)
    p.append('<path d="M 510 195 Q 820 95 1128 195" fill="none" stroke="#1F4E79" stroke-width="1.8" marker-end="url(#arrow)"/>')
    p.append(edge_label(820, 128, "Gia hạn trước hạn [cộng dồn ngày hết hạn cũ & giảm giá 5%]", "#1F4E79", 10.5))

    # Gia han -> Active (bottom-top return arc)
    p.append('<path d="M 1128 295 Q 860 355 595 295" fill="none" stroke="#059669" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arrow-green)"/>')
    p.append(edge_label(885, 340, "Kích hoạt kỳ hạn mới", "#059669", 9.8))

    # Active -> Upgrade & Transfer
    p.append('<path d="M 580 295 L 745 450" fill="none" stroke="#6d28d9" stroke-width="1.6" marker-end="url(#arrow)"/>')
    p.append(edge_label(678, 398, "Nâng cấp gói", "#6d28d9", 9.8))
    p.append('<path d="M 605 295 Q 860 375 1035 450" fill="none" stroke="#334155" stroke-width="1.5" marker-end="url(#arrow-dark)"/>')
    p.append(edge_label(955, 396, "Chuyển nhượng", "#334155", 9.8))

    # Final node from Upgrade/Transfer
    p.append('<line x1="840" y1="512" x2="840" y2="554" stroke="#475569" stroke-width="1.6" marker-end="url(#arrow-dark)"/>')
    p.append('<line x1="1128" y1="512" x2="1128" y2="554" stroke="#475569" stroke-width="1.6" marker-end="url(#arrow-dark)"/>')
    p.append('<circle cx="840" cy="568" r="11" fill="#ffffff" stroke="#012d1d" stroke-width="2"/><circle cx="840" cy="568" r="6" fill="#012d1d"/>')
    p.append('<circle cx="1128" cy="568" r="11" fill="#ffffff" stroke="#012d1d" stroke-width="2"/><circle cx="1128" cy="568" r="6" fill="#012d1d"/>')

    # Cancel note from Chưa kích hoạt
    p.append('<line x1="205" y1="290" x2="205" y2="345" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow-dark)"/>')
    p.append(edge_label(250, 318, "Hủy trước khi KT", "#64748b", 9.5))
    p.append('<circle cx="205" cy="360" r="11" fill="#ffffff" stroke="#012d1d" stroke-width="2"/><circle cx="205" cy="360" r="6" fill="#012d1d"/>')

    p.append('<rect x="45" y="542" width="660" height="44" rx="8" fill="#f1f5f9" stroke="#cbd5e1"/>')
    p.append('<text x="375" y="568" text-anchor="middle" font-size="11" fill="#334155">Chu trình chính: Chưa kích hoạt → Đang hoạt động ↔ Bảo lưu → Hết hạn → Gia hạn → Đang hoạt động</text>')

    return render_svg_page("hinh_2_16_state_goitap", W, H, "\n".join(p), "BIỂU ĐỒ TRẠNG THÁI (STATE MACHINE) – VÒNG ĐỜI GÓI TẬP HỘI VIÊN")


# ============================================================
# 17. HINH 2.17: Relational DB Schema (16 tables + THAM_SO)
# ============================================================
def gen_db_schema():
    W, H = 1540, 1020
    p = []
    tables = [
        ("HOI_VIEN", 35, 68, 220, ["*ma_hv VARCHAR(12)", "ho_ten NVARCHAR(100)", "sdt VARCHAR(15) UQ", "ngay_sinh DATE", "ma_qr VARCHAR(40) UQ", "trang_thai VARCHAR(20)"], "#012d1d"),
        ("DANG_KY_GOI", 365, 68, 235, ["*ma_dk VARCHAR(14)", "#ma_hv VARCHAR(12)", "#ma_goi VARCHAR(12)", "ngay_bd, ngay_kt DATE", "so_buoi_con INT", "trang_thai VARCHAR(20)"], "#059669"),
        ("GOI_TAP", 715, 68, 220, ["*ma_goi VARCHAR(12)", "ten_goi NVARCHAR(80)", "loai_goi VARCHAR(20)", "gia_ban DECIMAL(12,0)", "so_ngay_bl_max INT", "dang_mo_ban BIT"], "#1F4E79"),
        ("THANH_TOAN", 1045, 68, 235, ["*ma_tt VARCHAR(14)", "#ma_dk VARCHAR(14)", "#ma_nv VARCHAR(12)", "so_tien DECIMAL(12,0)", "hinh_thuc VARCHAR(20)", "ngay_tt DATETIME"], "#059669"),

        ("BAO_LUU", 35, 295, 220, ["*ma_bl VARCHAR(14)", "#ma_dk VARCHAR(14)", "tu_ngay, den_ngay DATE", "so_ngay_bl INT", "ly_do NVARCHAR(200)", "trang_thai VARCHAR(20)"], "#b45309"),
        ("CHUYEN_NHUONG", 365, 295, 235, ["*ma_cn VARCHAR(14)", "#ma_dk_cu VARCHAR(14)", "#ma_hv_nhan VARCHAR(12)", "loai_gd VARCHAR(15)", "phi_thu DECIMAL(12,0)", "#ma_nv VARCHAR(12)"], "#b45309"),
        ("DIEM_DANH", 715, 295, 220, ["*ma_dd VARCHAR(16)", "#ma_hv VARCHAR(12)", "#ma_dk VARCHAR(14)", "gio_vao DATETIME", "gio_ra DATETIME NULL", "hinh_thuc VARCHAR(15)"], "#0f766e"),
        ("VI_PHAM", 1045, 295, 235, ["*ma_vp VARCHAR(14)", "#ma_hv VARCHAR(12)", "#ma_dat VARCHAR(14) NULL", "loai_vp VARCHAR(25)", "ngay_vp DATE", "khoa_den_ngay DATE"], "#dc2626"),

        ("LOP_HOC", 35, 530, 220, ["*ma_lop VARCHAR(12)", "ten_lop NVARCHAR(80)", "bo_mon VARCHAR(30)", "#ma_hlv VARCHAR(12)", "si_so_max INT", "thoi_luong INT"], "#1F4E79"),
        ("BUOI_HOC", 365, 530, 235, ["*ma_buoi VARCHAR(14)", "#ma_lop VARCHAR(12)", "#ma_phong VARCHAR(12)", "#ma_hlv VARCHAR(12)", "ngay DATE, gio_bd TIME", "trang_thai VARCHAR(20)"], "#1F4E79"),
        ("DAT_CHO", 715, 530, 220, ["*ma_dat VARCHAR(14)", "#ma_hv VARCHAR(12)", "#ma_buoi VARCHAR(14)", "luc_dat DATETIME", "stt_hang_cho INT", "trang_thai VARCHAR(20)"], "#059669"),
        ("PHONG_TAP", 1045, 530, 235, ["*ma_phong VARCHAR(12)", "ten_phong NVARCHAR(60)", "suc_chua INT", "trang_thai VARCHAR(20)"], "#1F4E79"),

        ("HUAN_LUYEN_VIEN", 35, 760, 220, ["*ma_hlv VARCHAR(12)", "#ma_nv VARCHAR(12) UQ", "chuyen_mon NVARCHAR(80)", "hh_lop DECIMAL(10,0)", "hh_pt DECIMAL(5,2)", "chi_tieu_thang INT"], "#6d28d9"),
        ("BUOI_PT", 365, 760, 235, ["*ma_pt VARCHAR(14)", "#ma_hlv VARCHAR(12)", "#ma_hv VARCHAR(12)", "#ma_dk VARCHAR(14)", "ngay_gio DATETIME", "trang_thai VARCHAR(20)"], "#6d28d9"),
        ("NHAN_VIEN", 715, 760, 220, ["*ma_nv VARCHAR(12)", "ho_ten NVARCHAR(100)", "sdt VARCHAR(15)", "chuc_vu NVARCHAR(40)", "trang_thai VARCHAR(20)"], "#334155"),
        ("TAI_KHOAN", 1045, 760, 235, ["*ma_tk VARCHAR(12)", "ten_dn VARCHAR(50) UQ", "mat_khau_hash CHAR(60)", "vai_tro VARCHAR(20)", "#ma_nv VARCHAR(12) NULL", "#ma_hv VARCHAR(12) NULL"], "#334155"),
    ]
    for name, bx, by, bw, attrs, hdr in tables:
        s, _ = erd_box(bx, by, bw, name, attrs, hdr)
        p.append(s)
    tham_so_svg, _ = erd_box(1312, 385, 195, "THAM_SO", ["*ten_tham_so", "gia_tri VARCHAR(50)", "mo_ta NVARCHAR(100)"], "#475569")
    p.append(tham_so_svg)

    # FK connectors (clean orthogonal lines)
    conns = [
        ("M 255 128 L 365 128", "#059669"),
        ("M 715 128 L 600 128", "#1F4E79"),
        ("M 480 68 L 480 48 L 1160 48 L 1160 68", "#059669"),
        ("M 380 198 L 380 250 L 145 250 L 145 295", "#b45309"),
        ("M 482 198 L 482 295", "#b45309"),
        ("M 565 198 L 565 262 L 825 262 L 825 295", "#0f766e"),
        ("M 255 595 L 365 595", "#1F4E79"),
        ("M 600 595 L 715 595", "#059669"),
        ("M 1162 530 L 1162 490 L 482 490 L 482 530", "#1F4E79"),
        ("M 935 588 L 990 588 L 990 365 L 1045 365", "#dc2626"),
        ("M 255 820 L 365 820", "#6d28d9"),
        ("M 935 820 L 1045 820", "#334155"),
        ("M 825 876 L 825 908 L 145 908 L 145 886", "#6d28d9"),
    ]
    for d, col in conns:
        p.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.6" marker-end="url(#arrow-dark)"/>')

    p.append('<rect x="35" y="936" width="1472" height="52" rx="8" fill="#e8f5ee" stroke="#059669" stroke-width="1.2"/>')
    p.append('<text x="771" y="966" text-anchor="middle" font-size="11.5" font-weight="600" fill="#012d1d">Lược đồ vật lý đã chuẩn hóa 3NF (16 bảng nghiệp vụ + bảng cấu hình THAM_SO)  •  PK: Khóa chính gạch chân  •  FK: Khóa ngoại in nghiêng  •  UQ: Duy nhất (UNIQUE)</text>')

    return render_svg_page("hinh_2_17_db_schema", W, H, "\n".join(p), "SƠ ĐỒ CƠ SỞ DỮ LIỆU QUAN HỆ – FITCORE GYM & FITNESS (3NF)")


def main():
    gens = [
        gen_bfd,
        gen_dfd_context,
        gen_dfd_level0,
        gen_dfd_l1_dangky,
        gen_dfd_l1_checkin,
        gen_dfd_l1_datlop,
        gen_erd,
        gen_uc_overview,
        gen_uc_goitap,
        gen_uc_vanhanh,
        gen_uc_quantri,
        gen_activity_checkin,
        gen_activity_giahan,
        gen_sequence_datlop,
        gen_class_diagram,
        gen_state_goitap,
        gen_db_schema,
    ]
    for fn in gens:
        out = fn()
        print(f"OK  {out.name:36s} {out.stat().st_size:>8d} bytes")
    print(f"DONE: {len(gens)} diagrams generated.")


if __name__ == "__main__":
    main()
