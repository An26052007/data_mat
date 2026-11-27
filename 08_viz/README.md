<!-- covers: overview-only -->

# Module 08: Trực quan hóa 12 biểu đồ Báo cáo Inside Airbnb Porto

Tài liệu giải phẫu chi tiết mã nguồn `src/viz.py` phục vụ ôn tập vấn đáp môn Lập trình xử lý dữ liệu (LTXLDL).

---

## Khung A: Tóm tắt I/O

- **File nguồn:** `src/viz.py` (695 dòng).
- **Đọc vào:** 4 file CSV tổng hợp từ `data/processed/` gồm `kpi_by_area_and_snapshot.csv`, `kpi_by_room_type_and_snapshot.csv`, `kpi_llm_aspects_by_area.csv`, `kpi_calendar_monthly_trend.csv`.
- **Xuất ra:** 12 file biểu đồ định dạng PNG vào thư mục `figures/` (từ `fig01_1_price_overview.png` đến `fig09_calendar_monthly.png`).
- **Key đọc từ `configs/porto.yaml`:** `city`, `currency`, `snapshots`, `primary_snapshot`, `kpi.total_area_label`, `kpi.primary_price_snapshot`.

---

## Khung B: Góc cú pháp Python/Data trong Trực quan hóa

| Cú pháp | Giải thích 1 câu |
|---|---|
| `matplotlib.use("Agg")` | Kích hoạt backend không đồ họa (non-interactive) để vẽ và xuất ảnh PNG trực tiếp vào đĩa mà không cần mở cửa sổ giao diện desktop. |
| `fig, ax = plt.subplots(rows, cols)` | Tạo một khung tranh lớn (`Figure`) và các ô lưới tọa độ con (`Axes`) để vẽ từng đồ thị thành phần độc lập. |
| `ax.barh(y, width, color=...)` | Vẽ biểu đồ thanh ngang (Horizontal Bar Chart) với nhãn phân loại nằm trên trục tung Y và độ dài số liệu đo lường nằm trên trục hoành X. |
| `sns.heatmap(matrix, ax=ax, annot=True)` | Vẽ bản đồ nhiệt ma trận hai chiều từ DataFrame của pandas, tự động tô màu theo dải giá trị và điền số liệu trực tiếp vào từng ô. |
| `PercentFormatter(100)` | Bộ định dạng tự động chuyển đổi số thực thành chuỗi hiển thị có ký hiệu phần trăm (%), với mốc 100 tương đương 100%. |
| `mdates.MonthLocator() & DateFormatter` | Bộ định vị đánh dấu vị trí các mốc thời gian cách đều từng tháng và chuyển đổi đối tượng thời gian thành chuỗi ngày tháng trên trục X. |
| `fig.tight_layout(rect=(0, bottom, 1, 0.92))` | Tự động căn chỉnh lề các ô đồ thị con để không bị đè nhãn, đồng thời chừa sẵn khoảng trống ở đáy cho phần ghi chú nguồn dữ liệu (footer). |
| `fig.savefig(path, dpi=220, facecolor="white")` | Xuất toàn bộ biểu đồ ra file ảnh độ nét cao (220 điểm ảnh/inch) với màu nền trắng đồng nhất cho báo cáo khoa học. |
| `ax.annotate(text, xy, xytext, ...)` | Đặt nhãn chú thích kèm mũi tên hoặc tọa độ tương đối trỏ chính xác vào một điểm số liệu đặc biệt trên đường đồ thị. |
| `ax.text(x, y, text, ...)` | In chuỗi văn bản trực tiếp lên vị trí tọa độ (x, y) trên đồ thị kèm khung nền trắng che mờ lưới nhằm chống rối mắt người đọc. |

---

## Kiến trúc và Luồng điều phối nội bộ của `viz.py`

Mã nguồn `viz.py` hoạt động theo nguyên tắc: **Chỉ trực quan hóa từ số liệu KPI đã được làm sạch và tổng hợp sẵn; tuyệt đối không tính toán lại dữ liệu thô.**

```mermaid
flowchart TD
    subgraph INPUT ["Dau vao (data/processed/ & configs/)"]
        YAML["configs/porto.yaml"]
        CSV1["kpi_by_area_and_snapshot.csv"]
        CSV2["kpi_by_room_type_and_snapshot.csv"]
        CSV3["kpi_llm_aspects_by_area.csv"]
        CSV4["kpi_calendar_monthly_trend.csv"]
    end

    subgraph CORE ["Khoi Dieu phoi & Xu ly nen (viz.py)"]
        LOAD["load_data() - Kiem tra khoa, kieu so, dung sai"]
        CFG["main() - Doc cau hinh porto.yaml / Nhan dien tu dong"]
        HELPERS["Helpers: rate_bars, room_panels, room_snapshot_heatmaps, comparison_title, save_figure"]
    end

    subgraph CHARTS ["12 Ham ve bieu do chuyen biet"]
        C1["fig01_1: plot_price_overview"]
        C2["fig01_2: plot_median_price"]
        C3["fig02_1: plot_low_price_share"]
        C4["fig02_2: plot_low_price_by_room"]
        C5["fig03_1: plot_availability"]
        C6["fig03_2: plot_availability_by_area"]
        C7["fig04: plot_low_availability"]
        C8["fig05: plot_high_rating"]
        C9["fig06: plot_unrated"]
        C10["fig07: plot_dissatisfaction"]
        C11["fig08: plot_aspect_complaints"]
        C12["fig09: plot_calendar_monthly"]
    end

    subgraph OUTPUT ["Dau ra (figures/*.png)"]
        FIGS["12 file PNG chuan bao cao (220 DPI)"]
    end

    YAML --> CFG
    CSV1 & CSV2 & CSV3 & CSV4 --> LOAD
    LOAD --> CFG
    CFG --> HELPERS
    HELPERS --> C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9 & C10 & C11 & C12
    C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9 & C10 & C11 & C12 --> FIGS
```

---

## Bảng danh mục đầy đủ 12 biểu đồ báo cáo

Hệ thống sinh ra chuẩn xác 12 biểu đồ PNG phục vụ báo cáo Inside Airbnb Porto, đối chiếu chặt chẽ với tài liệu [Báo cáo Kể chuyện Dữ liệu Visual Storytelling](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/viz_storytelling.md):

| STT | Mã biểu đồ | Tên file PNG xuất ra | Mục tiêu trực quan hóa và thông điệp cốt lõi | File số liệu CSV đầu vào |
|---|---|---|---|---|
| 1 | fig01_1 | `fig01_1_price_overview.png` | So sánh giá trung vị độc lập theo khu vực (gộp loại phòng) và theo loại phòng (toàn mẫu Porto) tại mốc chuẩn 23/06/2026. | `kpi_by_area_and_snapshot.csv`<br>`kpi_by_room_type_and_snapshot.csv` |
| 2 | fig01_2 | `fig01_2_median_price.png` | KPI 1: So sánh giá lưu trú trung vị giữa Nguyên căn và Phòng riêng tại từng khu vực phân tích A01-A08. | `kpi_by_room_type_and_snapshot.csv` |
| 3 | fig02_1 | `fig02_1_low_price_share.png` | KPI 2: Tỷ lệ listing có giá tương đối thấp theo khu vực, so sánh chênh lệch giữa các vùng và đường mốc toàn mẫu ALL_PORTO. | `kpi_by_area_and_snapshot.csv` |
| 4 | fig02_2 | `fig02_2_low_price_by_room.png` | Bổ trợ KPI 2: Tỷ lệ giá tương đối thấp phân rã theo loại phòng trong từng khu vực, giữ nguyên thứ tự vùng của fig02_1. | `kpi_by_area_and_snapshot.csv`<br>`kpi_by_room_type_and_snapshot.csv` |
| 5 | fig03_1 | `fig03_1_availability.png` | KPI 3: So sánh đường tỷ lệ ngày khả dụng toàn mẫu theo tháng lưu trú giữa 4 lần chụp lịch (snapshot). | `kpi_calendar_monthly_trend.csv` |
| 6 | fig03_2 | `fig03_2_availability_by_area.png` | Bổ trợ KPI 3: Hai bản đồ nhiệt (heatmap) tỷ lệ ngày khả dụng theo khu vực và snapshot, tách biệt Nguyên căn và Phòng riêng. | `kpi_by_room_type_and_snapshot.csv` |
| 7 | fig04 | `fig04_low_availability.png` | KPI 4: Hai heatmap tỷ lệ listing khả dụng thấp (còn mở bán dưới 20% số ngày hợp lệ) theo khu vực, snapshot và loại phòng. | `kpi_by_room_type_and_snapshot.csv` |
| 8 | fig05 | `fig05_high_rating.png` | KPI 5: Hai heatmap tỷ lệ listing đạt đánh giá cao (rating >= 4.5/5) theo khu vực, snapshot và loại phòng trên thang màu chung 0-100%. | `kpi_by_room_type_and_snapshot.csv` |
| 9 | fig06 | `fig06_unrated.png` | KPI 6: Thanh ngang ghép cặp so sánh tỷ lệ listing chưa có điểm rating theo khu vực và loại phòng ở snapshot mới nhất. | `kpi_by_room_type_and_snapshot.csv` |
| 10 | fig07 | `fig07_negative_reviews.png` | KPI 7: Tỷ lệ phản hồi có yếu tố tiêu cực gộp (negative + mixed do LLM phân loại) tại từng khu vực so với mốc toàn mẫu. | `kpi_by_area_and_snapshot.csv` |
| 11 | fig08 | `fig08_aspect_complaints.png` | KPI 8: Tỷ lệ phàn nàn theo 7 khía cạnh dịch vụ toàn mẫu (thanh ngang) và bản đồ nhiệt mức độ phàn nàn tại từng khu vực. | `kpi_llm_aspects_by_area.csv` |
| 12 | fig09 | `fig09_calendar_monthly.png` | Bổ trợ KPI 3: Lịch mở bán tương lai nhìn từ snapshot mới nhất, ghi chú tháng biên có thể thiếu ngày quan sát. | `kpi_calendar_monthly_trend.csv` |

> **Lưu ý đối chiếu tên file và số liệu thực tế (`data/processed/` & `figures/`):**
> - Tài liệu [viz_storytelling.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/viz_storytelling.md) vẫn gọi theo bộ tên cũ (`fig 10`, `fig11_low_price_by_room.png`, `fig12_availability_by_area.png`), tương ứng với 3 file thực tế do `src/viz.py` xuất ra là `fig01_1_price_overview.png`, `fig02_2_low_price_by_room.png`, `fig03_2_availability_by_area.png`.
> - Kích thước 4 file CSV đầu vào thực tế: `kpi_by_area_and_snapshot.csv` (36 dòng x 23 cột), `kpi_by_room_type_and_snapshot.csv` (72 dòng x 15 cột), `kpi_llm_aspects_by_area.csv` (252 dòng x 7 cột), `kpi_calendar_monthly_trend.csv` (477 dòng x 7 cột).
> - Số liệu `ALL_PORTO` tại mốc chuẩn `2026-06-23`: `median_price_eur = 118.41 EUR` (`Entire home/apt = 125.00 EUR`, `Private room = 67.50 EUR`), `low_price_listing_share_pct = 50.51%`, `calendar_available_rate_pct = 68.37%`, `low_availability_listing_share_pct = 7.70%`, `high_rating_share_pct = 88.51%`, `unrated_listing_share_pct = 2.50%`, `llm_dissatisfaction_rate_pct = 16.30%`, `top_criticized_aspect = amenities` (`8.50%`).

---

## Mục lục chi tiết các file tài liệu giải phẫu

Hồ sơ giải phẫu `src/viz.py` (695 dòng) được chia thành 4 file chuyên đề liên tục:

1. [01_helpers_va_load_data.md](01_helpers_va_load_data.md) (L1-L260):
   - Nạp thư viện, cấu hình font chữ quốc tế, bảng mã màu nhận diện thương hiệu (`HIGHLIGHT`, `CONTRAST`, `CONTEXT`).
   - Hàm `comparison_title`: Tự động sinh tiêu đề so sánh dựa trên số liệu thực tế, kiểm soát đồng hạng và thiếu dữ liệu.
   - Hàm `rate_bars`: Vẽ biểu đồ thanh ngang chuyên nghiệp, xử lý nhãn phần trăm, cỡ mẫu n và đường gióng toàn mẫu.
   - Hàm `load_data`: Đọc và kiểm định nghiêm ngặt 4 file CSV đầu vào (khóa chính, kiểu số thực/nguyên, thang 0-100%, dung sai kiểm tra lịch).
   - Hàm `save_figure`: Xuất file ảnh với chân trang giới hạn diễn giải khoa học tự động bẻ dòng theo chiều rộng hình.
   - Hàm `unavailable`: Hiển thị ô thông báo thiếu dữ liệu trang nhã thay vì vẽ sai giá trị 0.
   - Hàm `room_panels`: Bộ khung vẽ biểu đồ thanh ngang phân tổ đa snapshot chia theo loại phòng và khu vực.
2. [02_bieu_do_gia_va_phan_khuc.md](02_bieu_do_gia_va_phan_khuc.md) (L261-L365):
   - Cụm biểu đồ giá lưu trú và phân khúc giá tương đối thấp.
   - Giải phẫu chi tiết: `plot_price_overview` (fig01_1), `plot_median_price` (fig01_2), `plot_low_price_share` (fig02_1), `plot_low_price_by_room` (fig02_2).
3. [03_bieu_do_kha_dung_va_rating.md](03_bieu_do_kha_dung_va_rating.md) (L366-L536):
   - Cụm biểu đồ lịch khả dụng và đánh giá chất lượng phòng.
   - Giải phẫu chi tiết: `plot_availability` (fig03_1), `plot_availability_by_area` (fig03_2), `room_snapshot_heatmaps` (khung dựng 2 heatmap dùng chung), `plot_low_availability` (fig04), `plot_high_rating` (fig05), `plot_unrated` (fig06).
4. [04_bieu_do_review_va_xu_huong_thang.md](04_bieu_do_review_va_xu_huong_thang.md) (L537-L695):
   - Cụm biểu đồ phân tích đánh giá NLP/LLM và xu hướng mở bán lịch tháng.
   - Giải phẫu chi tiết: `latest_snapshot`, `plot_dissatisfaction` (fig07), `plot_aspect_complaints` (fig08), `plot_calendar_monthly` (fig09), hàm điều phối `main()` và khối thực thi `__main__`.

---

## Liên kết tham chiếu chéo trong hệ thống

- [Quay lại Mục lục Tổng quan toàn bộ tài liệu](../README.md)
- [Xem Module 07: Động cơ tính toán số liệu KPI](../07_kpi/README.md)
- [Xem Báo cáo Kể chuyện Dữ liệu Visual Storytelling](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/viz_storytelling.md)
