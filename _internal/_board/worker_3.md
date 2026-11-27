# Báo Cáo Tổng Hợp Worker 3: Module 07_kpi
- Thực hiện bởi: Worker 3 (Động cơ tính toán Bộ 8 KPI Porto)
- File mã nguồn: src/kpi.py (811 dòng) &#124; Config: configs/porto.yaml
- Thư mục xuất bản: docs_van_dap/07_kpi/
## Danh sách file tài liệu đã tạo:
1. 07_kpi/README.md: Tổng quan Khung A, Khung B, bản đồ 4 CSV, danh mục 8 KPI (covers: overview-only)
2. 07_kpi/01_config_va_nap_du_lieu.md: Cấu hình & nạp dữ liệu (covers: kpi.py L1-L304)
3. 07_kpi/02_tinh_kpi_listing_calendar_llm.md: Lõi tính toán 8 KPI (covers: kpi.py L305-L500)
4. 07_kpi/03_xuat_bang_csv_kpi.md: Sinh dữ liệu khía cạnh & xu hướng tháng (covers: kpi.py L501-L570)
5. 07_kpi/04_dieu_phoi_va_tong_hop.md: Điều phối pipeline & báo cáo (covers: kpi.py L571-L811)
## 4 Tệp CSV đầu ra sinh bởi module (data/processed/):
- kpi_by_area_and_snapshot.csv: Bộ 8 KPI và cơ cấu phòng theo 9 vùng địa lý qua 4 snapshot (Bảng 1)
- kpi_by_room_type_and_snapshot.csv: Phân rã KPI theo 2 loại phòng Entire home và Private room (Bảng 2)
- kpi_llm_aspects_by_area.csv: Chi tiết tỷ lệ khen/chê 7 khía cạnh trải nghiệm khách hàng (Bảng 3)
- kpi_calendar_monthly_trend.csv: Xu hướng mở bán và độ khả dụng theo từng tháng (Bảng 4)
## Tham số porto.yaml sử dụng: snapshots, primary_snapshot, kpi.area_col, kpi.total_area_label, llm.aspects, llm.cache
## Điểm neo liên module (kpi.py:Lxx - Ý nghĩa):
- kpi.py:L55 - Ép kiểu snapshot về str tránh lỗi TypeError khi ghép đường dẫn hoặc lọc dữ liệu
- kpi.py:L80 - Xử lý dấu phẩy thập phân kiểu châu Âu (1.200,50 EUR -> 1200.50)
- kpi.py:L314 - Quy ước chỉ tính KPI giá trên mốc chuẩn 2026-06-23, các mốc khác nhận NaN
- kpi.py:L350 - KPI 2 so sánh giá tương đối với trung vị toàn thành phố theo từng loại phòng
- kpi.py:L635 - Tối ưu hóa hiệu năng: tính trước low_avail_set cấp thành phố bằng set lookup O(1)
