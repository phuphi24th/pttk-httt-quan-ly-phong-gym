# -*- coding: utf-8 -*-
"""Chapter 2 Part 2: 2.3 (OOP/UML), 2.4 (DB 3NF), 2.5 (12 UI mockups), Conclusion & References."""
from pathlib import Path
from docx_helpers import (
    add_para, add_bullet, add_h1, add_h2, add_h3, add_h4,
    add_caption_table, add_styled_table, add_callout_box, add_figure,
    add_reference_entry,
)
from references_data import REFERENCES

DIAG_DIR = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym\assets\diagrams")
UI_DIR = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym\assets\mockups")


def _add_uc_spec(doc, caption, title, actors, pre, post, main_flow, alt_flow):
    add_caption_table(doc, caption)
    add_styled_table(
        doc,
        ["Hạng mục đặc tả", "Nội dung chi tiết"],
        [
            ["**Tên ca sử dụng**", title],
            ["**Tác nhân chính / phụ**", actors],
            ["**Điều kiện trước**", pre],
            ["**Điều kiện sau**", post],
            ["**Luồng sự kiện chính**", main_flow],
            ["**Luồng rẽ nhánh / Ngoại lệ**", alt_flow],
        ],
        col_widths_cm=[4.2, 11.8],
        font_size=10.3,
    )


def _add_db_table_spec(doc, title, rows):
    add_h4(doc, title, space_before=6, space_after=2)
    add_styled_table(
        doc,
        ["STT", "Tên thuộc tính", "Kiểu dữ liệu", "Ràng buộc", "Mặc định", "Ý nghĩa / Ghi chú"],
        rows,
        col_widths_cm=[1.0, 3.0, 2.7, 2.7, 1.9, 4.7],
        font_size=9.5,
        center_cols=[0],
    )


def build_ch2_part2(doc):
    # ============================================================
    # 2.3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG THEO HƯỚNG ĐỐI TƯỢNG
    # ============================================================
    add_h2(doc, "2.3. Phân tích và thiết kế hệ thống theo hướng đối tượng")
    add_para(doc, "Tiếp nối bức tranh dữ liệu hướng cấu trúc ở mục 2.2, phần này sử dụng các biểu đồ chuẩn UML để mô tả rõ hành vi, trách nhiệm từng vai trò và các kịch bản tương tác phức tạp như check-in nhiều gói song song, gia hạn sớm/trễ, hàng chờ lớp học và vòng đời gói tập.")

    add_h3(doc, "2.3.1. Biểu đồ ca sử dụng (Use Case Diagram)")
    add_para(doc, "Biểu đồ Use Case xác định ranh giới chức năng của hệ thống dưới góc nhìn của người sử dụng thực tế {{ref:6}}.")

    add_h4(doc, "2.3.1.1. Xác định các tác nhân (Actor)")
    add_caption_table(doc, "Bảng 2.16: Danh sách 4 tác nhân chính của hệ thống FitCore Gym")
    add_styled_table(
        doc,
        ["Tác nhân", "Mô tả vai trò", "Phạm vi thao tác tiêu biểu"],
        [
            ["**Hội viên**", "Khách hàng đã đăng ký hồ sơ tại phòng gym.", "Xem thông tin gói tập, mã QR cá nhân, tra cứu lịch lớp, đặt chỗ/hủy lớp, đăng ký hàng chờ."],
            ["**Lễ tân**", "Nhân viên trực quầy giao dịch và kiểm soát ra vào.", "Tạo hồ sơ hội viên, bán gói, thu phí, quét check-in/out, xử lý gia hạn, bảo lưu, chuyển nhượng."],
            ["**Huấn luyện viên**", "HLV phụ trách lớp nhóm và kèm PT 1-1.", "Xem lịch dạy, điểm danh học viên lớp/buổi PT, báo vắng và theo dõi bảng hoa hồng cá nhân."],
            ["**Quản lý**", "Chủ phòng hoặc người điều hành toàn hệ thống.", "Cấu hình gói tập, xếp lịch chống trùng, xử lý/mở khóa vi phạm, tính lương HLV, phân quyền và xem báo cáo."],
        ],
        col_widths_cm=[3.2, 4.8, 8.0],
        font_size=10.6,
    )

    add_h4(doc, "2.3.1.2. Xác định các ca sử dụng")
    add_caption_table(doc, "Bảng 2.17: Danh mục 24 ca sử dụng (UC-01 đến UC-24) của hệ thống")
    add_styled_table(
        doc,
        ["Mã UC", "Tên ca sử dụng", "Tác nhân", "Mã UC", "Tên ca sử dụng", "Tác nhân"],
        [
            ["UC-01", "Đăng nhập hệ thống", "Tất cả", "UC-13", "Đăng ký hàng chờ", "Hội viên"],
            ["UC-02", "Đổi mật khẩu / Đăng xuất", "Tất cả", "UC-14", "Hủy đặt chỗ lớp", "Hội viên, Lễ tân"],
            ["UC-03", "Quản lý danh mục gói tập", "Quản lý", "UC-15", "Tự động đôn hàng chờ", "Hệ thống"],
            ["UC-04", "Quản lý hồ sơ hội viên", "Lễ tân, QL", "UC-16", "Ghi nhận vi phạm", "HLV, Hệ thống"],
            ["UC-05", "Đăng ký gói tập mới", "Lễ tân", "UC-17", "Khóa / Mở khóa đặt lớp", "Quản lý, HT"],
            ["UC-06", "Thanh toán & In phiếu thu", "Lễ tân", "UC-18", "Tra cứu gói tập / lớp / lịch sử", "Tất cả"],
            ["UC-07", "Check-in / Check-out (QR/Thẻ)", "Lễ tân, HV", "UC-19", "Quản lý lớp học & phòng tập", "Quản lý"],
            ["UC-08", "Điểm danh lớp & buổi PT", "HLV", "UC-20", "Quản lý hồ sơ HLV", "Quản lý"],
            ["UC-09", "Gia hạn gói tập (sớm/trễ)", "Lễ tân, HV", "UC-21", "Chấm công & Tính hoa hồng HLV", "Quản lý, HLV"],
            ["UC-10", "Bảo lưu gói tập", "Lễ tân, HV", "UC-22", "Thống kê doanh thu & báo cáo", "Quản lý"],
            ["UC-11", "Nâng cấp / Chuyển nhượng gói", "Lễ tân", "UC-23", "Quản lý tài khoản người dùng", "Quản lý"],
            ["UC-12", "Đặt chỗ lớp học nhóm", "Hội viên", "UC-24", "Phân quyền RBAC & Tham số", "Quản lý"],
        ],
        col_widths_cm=[1.3, 4.5, 2.2, 1.3, 4.5, 2.2],
        font_size=9.5,
        center_cols=[0, 3],
    )

    add_h4(doc, "2.3.1.3. Biểu đồ Use Case tổng quát")
    add_figure(doc, DIAG_DIR / "hinh_2_8_uc_overview.png", "Hình 2.8: Biểu đồ Use Case tổng quát – Hệ thống quản lý phòng gym FitCore", width_cm=15.7)

    add_h4(doc, "2.3.1.4. Biểu đồ Use Case chi tiết")
    add_para(doc, "Để nhìn rõ mối quan hệ `«include»` và `«extend»` trong từng phân hệ nghiệp vụ, biểu đồ tổng quát được chi tiết hóa thành ba biểu đồ con tương ứng Hình 2.9, Hình 2.10 và Hình 2.11.")
    add_figure(doc, DIAG_DIR / "hinh_2_9_uc_goitap.png", "Hình 2.9: Biểu đồ Use Case chi tiết – Phân hệ gói tập, bảo lưu, gia hạn & thanh toán", width_cm=15.4)
    add_figure(doc, DIAG_DIR / "hinh_2_10_uc_vanhanh.png", "Hình 2.10: Biểu đồ Use Case chi tiết – Check-in, đặt lớp, hàng chờ & vi phạm", width_cm=15.4)
    add_figure(doc, DIAG_DIR / "hinh_2_11_uc_quantri.png", "Hình 2.11: Biểu đồ Use Case chi tiết – Quản lý lớp học, HLV, hoa hồng & báo cáo", width_cm=15.4)

    add_h4(doc, "2.3.1.5. Đặc tả các ca sử dụng")
    add_para(doc, "Dưới đây là 6 bảng đặc tả đầy đủ cho những ca sử dụng cốt lõi nhất của phòng gym:")

    _add_uc_spec(
        doc,
        "Bảng 2.18: Đặc tả UC-05/06 – Đăng ký gói tập mới và thanh toán",
        "Đăng ký gói tập mới và thanh toán (UC-05, UC-06)",
        "Chính: Lễ tân | Phụ: Hội viên",
        "Lễ tân đã đăng nhập; danh mục gói tập đang mở bán đã được cấu hình.",
        "Tạo mới bản ghi `DANG_KY_GOI`, `THANH_TOAN`; gói chuyển sang *Đang hoạt động* (hoặc *Chưa kích hoạt* nếu chọn ngày bắt đầu ở tương lai); xuất phiếu thu.",
        "1. Lễ tân chọn hội viên có sẵn hoặc lập hồ sơ mới.\n2. Chọn gói tập, ngày bắt đầu và nhập mã ưu đãi (nếu có).\n3. Hệ thống tự động tính tổng tiền, giảm giá, ngày hết hạn và hạn mức bảo lưu.\n4. Hội viên thanh toán (tiền mặt/chuyển khoản/POS).\n5. Lễ tân xác nhận thu phí, hệ thống lưu giao dịch và in phiếu thu A5.",
        "3a. Gói tập đã ngưng bán → hệ thống ẩn khỏi danh sách chọn.\n4a. Thanh toán thất bại/chưa nhận được tiền → giữ trạng thái *Chưa kích hoạt*, chưa cấp quyền check-in."
    )

    _add_uc_spec(
        doc,
        "Bảng 2.19: Đặc tả UC-07 – Check-in, check-out và trừ buổi tự động",
        "Check-in, check-out phòng tập (UC-07)",
        "Chính: Lễ tân | Phụ: Hội viên",
        "Hội viên đã có mã QR/thẻ và ít nhất một hồ sơ trong hệ thống.",
        "Ghi nhận bản ghi `DIEM_DANH` (giờ vào/giờ ra); trừ 1 buổi nếu dùng gói theo buổi hoặc PT.",
        "1. Hội viên trình mã QR/thẻ; lễ tân quét tại quầy.\n2. Hệ thống hiển thị ảnh đại diện, thông tin hội viên và toàn bộ các gói đang sở hữu.\n3. Hệ thống lọc các gói hợp lệ (đang hoạt động, còn hạn, còn buổi).\n4. Nếu có từ 2 gói hợp lệ (VD: Tự do + PT), lễ tân chọn đúng gói cần dùng.\n5. Nếu là gói theo buổi/PT, hệ thống tự trừ 1 buổi còn lại.\n6. Ghi giờ vào vào `DIEM_DANH`; khi tập xong quét lại để ghi giờ ra.",
        "3a. Gói đang *Bảo lưu* / *Hết hạn* / *Hết buổi* → báo đỏ, chặn check-in và hiện nút gợi ý mở bảo lưu hoặc gia hạn.\n5a. Quét trùng mã trong vòng 2 phút → cảnh báo tránh trừ nhầm 2 buổi liên tiếp."
    )

    _add_uc_spec(
        doc,
        "Bảng 2.20: Đặc tả UC-12/13/14/15 – Đặt lớp, hủy lớp và hàng chờ tự động",
        "Đặt chỗ lớp học có hàng chờ tự động (UC-12 – UC-15)",
        "Chính: Hội viên | Phụ: Lễ tân, Dịch vụ thông báo",
        "Hội viên có gói tập hợp lệ được phép học lớp nhóm và không bị tạm khóa đặt lớp.",
        "Tạo bản ghi `DAT_CHO` ở trạng thái *Đã đặt* hoặc *Hàng chờ*; tự động đôn người đầu hàng chờ khi có hủy.",
        "1. Hội viên chọn buổi học từ lịch lớp tuần.\n2. Hệ thống kiểm tra gói hợp lệ và tình trạng khóa vi phạm.\n3. Nếu còn chỗ trống → ghi trạng thái *Đã đặt*, tăng sĩ số lớp.\n4. Nếu lớp đã đầy → xếp vào *Hàng chờ* với số thứ tự tăng dần theo thời gian.\n5. Khi có hội viên khác hủy chỗ trước giờ học → hệ thống lấy người đứng đầu hàng chờ (#1), đổi sang *Đã đặt* và gửi thông báo xác nhận.",
        "2a. Đang bị tạm khóa đặt lớp do ≥3 vi phạm/tháng → từ chối và hiển thị ngày mở khóa lại.\n5a. Không còn ai trong hàng chờ → giảm sĩ số lớp để mở lại 1 chỗ trống."
    )

    _add_uc_spec(
        doc,
        "Bảng 2.21: Đặc tả UC-09/10/11 – Gia hạn, bảo lưu, chuyển nhượng và nâng cấp gói",
        "Biến động vòng đời gói tập (UC-09 – UC-11)",
        "Chính: Lễ tân | Phụ: Hội viên, Quản lý",
        "Hội viên đang sở hữu bản ghi `DANG_KY_GOI`.",
        "Cập nhật ngày hết hạn/trạng thái gói mới; lưu chứng từ `BAO_LUU`, `CHUYEN_NHUONG` và `THANH_TOAN`.",
        "1. Lễ tân tra cứu hội viên, chọn gói cần xử lý và chọn tab nghiệp vụ tương ứng.\n2. *Gia hạn:* Trước hạn → cộng dồn ngày hết hạn cũ & giảm 5%; trễ hạn → tính từ ngày đóng tiền.\n3. *Bảo lưu:* Nhập khoảng ngày & lý do; nếu còn hạn mức N ngày → khóa check-in và tự dời ngày hết hạn.\n4. *Nâng cấp:* Hệ thống khấu trừ giá trị còn lại của gói cũ, tính tiền chênh lệch.\n5. *Chuyển nhượng:* Chọn hội viên nhận, thu phí 200.000đ và đổi chủ sở hữu.",
        "3a. Tổng số ngày bảo lưu vượt hạn mức N ngày của gói → hệ thống từ chối và hiển thị số ngày còn lại được phép bảo lưu."
    )

    _add_uc_spec(
        doc,
        "Bảng 2.22: Đặc tả UC-16/17 – Quản lý và xử lý vi phạm",
        "Ghi nhận vi phạm và tạm khóa quyền đặt lớp (UC-16, UC-17)",
        "Chính: Quản lý / Hệ thống | Phụ: HLV",
        "Có lượt đặt lớp bị hủy muộn (<4h) hoặc HLV điểm danh vắng không báo.",
        "Tạo bản ghi `VI_PHAM`; tự động khóa đặt lớp 7 ngày khi đạt ngưỡng 3 lần/tháng.",
        "1. Khi hội viên hủy sát giờ (<4h) hoặc vắng không báo sau giờ học, hệ thống tự thêm 1 bản ghi vào `VI_PHAM`.\n2. Hệ thống đếm tổng số vi phạm trong tháng của hội viên đó.\n3. Nếu đạt ≥3 lần/tháng → cập nhật `khoa_den_ngay = hôm nay + 7 ngày`.\n4. Quản lý xem danh sách cảnh báo, theo dõi trạng thái và có thể mở khóa sớm nếu có lý do chính đáng (kèm ghi chú).",
        "4a. Mở khóa sớm bắt buộc nhập lý do giải trình để lưu nhật ký kiểm tra."
    )

    _add_uc_spec(
        doc,
        "Bảng 2.23: Đặc tả UC-21 – Chấm công và tính hoa hồng huấn luyện viên",
        "Chấm công và tính hoa hồng HLV (UC-21)",
        "Chính: Quản lý | Phụ: Huấn luyện viên",
        "Các buổi lớp nhóm và buổi PT trong tháng đã được điểm danh hoàn tất.",
        "Xuất bảng tổng hợp công, hoa hồng bán PT, thưởng vượt chỉ tiêu và tổng thu nhập HLV.",
        "1. Quản lý chọn tháng cần chốt công hoa hồng.\n2. Hệ thống đếm số buổi lớp nhóm và buổi PT đã hoàn thành của từng HLV.\n3. Hệ thống cộng doanh số gói PT HLV đã tư vấn bán trong kỳ và nhân với tỷ lệ hoa hồng.\n4. Nếu doanh số vượt chỉ tiêu tháng → cộng thêm mức thưởng KPI tương ứng.\n5. Quản lý duyệt và xuất bảng lương hoa hồng cho từng HLV.",
        "2a. Có buổi dạy chưa hoàn tất điểm danh → hệ thống cảnh báo vàng để HLV bổ sung trước khi chốt sổ."
    )

    add_h3(doc, "2.3.2. Biểu đồ hoạt động (Activity Diagram)")
    add_para(doc, "Áp dụng mô hình làn bơi (Swimlane) chuẩn UML {{ref:7}}, hai quy trình dễ phát sinh nhầm lẫn nhất tại quầy lễ tân là **Check-in** và **Gia hạn gói tập** được mô tả trực quan như sau:")
    add_para(doc, "**a) Luồng Check-in, xét nhiều gói song song và trừ buổi:** Phân định rõ ba làn *Hội viên | Lễ tân | Hệ thống FitCore*. Điểm kiểm soát cốt lõi nằm ở hai nút hình thoi kiểm tra gói hợp lệ (chặn gói bảo lưu/hết hạn) và kiểm tra hội viên có trên 1 gói song song để lễ tân chọn đúng gói trước khi trừ buổi.")
    add_figure(doc, DIAG_DIR / "hinh_2_12_activity_checkin.png", "Hình 2.12: Biểu đồ hoạt động (Swimlane) – Luồng check-in, trừ buổi và check-out", width_cm=15.4)

    add_para(doc, "**b) Luồng Gia hạn gói tập (sớm vs. trễ hạn):** Làm rõ sự khác biệt giữa hai nhánh xử lý: *gia hạn trước hạn* được cộng dồn từ ngày hết hạn cũ và hưởng ưu đãi giảm giá 5%; trong khi *gia hạn trễ hạn* sẽ tính lại ngày bắt đầu từ ngày đóng tiền thực tế.")
    add_figure(doc, DIAG_DIR / "hinh_2_13_activity_giahan.png", "Hình 2.13: Biểu đồ hoạt động (Swimlane) – Luồng gia hạn gói tập (sớm và trễ hạn)", width_cm=15.4)

    add_h3(doc, "2.3.3. Biểu đồ tuần tự (Sequence Diagram)")
    add_para(doc, "Biểu đồ tuần tự theo mô hình **BCE (Boundary – Control – Entity)** {{ref:8}} mô tả chi tiết luồng tương tác khi hội viên đặt chỗ lớp học có hàng chờ (Hình 2.14). Khung `alt` ngoài kiểm tra điều kiện đủ quyền đặt (gói còn hạn và không bị tạm khóa vi phạm); khung `alt` trong phân nhánh giữa còn chỗ (*Đã đặt*) và hết chỗ (*Hàng chờ #N*); khung `opt` cuối cùng minh họa cơ chế **tự động đôn người đứng đầu hàng chờ** ngay khi có hội viên khác hủy chỗ trước giờ học.")
    add_figure(doc, DIAG_DIR / "hinh_2_14_sequence_datlop.png", "Hình 2.14: Biểu đồ tuần tự (Sequence Diagram) – Đặt lớp có hàng chờ và tự động đôn người", width_cm=15.8)

    add_h3(doc, "2.3.4. Biểu đồ lớp (Class Diagram)")
    add_para(doc, "Biểu đồ lớp mô hình hóa cấu trúc tĩnh của tầng nghiệp vụ hướng đối tượng, làm cầu nối trực tiếp sang thiết kế CSDL quan hệ và lập trình sau này {{ref:9}}.")

    add_h4(doc, "2.3.4.1. Xác định các lớp")
    add_para(doc, "Từ phân tích Use Case và các thực thể ERD, hệ thống xác định **12 lớp nghiệp vụ cốt lõi** thuộc 3 nhóm: (1) Nhóm hội viên & gói tập (`HoiVien`, `DangKyGoi`, `GoiTap`, `ThanhToan`, `BaoLuu`); (2) Nhóm vận hành & lớp học (`DiemDanh`, `DatCho`, `ViPham`, `BuoiHoc`, `LopHoc`); và (3) Nhóm nhân sự (`HuanLuyenVien`, `NhanVien`).")

    add_h4(doc, "2.3.4.2. Xác định thuộc tính và phương thức của các lớp")
    add_caption_table(doc, "Bảng 2.24: Tóm tắt thuộc tính và phương thức chính của 12 lớp nghiệp vụ")
    add_styled_table(
        doc,
        ["Tên lớp", "Thuộc tính trọng tâm", "Phương thức chính"],
        [
            ["`HoiVien`", "`maHV`, `hoTen`, `sdt`, `maQR`, `trangThai`", "`dangKyGoi()`, `datLop()`, `xemLichSu()`"],
            ["`DangKyGoi`", "`maDK`, `ngayBatDau`, `ngayHetHan`, `soBuoiConLai`, `trangThai`", "`kichHoat()`, `truBuoi()`, `giaHan()`, `baoLuu()`"],
            ["`GoiTap`", "`maGoi`, `tenGoi`, `loaiGoi`, `giaBan`, `soNgayBaoLuuMax`", "`capNhatGia()`, `kiemTraMoBan()`"],
            ["`ThanhToan`", "`maTT`, `soTien`, `hinhThuc`, `ngayTT`, `giamGia`", "`tinhTien()`, `xuatPhieuThu()`"],
            ["`BaoLuu`", "`maBL`, `tuNgay`, `denNgay`, `lyDo`", "`kiemTraHanMuc()`, `ketThucBaoLuu()`"],
            ["`DiemDanh`", "`maDD`, `thoiGianVao`, `thoiGianRa`, `hinhThuc`", "`checkIn()`, `checkOut()`"],
            ["`DatCho`", "`maDat`, `thoiDiemDat`, `thuTuHangCho`, `trangThai`", "`xepHangCho()`, `huyCho()`, `donLenLop()`"],
            ["`ViPham`", "`maVP`, `loaiVP`, `ngayVP`, `biKhoaDenNgay`", "`demViPhamThang()`, `khoaDatLop()`, `moKhoaSom()`"],
            ["`BuoiHoc`", "`maBuoi`, `ngayHoc`, `gioBD`, `gioKT`, `siSoToiDa`", "`kiemTraTrungLich()`, `conChoTrong()`"],
            ["`LopHoc`", "`maLop`, `tenLop`, `boMon`, `siSoToiDa`", "`moBuoiHoc()`, `thongKeChuyenCan()`"],
            ["`HuanLuyenVien`", "`maHLV`, `chuyenMon`, `mucHoaHongLop`, `mucHoaHongPT`", "`diemDanhBuoi()`, `tinhHoaHong()`"],
            ["`NhanVien`", "`maNV`, `hoTen`, `chucVu`, `email`", "`dangNhap()`, `xuLyNghiepVu()`"],
        ],
        col_widths_cm=[3.2, 6.2, 6.6],
        font_size=10.0,
    )

    add_h4(doc, "2.3.4.3. Xác định mối quan hệ giữa các lớp")
    add_bullet(doc, "**Kết hợp (Association):** `HoiVien (1) — (0..*) DangKyGoi`; `DangKyGoi (0..*) — (1) GoiTap`; `DangKyGoi (1) — (1..*) ThanhToan`; `BuoiHoc (1) — (0..*) DatCho`; `LopHoc (1) — (0..*) BuoiHoc`.")
    add_bullet(doc, "**Phát sinh điều kiện:** `DatCho (1) — (0..1) ViPham` khi hủy muộn hoặc vắng không báo; `DangKyGoi (1) — (0..*) BaoLuu` khi tạm nghỉ có lý do.")
    add_bullet(doc, "**Kế thừa (Generalization):** `HuanLuyenVien` kế thừa `NhanVien` nhằm tái sử dụng thông tin nhân sự và cơ chế đăng nhập phân quyền.")

    add_h4(doc, "2.3.4.4. Xây dựng biểu đồ lớp")
    add_figure(doc, DIAG_DIR / "hinh_2_15_class_diagram.png", "Hình 2.15: Biểu đồ lớp (Class Diagram) – Hệ thống quản lý phòng gym FitCore", width_cm=15.9)

    add_h3(doc, "2.3.5. Biểu đồ trạng thái của gói tập")
    add_para(doc, "Gói tập hội viên là đối tượng có vòng đời biến đổi liên tục nên việc mô hình hóa bằng biểu đồ trạng thái (State Machine Diagram) {{ref:10}} giúp bảo đảm hệ thống không bao giờ cho phép thao tác trái quy định (ví dụ check-in khi đang bảo lưu hoặc gia hạn giảm giá sớm khi gói đã hết hạn).")
    add_figure(doc, DIAG_DIR / "hinh_2_16_state_goitap.png", "Hình 2.16: Biểu đồ trạng thái (State Machine) – Vòng đời gói tập hội viên", width_cm=15.6)

    add_caption_table(doc, "Bảng 2.25: Bảng chuyển đổi trạng thái vòng đời gói tập")
    add_styled_table(
        doc,
        ["Trạng thái hiện tại", "Sự kiện kích hoạt", "Điều kiện bảo vệ", "Trạng thái đích"],
        [
            ["*(Bắt đầu)*", "Lễ tân lập đơn đăng ký", "Chọn gói đang mở bán", "Chưa kích hoạt"],
            ["Chưa kích hoạt", "Hoàn tất thanh toán & đến ngày BĐ", "Đã thu đủ phí", "Đang hoạt động"],
            ["Chưa kích hoạt", "Hủy trước ngày bắt đầu", "Chưa phát sinh check-in", "*(Kết thúc / Đã hủy)*"],
            ["Đang hoạt động", "Yêu cầu bảo lưu gói", "Số ngày BL còn lại ≥ số ngày xin", "Bảo lưu"],
            ["Bảo lưu", "Mở lại / Hết hạn bảo lưu", "Tự dời ngày hết hạn cũ + N ngày", "Đang hoạt động"],
            ["Đang hoạt động", "Quá ngày kết thúc / Buổi = 0", "Tự động kiểm tra hằng ngày", "Hết hạn"],
            ["Đang hoạt động", "Gia hạn trước hạn", "Cộng dồn hạn cũ, giảm giá 5%", "Đã gia hạn → Đang hoạt động"],
            ["Hết hạn", "Gia hạn trễ hạn", "Tính hạn mới từ ngày đóng tiền", "Đã gia hạn → Đang hoạt động"],
            ["Đang hoạt động", "Nâng cấp gói cao hơn", "Thu bù phần chênh lệch", "Đã nâng cấp"],
            ["Đang hoạt động", "Chuyển nhượng sang HV mới", "Thu phí 200.000đ/lần", "Đã chuyển nhượng"],
        ],
        col_widths_cm=[3.4, 4.3, 4.6, 3.7],
        font_size=10.0,
    )

    # ============================================================
    # 2.4. THIẾT KẾ CƠ SỞ DỮ LIỆU
    # ============================================================
    add_h2(doc, "2.4. Thiết kế cơ sở dữ liệu")

    add_h3(doc, "2.4.1. Chuyển đổi mô hình thực thể – liên kết sang mô hình dữ liệu quan hệ")
    add_para(doc, "Áp dụng quy tắc ánh xạ chuẩn từ ERD sang lược đồ quan hệ {{ref:12}}: (1) mỗi thực thể mạnh thành một bảng giữ nguyên khóa chính PK; (2) với quan hệ 1–n, đặt khóa chính bên “1” làm khóa ngoại FK ở bên “n”; (3) với quan hệ n–m (như `HOI_VIEN` đặt `BUOI_HOC`), sử dụng bảng trung gian (`DAT_CHO`) chứa cả hai khóa ngoại. Thu được **16 bảng nghiệp vụ và 1 bảng tham số động** như sau (khóa chính được **in đậm và gạch đầu PK**, khóa ngoại ghi chú *FK*):")

    schemas = [
        "**HOI_VIEN** (**`ma_hv`**, `ho_ten`, `sdt`, `ngay_sinh`, `muc_tieu`, `ma_qr`, `trang_thai`, `so_lan_vp`)",
        "**GOI_TAP** (**`ma_goi`**, `ten_goi`, `loai_goi`, `gia_ban`, `so_ngay`, `so_buoi`, `bao_luu_max`, `dang_mo_ban`)",
        "**DANG_KY_GOI** (**`ma_dk`**, *`ma_hv`*, *`ma_goi`*, `ngay_bd`, `ngay_kt`, `so_buoi_con`, `trang_thai`)",
        "**THANH_TOAN** (**`ma_tt`**, *`ma_dk`*, *`ma_nv`*, `so_tien`, `hinh_thuc`, `giam_gia`, `loai_phieu`, `ngay_tt`)",
        "**BAO_LUU** (**`ma_bl`**, *`ma_dk`*, `tu_ngay`, `den_ngay`, `so_ngay_bl`, `ly_do`, `trang_thai`)",
        "**CHUYEN_NHUONG** (**`ma_cn`**, *`ma_dk_cu`*, *`ma_hv_nhan`*, `loai_gd`, `phi_thu`, `ngay_gd`, *`ma_nv_xu_ly`*)",
        "**LOP_HOC** (**`ma_lop`**, `ten_lop`, `bo_mon`, *`ma_hlv_chinh`*, `si_so_max`, `thoi_luong`)",
        "**PHONG_TAP** (**`ma_phong`**, `ten_phong`, `khu_vuc`, `suc_chua`, `trang_thai`)",
        "**BUOI_HOC** (**`ma_buoi`**, *`ma_lop`*, *`ma_phong`*, *`ma_hlv`*, `ngay_hoc`, `gio_bd`, `gio_kt`, `trang_thai`)",
        "**DAT_CHO** (**`ma_dat`**, *`ma_hv`*, *`ma_buoi`*, `luc_dat`, `stt_hang_cho`, `trang_thai`)",
        "**DIEM_DANH** (**`ma_dd`**, *`ma_hv`*, *`ma_dk`*, `gio_vao`, `gio_ra`, `hinh_thuc`)",
        "**VI_PHAM** (**`ma_vp`**, *`ma_hv`*, *`ma_dat`*, `loai_vp`, `ngay_vp`, `khoa_den_ngay`, `ghi_chu`)",
        "**NHAN_VIEN** (**`ma_nv`**, `ho_ten`, `sdt`, `email`, `chuc_vu`, `ngay_vao`, `trang_thai`)",
        "**HUAN_LUYEN_VIEN** (**`ma_hlv`**, *`ma_nv`*, `chuyen_mon`, `hh_lop`, `hh_pt`, `chi_tieu_thang`)",
        "**BUOI_PT** (**`ma_pt`**, *`ma_hlv`*, *`ma_hv`*, *`ma_dk`*, `ngay_gio`, `trang_thai`)",
        "**TAI_KHOAN** (**`ma_tk`**, `ten_dn`, `mat_khau_hash`, `vai_tro`, *`ma_nv`*, *`ma_hv`*, `trang_thai`)",
        "**THAM_SO** (**`ten_tham_so`**, `gia_tri`, `don_vi`, `mo_ta`)",
    ]
    for s in schemas:
        add_bullet(doc, s, indent_cm=0.7, space_after=1.8, size_pt=11.0, marker="▪ ")

    add_h3(doc, "2.4.2. Chuẩn hóa cơ sở dữ liệu (1NF → 2NF → 3NF)")
    add_para(doc, "Chuẩn hóa nhằm loại bỏ dư thừa dữ liệu và tránh các dị thường khi thêm, sửa, xóa {{ref:11}}. Minh họa trực tiếp trên phiếu đăng ký gói tập ban đầu của FitCore Gym:")
    add_bullet(doc, "**Dạng chưa chuẩn (0NF):** Một bảng Excel duy nhất chứa `ma_hv, ho_ten, sdt, ds_goi_da_mua(ten_goi, gia_ban, ngay_bd, ngay_kt, ten_hlv, muc_hh)`. Cột `ds_goi_da_mua` chứa nhiều giá trị lặp → rất khó lọc khách sắp hết hạn và dễ sai khi sửa giá gói.")
    add_bullet(doc, "**Chuyển lên 1NF (giá trị nguyên tử):** Tách mỗi gói tập mà hội viên mua thành một dòng riêng biệt; không còn nhóm thuộc tính lặp trong cùng một ô.")
    add_bullet(doc, "**Chuyển lên 2NF (loại phụ thuộc hàm một phần):** Với khóa ghép `(ma_hv, ma_goi, ngay_bd)`, các thông tin như `ho_ten, sdt` chỉ phụ thuộc `ma_hv`, còn `ten_goi, gia_ban` chỉ phụ thuộc `ma_goi`. Tách riêng bảng `HOI_VIEN`, `GOI_TAP` và `DANG_KY_GOI` (tạo khóa thay thế `ma_dk`).")
    add_bullet(doc, "**Chuyển lên 3NF (loại phụ thuộc bắc cầu):** Trong bảng `BUOI_HOC`, thông tin `suc_chua` phụ thuộc `ma_phong` chứ không phụ thuộc trực tiếp `ma_buoi`; tương tự `chuyen_mon, hh_pt` phụ thuộc `ma_hlv`. Tách riêng `PHONG_TAP`, `LOP_HOC`, `HUAN_LUYEN_VIEN` để toàn bộ 16 bảng đều đạt chuẩn **3NF**.")

    add_h3(doc, "2.4.3. Sơ đồ cơ sở dữ liệu")
    add_para(doc, "Hình 2.17 thể hiện sơ đồ cơ sở dữ liệu quan hệ hoàn chỉnh (3NF) kèm kiểu dữ liệu gợi ý, khóa chính (PK), khóa ngoại (FK) và ràng buộc duy nhất (UQ).")
    add_figure(doc, DIAG_DIR / "hinh_2_17_db_schema.png", "Hình 2.17: Sơ đồ cơ sở dữ liệu quan hệ – FitCore Gym & Fitness (chuẩn 3NF)", width_cm=15.9)

    add_h3(doc, "2.4.4. Đặc tả cấu trúc các bảng dữ liệu")
    add_para(doc, "Cấu trúc chi tiết của toàn bộ 16 bảng nghiệp vụ và bảng cấu hình động `THAM_SO` được đặc tả theo định dạng thống nhất dưới đây {{ref:12}}:")

    _add_db_table_spec(doc, "Bảng 1: HOI_VIEN (Hồ sơ hội viên)", [
        ["1", "**ma_hv**", "VARCHAR(12)", "PK, NOT NULL", "Tự sinh", "Mã định danh hội viên (VD: HV0042)"],
        ["2", "ho_ten", "NVARCHAR(100)", "NOT NULL", "", "Họ và tên đầy đủ"],
        ["3", "sdt", "VARCHAR(15)", "UNIQUE, NOT NULL", "", "Số điện thoại liên hệ"],
        ["4", "ngay_sinh", "DATE", "NULL", "", "Ngày tháng năm sinh"],
        ["5", "muc_tieu", "NVARCHAR(120)", "NULL", "", "Giảm mỡ / Tăng cơ / Sức khỏe"],
        ["6", "ma_qr", "VARCHAR(40)", "UNIQUE, NOT NULL", "Tự sinh", "Chuỗi định danh quét QR check-in"],
        ["7", "trang_thai", "VARCHAR(20)", "NOT NULL", "'HOAT_DONG'", "HOAT_DONG / KHOA"],
        ["8", "so_lan_vp", "INT", "CHECK >= 0", "0", "Bộ đếm vi phạm tháng hiện tại"],
    ])
    _add_db_table_spec(doc, "Bảng 2: GOI_TAP (Danh mục gói tập)", [
        ["1", "**ma_goi**", "VARCHAR(12)", "PK, NOT NULL", "", "Mã gói (VD: GT03)"],
        ["2", "ten_goi", "NVARCHAR(80)", "NOT NULL", "", "Tên hiển thị của gói tập"],
        ["3", "loai_goi", "VARCHAR(20)", "NOT NULL", "", "THOI_HAN / THEO_BUOI / PT"],
        ["4", "gia_ban", "DECIMAL(12,0)", "CHECK > 0", "", "Giá niêm yết (VNĐ)"],
        ["5", "so_ngay", "INT", "CHECK > 0", "30", "Thời hạn sử dụng tối đa (ngày)"],
        ["6", "so_buoi", "INT", "NULL", "NULL", "Tổng số buổi (nếu gói buổi/PT)"],
        ["7", "bao_luu_max", "INT", "CHECK >= 0", "0", "Số ngày bảo lưu tối đa của gói"],
        ["8", "dang_mo_ban", "BIT", "NOT NULL", "1", "1: Đang bán, 0: Ngưng bán"],
    ])
    _add_db_table_spec(doc, "Bảng 3: DANG_KY_GOI (Các gói tập hội viên sở hữu)", [
        ["1", "**ma_dk**", "VARCHAR(14)", "PK, NOT NULL", "Tự sinh", "Mã lượt đăng ký gói"],
        ["2", "*ma_hv*", "VARCHAR(12)", "FK → HOI_VIEN", "", "Chủ sở hữu gói (quan hệ 1–n)"],
        ["3", "*ma_goi*", "VARCHAR(12)", "FK → GOI_TAP", "", "Loại gói tập đã đăng ký"],
        ["4", "ngay_bd", "DATE", "NOT NULL", "", "Ngày bắt đầu hiệu lực"],
        ["5", "ngay_kt", "DATE", "CHECK >= ngay_bd", "", "Ngày hết hạn (tự dời khi bảo lưu)"],
        ["6", "so_buoi_con", "INT", "CHECK >= 0", "NULL", "Số buổi còn lại (gói buổi/PT)"],
        ["7", "trang_thai", "VARCHAR(20)", "NOT NULL", "'CHUA_KICH_HOAT'", "CHUA_KH / HOAT_DONG / BAO_LUU / HET_HAN"],
    ])
    _add_db_table_spec(doc, "Bảng 4: THANH_TOAN (Phiếu thu & chứng từ)", [
        ["1", "**ma_tt**", "VARCHAR(14)", "PK, NOT NULL", "Tự sinh", "Mã phiếu thu"],
        ["2", "*ma_dk*", "VARCHAR(14)", "FK → DANG_KY_GOI", "", "Lượt đăng ký gói liên quan"],
        ["3", "*ma_nv*", "VARCHAR(12)", "FK → NHAN_VIEN", "", "Nhân viên lễ tân thu tiền"],
        ["4", "so_tien", "DECIMAL(12,0)", "CHECK >= 0", "", "Số tiền thực thu (VNĐ)"],
        ["5", "giam_gia", "DECIMAL(12,0)", "CHECK >= 0", "0", "Tiền chiết khấu / giảm sớm"],
        ["6", "hinh_thuc", "VARCHAR(20)", "NOT NULL", "", "TIEN_MAT / CHUYEN_KHOAN / POS"],
        ["7", "loai_phieu", "VARCHAR(20)", "NOT NULL", "'DANG_KY'", "DANG_KY / GIA_HAN / NANG_CAP / PHI_CN"],
        ["8", "ngay_tt", "DATETIME", "NOT NULL", "NOW()", "Thời điểm thanh toán"],
    ])
    _add_db_table_spec(doc, "Bảng 5: BAO_LUU (Lịch sử bảo lưu gói tập)", [
        ["1", "**ma_bl**", "VARCHAR(14)", "PK, NOT NULL", "Tự sinh", "Mã phiếu bảo lưu"],
        ["2", "*ma_dk*", "VARCHAR(14)", "FK → DANG_KY_GOI", "", "Gói tập xin tạm dừng"],
        ["3", "tu_ngay", "DATE", "NOT NULL", "", "Ngày bắt đầu bảo lưu"],
        ["4", "den_ngay", "DATE", "CHECK >= tu_ngay", "", "Ngày kết thúc bảo lưu"],
        ["5", "so_ngay_bl", "INT", "CHECK > 0", "", "Số ngày dời hạn tương ứng"],
        ["6", "ly_do", "NVARCHAR(200)", "NOT NULL", "", "Lý do tạm nghỉ (bắt buộc)"],
        ["7", "trang_thai", "VARCHAR(20)", "NOT NULL", "'CHO_DUYET'", "CHO_DUYET / DA_DUYET / HOAN_TAT"],
    ])
    _add_db_table_spec(doc, "Bảng 6: CHUYEN_NHUONG (Chuyển nhượng & Nâng cấp)", [
        ["1", "**ma_cn**", "VARCHAR(14)", "PK, NOT NULL", "Tự sinh", "Mã giao dịch"],
        ["2", "*ma_dk_cu*", "VARCHAR(14)", "FK → DANG_KY_GOI", "", "Gói gốc cần chuyển/nâng cấp"],
        ["3", "*ma_hv_nhan*", "VARCHAR(12)", "FK → HOI_VIEN", "NULL", "Hội viên nhận (nếu chuyển nhượng)"],
        ["4", "loai_gd", "VARCHAR(15)", "NOT NULL", "", "CHUYEN_NHUONG / NANG_CAP"],
        ["5", "phi_thu", "DECIMAL(12,0)", "CHECK >= 0", "0", "Phí CN (200k) hoặc chênh lệch"],
        ["6", "*ma_nv_xu_ly*", "VARCHAR(12)", "FK → NHAN_VIEN", "", "Lễ tân xác nhận giao dịch"],
        ["7", "ngay_gd", "DATETIME", "NOT NULL", "NOW()", "Ngày giờ lập biên bản"],
    ])
    _add_db_table_spec(doc, "Bảng 7: LOP_HOC (Danh mục lớp tập nhóm)", [
        ["1", "**ma_lop**", "VARCHAR(12)", "PK, NOT NULL", "", "Mã lớp (VD: LH_ZUMBA)"],
        ["2", "ten_lop", "NVARCHAR(80)", "NOT NULL", "", "Tên lớp học"],
        ["3", "bo_mon", "VARCHAR(30)", "NOT NULL", "", "Zumba / Boxing / Yoga / Cycling"],
        ["4", "*ma_hlv_chinh*", "VARCHAR(12)", "FK → HUAN_LUYEN_VIEN", "", "HLV phụ trách chính"],
        ["5", "si_so_max", "INT", "CHECK > 0", "20", "Số học viên tối đa mỗi buổi"],
        ["6", "thoi_luong", "INT", "CHECK > 0", "60", "Thời lượng chuẩn (phút)"],
    ])
    _add_db_table_spec(doc, "Bảng 8: PHONG_TAP (Danh mục không gian phòng học)", [
        ["1", "**ma_phong**", "VARCHAR(12)", "PK, NOT NULL", "", "Mã phòng (STUDIO_A, SPIN…)"],
        ["2", "ten_phong", "NVARCHAR(60)", "NOT NULL", "", "Tên phòng tập"],
        ["3", "khu_vuc", "NVARCHAR(50)", "NULL", "", "Tầng 1 / Tầng 2 / Khu PT"],
        ["4", "suc_chua", "INT", "CHECK > 0", "", "Sức chứa tối đa của phòng"],
        ["5", "trang_thai", "VARCHAR(20)", "NOT NULL", "'SAN_SANG'", "SAN_SANG / BAO_TRI"],
    ])
    _add_db_table_spec(doc, "Bảng 9: BUOI_HOC (Lịch từng buổi học cụ thể)", [
        ["1", "**ma_buoi**", "VARCHAR(14)", "PK, NOT NULL", "Tự sinh", "Mã buổi học cụ thể"],
        ["2", "*ma_lop*", "VARCHAR(12)", "FK → LOP_HOC", "", "Thuộc lớp danh mục nào"],
        ["3", "*ma_phong*", "VARCHAR(12)", "FK → PHONG_TAP", "", "Phòng tổ chức (chống trùng)"],
        ["4", "*ma_hlv*", "VARCHAR(12)", "FK → HUAN_LUYEN_VIEN", "", "HLV đứng lớp (chống trùng)"],
        ["5", "ngay_hoc", "DATE", "NOT NULL", "", "Ngày diễn ra buổi học"],
        ["6", "gio_bd / gio_kt", "TIME", "gio_kt > gio_bd", "", "Khung giờ bắt đầu & kết thúc"],
        ["7", "trang_thai", "VARCHAR(20)", "NOT NULL", "'MO'", "MO / DA_HUY / HOAN_THANH"],
    ])
    _add_db_table_spec(doc, "Bảng 10: DAT_CHO (Đặt lớp & Hàng chờ tự động)", [
        ["1", "**ma_dat**", "VARCHAR(14)", "PK, NOT NULL", "Tự sinh", "Mã lượt đặt chỗ"],
        ["2", "*ma_hv*", "VARCHAR(12)", "FK → HOI_VIEN", "", "Hội viên đặt chỗ"],
        ["3", "*ma_buoi*", "VARCHAR(14)", "FK → BUOI_HOC", "", "Buổi học được đặt"],
        ["4", "luc_dat", "DATETIME", "NOT NULL", "NOW()", "Mốc xếp ưu tiên hàng chờ"],
        ["5", "stt_hang_cho", "INT", "NULL", "NULL", "Thứ tự chờ khi lớp đã đầy"],
        ["6", "trang_thai", "VARCHAR(20)", "NOT NULL", "'DA_DAT'", "DA_DAT / HANG_CHO / DA_HUY / VANG / CO_MAT"],
    ])
    _add_db_table_spec(doc, "Bảng 11: DIEM_DANH (Nhật ký Check-in / Check-out)", [
        ["1", "**ma_dd**", "VARCHAR(16)", "PK, NOT NULL", "Tự sinh", "Mã lượt điểm danh"],
        ["2", "*ma_hv*", "VARCHAR(12)", "FK → HOI_VIEN", "", "Hội viên vào tập"],
        ["3", "*ma_dk*", "VARCHAR(14)", "FK → DANG_KY_GOI", "", "Gói tập cụ thể được dùng"],
        ["4", "gio_vao", "DATETIME", "NOT NULL", "NOW()", "Thời điểm check-in"],
        ["5", "gio_ra", "DATETIME", "NULL", "NULL", "Thời điểm check-out"],
        ["6", "hinh_thuc", "VARCHAR(15)", "NOT NULL", "'QR'", "QR / THE_TU / THU_CONG"],
    ])
    _add_db_table_spec(doc, "Bảng 12: VI_PHAM (Hủy muộn, vắng không báo & khóa đặt lớp)", [
        ["1", "**ma_vp**", "VARCHAR(14)", "PK, NOT NULL", "Tự sinh", "Mã bản ghi vi phạm"],
        ["2", "*ma_hv*", "VARCHAR(12)", "FK → HOI_VIEN", "", "Hội viên vi phạm"],
        ["3", "*ma_dat*", "VARCHAR(14)", "FK → DAT_CHO", "NULL", "Buổi đặt chỗ phát sinh vi phạm"],
        ["4", "loai_vp", "VARCHAR(25)", "NOT NULL", "", "HUY_MUON / VANG_KHONG_BAO"],
        ["5", "ngay_vp", "DATE", "NOT NULL", "TODAY()", "Ngày ghi nhận"],
        ["6", "khoa_den_ngay", "DATE", "NULL", "NULL", "Khóa đặt lớp đến ngày (nếu ≥3 lần)"],
        ["7", "ghi_chu", "NVARCHAR(200)", "NULL", "", "Lý do / ghi chú mở khóa sớm"],
    ])
    _add_db_table_spec(doc, "Bảng 13: NHAN_VIEN (Hồ sơ nhân sự)", [
        ["1", "**ma_nv**", "VARCHAR(12)", "PK, NOT NULL", "", "Mã nhân viên"],
        ["2", "ho_ten", "NVARCHAR(100)", "NOT NULL", "", "Họ và tên nhân viên"],
        ["3", "sdt", "VARCHAR(15)", "UNIQUE, NOT NULL", "", "Số điện thoại"],
        ["4", "email", "VARCHAR(80)", "NULL", "", "Email công việc"],
        ["5", "chuc_vu", "NVARCHAR(40)", "NOT NULL", "", "Quản lý / Lễ tân / HLV"],
        ["6", "ngay_vao", "DATE", "NOT NULL", "", "Ngày bắt đầu làm việc"],
        ["7", "trang_thai", "VARCHAR(20)", "NOT NULL", "'DANG_LAM'", "DANG_LAM / DA_NGHI"],
    ])
    _add_db_table_spec(doc, "Bảng 14: HUAN_LUYEN_VIEN (Chuyên môn & Hoa hồng HLV)", [
        ["1", "**ma_hlv**", "VARCHAR(12)", "PK, NOT NULL", "", "Mã huấn luyện viên"],
        ["2", "*ma_nv*", "VARCHAR(12)", "FK, UNIQUE", "", "Liên kết 1–0..1 với NHAN_VIEN"],
        ["3", "chuyen_mon", "NVARCHAR(80)", "NOT NULL", "", "Boxing, Zumba, Yoga, PT…"],
        ["4", "hh_lop", "DECIMAL(10,0)", "CHECK >= 0", "220000", "Thù lao mỗi buổi lớp nhóm"],
        ["5", "hh_pt", "DECIMAL(5,2)", "CHECK 0..100", "12.00", "Tỷ lệ % hoa hồng doanh số PT"],
        ["6", "chi_tieu_thang", "DECIMAL(12,0)", "CHECK >= 0", "25000000", "Chỉ tiêu doanh số xét thưởng KPI"],
    ])
    _add_db_table_spec(doc, "Bảng 15: BUOI_PT (Lịch dạy kèm cá nhân PT 1-1)", [
        ["1", "**ma_pt**", "VARCHAR(14)", "PK, NOT NULL", "Tự sinh", "Mã buổi PT"],
        ["2", "*ma_hlv*", "VARCHAR(12)", "FK → HUAN_LUYEN_VIEN", "", "HLV dạy kèm"],
        ["3", "*ma_hv*", "VARCHAR(12)", "FK → HOI_VIEN", "", "Hội viên tập PT"],
        ["4", "*ma_dk*", "VARCHAR(14)", "FK → DANG_KY_GOI", "", "Gói PT bị trừ buổi"],
        ["5", "ngay_gio", "DATETIME", "NOT NULL", "", "Thời điểm buổi tập 1-1"],
        ["6", "trang_thai", "VARCHAR(20)", "NOT NULL", "'DA_LEN_LICH'", "DA_LEN_LICH / HOAN_THANH / VANG / HUY"],
    ])
    _add_db_table_spec(doc, "Bảng 16: TAI_KHOAN (Tài khoản đăng nhập & Vai trò RBAC)", [
        ["1", "**ma_tk**", "VARCHAR(12)", "PK, NOT NULL", "Tự sinh", "Mã tài khoản"],
        ["2", "ten_dn", "VARCHAR(50)", "UNIQUE, NOT NULL", "", "Tên đăng nhập"],
        ["3", "mat_khau_hash", "CHAR(60)", "NOT NULL", "", "Mật khẩu đã băm an toàn (bcrypt)"],
        ["4", "vai_tro", "VARCHAR(20)", "NOT NULL", "", "QUAN_LY / LE_TAN / HLV / HOI_VIEN"],
        ["5", "*ma_nv*", "VARCHAR(12)", "FK, NULL", "NULL", "Gắn nếu là tài khoản nhân viên"],
        ["6", "*ma_hv*", "VARCHAR(12)", "FK, NULL", "NULL", "Gắn nếu là tài khoản hội viên"],
        ["7", "trang_thai", "VARCHAR(20)", "NOT NULL", "'HOAT_DONG'", "HOAT_DONG / KHOA"],
    ])
    _add_db_table_spec(doc, "Bảng phụ: THAM_SO (Cấu hình quy tắc nghiệp vụ động)", [
        ["1", "**ten_tham_so**", "VARCHAR(40)", "PK, NOT NULL", "", "Tên khóa cấu hình"],
        ["2", "gia_tri", "VARCHAR(50)", "NOT NULL", "", "Giá trị áp dụng hiện hành"],
        ["3", "don_vi", "NVARCHAR(20)", "NULL", "", "giờ / ngày / % / VNĐ / lần"],
        ["4", "mo_ta", "NVARCHAR(120)", "NULL", "", "Giải thích ý nghĩa nghiệp vụ"],
    ])
    add_caption_table(doc, "Bảng 2.26: Giá trị khởi tạo mặc định trong bảng THAM_SO")
    add_styled_table(
        doc,
        ["ten_tham_so", "gia_tri", "don_vi", "Ý nghĩa nghiệp vụ"],
        [
            ["`GIO_HUY_MUON_TOI_THIEU`", "4", "giờ", "Hủy lớp dưới 4 tiếng trước giờ học tính là hủy muộn"],
            ["`NGUONG_VI_PHAM_THANG`", "3", "lần", "Số lần vi phạm tối đa trong tháng trước khi bị khóa"],
            ["`SO_NGAY_KHOA_DAT_LOP`", "7", "ngày", "Thời gian tạm khóa quyền đặt lớp khi vượt ngưỡng"],
            ["`TY_LE_GIAM_GIA_HAN_SOM`", "5", "%", "Mức giảm giá khi hội viên gia hạn trước ngày hết hạn cũ"],
            ["`PHI_CHUYEN_NHUONG_GOI`", "200000", "VNĐ", "Phí cố định mỗi lần chuyển nhượng gói sang người khác"],
            ["`PHUT_CHONG_QUET_TRUNG`", "2", "phút", "Khoảng chặn quét QR trùng để không trừ nhầm 2 buổi"],
        ],
        col_widths_cm=[5.2, 2.0, 1.8, 7.0],
        font_size=10.0,
        center_cols=[1, 2],
    )

    add_h3(doc, "2.4.5. Các ràng buộc toàn vẹn dữ liệu")
    add_para(doc, "Bên cạnh các ràng buộc khóa chính (`PK`), khóa ngoại (`FK`), duy nhất (`UNIQUE`) và miền giá trị (`CHECK`) {{ref:13}}, hệ thống áp dụng thêm **6 ràng buộc toàn vẹn liên bảng trọng yếu** để giữ dữ liệu luôn chính xác tuyệt đối:")
    add_caption_table(doc, "Bảng 2.27: Đặc tả các ràng buộc toàn vẹn nghiệp vụ trọng yếu")
    add_styled_table(
        doc,
        ["Mã RB", "Tên ràng buộc", "Phạm vi bảng", "Quy tắc kiểm tra khi ghi dữ liệu"],
        [
            ["RB-01", "Không check-in khi bảo lưu/hết hạn", "DIEM_DANH, DANG_KY_GOI", "Chỉ cho phép ghi `DIEM_DANH` khi `DANG_KY_GOI.trang_thai = 'HOAT_DONG'` và `gio_vao` nằm trong `[ngay_bd, ngay_kt]`."],
            ["RB-02", "Trừ buổi không âm", "DANG_KY_GOI", "Gói `THEO_BUOI`/`PT` khi check-in phải có `so_buoi_con >= 1`; trừ xong nếu bằng 0 chuyển sang `HET_HAN`."],
            ["RB-03", "Tổng ngày bảo lưu ≤ hạn mức", "BAO_LUU, DANG_KY_GOI, GOI_TAP", "Tổng `so_ngay_bl` đã duyệt của 1 `ma_dk` không được vượt quá `GOI_TAP.bao_luu_max`."],
            ["RB-04", "Chống trùng lịch phòng & HLV", "BUOI_HOC, BUOI_PT", "Hai buổi có cùng `ma_phong` hoặc cùng `ma_hlv` trong cùng ngày không được có khoảng giờ `[gio_bd, gio_kt]` giao nhau."],
            ["RB-05", "Sĩ số lớp & không đặt trùng", "DAT_CHO, BUOI_HOC, LOP_HOC", "Mỗi cặp `(ma_hv, ma_buoi)` chỉ có 1 bản ghi đang hoạt động; số bản ghi `DA_DAT` ≤ `si_so_max`."],
            ["RB-06", "Khóa đặt lớp khi vượt vi phạm", "DAT_CHO, VI_PHAM", "Từ chối tạo `DAT_CHO` mới nếu tồn tại bản ghi `VI_PHAM` có `khoa_den_ngay >= TODAY()`."],
        ],
        col_widths_cm=[1.5, 4.0, 3.8, 6.7],
        font_size=10.0,
        center_cols=[0],
    )

    # ============================================================
    # 2.5. THIẾT KẾ GIAO DIỆN MÀN HÌNH (12 MOCKUPS)
    # ============================================================
    add_h2(doc, "2.5. Thiết kế giao diện màn hình")
    add_para(doc, "Bộ 12 màn hình Web App cho **FitCore Gym & Fitness** được thiết kế đồng nhất theo ngôn ngữ hiện đại: thanh điều hướng bên trái màu **xanh rừng đậm (`#012d1d`)**, nền làm việc trắng sáng sạch sẽ, tiêu đề bảng xanh bạc hà (`#e8f5ee`) và nút thao tác chính màu xanh ngọc (`#059669`). Cách bố trí này áp dụng trực tiếp các nguyên tắc trải nghiệm người dùng phổ quát {{ref:15}} — rõ trạng thái hệ thống, nhất quán vị trí nút bấm, màu sắc cảnh báo trực quan và hạn chế tối đa thao tác thừa.")
    add_para(doc, "Mỗi màn hình dưới đây đi kèm hình minh họa có **số chú thích tròn `(1), (2), ...`** và bảng **Danh sách các biến cố & thao tác** tương ứng để đội ngũ phát triển có thể triển khai đúng ngay từng thành phần.")

    screens = [
        ("2.5.1. Giao diện đăng nhập", "Màn hình cổng vào chung cho cả 4 vai trò, tách rõ khu vực đăng nhập nội bộ (*Quản lý / Lễ tân*) và cổng tra cứu (*HLV / Hội viên*) để hạn chế nhầm lẫn khi sử dụng.", "ui_2_5_1_dang_nhap.png", "Hình 2.18: Thiết kế giao diện Đăng nhập hệ thống", [
            ["1", "Chọn cổng truy cập", "Chuyển giữa cổng *Quản lý / Lễ tân* và *HLV / Hội viên*."],
            ["2", "Ô Tên đăng nhập / SĐT", "Nhập tên tài khoản hoặc số điện thoại đã đăng ký."],
            ["3", "Ô Mật khẩu + nút Hiện", "Nhập mật khẩu (mặc định ẩn ký tự); bấm *Hiện* để kiểm tra."],
            ["4", "Liên kết Quên mật khẩu?", "Gửi yêu cầu đặt lại mật khẩu qua quản lý / xác thực."],
            ["5", "Nút Đăng nhập vào hệ thống", "Xác thực tài khoản, nạp đúng menu theo vai trò RBAC."],
            ["6", "Thông báo bảo mật phiên", "Tự động đăng xuất sau 30 phút không thao tác."],
        ]),
        ("2.5.2. Giao diện trang chủ", "Bảng điều khiển tổng quan mở ra ngay sau khi Quản lý đăng nhập, giúp nắm nhanh doanh thu, lượng khách đang tập trong phòng, lớp sắp bắt đầu và các cảnh báo cần xử lý trong ngày.", "ui_2_5_2_trang_chu.png", "Hình 2.19: Thiết kế giao diện Trang chủ Tổng quan", [
            ["1", "Thanh điều hướng bên trái", "Chuyển nhanh giữa 11 phân hệ chức năng chính."],
            ["2", "Thẻ KPI doanh thu & hội viên", "Hiển thị doanh thu tháng, tổng hội viên, check-in, gói sắp hết."],
            ["3", "Nhãn trạng thái hệ thống", "Báo ngày hiện tại và tình trạng sẵn sàng đồng bộ."],
            ["4", "Biểu đồ Check-in theo giờ", "Giúp nhận diện khung giờ cao điểm (17h–19h) để bố trí nhân sự."],
            ["5", "Danh sách lớp sắp diễn ra", "Theo dõi sĩ số hiện tại và số lượng đang chờ (hàng chờ)."],
            ["6", "Nhóm nút thao tác nhanh", "Mở thẳng màn Check-in QR, Bán gói mới hoặc Xử lý bảo lưu."],
            ["7", "Liên kết Xem tất cả", "Chuyển sang danh sách chi tiết toàn bộ cảnh báo."],
            ["8", "Thanh ngày hệ thống", "Hiển thị ngày làm việc hiện hành trên tiêu đề."],
        ]),
        ("2.5.3. Giao diện quản lý gói tập", "Dành cho Quản lý thiết lập và điều chỉnh toàn bộ danh mục gói tập (thời hạn, theo buổi, PT 1-1), mức giá bán và hạn mức ngày bảo lưu tối đa.", "ui_2_5_3_quan_ly_goi_tap.png", "Hình 2.20: Thiết kế giao diện Quản lý gói tập", [
            ["1", "Ô tìm kiếm gói tập", "Lọc nhanh theo tên gói hoặc mã gói."],
            ["2", "Bộ lọc loại gói & trạng thái", "Tách riêng gói Thời hạn / Theo buổi / PT và Đang bán / Ngưng bán."],
            ["3", "Nút + Thêm gói tập mới", "Mở biểu mẫu tạo gói mới với hạn mức bảo lưu tương ứng."],
            ["4", "Bảng danh sách gói hiện hành", "Hiển thị giá, thời hạn/buổi, số ngày bảo lưu tối đa, trạng thái."],
            ["5", "Khung chỉnh sửa nhanh", "Tải dữ liệu gói đang chọn để cập nhật trực tiếp."],
            ["6", "Ô cấu hình số ngày & bảo lưu", "Ràng buộc số nguyên không âm theo quy tắc BR-01."],
            ["7", "Nút Lưu thay đổi / Ngưng bán", "Cập nhật thông tin hoặc ẩn gói cũ (không xóa lịch sử đã bán)."],
        ]),
        ("2.5.4. Giao diện quản lý hội viên", "Giúp Lễ tân và Quản lý nắm trọn hồ sơ cá nhân, mã QR check-in và đặc biệt là danh sách **nhiều gói tập đang sở hữu song song** của từng hội viên.", "ui_2_5_4_quan_ly_hoi_vien.png", "Hình 2.21: Thiết kế giao diện Quản lý hội viên", [
            ["1", "Ô tìm kiếm đa tiêu chí", "Tìm nhanh theo mã HV, họ tên hoặc số điện thoại."],
            ["2", "Bộ lọc trạng thái / loại gói", "Lọc nhanh khách sắp hết hạn, đang bảo lưu hoặc có gói PT."],
            ["3", "Nút + Thêm hội viên mới", "Tạo hồ sơ mới và tự động sinh mã QR định danh."],
            ["4", "Danh sách hội viên", "Hiển thị số lượng gói đang sở hữu và trạng thái màu sắc."],
            ["5", "Khung mã QR cá nhân", "Phóng to hoặc in lại thẻ hội viên ngay tại quầy."],
            ["6", "Thẻ gói tập tự do đang dùng", "Hiển thị hiệu lực và số ngày bảo lưu đã sử dụng."],
            ["7", "Thẻ gói PT 1-1 song song", "Hiển thị rõ HLV phụ trách và số buổi PT còn lại."],
            ["8", "Nút Sửa / Lịch sử / In thẻ", "Mở chi tiết lịch sử check-in hoặc cập nhật thông tin."],
        ]),
        ("2.5.5. Giao diện đăng ký gói và thanh toán", "Hỗ trợ Lễ tân hoàn tất bán gói mới chỉ trên một màn hình duy nhất: chọn khách, chọn gói, áp ưu đãi, tự tính hạn và xem trước phiếu thu A5 trước khi in.", "ui_2_5_5_dang_ky_thanh_toan.png", "Hình 2.22: Thiết kế giao diện Đăng ký gói tập và Thanh toán", [
            ["1", "Chọn hội viên", "Tìm nhanh hoặc liên kết hồ sơ mới vừa tạo."],
            ["2", "Chọn ngày bắt đầu kích hoạt", "Mặc định hôm nay; hỗ trợ chọn ngày kích hoạt tương lai."],
            ["3", "Chọn gói tập & tính hạn", "Hệ thống tự động tính ngày hết hạn theo số ngày của gói."],
            ["4", "Ô nhập mã ưu đãi / giảm giá", "Tự khấu trừ tỷ lệ phần trăm hoặc tiền mặt hợp lệ."],
            ["5", "Chọn hình thức thanh toán", "Chuyển khoản QR, Tiền mặt tại quầy hoặc quẹt thẻ POS."],
            ["6", "Nút Xác nhận & Kích hoạt gói", "Lưu đồng thời `DANG_KY_GOI` và `THANH_TOAN` nguyên vẹn."],
            ["7", "Khung xem trước phiếu thu A5", "Hiển thị đầy đủ số HĐ, gói, hạn bảo lưu và chữ ký."],
            ["8", "Nút In phiếu thu / Xuất PDF", "In trực tiếp cho hội viên lưu giữ làm bằng chứng."],
        ]),
        ("2.5.6. Giao diện check-in, check-out và điểm danh", "Màn hình quan trọng nhất vào giờ cao điểm tại quầy lễ tân: quét mã QR nhanh, cảnh báo đỏ gói không hợp lệ và bắt buộc chọn đúng gói khi hội viên có cả gói tự do lẫn PT.", "ui_2_5_6_checkin_diem_danh.png", "Hình 2.23: Thiết kế giao diện Check-in, Check-out và Điểm danh", [
            ["1", "Ô quét mã QR / nhập mã thẻ", "Tự động nhận chuỗi từ máy quét USB hoặc gõ tìm nhanh."],
            ["2", "Nút ✓ Check-in", "Ghi nhận giờ vào và tự trừ 1 buổi nếu dùng gói theo buổi/PT."],
            ["3", "Nút ↩ Check-out", "Cập nhật giờ ra để thống kê chính xác lưu lượng phòng."],
            ["4", "Hồ sơ vừa quét", "Hiển thị ảnh, tên, lịch hẹn hôm nay và số vi phạm tháng."],
            ["5", "Khung chọn gói hợp lệ (1–n)", "Bắt buộc chọn đúng gói (PT hoặc Tự do) tránh trừ nhầm."],
            ["6", "Cảnh báo an toàn tự động", "Gói Bảo lưu / Hết hạn bị tô đỏ và khóa check-in."],
            ["7", "Thống kê đang trong phòng", "Hiển thị số hội viên đang tập theo thời gian thực."],
            ["8", "Bảng nhật ký ra/vào hôm nay", "Ghi rõ giờ vào, giờ ra, gói đã dùng và hình thức quét."],
        ]),
        ("2.5.7. Giao diện gia hạn, bảo lưu, chuyển nhượng gói và đặt chỗ lớp", "Tập trung toàn bộ nghiệp vụ biến động vòng đời gói tập và điều phối hàng chờ lớp nhóm trong 4 tab mạch lạc, giúp lễ tân xử lý nhanh mà không cần chuyển nhiều trang.", "ui_2_5_7_gia_han_bao_luu_dat_cho.png", "Hình 2.24: Thiết kế giao diện Gia hạn, Bảo lưu, Chuyển nhượng và Đặt chỗ lớp", [
            ["1", "Tab Gia hạn gói tập", "Tự phân biệt gia hạn sớm (cộng dồn, −5%) vs. trễ hạn."],
            ["2", "Tab Chuyển nhượng / Nâng cấp", "Tính phí chuyển nhượng 200k hoặc tiền chênh lệch nâng gói."],
            ["3", "Tab Đặt chỗ lớp & Hàng chờ", "Xem sĩ số lớp và danh sách chờ theo thời gian thực."],
            ["4", "Chọn khoảng ngày bảo lưu", "Tự tính số ngày bảo lưu và kiểm tra ≤ hạn mức còn lại."],
            ["5", "Ô lý do bảo lưu (bắt buộc)", "Lưu căn cứ đối soát và tự dời ngày hết hạn mới."],
            ["6", "Nút Xác nhận / In phiếu BL", "Chuyển gói sang *Bảo lưu* (tạm khóa check-in) và in phiếu."],
            ["7", "Danh sách hàng chờ ưu tiên", "Cho phép hệ thống tự đôn hoặc lễ tân hỗ trợ đôn người #1."],
            ["8", "Lịch sử phiếu gần đây", "Theo dõi nhanh các yêu cầu chờ duyệt và đã hoàn tất."],
        ]),
        ("2.5.8. Giao diện quản lý vi phạm", "Giúp Quản lý giám sát tình trạng hủy muộn (<4h), vắng không báo và kiểm soát danh sách hội viên đang bị tạm khóa quyền đặt lớp 7 ngày.", "ui_2_5_8_quan_ly_vi_pham.png", "Hình 2.25: Thiết kế giao diện Quản lý vi phạm", [
            ["1", "Thẻ thống kê vi phạm tháng", "Phân tách số lượt hủy muộn và vắng không báo."],
            ["2", "Thẻ hội viên đang tạm khóa", "Hiển thị nhanh số khách đã chạm ngưỡng ≥3 lần/tháng."],
            ["3", "Bộ lọc loại VP & trạng thái", "Tìm nhanh theo tên khách, mã HV hoặc đang bị khóa."],
            ["4", "Nút Ghi nhận thủ công", "Cho phép bổ sung vi phạm ngoài giờ kèm ghi chú."],
            ["5", "Bảng lịch sử vi phạm chi tiết", "Hiển thị buổi học, số lần tích lũy tháng và ngày mở khóa."],
            ["6", "Nút Mở khóa sớm", "Dành cho Quản lý xử lý trường hợp bất khả kháng có lý do."],
            ["7", "Thanh quy tắc tham chiếu", "Nhắc rõ mốc hủy muộn (<4h) lấy từ bảng `THAM_SO`."],
        ]),
        ("2.5.9. Giao diện tra cứu", "Thiết kế đơn giản, thân thiện để cả Hội viên và Lễ tân đều tra cứu tức thời danh mục gói tập, lịch lớp trống chỗ và lịch sử tập luyện cá nhân.", "ui_2_5_9_tra_cuu.png", "Hình 2.26: Thiết kế giao diện Tra cứu đa tiêu chí", [
            ["1", "Tab Tra cứu gói tập", "Xem giá niêm yết, thời hạn và quyền lợi các gói đang mở."],
            ["2", "Tab Tra cứu lịch lớp học", "Xem khung giờ, phòng tập, HLV và số chỗ còn trống."],
            ["3", "Ô nhập từ khóa tìm kiếm", "Hỗ trợ tìm theo tên lớp, bộ môn hoặc tên HLV."],
            ["4", "Nút ⌕ Tìm kiếm", "Thực thi lọc kết hợp đa tiêu chí (bộ môn + phòng + ngày)."],
            ["5", "Nút ↓ Xuất Excel", "Tải danh sách lịch lớp hoặc lịch sử ra tệp bảng tính."],
            ["6", "Bảng kết quả tra cứu", "Ghi rõ màu trạng thái *Còn chỗ* (xanh) / *Hàng chờ* (vàng)."],
            ["7", "Chú thích đồng bộ thực", "Dữ liệu hiển thị cập nhật ngay khi có lượt đặt/hủy mới."],
        ]),
        ("2.5.10. Giao diện thống kê, báo cáo", "Màn hình dành riêng cho Chủ phòng/Quản lý để theo dõi sức khỏe tài chính, tỷ lệ hội viên gia hạn đúng hạn, lưu lượng tập luyện và bảng hoa hồng HLV.", "ui_2_5_10_thong_ke_bao_cao.png", "Hình 2.27: Thiết kế giao diện Thống kê và Báo cáo", [
            ["1", "Bộ chọn loại báo cáo", "Doanh thu, Tỷ lệ gia hạn, Chuyên cần lớp, Hoa hồng HLV."],
            ["2", "Bộ lọc Từ ngày – Đến ngày", "Tùy chọn kỳ báo cáo theo tuần, tháng, quý hoặc năm."],
            ["3", "Nút Xuất Excel / In PDF", "Xuất báo biểu đẹp chuẩn để lưu trữ hoặc họp giao ban."],
            ["4", "4 thẻ KPI tài chính & vận hành", "Tổng doanh thu, tỷ lệ gia hạn sớm, check-in, tổng hoa hồng."],
            ["5", "Biểu đồ cơ cấu doanh thu", "So sánh tỷ trọng giữa gói Thời hạn, PT 1-1, Theo buổi và Phí."],
            ["6", "Bảng hoa hồng & lương HLV", "Hiển thị rõ buổi lớp, doanh số PT, thưởng KPI, tổng thực nhận."],
            ["7", "Chân trang đối soát", "Tổng hợp số liệu nhất quán từ bảng `THANH_TOAN` và `BUOI_PT`."],
            ["8", "Nút Lọc dữ liệu", "Cập nhật lại toàn bộ thẻ KPI và biểu đồ theo kỳ đã chọn."],
        ]),
        ("2.5.11. Giao diện quản lý tài khoản và phân quyền", "Thực thi kiểm soát truy cập theo vai trò (RBAC) dựa trên nguyên tắc đặc quyền tối thiểu của OWASP {{ref:14}}, bảo vệ dữ liệu tài chính và thông tin cá nhân hội viên.", "ui_2_5_11_tai_khoan_phan_quyen.png", "Hình 2.28: Thiết kế giao diện Quản lý tài khoản và Phân quyền (RBAC)", [
            ["1", "Nút + Tạo tài khoản", "Cấp tài khoản đăng nhập mới gắn với hồ sơ NV hoặc HV."],
            ["2", "Bảng danh sách tài khoản", "Hiển thị tên đăng nhập, họ tên, vai trò và trạng thái Mở/Khóa."],
            ["3", "Nút Đặt lại mật khẩu", "Khôi phục mật khẩu tạm thời khi người dùng quên."],
            ["4", "Nút Khóa / Mở tài khoản", "Thu hồi quyền truy cập ngay khi nhân viên nghỉ việc."],
            ["5", "Bảng ma trận phân quyền RBAC", "Bật/tắt quyền chi tiết theo 4 vai trò (Quản lý/Lễ tân/HLV/HV)."],
            ["6", "Chú giải bảo mật OWASP", "Ẩn hoàn toàn doanh thu & phân quyền khỏi Lễ tân/HLV/HV."],
            ["7", "Nút Lưu cấu hình phân quyền", "Áp dụng ngay thay đổi quyền hạn vào hệ thống."],
        ]),
        ("2.5.12. Giao diện quản lý lớp học và huấn luyện viên", "Màn hình đặc thù của phòng tập giúp xếp thời khóa biểu lớp nhóm theo tuần có cảnh báo **chống trùng lịch phòng/HLV** và quản lý hồ sơ chuyên môn cùng mức hoa hồng HLV.", "ui_2_5_12_lop_hoc_hlv.png", "Hình 2.29: Thiết kế giao diện Quản lý lớp học và Huấn luyện viên", [
            ["1", "Tab Lịch lớp nhóm theo tuần", "Xem toàn cảnh khung giờ Studio A/B, Phòng Spin, Khu PT."],
            ["2", "Tab Hồ sơ HLV & Chấm công", "Chuyển sang danh sách HLV, mức hoa hồng và bảng chấm công."],
            ["3", "Nút + Mở buổi học mới", "Thêm buổi mới kèm kiểm tra tự động chống trùng lịch (BR-08)."],
            ["4", "Lưới thời khóa biểu trực quan", "Mỗi ô hiển thị bộ môn, phòng, HLV và sĩ số hiện tại."],
            ["5", "Nhãn kiểm tra xung đột", "Báo xanh khi không trùng hoặc báo đỏ nếu bị chồng giờ."],
            ["6", "Ghi chú quy tắc tự động", "Nhắc rõ điều kiện khóa trùng lịch HLV và phòng tập."],
            ["7", "Bảng danh sách HLV hoạt động", "Quản lý chuyên môn chính, mức HH lớp, % PT và KPI tháng."],
            ["8", "Cột trạng thái & thao tác HLV", "Cập nhật nhanh tình trạng *Đang dạy / Tạm nghỉ*."],
        ]),
    ]

    for heading, intro, img_name, caption, events in screens:
        add_h3(doc, heading)
        add_para(doc, intro)
        add_figure(doc, UI_DIR / img_name, caption, width_cm=15.8)
        add_caption_table(doc, f"Bảng đặc tả biến cố – {caption.split(':')[0].replace('Hình', 'Màn hình')}")
        add_styled_table(
            doc,
            ["Số", "Thành phần / Điều kiện kích hoạt", "Xử lý tương ứng của hệ thống"],
            events,
            col_widths_cm=[1.2, 5.8, 9.0],
            font_size=10.2,
            center_cols=[0],
        )

    # ============================================================
    # KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN
    # ============================================================
    add_h1(doc, "KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", page_break=True)

    add_h3(doc, "1. Kết quả đạt được")
    add_para(doc, "Qua quá trình khảo sát nghiệp vụ, phân tích yêu cầu và thiết kế hệ thống trong khuôn khổ môn học **Phân tích và Thiết kế Hệ thống Thông tin** {{ref:1}}, đề tài đã hoàn thành trọn vẹn hồ sơ thiết kế cho hệ thống quản lý phòng gym **FitCore Gym & Fitness** với những kết quả cụ thể:")
    add_bullet(doc, "**Chuẩn hóa đầy đủ bài toán và quy tắc nghiệp vụ:** Hệ thống hóa 6 quy trình vận hành thực tế theo hành trình 4 vai trò, 6 biểu mẫu chuẩn phòng tập, 10 nhóm yêu cầu chức năng, 5 nhóm yêu cầu phi chức năng và 8 quy tắc nghiệp vụ định lượng (bảo lưu, gia hạn sớm/trễ, trừ buổi, hàng chờ tự động, vi phạm, nâng cấp/chuyển nhượng, chống trùng lịch và hoa hồng HLV).")
    add_bullet(doc, "**Hoàn chỉnh song song hai bộ mô hình phân tích thiết kế:** Gồm **17 sơ đồ chuẩn** — từ BFD, DFD (ngữ cảnh, mức 0, 3 sơ đồ mức 1), ERD 16 thực thể (+ bảng `THAM_SO`) đến Use Case tổng quát & chi tiết, Activity Swimlane, Sequence BCE, Class Diagram và State Machine vòng đời gói tập.")
    add_bullet(doc, "**Thiết kế cơ sở dữ liệu chuẩn hóa 3NF:** Chuyển đổi chặt chẽ từ ERD sang 16 bảng nghiệp vụ và bảng cấu hình động `THAM_SO`, đặc tả chi tiết kiểu dữ liệu, khóa chính/khóa ngoại và 6 ràng buộc toàn vẹn liên bảng trọng yếu.")
    add_bullet(doc, "**Hoàn thiện bộ 12 mockup giao diện Web App đồng bộ:** Thiết kế trực quan, có đánh số chú thích và bảng mô tả biến cố rõ ràng cho từng màn hình, sẵn sàng làm đầu vào trực tiếp cho giai đoạn lập trình.")

    add_h3(doc, "2. Hạn chế của đề tài")
    add_para(doc, "Trung thực với phạm vi một đồ án phân tích và thiết kế, báo cáo hiện vẫn còn một số giới hạn nhất định:")
    add_bullet(doc, "**Dừng ở giai đoạn phân tích – thiết kế:** Hệ thống chưa được cài đặt thành mã nguồn vận hành thực tế, chưa có dữ liệu đo kiểm hiệu năng hay phản hồi thực nghiệm từ người dùng tại phòng gym thật.")
    add_bullet(doc, "**Chưa kiểm chứng tích hợp phần cứng và cổng thanh toán ngoài:** Các thiết bị như đầu đọc vân tay, cổng xoay Flap Barrier hay webhook biến động số dư ngân hàng mới được định hướng ở mức thiết kế mở rộng, chưa kiểm thử kết nối thật.")
    add_bullet(doc, "**Phạm vi một cơ sở:** Thiết kế CSDL hiện tại tối ưu cho mô hình một phòng gym đơn lẻ; nếu mở rộng thành chuỗi nhiều chi nhánh cần bổ sung thực thể `CHI_NHANH` và cơ chế đồng bộ liên chi nhánh.")

    add_h3(doc, "3. Hướng phát triển tiếp theo")
    add_para(doc, "Để đưa bản thiết kế thành sản phẩm hoàn chỉnh phục vụ thương mại, dự án có thể phát triển tiếp theo bốn hướng ưu tiên:")
    add_caption_table(doc, "Bảng 2.28: Lộ trình nâng cấp và phát triển tiếp theo cho FitCore Gym")
    add_styled_table(
        doc,
        ["Giai đoạn", "Hạng mục mở rộng", "Giá trị thực tế mang lại"],
        [
            ["**Giai đoạn 1**", "Hiện thực hóa ứng dụng Web App & **Ứng dụng di động cho hội viên**", "Lập trình trọn bộ backend/frontend theo đúng CSDL 3NF và 12 màn hình; hội viên tự đặt lớp, xem mã QR và theo dõi số buổi PT ngay trên điện thoại."],
            ["**Giai đoạn 2**", "**Check-in bằng mã QR / vân tay kết nối cổng xoay**", "Tích hợp đầu đọc QR hoặc vân tay tại cửa ra vào để tự động mở cổng khi gói hợp lệ, giảm tải hoàn toàn cho quầy lễ tân giờ cao điểm."],
            ["**Giai đoạn 3**", "**Thanh toán trực tuyến (VietQR / VNPay / MoMo)**", "Tự động đối soát giao dịch chuyển khoản và kích hoạt gói/gia hạn tức thời mà không cần chờ lễ tân xác nhận thủ công."],
            ["**Giai đoạn 4**", "**Nhắc hết hạn & thông báo hàng chờ qua Zalo OA**", "Tự động gửi tin nhắn nhắc trước ngày hết hạn gói (đủ điều kiện giảm 5%), nhắc giờ học và báo ngay khi hội viên được đôn từ hàng chờ lên lớp."],
        ],
        col_widths_cm=[2.6, 5.8, 7.6],
        font_size=10.5,
        center_cols=[0],
    )

    # ============================================================
    # TÀI LIỆU THAM KHẢO (15 MỤC, LIÊN KẾT 2 TẦNG)
    # ============================================================
    add_h1(doc, "TÀI LIỆU THAM KHẢO", page_break=True)
    add_para(doc, "Tất cả các tài liệu tham khảo dưới đây đều đã được trích dẫn tương ứng ngay trong thân bài bằng ký hiệu liên kết nội bộ màu xanh gạch chân `[k]` (nhấn `Ctrl + Click` để nhảy xuống mục nguồn, nhấn vào đường dẫn URL để mở trang tài liệu gốc):", first_line_cm=0, space_after=10, italic=True, size_pt=12)
    for ref in REFERENCES:
        add_reference_entry(doc, ref)
