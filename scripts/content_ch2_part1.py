# -*- coding: utf-8 -*-
"""Chapter 2 Part 1: Section 2.1 (Problem Description) and Section 2.2 (Structured A&D)."""
from pathlib import Path
from docx_helpers import (
    add_para, add_bullet, add_h1, add_h2, add_h3, add_h4,
    add_caption_table, add_styled_table, add_callout_box, add_form_box, add_figure,
)

DIAG_DIR = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym\assets\diagrams")


def build_ch2_part1(doc):
    add_h1(doc, "CHƯƠNG 2. NỘI DUNG THỰC HIỆN", page_break=True)
    add_para(doc, "Chương này trình bày trọn vẹn kết quả khảo sát, phân tích và thiết kế hệ thống quản lý phòng gym **FitCore Gym & Fitness** theo đúng tiến trình từ thực tế nghiệp vụ đến mô hình dữ liệu và giao diện màn hình. Nội dung được tổ chức xuyên suốt theo hành trình của bốn vai trò: **Quản lý/Chủ phòng**, **Nhân viên Lễ tân**, **Huấn luyện viên (HLV)** và **Hội viên**.")

    # ============================================================
    # 2.1. MÔ TẢ BÀI TOÁN
    # ============================================================
    add_h2(doc, "2.1. Mô tả bài toán")

    add_h3(doc, "2.1.1. Giới thiệu phòng gym")
    add_para(doc, "**FitCore Gym & Fitness** là mô hình phòng tập thể hình và rèn luyện sức khỏe quy mô vừa tại khu vực đô thị, hướng đến khách hàng đi làm, sinh viên và người muốn tập luyện có lộ trình rõ ràng. Phòng tập hoạt động từ **05:30 đến 22:00** mỗi ngày trong tuần, phục vụ khoảng **650 hội viên đang hoạt động** với ba nhóm dịch vụ chính:")
    add_bullet(doc, "**Tập luyện tự do (Gym & Cardio):** Không gian máy chạy bộ, xe đạp, giàn tạ đa năng và khu vực giãn cơ, áp dụng cho các gói theo thời hạn (1, 3, 6, 12 tháng) hoặc gói linh hoạt theo buổi (Flex 10 buổi).")
    add_bullet(doc, "**Lớp tập nhóm (Group-X):** Tổ chức tại *Studio A*, *Studio B* và *Phòng Spin* với khoảng 18 buổi mỗi tuần gồm Zumba Cardio, Boxing Cơ bản/Nâng cao, Yoga Phục hồi và Cycling Đốt mỡ. Mỗi lớp có sĩ số tối đa cố định (16–25 người) để bảo đảm chất lượng hướng dẫn.")
    add_bullet(doc, "**Huấn luyện viên cá nhân (PT 1-1):** Các gói kèm cặp riêng 12 buổi hoặc 24 buổi theo mục tiêu giảm mỡ, tăng cơ hoặc phục hồi chức năng, do đội ngũ HLV chuyên môn trực tiếp phụ trách.")

    add_para(doc, "Để phục vụ hiệu quả các dịch vụ trên, cơ cấu nhân sự và đối tượng tham gia vận hành tại FitCore Gym gồm bốn vai trò rõ ràng:")
    add_caption_table(doc, "Bảng 2.1: Cơ cấu vai trò tham gia vận hành tại FitCore Gym & Fitness")
    add_styled_table(
        doc,
        ["Vai trò", "Số lượng giả định", "Công việc hằng ngày gắn với hệ thống"],
        [
            ["**Quản lý / Chủ phòng**", "01 người", "Cấu hình gói tập, giá bán, chính sách bảo lưu/vi phạm; xếp lịch lớp không trùng; duyệt bảng hoa hồng HLV; phân quyền tài khoản và xem báo cáo doanh thu."],
            ["**Nhân viên Lễ tân**", "04–06 người (xoay ca)", "Tư vấn & đăng ký hội viên mới, thu tiền/in phiếu thu, quét mã QR check-in/check-out, chọn đúng gói khi khách có nhiều gói song song, tiếp nhận yêu cầu gia hạn/bảo lưu/chuyển nhượng."],
            ["**Huấn luyện viên (HLV)**", "04 người chính thức", "Xem lịch dạy lớp nhóm & lịch PT cá nhân, điểm danh học viên tham gia lớp/buổi PT, ghi nhận vắng mặt và theo dõi hoa hồng/thưởng vượt chỉ tiêu hàng tháng."],
            ["**Hội viên**", "~650 người hoạt động", "Trình mã QR/thẻ khi đến tập, tra cứu gói tập đang còn hạn, xem lịch lớp theo bộ môn/HLV, chủ động đặt chỗ/hủy lớp hoặc đăng ký vào hàng chờ khi lớp đầy."],
        ],
        col_widths_cm=[3.6, 3.2, 9.2],
        font_size=11.0,
    )

    add_h3(doc, "2.1.2. Khảo sát hiện trạng hệ thống")
    add_para(doc, "Trước khi đề xuất hệ thống mới, công tác vận hành tại FitCore Gym chủ yếu dựa trên sổ giấy ghi tay tại quầy lễ tân, một vài tệp Excel tách rời trên máy tính thu ngân và nhóm Zalo trao đổi nội bộ giữa quản lý – lễ tân – HLV. Cách làm thủ công này từng đáp ứng tốt khi phòng mới mở dưới 150 khách, nhưng khi quy mô vượt 600 hội viên đã phát sinh nhiều bất cập rõ rệt.")
    add_para(doc, "Để nắm sát thực trạng, báo cáo mô phỏng kế hoạch khảo sát thực tế qua ba buổi trao đổi trực tiếp với đại diện từng bộ phận:")
    add_caption_table(doc, "Bảng 2.2: Tổng hợp kế hoạch và ghi nhận khảo sát hiện trạng tại FitCore Gym")
    add_styled_table(
        doc,
        ["Đối tượng khảo sát", "Chủ đề trao đổi trọng tâm", "Vấn đề thực tế được ghi nhận"],
        [
            ["**Quản lý / Chủ phòng**", "Gói tập, chính sách bảo lưu, gia hạn, chuyển nhượng và báo cáo doanh thu.", "Phải cộng tay nhiều file Excel vào cuối tháng mất 2–3 ngày; dễ sai sót khi tính giảm giá gia hạn sớm hoặc phí chuyển nhượng. Không có số liệu nhanh về tỷ lệ gia hạn hay lớp nào đông nhất."],
            ["**Nhân viên Lễ tân**", "Quy trình bán gói, check-in giờ cao điểm (17h–19h) và xử lý nhiều gói song song.", "Giờ cao điểm khách xếp hàng chờ tra tên trong Excel rất lâu. Nhiều hội viên vừa có gói tập tự do vừa có gói PT khiến lễ tân dễ đánh dấu trừ nhầm buổi. Khách đang bảo lưu đôi khi vẫn vào tập vì không kịp rà sổ."],
            ["**Huấn luyện viên (HLV)**", "Đặt lớp nhóm, hàng chờ, hủy muộn/vắng mặt và cách tính hoa hồng.", "Lớp Boxing và Cycling thường xuyên quá tải hoặc bị “giữ chỗ ảo” vì khách đặt qua Zalo rồi sát giờ mới hủy. Thiếu lịch chung nên thỉnh thoảng hai lớp bị xếp trùng phòng hoặc trùng HLV. Cuối tháng dễ tranh cãi số buổi dạy PT thực tế."],
        ],
        col_widths_cm=[3.2, 4.8, 8.0],
        font_size=10.8,
    )

    add_h3(doc, "2.1.3. Mô tả các quy trình nghiệp vụ")
    add_para(doc, "Dựa trên kết quả khảo sát, toàn bộ hoạt động cốt lõi của FitCore Gym được chuẩn hóa thành **sáu quy trình nghiệp vụ** tự nhiên dưới đây:")

    add_h4(doc, "a) Quy trình đăng ký hội viên và bán gói tập")
    add_bullet(doc, "**Bước 1:** Khách hàng đến quầy lễ tân nghe tư vấn về các gói tập (thời hạn, theo buổi hoặc PT 1-1), mục tiêu rèn luyện và mức giá niêm yết.", marker="1. ")
    add_bullet(doc, "**Bước 2:** Lễ tân lập hồ sơ hội viên mới (hoặc tra cứu hồ sơ cũ nếu khách quay lại), ghi nhận họ tên, số điện thoại, ngày sinh và mục tiêu tập luyện.", marker="2. ")
    add_bullet(doc, "**Bước 3:** Chọn gói tập, ngày bắt đầu hiệu lực và mã ưu đãi (nếu có). Hệ thống tự tính tổng tiền cần thu, ngày hết hạn dự kiến và hạn mức bảo lưu tối đa.", marker="3. ")
    add_bullet(doc, "**Bước 4:** Hội viên thanh toán bằng tiền mặt, chuyển khoản hoặc quẹt thẻ POS. Lễ tân xác nhận thu tiền, in hợp đồng/phiếu thu và cấp thẻ hoặc mã QR check-in cho hội viên.", marker="4. ")

    add_h4(doc, "b) Quy trình check-in, check-out và điểm danh")
    add_bullet(doc, "**Bước 1:** Khi đến phòng tập, hội viên trình thẻ hội viên hoặc mở mã QR cá nhân tại quầy lễ tân.", marker="1. ")
    add_bullet(doc, "**Bước 2:** Lễ tân quét mã; hệ thống lập tức hiển thị thông tin hội viên và **tất cả các gói tập khách đang sở hữu** (trạng thái Đang hoạt động, Bảo lưu hay Hết hạn).", marker="2. ")
    add_bullet(doc, "**Bước 3:** Nếu gói không hợp lệ (đang bảo lưu, hết hạn hoặc hết buổi), hệ thống cảnh báo đỏ và từ chối check-in để lễ tân tư vấn mở bảo lưu hoặc gia hạn.", marker="3. ")
    add_bullet(doc, "**Bước 4:** Nếu hội viên có từ 2 gói hợp lệ trở lên (ví dụ gói tự do và gói PT), lễ tân chọn đúng gói dùng cho buổi hôm đó. Với gói theo buổi/PT, hệ thống tự động trừ 1 buổi còn lại và ghi nhận giờ vào. Khi tập xong ra về, hội viên quét check-out để cập nhật giờ ra. Riêng lớp nhóm và buổi PT, HLV thực hiện điểm danh xác nhận có mặt/vắng mặt trực tiếp.", marker="4. ")

    add_h4(doc, "c) Quy trình đặt lớp, hủy lớp và hàng chờ")
    add_bullet(doc, "**Bước 1:** Hội viên tra cứu lịch lớp nhóm theo ngày, bộ môn hoặc HLV và chọn buổi học muốn tham gia.", marker="1. ")
    add_bullet(doc, "**Bước 2:** Hệ thống kiểm tra hai điều kiện: hội viên có gói hợp lệ được phép vào lớp hay không, và tài khoản có đang bị tạm khóa đặt lớp do vi phạm hay không.", marker="2. ")
    add_bullet(doc, "**Bước 3:** Nếu lớp còn chỗ trống (`sĩ số hiện tại < sĩ số tối đa`), hệ thống ghi nhận trạng thái *Đã đặt*. Nếu lớp đã đầy, hội viên được đưa vào *Hàng chờ* theo thứ tự thời gian đăng ký (FIFO).", marker="3. ")
    add_bullet(doc, "**Bước 4:** Khi có hội viên đã đặt chủ động hủy chỗ trước giờ học, hệ thống **tự động đôn người đứng đầu hàng chờ** lên trạng thái *Đã đặt* và gửi thông báo xác nhận ngay lập tức.", marker="4. ")

    add_h4(doc, "d) Quy trình bảo lưu, gia hạn, nâng cấp và chuyển nhượng gói")
    add_bullet(doc, "**Bảo lưu gói:** Hội viên nộp yêu cầu kèm khoảng ngày tạm nghỉ và lý do. Nếu còn trong hạn mức số ngày bảo lưu tối đa của gói, gói chuyển sang *Bảo lưu* (tạm khóa check-in) và ngày hết hạn được tự động dời tương ứng.", marker="• ")
    add_bullet(doc, "**Gia hạn gói:** Nếu gia hạn **trước ngày hết hạn cũ**, thời hạn mới được cộng dồn nối tiếp ngày hết hạn cũ và áp dụng mức giảm giá gia hạn sớm (**5%**). Nếu gia hạn **trễ hạn**, kỳ hạn mới tính từ ngày đóng tiền thực tế và không hưởng giảm giá sớm.", marker="• ")
    add_bullet(doc, "**Nâng cấp gói:** Hội viên đang dùng gói thấp muốn chuyển lên gói cao hơn (ví dụ từ Standard 3 tháng lên VIP All-Class 6 tháng) sẽ được tính phần giá trị thời gian còn lại để khấu trừ và chỉ đóng khoản chênh lệch.", marker="• ")
    add_bullet(doc, "**Chuyển nhượng gói:** Hội viên nhượng lại gói đang hoạt động cho người khác phải cung cấp thông tin người nhận, đóng phí chuyển nhượng cố định (**200.000đ/lần**) và lập biên bản bàn giao có lễ tân xác nhận.", marker="• ")

    add_h4(doc, "e) Quy trình xử lý vi phạm (hủy muộn, vắng không báo)")
    add_bullet(doc, "**Bước 1:** Khi hội viên hủy đặt chỗ sát giờ học (dưới **4 tiếng** trước giờ bắt đầu) hoặc được HLV đánh dấu *vắng không báo* sau khi lớp kết thúc, hệ thống tự động tạo một bản ghi vi phạm gắn với buổi học đó.", marker="1. ")
    add_bullet(doc, "**Bước 2:** Hệ thống đếm tổng số lần vi phạm của hội viên trong tháng hiện tại (lưu giữ lịch sử đầy đủ, minh bạch).", marker="2. ")
    add_bullet(doc, "**Bước 3:** Khi hội viên chạm ngưỡng **3 lần vi phạm trong cùng một tháng**, hệ thống tự động **tạm khóa quyền đặt lớp trong 7 ngày** (vẫn cho phép tập tự do nếu gói còn hạn).", marker="3. ")
    add_bullet(doc, "**Bước 4:** Hết 7 ngày, quyền đặt lớp tự động mở lại. Trong trường hợp khách có lý do bất khả kháng chính đáng (ốm đau có giấy xác nhận), Quản lý có quyền mở khóa sớm và ghi chú lý do.", marker="4. ")

    add_h4(doc, "f) Quy trình tính hoa hồng và lương huấn luyện viên")
    add_bullet(doc, "**Bước 1:** Trong suốt tháng, mỗi buổi lớp nhóm hoặc buổi PT 1-1 hoàn tất điểm danh sẽ tự động cộng vào bảng chấm công của HLV phụ trách.", marker="1. ")
    add_bullet(doc, "**Bước 2:** Hệ thống tổng hợp doanh số các gói PT do HLV tư vấn bán được và đối chiếu với chỉ tiêu doanh số tháng đã cấu hình.", marker="2. ")
    add_bullet(doc, "**Bước 3:** Cuối tháng, hệ thống tính tổng thu nhập gồm: *(số buổi dạy lớp × mức thù lao/buổi)* + *(doanh số PT × tỷ lệ hoa hồng %)* + *(thưởng vượt chỉ tiêu nếu đạt KPI)*.", marker="3. ")
    add_bullet(doc, "**Bước 4:** Quản lý kiểm tra, chốt bảng công và xuất báo cáo chi trả minh bạch cho từng HLV.", marker="4. ")

    add_h3(doc, "2.1.4. Các biểu mẫu sử dụng trong quản lý phòng tập")
    add_para(doc, "Để đảm bảo thông tin trên phần mềm phản ánh chính xác giấy tờ nghiệp vụ thực tế, sáu biểu mẫu chuẩn đang dùng tại FitCore Gym được chuẩn hóa cấu trúc như sau:")

    add_caption_table(doc, "Bảng 2.3: Mẫu 1 – Phiếu đăng ký hội viên")
    add_form_box(
        doc,
        "FITCORE GYM & FITNESS  —  PHIẾU ĐĂNG KÝ HỘI VIÊN MỚI",
        [
            ("**Mã hội viên:** HV............ (tự cấp)", "**Ngày đăng ký:** ...../...../2026"),
            ("**Họ và tên:** ................................................", "**Ngày sinh:** ...../...../.......   **Giới tính:** ☐ Nam  ☐ Nữ"),
            ("**Số điện thoại:** ........................................", "**Email (nếu có):** ......................................."),
            ("**Địa chỉ liên hệ:** ....................................", "**Liên hệ khẩn cấp (Tên/SĐT):** ..................."),
            ("**Mục tiêu tập:** ☐ Giảm mỡ  ☐ Tăng cơ  ☐ Sức khỏe", "**Tiền sử chấn thương/bệnh lý:** ..................."),
        ],
        "Cam kết: Hội viên đã đọc và đồng ý với nội quy phòng tập, quy định đặt/hủy lớp và bảo lưu của FitCore Gym."
    )

    add_caption_table(doc, "Bảng 2.4: Mẫu 2 – Hợp đồng đăng ký gói và phiếu thu")
    add_form_box(
        doc,
        "HỢP ĐỒNG DỊCH VỤ & PHIẾU THU PHÍ GÓI TẬP (MẪU A5)",
        [
            ("**Số hợp đồng / Phiếu thu:** HD2026-........", "**Ngày lập:** ...../...../2026  **Giờ:** .....:....."),
            ("**Hội viên:** ................................ (Mã HV: ........)", "**Số điện thoại:** ......................................."),
            ("**Tên gói tập:** ............................................", "**Loại gói:** ☐ Thời hạn  ☐ Theo buổi  ☐ PT 1-1"),
            ("**Ngày bắt đầu:** ...../...../2026", "**Ngày hết hạn:** ...../...../2026 (Số buổi: .....)"),
            ("**Hạn mức bảo lưu tối đa:** ....... ngày", "**Giá niêm yết:** .......................... VNĐ"),
            ("**Giảm giá / Ưu đãi:** ................... VNĐ", "**THỰC THU:** .......................... VNĐ"),
            ("**Hình thức:** ☐ Tiền mặt  ☐ Chuyển khoản  ☐ POS", "**Nhân viên thu:** ...................................."),
        ],
        "Chữ ký Hội viên                                        |                                        Chữ ký Lễ tân thu phí"
    )

    add_caption_table(doc, "Bảng 2.5: Mẫu 3 – Phiếu bảo lưu gói tập")
    add_form_box(
        doc,
        "PHIẾU YÊU CẦU BẢO LƯU GÓI TẬP",
        [
            ("**Mã phiếu:** BL-........", "**Mã đăng ký gói:** DK-...................."),
            ("**Họ tên hội viên:** ....................................", "**Tên gói đang dùng:** ................................"),
            ("**Hạn mức tối đa của gói:** ....... ngày", "**Đã bảo lưu trước đó:** ....... ngày"),
            ("**Bảo lưu từ ngày:** ...../...../2026", "**Đến hết ngày:** ...../...../2026 (..... ngày)"),
            ("**Ngày hết hạn cũ:** ...../...../2026", "**Ngày hết hạn MỚI (tự dời):** ...../...../2026"),
            ("**Lý do bảo lưu:** ......................................", "**Tình trạng duyệt:** ☐ Chờ duyệt  ☐ Đã duyệt"),
        ],
        "Lưu ý: Trong thời gian bảo lưu, thẻ hội viên tạm khóa chức năng check-in và không bị trừ ngày sử dụng."
    )

    add_caption_table(doc, "Bảng 2.6: Mẫu 4 – Thẻ hội viên (bản cứng và mã QR điện tử)")
    add_form_box(
        doc,
        "THẺ HỘI VIÊN — FITCORE GYM & FITNESS (MẶT TRƯỚC & MẶT SAU)",
        [
            ("**[ẢNH ĐẠI DIỆN 3x4]**   **Mã HV:** HV0042", "**[MÃ QR ĐỊNH DANH CÁ NHÂN]**"),
            ("**Họ tên:** Nguyễn Hoàng An", "**Hotline hỗ trợ:** 1900 xxxx — 05:30–22:00"),
            ("**Gói chính:** VIP All-Class 6 Tháng", "**Lưu ý:** Thẻ có giá trị định danh riêng, không cho mượn"),
        ],
        "Chuyển nhượng gói tập phải thực hiện trực tiếp tại quầy lễ tân theo quy định của phòng tập."
    )

    add_caption_table(doc, "Bảng 2.7: Mẫu 5 – Lịch lớp nhóm theo tuần")
    add_styled_table(
        doc,
        ["Khung giờ", "Thứ 2 / 4 / 6", "Thứ 3 / 5", "Thứ 7"],
        [
            ["07:00 – 08:00", "Yoga Phục hồi (Studio A – HLV Thanh Thảo)", "Cycling Đốt mỡ (Spin – HLV Quốc Bảo)", "Zumba Sáng (Studio A – HLV Ngọc Ánh)"],
            ["17:30 – 18:30", "Zumba Cardio (Studio A – HLV Ngọc Ánh)", "Boxing Cơ bản (Studio B – HLV Hoàng Nam)", "Yoga Cuối tuần (Studio A – HLV Thanh Thảo)"],
            ["18:30 – 19:30", "Yoga Giãn cơ (Studio A – HLV Thanh Thảo)", "Cycling Nâng cao (Spin – HLV Quốc Bảo)", "Khung giờ kèm PT 1-1"],
        ],
        col_widths_cm=[2.8, 4.8, 4.6, 3.8],
        font_size=10.2,
    )

    add_caption_table(doc, "Bảng 2.8: Mẫu 6 – Bảng chấm công và tổng hợp hoa hồng huấn luyện viên")
    add_styled_table(
        doc,
        ["Mã HLV", "Họ tên HLV", "Số buổi lớp nhóm", "Số buổi PT đã dạy", "Doanh số bán PT", "Thưởng KPI", "Tổng thu nhập"],
        [
            ["HLV01", "Trần Hoàng Nam", "18 buổi", "28 buổi", "46.200.000đ", "2.000.000đ", "15.460.000đ"],
            ["HLV02", "Phạm Ngọc Ánh", "24 buổi", "12 buổi", "18.500.000đ", "1.000.000đ", "10.700.000đ"],
            ["HLV03", "Nguyễn Thanh Thảo", "20 buổi", "10 buổi", "15.200.000đ", "0đ", "8.040.000đ"],
            ["HLV04", "Lê Quốc Bảo", "16 buổi", "15 buổi", "22.500.000đ", "0đ", "7.600.000đ"],
        ],
        col_widths_cm=[1.5, 3.1, 2.1, 2.1, 2.6, 2.1, 2.5],
        font_size=10.0,
        center_cols=[0, 2, 3],
    )

    add_h3(doc, "2.1.5. Đánh giá hiện trạng và đề xuất giải pháp")
    add_para(doc, "Tổng hợp từ khảo sát thực tế, những tồn tại của cách quản lý thủ công tại FitCore Gym có thể được nhìn rõ qua ba nhóm hạn chế lớn:")
    add_bullet(doc, "**Thiếu thông tin và kiểm soát tức thời:** Thiếu công cụ cảnh báo tự động gói sắp hết hạn, thiếu danh sách hàng chờ công bằng khi lớp đầy, thiếu cơ chế chặn tự động khách đang bảo lưu hoặc đang bị tạm khóa quyền đặt lớp.")
    add_bullet(doc, "**Kém hiệu lực trong vận hành:** Dữ liệu phân tán giữa sổ giấy – Excel – Zalo dẫn đến dễ trừ nhầm buổi với hội viên có nhiều gói song song, thỉnh thoảng xếp trùng lịch phòng/HLV và mất uy tín khi khách phản ánh bị bỏ sót chỗ chờ.")
    add_bullet(doc, "**Tốn kém thời gian và chi phí quản lý:** Lễ tân mất nhiều phút dò sổ vào giờ cao điểm; quản lý mất 2–3 ngày mỗi tháng để đối chiếu doanh thu, tính gia hạn và chốt công hoa hồng HLV; tốn chi phí in ấn và lưu trữ hồ sơ giấy.")

    add_para(doc, "**Đề xuất giải pháp:** Xây dựng thiết kế **Hệ thống Quản lý Phòng Gym FitCore** trên nền tảng ứng dụng web tập trung, dùng chung một cơ sở dữ liệu quan hệ duy nhất cho cả 4 vai trò (Quản lý, Lễ tân, HLV, Hội viên). Trong phạm vi đồ án hiện tại, giải pháp được hoàn thiện trọn vẹn ở mức **tài liệu phân tích và thiết kế hệ thống** (chưa triển khai mã nguồn chạy thực tế).")
    add_caption_table(doc, "Bảng 2.9: So sánh vận hành trước và sau khi áp dụng thiết kế hệ thống mới")
    add_styled_table(
        doc,
        ["Nghiệp vụ hằng ngày", "Cách làm thủ công hiện tại", "Khi áp dụng thiết kế FitCore Gym"],
        [
            ["Check-in giờ cao điểm", "Dò tên trong Excel, dễ nhầm khi đông khách.", "Quét QR/thẻ trong vài giây, hiện rõ mọi gói hợp lệ."],
            ["Hội viên có nhiều gói", "Dễ trừ nhầm buổi giữa gói tự do và PT.", "Bắt buộc chọn đúng gói khi check-in; tự trừ buổi chính xác."],
            ["Đặt lớp & hàng chờ", "Nhắn Zalo rời rạc, dễ sót lượt người đăng ký trước.", "Hàng chờ tự động theo thứ tự, tự đôn người khi có hủy."],
            ["Bảo lưu & gia hạn", "Tính tay ngày hết hạn mới, dễ sai chính sách giảm giá.", "Tự dời hạn bảo lưu, tự tính giảm 5% nếu gia hạn sớm."],
            ["Lịch lớp & HLV", "Dễ xếp trùng phòng hoặc trùng HLV giữa hai lớp.", "Hệ thống tự kiểm tra xung đột trước khi lưu buổi học."],
            ["Hoa hồng & báo cáo", "Cộng tay cuối tháng mất 2–3 ngày.", "Tổng hợp tự động theo buổi chấm công và doanh số PT."],
        ],
        col_widths_cm=[3.6, 5.8, 6.6],
        font_size=10.8,
    )

    add_h3(doc, "2.1.6. Xác định yêu cầu chức năng")
    add_para(doc, "Từ mục tiêu đề ra và các quy trình đã khảo sát, hệ thống cần đáp ứng đầy đủ **10 nhóm yêu cầu chức năng** sau đây, phân theo mức ưu tiên rõ ràng (*Bắt buộc*, *Cần thiết*, *Mong muốn*):")
    add_caption_table(doc, "Bảng 2.10: Tổng hợp 10 nhóm yêu cầu chức năng của hệ thống FitCore Gym")
    add_styled_table(
        doc,
        ["Mã", "Nhóm chức năng", "Mô tả yêu cầu cốt lõi", "Vai trò chính", "Ưu tiên"],
        [
            ["FR-01", "Quản lý gói tập", "Thêm/sửa/ngưng bán gói theo thời hạn, theo buổi, PT 1-1; cấu hình giá và số ngày bảo lưu tối đa.", "Quản lý", "Bắt buộc"],
            ["FR-02", "Quản lý hội viên", "Lưu hồ sơ, mục tiêu tập, mã QR định danh và hiển thị nhiều gói tập song song của hội viên.", "Lễ tân, Quản lý", "Bắt buộc"],
            ["FR-03", "Đăng ký gói & Thanh toán", "Bán gói mới, áp mã ưu đãi, tự tính ngày hết hạn, ghi nhận hình thức thu và in phiếu thu.", "Lễ tân", "Bắt buộc"],
            ["FR-04", "Check-in, Check-out & Điểm danh", "Quét mã QR/thẻ, xét đúng gói hợp lệ, tự trừ 1 buổi (gói buổi/PT), ghi giờ vào/ra và điểm danh lớp.", "Lễ tân, HLV", "Bắt buộc"],
            ["FR-05", "Gia hạn, Bảo lưu, Chuyển nhượng & Đặt chỗ lớp", "Gia hạn sớm/trễ, bảo lưu tự dời hạn, nâng cấp bù chênh lệch, chuyển nhượng thu phí, đặt lớp có hàng chờ.", "Lễ tân, Hội viên", "Bắt buộc"],
            ["FR-06", "Quản lý vi phạm", "Tự ghi nhận hủy muộn (<4h) hoặc vắng không báo; đếm lượt tháng và tạm khóa đặt lớp 7 ngày khi ≥3 lần.", "Quản lý, Hệ thống", "Cần thiết"],
            ["FR-07", "Tra cứu thông tin", "Tra cứu nhanh gói tập, lịch lớp theo phòng/bộ môn/HLV và lịch sử tập luyện của hội viên.", "Tất cả vai trò", "Bắt buộc"],
            ["FR-08", "Thống kê, báo cáo", "Báo cáo doanh thu theo loại gói/kỳ, tỷ lệ gia hạn, lưu lượng check-in, chuyên cần lớp và hoa hồng HLV.", "Quản lý", "Cần thiết"],
            ["FR-09", "Quản lý tài khoản & Phân quyền", "Tạo/khóa tài khoản, đặt lại mật khẩu và phân quyền RBAC chi tiết cho 4 vai trò.", "Quản lý", "Bắt buộc"],
            ["FR-10", "Quản lý lớp học & Huấn luyện viên", "Xếp lịch tuần chống trùng phòng/HLV, quản lý hồ sơ HLV, chấm công buổi dạy và cấu hình hoa hồng.", "Quản lý, HLV", "Cần thiết"],
        ],
        col_widths_cm=[1.4, 3.2, 6.7, 2.7, 2.0],
        font_size=10.2,
        center_cols=[0, 4],
    )

    add_h3(doc, "2.1.7. Xác định yêu cầu phi chức năng")
    add_para(doc, "Bên cạnh các chức năng nghiệp vụ, hệ thống cần đảm bảo chất lượng trải nghiệm và độ an toàn theo năm nhóm tiêu chí phi chức năng:")
    add_bullet(doc, "**Hiệu năng và tốc độ phản hồi (NFR-01):** Các thao tác thường xuyên tại quầy như quét mã QR check-in, tìm hội viên và mở lịch lớp phải phản hồi nhanh để tránh gây ùn tắc giờ cao điểm (17h–19h).")
    add_bullet(doc, "**Bảo mật và kiểm soát truy cập (NFR-02):** Áp dụng nguyên tắc phân quyền tối thiểu theo vai trò (RBAC) theo khuyến nghị bảo mật ứng dụng web OWASP {{ref:14}}. Mật khẩu người dùng phải được băm (hash) trước khi lưu, tuyệt đối không lưu dạng văn bản thuần; lễ tân không xem được báo cáo doanh thu tổng của chủ phòng và hội viên chỉ xem được dữ liệu cá nhân của mình.")
    add_bullet(doc, "**Tính dễ sử dụng và trực quan (NFR-03):** Thiết kế giao diện tuân thủ các nguyên tắc trải nghiệm người dùng của Nielsen Norman Group {{ref:15}} như nhất quán bố cục điều hướng, phân màu trạng thái rõ ràng (xanh = hợp lệ, vàng = bảo lưu/hàng chờ, đỏ = hết hạn/tạm khóa) và thông báo lỗi bằng tiếng Việt dễ hiểu để lễ tân mới có thể sử dụng nhanh chóng.")
    add_bullet(doc, "**Độ tin cậy và toàn vẹn dữ liệu (NFR-04):** Giao dịch thu phí và trừ buổi tập phải được xử lý nguyên vẹn (không xảy ra tình trạng trừ tiền mà chưa kích hoạt gói, hoặc quét trùng 2 lần liên tiếp bị trừ 2 buổi). Dữ liệu cần được sao lưu định kỳ để sẵn sàng khôi phục khi gặp sự cố.")
    add_bullet(doc, "**Khả năng bảo trì và mở rộng (NFR-05):** Đưa các ngưỡng chính sách (số ngày bảo lưu tối đa, % giảm gia hạn sớm, mốc hủy muộn, phí chuyển nhượng) vào bảng `THAM_SO` để quản lý linh hoạt điều chỉnh mà không cần sửa cấu trúc phần mềm, đồng thời sẵn sàng mở rộng mô hình nhiều chi nhánh trong tương lai.")

    add_h3(doc, "2.1.8. Xác định các quy tắc nghiệp vụ")
    add_para(doc, "Toàn bộ 8 quy tắc nghiệp vụ trọng yếu của phòng tập được định lượng rõ ràng nhằm làm cơ sở trực tiếp cho việc vẽ sơ đồ, thiết kế ràng buộc CSDL và lập trình xử lý sau này:")
    add_caption_table(doc, "Bảng 2.11: Bộ 8 quy tắc nghiệp vụ cốt lõi (BR-01 đến BR-08) của FitCore Gym")
    add_styled_table(
        doc,
        ["Mã", "Nghiệp vụ", "Quy tắc định lượng áp dụng", "Ví dụ thực tế minh họa"],
        [
            ["BR-01", "**Bảo lưu gói**", "Tối đa **N ngày** theo từng gói (0–45 ngày); bắt buộc có lý do; tự động dời ngày hết hạn cũ thêm đúng số ngày bảo lưu; **khóa check-in** trong suốt thời gian bảo lưu.", "Gói PT 24B (tối đa 30 ngày) đang hết hạn 02/05/2027, bảo lưu 15 ngày → dời hạn mới thành **17/05/2027**."],
            ["BR-02", "**Gia hạn gói**", "Gia hạn **trước hạn**: cộng dồn từ ngày hết hạn cũ và giảm giá **5%**. Gia hạn **trễ hạn**: tính từ ngày đóng tiền mới, không giảm giá sớm.", "Gói 3 tháng (1.450.000đ) gia hạn sớm → chỉ đóng **1.377.500đ** và nối tiếp kỳ hạn cũ."],
            ["BR-03", "**Gói theo buổi**", "Mỗi lần check-in hoặc tham gia lớp/buổi PT hợp lệ **trừ 1 buổi**. Số buổi chưa dùng hết sẽ **hết hạn** nếu vượt quá thời hạn sử dụng tối đa của gói.", "Gói Flex 10 buổi (hạn 60 ngày) đã tập 7 buổi, quá 60 ngày thì 3 buổi còn lại tự động hết hiệu lực."],
            ["BR-04", "**Đặt lớp & Hàng chờ**", "Lớp đầy sĩ số thì xếp vào hàng chờ theo thứ tự thời gian đăng ký. Khi có người hủy chỗ trước giờ học, **tự động đôn người đầu hàng chờ** lên lớp và gửi thông báo.", "Lớp Boxing đầy 18/18, chị Hà đứng #1 hàng chờ. Có 1 học viên hủy → chị Hà tự động chuyển sang *Đã đặt*."],
            ["BR-05", "**Hủy muộn, vắng không báo**", "Hủy dưới **4 tiếng** trước giờ học hoặc vắng không báo → ghi nhận 1 lần vi phạm (gói theo buổi có thể trừ buổi). Đạt **3 vi phạm/tháng** → tạm khóa đặt lớp **7 ngày**.", "Anh Khang hủy muộn lần thứ 3 trong tháng 12 ngày 24/12 → tạm khóa đặt lớp đến hết **31/12/2026**."],
            ["BR-06", "**Chuyển nhượng & Nâng cấp**", "Chuyển nhượng cho người khác thu phí cố định **200.000đ/lần**. Nâng cấp gói tính tiền **chênh lệch** giữa giá gói mới và giá trị còn lại của gói cũ.", "Gói Standard 3T còn lại 30 ngày (~483.000đ) nâng lên VIP 6T (2.690.000đ) → đóng chênh khoảng **2.207.000đ**."],
            ["BR-07", "**Hoa hồng HLV**", "Thu nhập gồm: *(số buổi lớp × mức thù lao/buổi)* + *(doanh số PT × tỷ lệ % hoa hồng)* + *thưởng vượt chỉ tiêu* khi đạt KPI tháng.", "HLV Nam dạy 18 lớp (×250k) + 46,2tr PT (×15%) + 2tr thưởng KPI = **13.430.000đ** (chưa tính phụ cấp)."],
            ["BR-08", "**Chống trùng lịch**", "Cùng một **HLV** hoặc cùng một **phòng tập** tuyệt đối không được xếp hai lớp nhóm hoặc buổi PT giao nhau về thời gian.", "Không thể xếp HLV Hoàng Nam dạy Boxing tại Studio B lúc 18:00–19:00 nếu anh đã có lịch PT cùng khung giờ."],
        ],
        col_widths_cm=[1.5, 2.7, 6.2, 5.6],
        font_size=10.0,
        center_cols=[0],
    )

    # ============================================================
    # 2.2. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG THEO HƯỚNG CẤU TRÚC
    # ============================================================
    add_h2(doc, "2.2. Phân tích và thiết kế hệ thống theo hướng cấu trúc")

    add_h3(doc, "2.2.1. Sơ đồ phân cấp chức năng (BFD)")
    add_para(doc, "Từ 10 nhóm yêu cầu chức năng ở mục 2.1.6, toàn bộ hệ thống FitCore Gym được phân rã theo cây chức năng gồm 3 mức: Mức 0 là hệ thống tổng thể, Mức 1 gồm **6 phân hệ nghiệp vụ cốt lõi**, và Mức 2 gồm **24 chức năng chi tiết**. Sơ đồ BFD trực quan được trình bày ở Hình 2.1.")
    add_figure(doc, DIAG_DIR / "hinh_2_1_bfd.png", "Hình 2.1: Sơ đồ phân cấp chức năng (BFD) – Hệ thống quản lý phòng gym FitCore", width_cm=15.8)

    add_caption_table(doc, "Bảng 2.12: Tóm tắt phạm vi 6 phân hệ chức năng trong sơ đồ BFD")
    add_styled_table(
        doc,
        ["Phân hệ (Mức 1)", "Số chức năng lá", "Giá trị mang lại cho vận hành phòng gym"],
        [
            ["1. Quản lý hệ thống & Phân quyền", "04 (1.1 – 1.4)", "Đảm bảo an toàn tài khoản, phân rõ trách nhiệm 4 vai trò và cấu hình tham số động."],
            ["2. Quản lý hội viên & Gói tập", "04 (2.1 – 2.4)", "Quản lý trọn vòng đời hội viên từ lúc đăng ký, thu phí đến gia hạn, bảo lưu, chuyển nhượng."],
            ["3. Vận hành Check-in & Điểm danh", "04 (3.1 – 3.4)", "Rút ngắn thời gian soát thẻ quầy lễ tân và đảm bảo trừ đúng gói, đúng số buổi."],
            ["4. Lớp học, Đặt chỗ & Vi phạm", "04 (4.1 – 4.4)", "Ngăn trùng lịch phòng/HLV, điều phối hàng chờ công bằng và giảm tình trạng giữ chỗ ảo."],
            ["5. Huấn luyện viên & Chấm công", "04 (5.1 – 5.4)", "Minh bạch hóa lịch dạy, số buổi PT thực tế và cách tính hoa hồng/thưởng vượt chỉ tiêu."],
            ["6. Tra cứu & Báo cáo thống kê", "04 (6.1 – 6.4)", "Giúp hội viên tự tra cứu nhanh và cung cấp số liệu ra quyết định tức thời cho chủ phòng."],
        ],
        col_widths_cm=[5.2, 2.8, 8.0],
        font_size=10.8,
        center_cols=[1],
    )

    add_h3(doc, "2.2.2. Sơ đồ luồng dữ liệu (DFD)")
    add_para(doc, "Áp dụng phương pháp mô hình hóa luồng dữ liệu chuẩn {{ref:4}}, hệ thống được đặc tả theo ba cấp độ từ tổng quát đến chi tiết: mức ngữ cảnh, mức 0 và ba sơ đồ mức 1 cho các tiến trình trọng yếu nhất.")

    add_h4(doc, "2.2.2.1. Sơ đồ luồng dữ liệu mức ngữ cảnh")
    add_para(doc, "Ở mức ngữ cảnh (Hình 2.2), toàn bộ hệ thống quản lý phòng gym FitCore được xem như một tiến trình duy nhất (tiến trình 0) tương tác với **4 tác nhân bên ngoài**: Hội viên, Nhân viên Lễ tân, Huấn luyện viên và Quản lý/Chủ phòng.")
    add_figure(doc, DIAG_DIR / "hinh_2_2_dfd_context.png", "Hình 2.2: Sơ đồ luồng dữ liệu mức ngữ cảnh (DFD Context)", width_cm=15.6)
    add_para(doc, "Các luồng dữ liệu chính đi vào hệ thống bao gồm hồ sơ đăng ký, yêu cầu đặt/hủy lớp và bảo lưu (từ Hội viên); dữ liệu quét mã QR, thu phí và xác nhận nghiệp vụ tại quầy (từ Lễ tân); kết quả điểm danh lớp/PT (từ HLV); cấu hình gói tập, lịch lớp và phân quyền (từ Quản lý). Ở chiều ngược lại, hệ thống phản hồi thẻ/mã QR, phiếu thu, lịch lớp, cảnh báo vi phạm/bảo lưu, bảng công hoa hồng và các báo cáo tổng hợp.")

    add_h4(doc, "2.2.2.2. Sơ đồ luồng dữ liệu mức 0")
    add_para(doc, "Phân rã tiến trình 0 thu được **6 tiến trình lớn (1.0 – 6.0)** cùng **8 kho dữ liệu dùng chung (D1 – D8)** như thể hiện ở Hình 2.3.")
    add_figure(doc, DIAG_DIR / "hinh_2_3_dfd_level0.png", "Hình 2.3: Sơ đồ luồng dữ liệu mức 0 (DFD Level 0) – Toàn hệ thống FitCore", width_cm=15.8)

    add_caption_table(doc, "Bảng 2.13: Mô tả 8 kho dữ liệu chính trong DFD mức 0")
    add_styled_table(
        doc,
        ["Mã kho", "Tên kho dữ liệu", "Nội dung thông tin lưu trữ chính"],
        [
            ["D1", "HOI_VIEN", "Hồ sơ cá nhân, số điện thoại, ngày sinh, mục tiêu tập, mã QR và trạng thái."],
            ["D2", "GOI_TAP & DANG_KY", "Danh mục gói tập niêm yết và lịch sử các gói tập mà hội viên đã/đang sở hữu."],
            ["D3", "THANH_TOAN & BAO_LUU", "Chứng từ phiếu thu, giao dịch nâng cấp/chuyển nhượng và hồ sơ bảo lưu gói."],
            ["D4", "DIEM_DANH", "Nhật ký giờ vào/giờ ra tại quầy và hình thức check-in (QR/thẻ từ)."],
            ["D5", "LOP_HOC & DAT_CHO", "Thông tin lớp nhóm, phòng tập, lịch buổi học, danh sách đặt chỗ và hàng chờ."],
            ["D6", "VI_PHAM", "Bản ghi hủy muộn, vắng không báo và mốc ngày tạm khóa đặt lớp."],
            ["D7", "HLV & BUOI_PT", "Hồ sơ chuyên môn HLV, mức hoa hồng, chỉ tiêu tháng và lịch dạy kèm PT 1-1."],
            ["D8", "TAI_KHOAN & THAM_SO", "Tài khoản đăng nhập, phân quyền vai trò và các ngưỡng tham số nghiệp vụ."],
        ],
        col_widths_cm=[1.8, 4.6, 9.6],
        font_size=10.6,
        center_cols=[0],
    )

    add_h4(doc, "2.2.2.3. Sơ đồ luồng dữ liệu mức 1")
    add_para(doc, "Ba tiến trình có logic rẽ nhánh và rủi ro sai sót cao nhất tại phòng gym được phân rã tiếp xuống mức 1:")
    add_para(doc, "**a) Tiến trình 2.0 – Đăng ký gói tập, gia hạn, bảo lưu và thanh toán:** Tách rõ khâu tiếp nhận đăng ký mới (2.1), xử lý biến động gói như gia hạn/bảo lưu/nâng cấp/chuyển nhượng (2.2), tính tiền theo tham số ưu đãi (2.3), cập nhật trạng thái và ngày hết hạn mới (2.4) rồi mới xuất phiếu thu và mã QR (2.5).")
    add_figure(doc, DIAG_DIR / "hinh_2_4_dfd_level1_dangky.png", "Hình 2.4: DFD mức 1 – Tiến trình 2.0 (Đăng ký gói tập, gia hạn, bảo lưu & thanh toán)", width_cm=15.6)

    add_para(doc, "**b) Tiến trình 3.0 – Check-in, check-out và điểm danh:** Nhấn mạnh bước **3.2 Kiểm tra & chọn gói hợp lệ** trước khi cho phép vào phòng. Nếu gói đang bảo lưu, hết hạn hoặc hết buổi, luồng đỏ báo thẳng về lễ tân; nếu hội viên có cả gói tự do lẫn gói PT, lễ tân phải chọn đúng gói trước khi tiến trình 3.3 thực hiện trừ 1 buổi (nếu là gói theo buổi).")
    add_figure(doc, DIAG_DIR / "hinh_2_5_dfd_level1_checkin.png", "Hình 2.5: DFD mức 1 – Tiến trình 3.0 (Check-in, check-out & điểm danh)", width_cm=15.6)

    add_para(doc, "**c) Tiến trình 4.0 – Đặt lớp, hủy lớp, hàng chờ và xử lý vi phạm:** Kết nối xuyên suốt từ kiểm tra quyền đặt (4.1), xếp chỗ hoặc đưa vào hàng chờ khi đầy (4.2), tự động đôn người đầu hàng chờ khi có hủy (4.3), ghi nhận vi phạm hủy muộn/vắng mặt (4.4) cho đến đếm số lần trong tháng và tạm khóa quyền đặt lớp 7 ngày (4.5).")
    add_figure(doc, DIAG_DIR / "hinh_2_6_dfd_level1_datlop.png", "Hình 2.6: DFD mức 1 – Tiến trình 4.0 (Đặt lớp, hủy lớp, hàng chờ & xử lý vi phạm)", width_cm=15.6)

    add_h3(doc, "2.2.3. Sơ đồ thực thể – liên kết (ERD)")
    add_para(doc, "Dựa trên toàn bộ quy trình và kho dữ liệu đã phân tích, mô hình thực thể – liên kết mức quan niệm được xây dựng theo chuẩn ký hiệu Crow's Foot {{ref:5}}, gồm **16 thực thể nghiệp vụ** cùng **1 thực thể cấu hình động (`THAM_SO`)**.")

    add_h4(doc, "2.2.3.1. Xác định các thực thể và thuộc tính")
    add_caption_table(doc, "Bảng 2.14: Danh sách 16 thực thể nghiệp vụ và bảng tham số động (mô hình ERD)")
    add_styled_table(
        doc,
        ["STT", "Tên thực thể", "Thuộc tính chính (khóa chính được gạch đầu *PK*)", "Ý nghĩa lưu trữ"],
        [
            ["1", "**HOI_VIEN**", "PK `ma_hv`, `ho_ten`, `sdt`, `ngay_sinh`, `muc_tieu`, `ma_qr`, `trang_thai`, `so_lan_vp`", "Thông tin cá nhân hội viên và mã QR định danh."],
            ["2", "**GOI_TAP**", "PK `ma_goi`, `ten_goi`, `loai_goi`, `gia_ban`, `so_ngay`, `so_buoi`, `bao_luu_max`, `dang_mo_ban`", "Danh mục gói theo thời hạn, theo buổi và PT 1-1."],
            ["3", "**DANG_KY_GOI**", "PK `ma_dk`, FK `ma_hv`, FK `ma_goi`, `ngay_bd`, `ngay_kt`, `so_buoi_con_lai`, `trang_thai`", "Mỗi lượt đăng ký/sở hữu gói của một hội viên."],
            ["4", "**THANH_TOAN**", "PK `ma_tt`, FK `ma_dk`, FK `ma_nv`, `so_tien`, `hinh_thuc`, `giam_gia`, `loai_phieu`, `ngay_tt`", "Phiếu thu cho đăng ký mới, gia hạn, nâng cấp, phí CN."],
            ["5", "**BAO_LUU**", "PK `ma_bl`, FK `ma_dk`, `tu_ngay`, `den_ngay`, `so_ngay_bl`, `ly_do`, `trang_thai`", "Lịch sử các lần bảo lưu gói tập."],
            ["6", "**CHUYEN_NHUONG**", "PK `ma_cn`, FK `ma_dk_cu`, FK `ma_hv_nhan`, `loai_gd`, `phi_thu`, `ngay_gd`, FK `ma_nv_xu_ly`", "Giao dịch chuyển nhượng hoặc nâng cấp gói."],
            ["7", "**LOP_HOC**", "PK `ma_lop`, `ten_lop`, `bo_mon`, FK `ma_hlv_chinh`, `si_so_toi_da`, `thoi_luong_phut`", "Danh mục lớp tập nhóm (Zumba, Boxing, Yoga…)."],
            ["8", "**BUOI_HOC**", "PK `ma_buoi`, FK `ma_lop`, FK `ma_phong`, FK `ma_hlv`, `ngay_hoc`, `gio_bd`, `gio_kt`, `trang_thai`", "Từng buổi học cụ thể theo lịch tuần."],
            ["9", "**DAT_CHO**", "PK `ma_dat`, FK `ma_hv`, FK `ma_buoi`, `thoi_diem_dat`, `thu_tu_hang_cho`, `trang_thai`", "Đặt chỗ chính thức, hàng chờ, hủy hoặc vắng."],
            ["10", "**DIEM_DANH**", "PK `ma_dd`, FK `ma_hv`, FK `ma_dk`, `thoi_gian_vao`, `thoi_gian_ra`, `hinh_thuc`", "Nhật ký check-in/out bằng QR hoặc thẻ."],
            ["11", "**VI_PHAM**", "PK `ma_vp`, FK `ma_hv`, FK `ma_dat`, `loai_vp`, `ngay_vp`, `bi_khoa_den_ngay`, `ghi_chu`", "Bản ghi hủy muộn, vắng mặt và mốc khóa 7 ngày."],
            ["12", "**HUAN_LUYEN_VIEN**", "PK `ma_hlv`, FK `ma_nv`, `chuyen_mon`, `muc_hh_lop`, `muc_hh_pt`, `chi_tieu_thang`", "Hồ sơ chuyên môn và mức hoa hồng của HLV."],
            ["13", "**BUOI_PT**", "PK `ma_pt`, FK `ma_hlv`, FK `ma_hv`, FK `ma_dk`, `ngay_gio`, `trang_thai`", "Lịch và trạng thái từng buổi tập PT 1-1."],
            ["14", "**PHONG_TAP**", "PK `ma_phong`, `ten_phong`, `khu_vuc`, `suc_chua`, `trang_thai`", "Danh mục phòng Studio A/B, Spin, khu PT."],
            ["15", "**NHAN_VIEN**", "PK `ma_nv`, `ho_ten`, `sdt`, `email`, `chuc_vu`, `ngay_vao`, `trang_thai`", "Hồ sơ nhân sự (Quản lý, Lễ tân, HLV)."],
            ["16", "**TAI_KHOAN**", "PK `ma_tk`, `ten_dang_nhap`, `mat_khau_hash`, `vai_tro`, FK `ma_nv`, FK `ma_hv`, `trang_thai`", "Tài khoản đăng nhập và phân quyền RBAC."],
            ["17", "**THAM_SO**", "PK `ten_tham_so`, `gia_tri`, `don_vi`, `mo_ta`", "Tham số nghiệp vụ động (4h, 3 VP, 7 ngày, 5%…)."],
        ],
        col_widths_cm=[1.0, 3.3, 6.9, 4.8],
        font_size=9.7,
        center_cols=[0],
    )

    add_h4(doc, "2.2.3.2. Xác định các mối liên kết giữa các thực thể")
    add_callout_box(
        doc,
        "Lưu ý thiết kế quan trọng nhất trong mô hình ERD",
        [
            "Trên thực tế, **một hội viên có thể sở hữu đồng thời nhiều gói tập cùng lúc** (ví dụ vừa có gói tập tự do *VIP All-Class 6 Tháng*, vừa mua thêm gói *PT 1-1 Pro 24 buổi*). Vì vậy, mối liên kết giữa `HOI_VIEN` và `DANG_KY_GOI` bắt buộc là **1 – n (chính xác hơn là 1 – 0..n)**. Nhờ thiết kế này, bảng `DIEM_DANH` mới gắn khóa ngoại trực tiếp tới `ma_dk` để lưu rõ mỗi lượt check-in đã sử dụng gói nào, tránh hoàn toàn lỗi trừ nhầm buổi."
        ],
    )
    add_caption_table(doc, "Bảng 2.15: Ma trận các mối liên kết và bản số chính trong mô hình ERD")
    add_styled_table(
        doc,
        ["Thực thể nguồn", "Tên mối liên kết", "Thực thể đích", "Bản số", "Giải thích nghiệp vụ"],
        [
            ["HOI_VIEN", "đăng ký nhiều gói", "DANG_KY_GOI", "1 – 0..n", "Một hội viên có thể mua nhiều gói song song hoặc qua nhiều kỳ."],
            ["GOI_TAP", "được đăng ký bởi", "DANG_KY_GOI", "1 – 0..n", "Một loại gói tập được bán cho nhiều lượt đăng ký."],
            ["DANG_KY_GOI", "phát sinh", "THANH_TOAN", "1 – 1..n", "Một gói có thể thanh toán 1 lần hoặc phát sinh thêm phiếu gia hạn/phí."],
            ["DANG_KY_GOI", "được bảo lưu", "BAO_LUU", "1 – 0..n", "Một gói có thể bảo lưu nhiều đợt miễn tổng ngày ≤ hạn mức."],
            ["DANG_KY_GOI", "chuyển nhượng/nâng cấp", "CHUYEN_NHUONG", "1 – 0..n", "Ghi vết đầy đủ lịch sử đổi chủ hoặc đổi hạng gói."],
            ["DANG_KY_GOI", "được dùng khi check-in", "DIEM_DANH", "1 – 0..n", "Xác định chính xác gói bị trừ buổi ở mỗi lần vào phòng."],
            ["LOP_HOC", "mở lịch các buổi", "BUOI_HOC", "1 – 0..n", "Một lớp (VD: Zumba) có nhiều buổi học hàng tuần."],
            ["PHONG_TAP", "tổ chức tại", "BUOI_HOC", "1 – 0..n", "Kiểm tra chống trùng lịch phòng tập theo khung giờ."],
            ["BUOI_HOC", "gồm chỗ / hàng chờ", "DAT_CHO", "1 – 0..n", "Tách quan hệ n–m giữa Hội viên và Buổi học."],
            ["DAT_CHO", "phát sinh vi phạm", "VI_PHAM", "1 – 0..1", "Mỗi lượt đặt hủy muộn hoặc vắng mặt tạo tối đa 1 vi phạm."],
            ["NHAN_VIEN", "là hồ sơ chuyên môn", "HUAN_LUYEN_VIEN", "1 – 0..1", "Chỉ nhân viên giữ vai trò HLV mới có thêm hồ sơ hoa hồng."],
            ["HUAN_LUYEN_VIEN", "dạy kèm", "BUOI_PT", "1 – 0..n", "Cơ sở tính số buổi PT thực tế và hoa hồng tháng."],
        ],
        col_widths_cm=[3.0, 3.2, 3.0, 1.8, 5.0],
        font_size=10.0,
        center_cols=[3],
    )

    add_h4(doc, "2.2.3.3. Xây dựng sơ đồ thực thể – liên kết")
    add_para(doc, "Hình 2.7 trình bày sơ đồ ERD hoàn chỉnh của hệ thống FitCore Gym gồm 16 thực thể nghiệp vụ và thực thể tham số động `THAM_SO`.")
    add_figure(doc, DIAG_DIR / "hinh_2_7_erd.png", "Hình 2.7: Sơ đồ thực thể – liên kết (ERD) – Hệ thống quản lý phòng gym FitCore", width_cm=15.9)
