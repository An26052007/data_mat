# Báo cáo Hoàn thành Nhiệm vụ Worker 4 (Module 08_viz)
- `README.md` (overview-only): Tổng quan I/O, Khung A, Khung B (10 cú pháp đồ họa), sơ đồ luồng gọi hàm, danh mục 12 biểu đồ.
- `01_helpers_va_load_data.md` (L1-L260): Cấu hình, comparison_title, rate_bars, load_data, save_figure, unavailable, room_panels.
- `02_bieu_do_gia_va_phan_khuc.md` (L261-L365): plot_price_overview, plot_median_price, plot_low_price_share, plot_low_price_by_room.
- `03_bieu_do_kha_dung_va_rating.md` (L366-L536): plot_availability, plot_availability_by_area, room_snapshot_heatmaps, plot_low_availability, plot_high_rating, plot_unrated.
- `04_bieu_do_review_va_xu_huong_thang.md` (L537-L695): latest_snapshot, plot_dissatisfaction, plot_aspect_complaints, plot_calendar_monthly, main, __main__.
- Đầu vào CSV: kpi_by_area_and_snapshot.csv, kpi_by_room_type_and_snapshot.csv, kpi_llm_aspects_by_area.csv, kpi_calendar_monthly_trend.csv.
- Keys porto.yaml đã dùng: city, currency, snapshots, primary_snapshot, kpi.total_area_label, kpi.primary_price_snapshot.
- Đầu ra 12 biểu đồ PNG (220 DPI): fig01_1_price_overview.png, fig01_2_median_price.png, fig02_1_low_price_share.png, fig02_2_low_price_by_room.png,
  fig03_1_availability.png, fig03_2_availability_by_area.png, fig04_low_availability.png, fig05_high_rating.png,
  fig06_unrated.png, fig07_negative_reviews.png, fig08_aspect_complaints.png, fig09_calendar_monthly.png.
- Dry-run giả định: Có đầy đủ cho rate_bars, room_panels, plot_price_overview, room_snapshot_heatmaps, plot_aspect_complaints.
- Quy tắc kiểm toán: Phủ kín 100% L1-L695, 0 ký tự em-dash/en-dash, 100% liên kết tương đối hợp lệ.

## Các điểm neo quan trọng phục vụ vấn đáp liên module
- viz.py:L71 - comparison_title: Tự động sinh tiêu đề so sánh từ số thật, kiểm soát đồng hạng và thiếu dữ liệu.
- viz.py:L122 - load_data: Kiểm định toàn vẹn 4 CSV, bắt lỗi lệch tử/mẫu lịch với dung sai 0.011 điểm phần trăm.
- viz.py:L269 - plot_price_overview: Dùng median toàn mẫu có sẵn của room, không tính trung bình median các vùng.
- viz.py:L377 - plot_availability: Chọn tháng đầy đủ kế tiếp và mốc sớm/muộn nhất, chống thổi phồng câu chuyện.
- viz.py:L538 - latest_snapshot: Chỉ lấy mốc mới nhất, không cộng dồn mẫu LLM tránh đếm trùng đánh giá.
