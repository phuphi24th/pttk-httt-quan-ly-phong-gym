# Báo cáo Phân tích và Thiết kế Hệ thống Quản lý Phòng Gym

**Mô hình ứng dụng:** FitCore Gym & Fitness  
**Môn học:** Phân tích và Thiết kế Hệ thống Thông tin  
**Trường:** Đại học Kinh tế Công nghiệp Long An — Khoa Công nghệ  
**Sinh viên thực hiện:** Đỗ Phú Phi (`2452010016` — Lớp `24TH`)

---

## Tải tài liệu & Xem trước trực tiếp

- **Bản Word chính thức (`.docx`):** [`2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.docx`](./2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.docx)
- **Bản PDF xem trước trực tiếp (`.pdf`):** [`2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.pdf`](./2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.pdf)

> **Lưu ý trung thực về trạng thái:** Đây là hồ sơ **phân tích và thiết kế hệ thống** hoàn chỉnh (chưa triển khai mã nguồn vận hành thực tế). Các hạng mục như ứng dụng di động cho hội viên, cổng kiểm soát QR/vân tay phần cứng, thanh toán trực tuyến tự động và nhắc lịch qua Zalo OA được trình bày ở phần *Hướng phát triển*.

---

## Điểm nổi bật của báo cáo

- **Bám sát 100% đề cương chuẩn môn học:** Lời mở đầu → Chương 1 (Cơ sở lý thuyết) → Chương 2 (2.1 Mô tả bài toán & quy tắc nghiệp vụ, 2.2 Hướng cấu trúc, 2.3 Hướng đối tượng, 2.4 CSDL 3NF, 2.5 Thiết kế 12 màn hình giao diện) → Kết luận & Hướng phát triển → Tài liệu tham khảo.
- **Định dạng chuẩn học thuật đại học:** Khổ A4, Times New Roman 13pt, giãn dòng 1.5, lề `3.0–2.0–2.5–2.5 cm`, Mục lục / Danh mục Hình ảnh / Danh mục Bảng biểu tự động cập nhật số trang thật qua Microsoft Word.
- **Liên kết hai tầng Tài liệu tham khảo (`#0563C1`):** 15 tài liệu (1 giáo trình nội bộ + 14 nguồn trực tuyến đã kiểm chứng `HTTP 200`), nhấn `Ctrl + Click` trên `[k]` trong thân bài để nhảy thẳng xuống cuối bài và bấm URL để mở trang tài liệu gốc.
- **17 sơ đồ phân tích thiết kế sắc nét (`assets/diagrams/`):** BFD, DFD (ngữ cảnh, mức 0, 3 sơ đồ mức 1), ERD 16 thực thể (+ bảng `THAM_SO`), Use Case tổng quát & 3 chi tiết, 2 Activity (Swimlane), Sequence (BCE có hàng chờ tự động), Class Diagram, State Machine vòng đời gói tập và Sơ đồ CSDL 3NF.
- **12 mockup giao diện Web App đồng bộ (`assets/mockups/`):** Đánh số chú thích trực quan tương ứng bảng đặc tả biến cố cho từng màn hình từ `2.5.1` đến `2.5.12`.

---

## Xem nhanh một số hình ảnh tiêu biểu

| Sơ đồ phân cấp chức năng (BFD) | Sơ đồ thực thể – liên kết (ERD) |
| :---: | :---: |
| ![BFD](assets/diagrams/hinh_2_1_bfd.png) | ![ERD](assets/diagrams/hinh_2_7_erd.png) |

| Biểu đồ tuần tự Đặt lớp & Hàng chờ | Giao diện Check-in / Điểm danh |
| :---: | :---: |
| ![Sequence](assets/diagrams/hinh_2_14_sequence_datlop.png) | ![Check-in UI](assets/mockups/ui_2_5_6_checkin_diem_danh.png) |

---

## Cấu trúc thư mục repository

```text
pttk-httt-quan-ly-phong-gym/
├── 2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.docx   # Báo cáo Word hoàn chỉnh
├── 2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.pdf    # Bản PDF xuất từ Microsoft Word
├── assets/
│   ├── logo_dla.png                                    # Logo Trường ĐH Kinh tế Công nghiệp Long An
│   ├── diagrams/                                       # 17 sơ đồ BFD, DFD, ERD, UML, DB Schema (PNG 2x)
│   └── mockups/                                        # 12 màn hình giao diện Web App có chú thích (PNG 2x)
├── scripts/                                            # Bộ mã sinh sơ đồ, mockup, Word và kiểm định
│   ├── generate_diagrams.py
│   ├── generate_ui_mockups.py
│   ├── docx_helpers.py
│   ├── references_data.py
│   ├── content_front_and_ch1.py
│   ├── content_ch2_part1.py
│   ├── content_ch2_part2.py
│   ├── build_report.py
│   └── export_and_verify.ps1
└── README.md
```
