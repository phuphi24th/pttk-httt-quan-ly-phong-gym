# -*- coding: utf-8 -*-
"""Cover pages, front matter (Roman pages), Loi mo dau, and Chapter 1."""
from pathlib import Path
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from docx_helpers import (
    COLOR_BLACK, COLOR_FOREST, COLOR_NAVY, COLOR_MUTED,
    set_run_font, add_para, add_bullet, add_h1, add_h2, add_h3,
    add_caption_table, add_styled_table, add_callout_box,
    add_toc_field, add_page_number_field, set_section_page_num,
    clear_section_borders, configure_page_margins, setup_main_header_footer,
)

LOGO_PATH = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym\assets\logo_dla.png")


def _add_cover_page(doc, is_subcover=False):
    p_gov = doc.add_paragraph()
    p_gov.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_gov.paragraph_format.space_before = Pt(8)
    p_gov.paragraph_format.space_after = Pt(2)
    p_gov.paragraph_format.line_spacing = 1.25
    r = p_gov.add_run("BỘ GIÁO DỤC VÀ ĐÀO TẠO")
    set_run_font(r, size_pt=14, bold=True, color=COLOR_BLACK)

    p_sch = doc.add_paragraph()
    p_sch.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sch.paragraph_format.space_after = Pt(2)
    p_sch.paragraph_format.line_spacing = 1.25
    r = p_sch.add_run("TRƯỜNG ĐẠI HỌC KINH TẾ CÔNG NGHIỆP LONG AN")
    set_run_font(r, size_pt=15.5, bold=True, color=COLOR_FOREST)

    p_fac = doc.add_paragraph()
    p_fac.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fac.paragraph_format.space_after = Pt(10)
    p_fac.paragraph_format.line_spacing = 1.25
    r = p_fac.add_run("KHOA CÔNG NGHỆ")
    set_run_font(r, size_pt=15, bold=True, color=COLOR_NAVY)

    # Logo
    if LOGO_PATH.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(6)
        p_logo.paragraph_format.space_after = Pt(14)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Cm(3.4))

    p_type = doc.add_paragraph()
    p_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_type.paragraph_format.space_before = Pt(12)
    p_type.paragraph_format.space_after = Pt(4)
    p_type.paragraph_format.line_spacing = 1.3
    r = p_type.add_run("BÁO CÁO ĐỒ ÁN MÔN HỌC")
    set_run_font(r, size_pt=16, bold=True, color=COLOR_BLACK)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(18)
    p_sub.paragraph_format.line_spacing = 1.3
    r = p_sub.add_run("PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG THÔNG TIN")
    set_run_font(r, size_pt=15.5, bold=True, color=COLOR_NAVY)

    p_dt = doc.add_paragraph()
    p_dt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dt.paragraph_format.space_before = Pt(12)
    p_dt.paragraph_format.space_after = Pt(6)
    r = p_dt.add_run("ĐỀ TÀI:")
    set_run_font(r, size_pt=14, bold=True, color=COLOR_MUTED)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(6)
    p_title.paragraph_format.line_spacing = 1.3
    r = p_title.add_run("PHÂN TÍCH VÀ THIẾT KẾ\nHỆ THỐNG QUẢN LÝ PHÒNG GYM")
    set_run_font(r, size_pt=19, bold=True, color=COLOR_FOREST)

    p_gym = doc.add_paragraph()
    p_gym.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_gym.paragraph_format.space_after = Pt(28 if is_subcover else 30)
    r = p_gym.add_run("(Mô hình ứng dụng: FitCore Gym & Fitness)")
    set_run_font(r, size_pt=13, bold=False, italic=True, color=COLOR_NAVY)

    # Info table (no borders)
    info = [
        ("Giảng viên hướng dẫn:", "[Điền họ tên Giảng viên hướng dẫn]"),
        ("Sinh viên thực hiện:", "ĐỖ PHÚ PHI"),
        ("Ngành:", "CÔNG NGHỆ THÔNG TIN"),
        ("Lớp:", "24TH"),
        ("MSSV:", "2452010016"),
    ]
    tbl = doc.add_table(rows=len(info), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))
    widths = [5.8, 7.6]
    for i, (k, v) in enumerate(info):
        for j, txt in enumerate((k, v)):
            c = tbl.rows[i].cells[j]
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.25
            r = p.add_run(txt)
            is_placeholder = txt.startswith("[")
            set_run_font(
                r, size_pt=13, bold=(j == 1 and not is_placeholder),
                italic=is_placeholder,
                color=(COLOR_MUTED if is_placeholder else COLOR_BLACK),
            )
            c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(widths[j]*567)}" w:type="dxa"/>'))

    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_before = Pt(32 if is_subcover else 34)
    p_space.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_space.add_run("LONG AN – THÁNG 12/2026")
    set_run_font(r, size_pt=13.5, bold=True, color=COLOR_BLACK)


def build_front_matter_and_ch1(doc):
    # Cover 1
    _add_cover_page(doc, is_subcover=False)
    doc.add_page_break()
    # Cover 2
    _add_cover_page(doc, is_subcover=True)

    # Section 1: Front Matter (no borders, lowercase Roman page numbers)
    s1 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_page_margins(s1)
    clear_section_borders(s1)
    set_section_page_num(s1, fmt="lowerRoman", start=1)
    s1.header.is_linked_to_previous = False
    s1.footer.is_linked_to_previous = False
    s1.header.paragraphs[0].text = ""
    fp1 = s1.footer.paragraphs[0]
    fp1.text = ""
    add_page_number_field(fp1, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=11, color=COLOR_MUTED)

    # Lời cảm ơn
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(8)
    p_t.paragraph_format.space_after = Pt(14)
    r = p_t.add_run("LỜI CẢM ƠN")
    set_run_font(r, size_pt=15.5, bold=True, color=COLOR_FOREST)

    add_para(doc, "Để hoàn thành đồ án môn học **Phân tích và Thiết kế Hệ thống Thông tin** cùng quyển báo cáo này, em xin gửi lời cảm ơn chân thành đến Ban Giám hiệu Trường Đại học Kinh tế Công nghiệp Long An và tập thể quý Thầy Cô Khoa Công nghệ đã tận tình giảng dạy, truyền đạt nền tảng kiến thức chuyên môn vững chắc trong suốt quá trình học tập.")
    add_para(doc, "Đặc biệt, em xin bày tỏ lòng biết ơn sâu sắc đến quý Giảng viên phụ trách môn học đã hướng dẫn chi tiết phương pháp khảo sát nghiệp vụ, xây dựng mô hình phân tích thiết kế theo cả hai hướng cấu trúc và hướng đối tượng, đồng thời góp ý thẳng thắn để em hoàn thiện tài liệu một cách mạch lạc và sát với thực tế.")
    add_para(doc, "Em cũng xin gửi lời cảm ơn đến gia đình và các bạn lớp 24TH đã luôn động viên, trao đổi góc nhìn người dùng thực tế khi khảo sát hành trình vận hành của một phòng tập thể hình quy mô vừa. Do thời gian nghiên cứu còn giới hạn và kinh nghiệm thực tế chưa nhiều, báo cáo khó tránh khỏi những thiếu sót nhất định. Em rất mong nhận được những ý kiến đóng góp quý báu từ quý Thầy Cô để tiếp tục hoàn thiện kiến thức và kỹ năng nghề nghiệp trong tương lai.")
    add_para(doc, "Long An, ngày .... tháng 12 năm 2026", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line_cm=0, space_before=18, space_after=4, italic=True)
    add_para(doc, "Sinh viên thực hiện", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line_cm=0, space_after=24, bold=True)
    add_para(doc, "Đỗ Phú Phi", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line_cm=0, bold=True, color=COLOR_FOREST)

    # Nhận xét của giảng viên
    doc.add_page_break()
    p_nx = doc.add_paragraph()
    p_nx.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_nx.paragraph_format.space_before = Pt(8)
    p_nx.paragraph_format.space_after = Pt(14)
    r = p_nx.add_run("NHẬN XÉT CỦA GIẢNG VIÊN")
    set_run_font(r, size_pt=15.5, bold=True, color=COLOR_FOREST)

    for _ in range(18):
        pl = doc.add_paragraph()
        pl.paragraph_format.line_spacing = 1.6
        pl.paragraph_format.space_after = Pt(2)
        rl = pl.add_run("." * 116)
        set_run_font(rl, size_pt=12, color=COLOR_MUTED)
    add_para(doc, "Điểm số: ....................................      Xếp loại: ....................................", first_line_cm=0, space_before=12, bold=True)
    add_para(doc, "Long An, ngày .... tháng .... năm 2026", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line_cm=0, space_before=18, italic=True)
    add_para(doc, "Giảng viên hướng dẫn", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line_cm=0, bold=True)

    # Mục lục tự động
    doc.add_page_break()
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_before = Pt(6)
    p_toc.paragraph_format.space_after = Pt(12)
    r = p_toc.add_run("MỤC LỤC")
    set_run_font(r, size_pt=15.5, bold=True, color=COLOR_FOREST)
    add_toc_field(doc, r'TOC \o "1-3" \h \z \u', "Mục lục sẽ được Microsoft Word cập nhật tự động.")

    # Danh mục hình ảnh
    doc.add_page_break()
    p_lof = doc.add_paragraph()
    p_lof.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lof.paragraph_format.space_before = Pt(6)
    p_lof.paragraph_format.space_after = Pt(12)
    r = p_lof.add_run("DANH MỤC HÌNH ẢNH")
    set_run_font(r, size_pt=15.5, bold=True, color=COLOR_FOREST)
    add_toc_field(doc, r'TOC \h \z \t "CaptionFigure,1"', "Danh mục hình ảnh sẽ được cập nhật tự động.")

    # Danh mục bảng biểu
    doc.add_page_break()
    p_lot = doc.add_paragraph()
    p_lot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lot.paragraph_format.space_before = Pt(6)
    p_lot.paragraph_format.space_after = Pt(12)
    r = p_lot.add_run("DANH MỤC BẢNG BIỂU")
    set_run_font(r, size_pt=15.5, bold=True, color=COLOR_FOREST)
    add_toc_field(doc, r'TOC \h \z \t "CaptionTable,1"', "Danh mục bảng biểu sẽ được cập nhật tự động.")

    # Danh mục từ viết tắt
    doc.add_page_break()
    p_abbr = doc.add_paragraph()
    p_abbr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abbr.paragraph_format.space_before = Pt(6)
    p_abbr.paragraph_format.space_after = Pt(12)
    r = p_abbr.add_run("DANH MỤC TỪ VIẾT TẮT")
    set_run_font(r, size_pt=15.5, bold=True, color=COLOR_FOREST)

    add_styled_table(
        doc,
        ["Từ viết tắt", "Tên đầy đủ (Tiếng Anh)", "Giải nghĩa tiếng Việt"],
        [
            ["BFD", "Business Function Diagram", "Sơ đồ phân cấp chức năng"],
            ["CSDL", "Database", "Cơ sở dữ liệu"],
            ["DFD", "Data Flow Diagram", "Sơ đồ luồng dữ liệu"],
            ["ERD", "Entity Relationship Diagram", "Sơ đồ thực thể – liên kết"],
            ["FK", "Foreign Key", "Khóa ngoại liên kết giữa các bảng"],
            ["FR / NFR", "Functional / Non-Functional Requirement", "Yêu cầu chức năng / Yêu cầu phi chức năng"],
            ["HLV / PT", "Personal Trainer", "Huấn luyện viên lớp nhóm / cá nhân 1-1"],
            ["HTTT", "Information System", "Hệ thống thông tin"],
            ["HV", "Member", "Hội viên phòng tập"],
            ["KPI", "Key Performance Indicator", "Chỉ số đánh giá hiệu suất công việc"],
            ["PK", "Primary Key", "Khóa chính định danh duy nhất bản ghi"],
            ["PTTK", "Systems Analysis & Design", "Phân tích và thiết kế"],
            ["QR", "Quick Response Code", "Mã phản hồi nhanh dùng để check-in"],
            ["RBAC", "Role-Based Access Control", "Phân quyền truy cập dựa trên vai trò"],
            ["SDLC", "Systems Development Life Cycle", "Vòng đời phát triển hệ thống thông tin"],
            ["UC", "Use Case", "Ca sử dụng trong mô hình hóa hướng đối tượng"],
            ["UI / UX", "User Interface / User Experience", "Giao diện người dùng / Trải nghiệm người dùng"],
            ["UML", "Unified Modeling Language", "Ngôn ngữ mô hình hóa thống nhất"],
        ],
        col_widths_cm=[2.8, 6.2, 7.0],
        font_size=11.0,
        center_cols=[0],
    )

    # ============================================================
    # SECTION 2: MAIN BODY (Arabic pages starting from 1)
    # ============================================================
    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_page_margins(s2)
    clear_section_borders(s2)
    set_section_page_num(s2, fmt="decimal", start=1)
    setup_main_header_footer(s2)

    # LỜI MỞ ĐẦU
    add_h1(doc, "LỜI MỞ ĐẦU", page_break=False)

    add_h3(doc, "1. Lý do chọn đề tài")
    add_para(doc, "Trong những năm gần đây, nhu cầu rèn luyện thể chất, cải thiện vóc dáng và chăm sóc sức khỏe tại các đô thị phát triển rất mạnh. Các phòng tập thể hình (gym & fitness) quy mô vừa không chỉ cung cấp dịch vụ tập luyện tự do với máy móc mà còn mở rộng thêm các lớp tập nhóm như Zumba, Yoga, Boxing, Cycling cùng gói huấn luyện viên cá nhân (PT 1-1). Khi số lượng hội viên tăng lên vài trăm người, việc vận hành bằng sổ ghi chép, bảng tính Excel rời rạc và nhóm chat Zalo nhanh chóng bộc lộ nhiều điểm nghẽn: khó kiểm soát ngày hết hạn, dễ trừ nhầm buổi tập của hội viên có nhiều gói song song, quá tải khi xếp lịch lớp và thiếu minh bạch khi tính hoa hồng cho huấn luyện viên.")
    add_para(doc, "Xuất phát từ thực tiễn đó, trong khuôn khổ môn học **Phân tích và Thiết kế Hệ thống Thông tin** {{ref:1}}, đề tài *“Phân tích và thiết kế hệ thống quản lý phòng gym”* được lựa chọn nhằm xây dựng một bản thiết kế hoàn chỉnh, dễ hiểu và khả thi cho mô hình phòng tập giả định thực tế **FitCore Gym & Fitness**. Thay vì tập trung vào các chi tiết lập trình nặng kỹ thuật, báo cáo đi thẳng vào cách các vai trò trong phòng tập làm việc cùng nhau mỗi ngày — từ Chủ phòng/Quản lý, Nhân viên Lễ tân, Huấn luyện viên cho tới Hội viên — để đảm bảo mọi quy trình nghiệp vụ đều được số hóa logic và nhất quán.")

    add_h3(doc, "2. Mục tiêu đề tài")
    add_para(doc, "Báo cáo hướng tới bốn mục tiêu cốt lõi:")
    add_bullet(doc, "**Khảo sát và chuẩn hóa nghiệp vụ phòng tập:** Hệ thống hóa đầy đủ 6 quy trình vận hành thực tế, bộ biểu mẫu giấy tờ hiện hành và 8 nhóm quy tắc nghiệp vụ cốt lõi (bảo lưu, gia hạn sớm/trễ, trừ buổi, đặt lớp có hàng chờ, xử lý vi phạm hủy muộn/vắng mặt, chuyển nhượng/nâng cấp, chống trùng lịch và tính hoa hồng HLV).")
    add_bullet(doc, "**Phân tích và thiết kế song song hai hướng tiếp cận:** Áp dụng chặt chẽ hướng cấu trúc (BFD, DFD mức ngữ cảnh – mức 0 – mức 1, ERD) kết hợp với hướng đối tượng UML (Use Case, Activity, Sequence, Class, State) để vừa thấy rõ dòng chảy dữ liệu, vừa mô tả trọn vẹn hành vi và tương tác người dùng.")
    add_bullet(doc, "**Thiết kế cơ sở dữ liệu chuẩn hóa 3NF:** Chuyển đổi chính xác mô hình thực thể – liên kết sang 16 bảng dữ liệu nghiệp vụ cùng bảng tham số động `THAM_SO`, bảo đảm toàn vẹn dữ liệu và dễ cấu hình chính sách mà không cần sửa cấu trúc bảng.")
    add_bullet(doc, "**Thiết kế bộ 12 giao diện màn hình trực quan:** Xây dựng hệ thống mockup Web App thống nhất bằng tiếng Việt theo ngôn ngữ màu xanh rừng đậm – trắng sáng hiện đại, có chú thích từng vùng thao tác để đội ngũ lập trình có thể triển khai ngay ở giai đoạn tiếp theo.")

    add_h3(doc, "3. Đối tượng và phạm vi nghiên cứu")
    add_bullet(doc, "**Đối tượng nghiên cứu:** Toàn bộ hoạt động quản lý hội viên, gói tập, thanh toán, check-in/check-out, đặt lớp nhóm, quản lý vi phạm, điều phối lịch huấn luyện viên và thống kê báo cáo tại phòng tập **FitCore Gym & Fitness** (quy mô 1 cơ sở, khoảng 650 hội viên hoạt động, 4 huấn luyện viên chính thức, 4–6 lễ tân xoay ca và 1 quản lý).")
    add_bullet(doc, "**Phạm vi báo cáo:** Tập trung hoàn thiện trọn vẹn **hồ sơ phân tích và thiết kế hệ thống** từ bước khảo sát bài toán đến đặc tả cơ sở dữ liệu và thiết kế giao diện mẫu. Các hạng mục triển khai mã nguồn thực tế, kết nối cổng kiểm soát phần cứng (vân tay/cổng xoay), thanh toán trực tuyến tự động và gửi tin nhắn nhắc lịch qua Zalo OA được ghi nhận trung thực là *hướng phát triển tiếp theo*.")

    add_h3(doc, "4. Phương pháp thực hiện")
    add_para(doc, "Để đảm bảo báo cáo vừa đúng chuẩn học thuật vừa dễ áp dụng vào thực tiễn, đề tài kết hợp bốn phương pháp chính:")
    add_bullet(doc, "**Phương pháp khảo sát và mô phỏng tình huống thực tế:** Thu thập quy trình làm việc của 4 vai trò trong phòng tập, đối chiếu các biểu mẫu giấy tờ (phiếu đăng ký, phiếu thu, phiếu bảo lưu, thẻ hội viên, lịch lớp, bảng chấm công HLV) và lập bảng ghi nhận nhu cầu.")
    add_bullet(doc, "**Phương pháp phân tích hướng cấu trúc:** Sử dụng BFD để phân rã cây chức năng, DFD để theo dõi luồng dữ liệu qua các kho lưu trữ và ERD (ký hiệu Crow's Foot) để mô hình hóa thực thể.")
    add_bullet(doc, "**Phương pháp phân tích hướng đối tượng (UML):** Vận dụng biểu đồ Use Case, Activity (swimlane), Sequence (BCE), Class và State Machine để mô tả chi tiết các tình huống phức tạp như xét nhiều gói song song khi check-in hay tự động đôn hàng chờ khi có người hủy lớp.")
    add_bullet(doc, "**Phương pháp thiết kế mẫu giao diện (Mockup Prototyping):** Dựng trực quan 12 màn hình Web App có đánh số chú thích tương ứng bảng mô tả biến cố, giúp người đọc hình dung ngay cách sản phẩm vận hành ngoài đời thực.")

    add_h3(doc, "5. Bố cục báo cáo")
    add_para(doc, "Ngoài phần trang bìa, lời cảm ơn, mục lục, danh mục hình ảnh/bảng biểu và tài liệu tham khảo, nội dung chính của báo cáo được chia thành hai chương rõ ràng:")
    add_bullet(doc, "**Lời mở đầu:** Trình bày lý do chọn đề tài, mục tiêu, phạm vi, phương pháp thực hiện và bố cục báo cáo.")
    add_bullet(doc, "**Chương 1 – Cơ sở lý thuyết:** Tóm lược ngắn gọn, dễ hiểu các khái niệm nền tảng về hệ thống thông tin, vòng đời phát triển, phân tích thiết kế hướng cấu trúc (BFD, DFD, ERD) và hướng đối tượng (Use Case, Activity, Sequence, Class).")
    add_bullet(doc, "**Chương 2 – Nội dung thực hiện:** Trọng tâm của đồ án, gồm 5 phần liên mạch: (2.1) Mô tả bài toán & quy tắc nghiệp vụ; (2.2) Thiết kế hướng cấu trúc; (2.3) Thiết kế hướng đối tượng; (2.4) Thiết kế cơ sở dữ liệu chuẩn 3NF; (2.5) Thiết kế 12 màn hình giao diện Web App có chú thích.")
    add_bullet(doc, "**Kết luận và hướng phát triển:** Tổng kết kết quả đạt được, nhìn nhận thẳng thắn các hạn chế ở giai đoạn thiết kế và đề xuất lộ trình nâng cấp tiếp theo.")

    # ============================================================
    # CHƯƠNG 1. CƠ SỞ LÝ THUYẾT
    # ============================================================
    add_h1(doc, "CHƯƠNG 1. CƠ SỞ LÝ THUYẾT", page_break=True)
    add_para(doc, "Trước khi đi vào phân tích bài toán cụ thể của phòng tập FitCore Gym & Fitness, chương này hệ thống lại các khái niệm nền tảng về phân tích và thiết kế hệ thống thông tin {{ref:1}}. Cách trình bày ưu tiên tính trực quan, gắn với ví dụ thực tế của phòng gym để người đọc dễ dàng liên hệ xuyên suốt sang Chương 2.")

    add_h2(doc, "1.1. Giới thiệu về phân tích và thiết kế hệ thống thông tin")

    add_h3(doc, "1.1.1. Khái niệm hệ thống thông tin")
    add_para(doc, "Hệ thống thông tin (Information System – IS) là một tập hợp các thành phần có liên hệ chặt chẽ với nhau, cùng phối hợp thu thập, lưu trữ, xử lý và cung cấp thông tin nhằm hỗ trợ hoạt động vận hành hằng ngày cũng như việc ra quyết định quản lý trong một tổ chức {{ref:2}}. Không phải mọi hệ thống thông tin đều là phần mềm máy tính; tuy nhiên, trong bối cảnh hiện đại, việc tin học hóa giúp tốc độ tra cứu và độ chính xác tăng vượt trội.")
    add_para(doc, "Lấy ví dụ ngay tại một phòng gym: khi lễ tân quét mã QR của hội viên để kiểm tra gói tập còn hạn hay đang bảo lưu, sau đó hệ thống tự động trừ 1 buổi nếu là gói PT và hiển thị cảnh báo đỏ khi hết hạn — toàn bộ chuỗi tiếp nhận, kiểm tra, cập nhật và phản hồi đó chính là một hệ thống thông tin đang vận hành.")

    add_h3(doc, "1.1.2. Các thành phần của hệ thống thông tin")
    add_para(doc, "Một hệ thống thông tin hoàn chỉnh thường gồm 5 thành phần cơ bản phối hợp chặt chẽ với nhau {{ref:2}}:")
    add_caption_table(doc, "Bảng 1.1: Năm thành phần cơ bản của hệ thống thông tin áp dụng vào phòng gym")
    add_styled_table(
        doc,
        ["Thành phần", "Vai trò chung", "Minh họa thực tế tại FitCore Gym"],
        [
            ["**Phần cứng**", "Thiết bị vật lý phục vụ nhập liệu, xử lý và hiển thị thông tin.", "Máy tính quầy lễ tân, máy quét mã QR/thẻ từ, máy in phiếu thu, điện thoại hội viên."],
            ["**Phần mềm**", "Chương trình điều khiển thiết bị và thực hiện các quy tắc nghiệp vụ.", "Ứng dụng Web App quản lý phòng gym, các mô-đun check-in, đặt lớp và báo cáo."],
            ["**Dữ liệu**", "Tài nguyên cốt lõi lưu trữ toàn bộ thông tin hoạt động của tổ chức.", "Hồ sơ hội viên, gói tập, hợp đồng, lịch lớp học, lịch sử điểm danh và vi phạm."],
            ["**Quy trình**", "Các bước hướng dẫn và quy định phối hợp công việc thống nhất.", "Quy định bảo lưu tối đa N ngày, hủy lớp trước 4 giờ, đôn hàng chờ tự động."],
            ["**Con người**", "Chủ thể trực tiếp vận hành, sử dụng và quản trị hệ thống.", "Chủ phòng/Quản lý, Nhân viên Lễ tân, Huấn luyện viên (HLV) và Hội viên."],
        ],
        col_widths_cm=[3.2, 6.2, 6.6],
        font_size=11.0,
    )

    add_h3(doc, "1.1.3. Vai trò của phân tích và thiết kế hệ thống thông tin")
    add_para(doc, "Phân tích và thiết kế hệ thống đóng vai trò như “bản vẽ kiến trúc” trước khi bắt tay vào xây dựng phần mềm {{ref:3}}. Trong thực tế, chi phí sửa một sai sót ở giai đoạn phân tích thấp hơn rất nhiều so với khi hệ thống đã lập trình xong và đưa vào vận hành. Cụ thể, công tác này mang lại ba lợi ích thiết thực:")
    add_bullet(doc, "**Hiểu đúng bài toán thực tế:** Giúp người làm hệ thống và chủ phòng gym thống nhất cách hiểu về quy trình, tránh tình trạng phần mềm làm xong nhưng nhân viên lễ tân không dùng được vì thao tác rườm rà.")
    add_bullet(doc, "**Giảm rủi ro sai lệch dữ liệu:** Nhờ mô hình hóa sớm các quan hệ phức tạp (như một hội viên mua song song gói tự do và gói PT), hệ thống tránh được lỗi trừ nhầm buổi hoặc ghi trùng lịch dạy.")
    add_bullet(doc, "**Dễ mở rộng và bảo trì:** Tài liệu đặc tả rõ ràng từ DFD, ERD đến UML và giao diện giúp đội ngũ phát triển dễ bàn giao công việc, kiểm thử và nâng cấp tính năng về sau.")

    add_h3(doc, "1.1.4. Quy trình phân tích và thiết kế hệ thống thông tin")
    add_para(doc, "Theo vòng đời phát triển hệ thống thông tin (SDLC) {{ref:3}}, quy trình xây dựng một hệ thống quản lý bài bản thường trải qua 6 giai đoạn liên tiếp nhau, trong đó đồ án này tập trung sâu vào ba giai đoạn đầu tiên (Khảo sát – Phân tích – Thiết kế):")
    add_caption_table(doc, "Bảng 1.2: Các giai đoạn trong quy trình phát triển hệ thống thông tin (SDLC)")
    add_styled_table(
        doc,
        ["Giai đoạn", "Công việc trọng tâm", "Sản phẩm đầu ra chính", "Phạm vi đồ án"],
        [
            ["1. Khảo sát & Lập kế hoạch", "Tìm hiểu hiện trạng, phỏng vấn các vai trò, thu thập biểu mẫu giấy tờ.", "Báo cáo khảo sát, mô tả quy trình, yêu cầu sơ bộ.", "Thực hiện đầy đủ (Mục 2.1)"],
            ["2. Phân tích yêu cầu", "Làm rõ yêu cầu chức năng, phi chức năng, quy tắc nghiệp vụ, vẽ DFD/ERD/Use Case.", "Mô hình luồng dữ liệu, ERD, Use Case, Activity, Sequence.", "Thực hiện đầy đủ (Mục 2.1–2.3)"],
            ["3. Thiết kế hệ thống", "Chuẩn hóa CSDL, thiết kế lớp chi tiết, ràng buộc toàn vẹn và mockup màn hình.", "Sơ đồ CSDL 3NF, đặc tả bảng, 12 màn hình giao diện mẫu.", "Thực hiện đầy đủ (Mục 2.3–2.5)"],
            ["4. Cài đặt (Lập trình)", "Xây dựng mã nguồn backend, frontend và kết nối CSDL thật.", "Ứng dụng chạy thực tế trên máy chủ và thiết bị người dùng.", "Hướng phát triển tiếp theo"],
            ["5. Kiểm thử & Triển khai", "Kiểm tra kịch bản nghiệp vụ, đào tạo lễ tân/HLV, đưa vào vận hành.", "Biên bản nghiệm thu, tài liệu hướng dẫn sử dụng.", "Hướng phát triển tiếp theo"],
            ["6. Bảo trì & Nâng cấp", "Theo dõi lỗi phát sinh, bổ sung tính năng mới theo nhu cầu thực tế.", "Các phiên bản cập nhật định kỳ.", "Hướng phát triển tiếp theo"],
        ],
        col_widths_cm=[3.2, 5.2, 4.4, 3.2],
        font_size=10.5,
    )

    add_h2(doc, "1.2. Phân tích và thiết kế hệ thống theo hướng cấu trúc")
    add_para(doc, "Phương pháp hướng cấu trúc tiếp cận bài toán bằng cách phân tách hệ thống lớn thành các chức năng nhỏ hơn và tập trung làm rõ dữ liệu đi qua các chức năng đó như thế nào {{ref:3}}. Ba công cụ cốt lõi của hướng tiếp cận này gồm BFD, DFD và ERD.")

    add_h3(doc, "1.2.1. Sơ đồ phân cấp chức năng (Business Function Diagram – BFD)")
    add_para(doc, "Sơ đồ phân cấp chức năng (BFD) là biểu đồ dạng cây dùng để liệt kê và phân rã toàn bộ chức năng của tổ chức theo từng cấp độ từ tổng quát đến chi tiết {{ref:3}}. Ở đỉnh cây là tên hệ thống, tầng tiếp theo là các phân hệ nghiệp vụ lớn (ví dụ: Quản lý hội viên & gói tập, Check-in & điểm danh, Báo cáo thống kê), và tầng dưới cùng là các chức năng lá cụ thể có thể ánh xạ trực tiếp sang màn hình hoặc mô-đun phần mềm.")
    add_para(doc, "Ưu điểm lớn nhất của BFD là dễ đọc đối với cả người không chuyên về công nghệ như chủ phòng tập. Chỉ cần nhìn vào sơ đồ BFD, mọi bên liên quan đều nhanh chóng trả lời được câu hỏi: *“Hệ thống này sẽ làm được những việc gì?”* mà không bị rối bởi chi tiết kỹ thuật hay thứ tự thời gian.")

    add_h3(doc, "1.2.2. Sơ đồ luồng dữ liệu (Data Flow Diagram – DFD)")
    add_para(doc, "Khác với BFD chỉ liệt kê chức năng, sơ đồ luồng dữ liệu (DFD) mô tả trực quan cách dữ liệu di chuyển bên trong hệ thống: đi vào từ đâu, được tiến trình nào xử lý, lưu lại ở kho dữ liệu nào và trả kết quả ra cho ai {{ref:4}}. DFD thường được xây dựng theo nhiều mức từ khái quát đến chi tiết:")
    add_bullet(doc, "**DFD mức ngữ cảnh (Context Diagram):** Coi toàn bộ hệ thống là một tiến trình duy nhất (đánh số 0), giúp chốt ranh giới hệ thống và các tác nhân bên ngoài trao đổi dữ liệu với nó.")
    add_bullet(doc, "**DFD mức 0:** Phân rã tiến trình 0 thành các tiến trình nghiệp vụ chính (1.0, 2.0, …) và làm xuất hiện các kho dữ liệu dùng chung (D1, D2, …).")
    add_bullet(doc, "**DFD mức 1:** Tiếp tục đi sâu vào từng tiến trình phức tạp (như Đăng ký/Thanh toán, Check-in, Đặt lớp có hàng chờ) để đội ngũ thiết kế không bỏ sót bước xử lý ngoại lệ nào.")
    add_caption_table(doc, "Bảng 1.3: Các ký hiệu cơ bản trong sơ đồ luồng dữ liệu (DFD)")
    add_styled_table(
        doc,
        ["Thành phần", "Hình dạng ký hiệu", "Ý nghĩa & Ví dụ tại FitCore Gym"],
        [
            ["**Tác nhân ngoài**", "Hình chữ nhật đứng (có viền trái đậm)", "Đối tượng nằm ngoài ranh giới hệ thống cung cấp hoặc nhận thông tin (Hội viên, Lễ tân, HLV, Quản lý)."],
            ["**Tiến trình xử lý**", "Hình chữ nhật bo góc (có thanh mã số)", "Hoạt động tiếp nhận, kiểm tra hoặc biến đổi dữ liệu (VD: 3.2 Kiểm tra gói hợp lệ)."],
            ["**Kho dữ liệu**", "Khung mở cạnh phải (mã D1, D2…)", "Nơi lưu trữ thông tin bền vững để các tiến trình đọc/ghi (VD: D2 GOI_TAP & DANG_KY)."],
            ["**Luồng dữ liệu**", "Mũi tên có nhãn mô tả dữ liệu", "Thông tin cụ thể chuyển động giữa các thành phần (VD: Mã QR, Phiếu thu, Cảnh báo bảo lưu)."],
        ],
        col_widths_cm=[3.5, 4.7, 7.8],
        font_size=11.0,
    )

    add_h3(doc, "1.2.3. Sơ đồ thực thể – liên kết (Entity Relationship Diagram – ERD)")
    add_para(doc, "Sơ đồ thực thể – liên kết (ERD) là công cụ chuẩn để mô hình hóa cấu trúc dữ liệu ở mức quan niệm trước khi chuyển thành các bảng trong hệ quản trị cơ sở dữ liệu quan hệ {{ref:5}}. ERD gồm ba yếu tố cơ bản: *Thực thể* (đối tượng cần lưu thông tin như `HOI_VIEN`, `GOI_TAP`, `LOP_HOC`), *Thuộc tính* (thông tin chi tiết mô tả thực thể, trong đó có khóa chính PK và khóa ngoại FK), và *Mối liên kết* thể hiện sự ràng buộc số lượng (bản số) giữa các thực thể.")
    add_caption_table(doc, "Bảng 1.4: Các kiểu bản số (Cardinality) phổ biến trong sơ đồ ERD")
    add_styled_table(
        doc,
        ["Ký hiệu bản số", "Tên gọi", "Ví dụ thực tế trong hệ thống FitCore Gym"],
        [
            ["**1 – 1 (hoặc 1 – 0..1)**", "Một – Một", "Một `NHAN_VIEN` tương ứng tối đa một hồ sơ `HUAN_LUYEN_VIEN` chuyên môn (nếu nhân viên đó là HLV)."],
            ["**1 – n (hoặc 1 – 0..n)**", "Một – Nhiều", "Một `HOI_VIEN` có thể đăng ký nhiều gói tập (`DANG_KY_GOI`) song song — ví dụ 1 gói tự do và 1 gói PT."],
            ["**n – m (tách bảng trung gian)**", "Nhiều – Nhiều", "Một `HOI_VIEN` đặt nhiều `BUOI_HOC` và một buổi học có nhiều hội viên tham gia → tách thành thực thể trung gian `DAT_CHO`."],
        ],
        col_widths_cm=[3.8, 3.2, 9.0],
        font_size=11.0,
        center_cols=[0],
    )

    add_h2(doc, "1.3. Phân tích và thiết kế hệ thống theo hướng đối tượng")
    add_para(doc, "Khi các hệ thống phần mềm ngày càng phức tạp với nhiều trạng thái và luồng tương tác đồng thời, phương pháp hướng đối tượng sử dụng ngôn ngữ mô hình hóa thống nhất **UML** giúp kết hợp chặt chẽ cả dữ liệu lẫn hành vi xử lý trong từng đối tượng thực tế. Bốn biểu đồ UML trọng tâm được áp dụng trong báo cáo gồm Use Case, Activity, Sequence và Class (cùng biểu đồ bổ sung State Machine ở mục 2.3.5).")

    add_h3(doc, "1.3.1. Biểu đồ ca sử dụng (Use Case Diagram)")
    add_para(doc, "Biểu đồ Use Case mô tả các chức năng mà hệ thống cung cấp dưới góc nhìn của người sử dụng bên ngoài (gọi là *Tác nhân – Actor*) {{ref:6}}. Thay vì đi sâu vào cách hệ thống xử lý bên trong, Use Case trả lời câu hỏi *“Ai được làm gì trên hệ thống?”*. Hai mối quan hệ mở rộng thường dùng là:")
    add_bullet(doc, "**«include» (bắt buộc kèm theo):** Một ca sử dụng luôn cần gọi đến một ca sử dụng chung khác (ví dụ: *Đăng ký gói* bắt buộc `«include»` *Thanh toán & Xuất phiếu thu*).")
    add_bullet(doc, "**«extend» (mở rộng có điều kiện):** Một ca sử dụng phụ chỉ kích hoạt khi thỏa mãn điều kiện đặc biệt (ví dụ: *Hủy đặt chỗ lớp* có thể `«extend»` *Ghi nhận vi phạm* nếu hủy sát giờ dưới 4 tiếng).")

    add_h3(doc, "1.3.2. Biểu đồ hoạt động (Activity Diagram)")
    add_para(doc, "Biểu đồ hoạt động mô tả dòng chảy công việc theo trình tự thời gian, đặc biệt hiệu quả khi kết hợp **làn bơi (Swimlane)** để phân định rõ trách nhiệm của từng vai trò {{ref:7}}. Ví dụ ở luồng check-in, biểu đồ giúp nhìn ngay bước nào do Hội viên thực hiện (trình mã QR), bước nào do Lễ tân thao tác (chọn đúng gói khi có nhiều gói song song) và bước nào do Hệ thống tự xử lý (kiểm tra bảo lưu, trừ buổi, ghi nhật ký). Các nút hình thoi giúp thể hiện rõ điều kiện rẽ nhánh để tránh bỏ sót tình huống ngoại lệ.")

    add_h3(doc, "1.3.3. Biểu đồ tuần tự (Sequence Diagram)")
    add_para(doc, "Biểu đồ tuần tự mô tả sự tương tác trao đổi thông điệp theo trình tự thời gian từ trên xuống dưới giữa các đối tượng trong một kịch bản cụ thể {{ref:8}}. Trong thiết kế hướng đối tượng, mô hình **BCE (Boundary – Control – Entity)** giúp tách bạch rõ lớp giao diện (`GiaoDienDatLop`), lớp điều khiển nghiệp vụ (`DieuKhienDatLop`) và lớp dữ liệu (`BuoiHoc`, `DatCho`). Các khung `alt` (rẽ nhánh điều kiện) và `opt` (tùy chọn khi có sự kiện) đặc biệt hữu ích để minh họa cơ chế đặt lớp có hàng chờ và tự động đôn người khi có hội viên hủy chỗ.")

    add_h3(doc, "1.3.4. Biểu đồ lớp (Class Diagram)")
    add_para(doc, "Biểu đồ lớp là bản thiết kế tĩnh mô tả cấu trúc các lớp đối tượng trong hệ thống {{ref:9}}. Mỗi lớp gồm ba ngăn: tên lớp, danh sách thuộc tính (kèm phạm vi truy cập `-` private, `+` public) và danh sách phương thức (hành vi mà lớp đó đảm nhận). Biểu đồ lớp cũng chỉ ra các mối quan hệ kết hợp, hợp thành và kế thừa (chẳng hạn lớp `HuanLuyenVien` kế thừa các thông tin cơ bản và xác thực tài khoản từ lớp `NhanVien`).")

    add_caption_table(doc, "Bảng 1.5: So sánh nhanh hướng tiếp cận cấu trúc và hướng đối tượng")
    add_styled_table(
        doc,
        ["Tiêu chí so sánh", "Hướng cấu trúc (BFD, DFD, ERD)", "Hướng đối tượng (UML)"],
        [
            ["**Góc nhìn trung tâm**", "Tách biệt dữ liệu (ERD) và xử lý chức năng (DFD).", "Gói gọn cả thuộc tính dữ liệu và hành vi trong từng đối tượng."],
            ["**Điểm mạnh nổi bật**", "Rất trực quan cho người quản lý và đội thiết kế CSDL quan hệ.", "Mô tả tốt kịch bản rẽ nhánh, trạng thái phức tạp và dễ chuyển sang lập trình."],
            ["**Biểu đồ đại diện**", "BFD, DFD ngữ cảnh / mức 0 / mức 1, ERD.", "Use Case, Activity, Sequence, Class, State Machine."],
            ["**Ứng dụng trong đồ án**", "Làm rõ dòng chảy dữ liệu và thiết kế 16 bảng CSDL chuẩn 3NF.", "Đặc tả hành vi check-in, gia hạn, hàng chờ lớp và vòng đời gói tập."],
        ],
        col_widths_cm=[3.8, 6.1, 6.1],
        font_size=11.0,
    )
    add_callout_box(
        doc,
        "Tại sao đồ án kết hợp cả hai hướng tiếp cận?",
        [
            "Trong thực tế phát triển hệ thống thông tin quản lý, hai hướng này không loại trừ mà bổ trợ chặt chẽ cho nhau. **Hướng cấu trúc** giúp chốt nhanh bức tranh chức năng, đường đi dữ liệu và lược đồ bảng CSDL; trong khi **hướng đối tượng (UML)** giúp diễn giải mượt mà các tương tác người dùng, kiểm tra điều kiện ngoại lệ và chuyển giao thuận lợi cho lập trình viên xây dựng phần mềm sau này."
        ],
    )
