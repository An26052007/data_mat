<!-- covers: overview-only -->

# Module 07: Động Cơ Tính Toán Bộ 8 Chỉ Số KPI Porto (`src/kpi.py`)

[← Về trang tổng quan tài liệu](../README.md) | [Sang module trực quan hóa 08_viz](../08_viz/README.md) | [Xem từ điển dữ liệu báo cáo](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/data_dictionary.md)

---

## 1. Khung A: Tóm Tắt I/O

- **File nguồn:** `src/kpi.py` (Tổng số: 811 dòng mã nguồn Python).
- **Đọc vào:**
  + File cấu hình: `configs/porto.yaml` (các tham số `snapshots`, `primary_snapshot`, `kpi`, `llm`).
  + Dữ liệu listings đã qua QA: `data/processed/{snapshot}/listings.csv` (các cột `id`, `price`, `numeric_price`, `room_type`, `analysis_area`, `availability_365`, `review_scores_rating`, `number_of_reviews`, `calculated_host_listings_count`).
  + Dữ liệu lịch phòng calendar: `data/processed/{snapshot}/calendar.csv` hoặc `calendar.csv.gz` (các cột `listing_id`, `date`, `available`).
  + Dữ liệu kết quả phân tích LLM: `data/processed/llm_results.csv` hoặc bộ nhớ đệm `data/processed/llm_cache.jsonl`.
- **Xuất ra:** 4 bảng dữ liệu chỉ số kinh doanh tại `data/processed/`:
  + `kpi_by_area_and_snapshot.csv` (Bảng 1: Bộ 8 KPI chuẩn và các chỉ số cơ cấu theo từng khu vực phân tích A01-A08 và ALL_PORTO qua 4 snapshot).
  + `kpi_by_room_type_and_snapshot.csv` (Bảng 2: Chỉ số phân rã theo 2 loại phòng Entire home/apt và Private room).
  + `kpi_llm_aspects_by_area.csv` (Bảng 3: Chi tiết tỷ lệ khen/chê 7 khía cạnh trải nghiệm khách lưu trú).
  + `kpi_calendar_monthly_trend.csv` (Bảng 4: Xu hướng mở bán và độ khả dụng phòng theo từng tháng năm).
- **Key đọc từ `porto.yaml`:**
  + `snapshots`: Danh sách 4 mốc thời gian phân tích (`["2025-09-21", "2025-12-25", "2026-03-26", "2026-06-23"]`).
  + `primary_snapshot`: Mốc chuẩn duy nhất được tính KPI giá (`"2026-06-23"`).
  + `kpi.area_col`: Tên cột phân vùng địa lý (`analysis_area`).
  + `kpi.total_area_label`: Nhãn cấp tổng thể toàn thành phố (`ALL_PORTO`).
  + `llm.aspects`: Danh sách 7 khía cạnh chuẩn (`[location, cleanliness, host, value, amenities, noise, safety]`).
  + `llm.cache`: Đường dẫn file cache LLM (`data/processed/llm_cache.jsonl`).

---

## 2. Khung B: Góc Cú Pháp Python/Data Phức Tạp

| Cú pháp Python / Pandas | Giải thích bản chất (Dành cho người mới học) |
|---|---|
| `df["listing_id"].map(mapping_dict)` | Ánh xạ giá trị từ Series sang từ điển (giống hàm VLOOKUP trong Excel), tìm mã phòng và điền tên khu vực tương ứng. |
| `series.quantile(0.75) - series.quantile(0.25)` | Tính khoảng phân vị IQR (Interquartile Range) phản ánh độ phân tán của giá, loại trừ ảnh hưởng của giá ảo/cực đoan. |
| `cal_valid.groupby("listing_id")["is_avail"].agg(["count", "mean"])` | Nhóm theo từng căn hộ giống Pivot Table, tính đồng thời tổng số ngày (`count`) và tỷ lệ mở bán (`mean`). |
| `cal_valid.groupby("year_month")` | Gom nhóm dữ liệu theo từng tháng năm (ví dụ "2026-07") để tính xu hướng mở bán theo chu kỳ thời gian. |
| `(series >= 4.5).sum() / len(series) * 100` | Vectorized boolean mask: tạo điều kiện Đúng/Sai trên toàn cột và đếm số lượng đạt chuẩn mà không cần vòng lặp for. |
| `df.reindex(columns=t1_columns)` | Sắp xếp lại thứ tự cột đúng theo hợp đồng dữ liệu chuẩn, tự động chèn NaN nếu thiếu cột mà không làm gián đoạn chương trình. |
| `re.sub(r"[^\d.,]", "", s)` | Biểu thức chính quy (Regex) loại bỏ toàn bộ ký tự không phải số, dấu chấm hoặc dấu phẩy (như ký hiệu EUR, \$, khoảng trắng). |
| `series.str.slice(0, 7)` | Cắt chuỗi ngày dạng "YYYY-MM-DD" lấy 7 ký tự đầu tiên để thu được định dạng tháng "YYYY-MM". |
| `round(val, 2)` | Làm tròn số thực đến 2 chữ số thập phân theo chuẩn báo cáo phân tích kinh doanh. |
| `json.loads(line)` | Giải mã chuỗi định dạng JSON trong file cache `.jsonl` thành kiểu từ điển (dict) trong Python. |

---

## 3. Bản Đồ Hàm Mã Nguồn Sang 4 File CSV Đầu Ra

Hệ thống tính toán trong `src/kpi.py` được thiết kế theo kiến trúc module hóa cao. Sơ đồ ánh xạ trực tiếp giữa các hàm tính toán và 4 tệp dữ liệu đầu ra:

```
src/kpi.py
│
├── load_config() ──────────────────────────► Cấu hình chung cho toàn pipeline
├── parse_price_value() / parse_numeric_price() ─► Chuẩn hóa số liệu giá
├── load_processed_listings() ──────────────► Bảng listings đã QA theo snapshot
├── load_processed_calendar() ──────────────► Bảng calendar đã QA theo snapshot
├── load_llm_cache() ───────────────────────► Kết quả phân tích cảm xúc & khía cạnh
│
├── compute_listing_kpis() ─────────────────────┐
├── compute_calendar_kpis_fast() ───────────────┼─► [1] kpi_by_area_and_snapshot.csv (36x23)
├── compute_llm_kpis() ─────────────────────────┘
│
├── run_kpi_pipeline() (inline listing/rating) ─┐
└── compute_calendar_kpis_fast() (theo room) ───┴─► [2] kpi_by_room_type_and_snapshot.csv (72x15)
│
├── generate_aspect_rows() ───────────────────────► [3] kpi_llm_aspects_by_area.csv (252x7)
│
└── generate_monthly_trend_rows() ────────────────► [4] kpi_calendar_monthly_trend.csv (477x7)
```

---

## 4. Danh Mục Bộ 8 Chỉ Số KPI Porto

Hiệp hội Du lịch Porto (Porto Tourism Association) yêu cầu theo dõi chuẩn 8 chỉ số kinh doanh chính:

| Mã KPI | Tên chỉ số nghiệp vụ | Cột trong CSV | Mô tả cách tính và quy ước nghiệp vụ |
|---|---|---|---|
| **KPI 1** | Giá thuê trung vị (EUR) | `median_price_eur` | Trung vị cột `numeric_price`. **Chỉ tính trên snapshot chuẩn 2026-06-23**, các mốc khác nhận `NaN` theo thỏa thuận nhóm do Inside Airbnb thay đổi cách lấy mẫu giá. |
| **KPI 2** | Tỷ lệ phòng giá tương đối thấp | `low_price_listing_share_pct` | Tỷ lệ phần trăm listing có giá <= trung vị toàn thành phố theo từng loại phòng tương ứng (`Entire home/apt` hoặc `Private room`). Chỉ tính trên mốc chuẩn 2026-06-23. |
| **KPI 3** | Tỷ lệ ngày phòng mở bán khả dụng | `calendar_available_rate_pct` | Tỷ lệ phần trăm số ngày có `available == 't'` trên tổng số ngày hợp lệ trong dữ liệu lịch 365 ngày tới. Lưu ý: Đây là tỷ lệ mở bán khả dụng, **không phải tỷ lệ lấp đầy (occupancy rate)**. |
| **KPI 4** | Tỷ lệ phòng có độ khả dụng thấp | `low_availability_listing_share_pct` | Tỷ lệ listing có số ngày mở bán < 20% trong tương lai (dấu hiệu phòng được đặt kín hoặc chủ nhà giữ chỗ). |
| **KPI 5** | Tỷ lệ phòng được đánh giá cao | `high_rating_share_pct` | Tỷ lệ listing có `review_scores_rating >= 4.5/5.0` trong tổng số các căn hộ đã nhận đánh giá. |
| **KPI 6** | Tỷ lệ phòng chưa nhận đánh giá | `unrated_listing_share_pct` | Tỷ lệ listing có `review_scores_rating` rỗng (`NaN`) trên tổng số listing đang hoạt động (phòng mới gia nhập thị trường). |
| **KPI 7** | Tỷ lệ khách hàng không hài lòng | `llm_dissatisfaction_rate_pct` | Tỷ lệ phần trăm review mang cảm xúc tiêu cực (`negative`) hoặc lẫn lộn (`mixed`) do mô hình ngôn ngữ lớn (LLM) phân loại. |
| **KPI 8** | Khía cạnh bị phàn nàn nhiều nhất | `top_criticized_aspect` | Tên khía cạnh (trong 7 khía cạnh chuẩn: `cleanliness`, `location`, `noise`, `host`, `amenities`, `value`, `safety`) nhận nhiều lời chê nhất. |

---

## 5. Sơ Đồ Luồng Tính Toán Nội Bộ (Data Flow)

Quy trình xử lý tuần tự qua 4 bước chính trong hàm điều phối `run_kpi_pipeline()`:

```
[porto.yaml]
     │
     ▼ (Bước 1: Nạp cấu hình & Bản đồ không gian)
load_config() ──► Đọc danh sách 4 snapshot, mốc chuẩn 2026-06-23
     │
     ▼ (Bước 2: Xây dựng Master Maps từ toàn bộ snapshot listings)
load_processed_listings() ──► Thu thập id, analysis_area, room_type
     │                   ──► Tạo master_area_map & master_room_map
     ▼
load_llm_cache() ────────► Nạp llm_results.csv (hoặc fallback cache jsonl)
     │
     ▼ (Bước 3: Vòng lặp tính toán qua từng snapshot & khu vực)
for s in snapshots:
     ├── Nạp listings_df & calendar_df (gán area/room bằng master maps)
     ├── Tính toán trước low_avail_set cấp toàn thành phố từ calendar
     ├── for area in spatial_areas (ALL_PORTO, A01..A08):
     │        ├── compute_listing_kpis() ──► KPI 1, 2, 5, 6 + cơ cấu phòng
     │        ├── compute_calendar_kpis_fast() ──► KPI 3, 4 (vectorized)
     │        ├── compute_llm_kpis() ──► KPI 7, 8
     │        ├── Ghép thành hàng Bảng 1: kpi_by_area_and_snapshot
     │        │
     │        ├── for r_type in ["Entire home/apt", "Private room"]:
     │        │        └── Ghép hàng Bảng 2: kpi_by_room_type_and_snapshot
     │        │
     │        ├── generate_aspect_rows() ──► Bảng 3: kpi_llm_aspects_by_area
     │        └── generate_monthly_trend_rows() ──► Bảng 4: kpi_calendar_monthly_trend
     │
     ▼ (Bước 4: Sắp xếp & Xuất 4 file CSV)
df.sort_values() & df.to_csv() ──► Ghi 4 file CSV vào data/processed/
```

---

## 6. Mục Lục Chi Tiết Các File Con Trong Module 07

Tài liệu giải phẫu chi tiết mã nguồn `src/kpi.py` được chia thành 4 tập tin nối tiếp nhau theo chuẩn `multi_doc`:

| Tên file tài liệu | Phạm vi dòng bao phủ | Các hàm và khối logic trọng tâm | Mô tả nội dung chi tiết |
|---|---|---|---|
| [01_config_va_nap_du_lieu.md](01_config_va_nap_du_lieu.md) | `kpi.py:L1-L304` | `load_config`, `parse_price_value`, `parse_numeric_price`, `load_processed_listings`, `load_processed_calendar`, `load_llm_cache` | Nạp cấu hình YAML, chuẩn hóa chuỗi giá tiền tệ đa quốc gia, đọc dữ liệu listings, đọc tối ưu bảng lịch calendar và cơ chế Graceful Fallback nạp kết quả phân tích LLM. |
| [02_tinh_kpi_listing_calendar_llm.md](02_tinh_kpi_listing_calendar_llm.md) | `kpi.py:L305-L500` | `compute_listing_kpis`, `compute_calendar_kpis_fast`, `compute_llm_kpis` | Lõi tính toán 8 chỉ số KPI chuẩn: Giá trung vị và tỷ lệ giá thấp theo loại phòng, tỷ lệ mở bán khả dụng ma trận hóa, tỷ lệ không hài lòng và khía cạnh bị phàn nàn nhiều nhất. |
| [03_xuat_bang_csv_kpi.md](03_xuat_bang_csv_kpi.md) | `kpi.py:L501-L570` | `generate_aspect_rows`, `generate_monthly_trend_rows` | Tạo bảng chi tiết 7 khía cạnh khen/chê (`kpi_llm_aspects_by_area.csv`) và bảng phân tích chuỗi thời gian xu hướng mở bán theo tháng (`kpi_calendar_monthly_trend.csv`). |
| [04_dieu_phoi_va_tong_hop.md](04_dieu_phoi_va_tong_hop.md) | `kpi.py:L571-L811` | `run_kpi_pipeline`, `print_summary_report`, `__main__` | Hàm điều phối luồng tổng thể, xây dựng bản đồ không gian, lặp qua 4 snapshot, xuất 4 bảng CSV ra đĩa và in báo cáo tóm tắt ra màn hình dòng lệnh. |

---

## 7. Các Điểm Neo Nghiệp Vụ & Số Liệu Kiểm Chứng Cần Ghi Nhớ Khi Vấn Đáp

1. `kpi.py:L55-L56`: Đảm bảo danh sách snapshot luôn ở dạng chuỗi (`str`), tránh lỗi sai kiểu dữ liệu khi so sánh ngày.
2. `kpi.py:L80-L96`: Thuật toán nhận diện và chuẩn hóa dấu phẩy/chấm thập phân kiểu châu Âu (`1.200,50 EUR -> 1200.50`).
3. `kpi.py:L314, L339-L365`: Quy tắc nghiệp vụ bắt buộc: Chỉ tính KPI giá trên mốc chuẩn duy nhất `2026-06-23`, các mốc khác gán `NaN`.
4. `kpi.py:L349-L352`: Định nghĩa listing giá thấp dựa trên so sánh tương đối với trung vị toàn thành phố theo từng loại phòng (`Entire home/apt`: `125.00 EUR`, `Private room`: `67.50 EUR`).
5. `kpi.py:L430`: KPI 3 là tỷ lệ ngày phòng mở bán khả dụng, tuyệt đối không được nhầm lẫn với tỷ lệ phòng được thuê (occupancy).
6. `kpi.py:L635-L636`: Tối ưu hóa hiệu năng bằng cách tính trước tập hợp các listing khả dụng thấp (`low_avail_set`) cấp toàn thành phố thay vì lặp từng vùng.
7. **Giá trị thực tế `ALL_PORTO` tại mốc chuẩn `2026-06-23` (đối chiếu từ CSV):**
   - KPI 1 (`median_price_eur`): `118.41 EUR` (`valid_price_count = 980`, `mean = 145.60`, `IQR = 69.00`).
   - KPI 2 (`low_price_listing_share_pct`): `50.51%`.
   - KPI 3 (`calendar_available_rate_pct`): `68.37%`.
   - KPI 4 (`low_availability_listing_share_pct`): `7.70%`.
   - KPI 5 (`high_rating_share_pct`): `88.51%` (`median_rating_score = 4.80`).
   - KPI 6 (`unrated_listing_share_pct`): `2.50%`.
   - KPI 7 (`llm_dissatisfaction_rate_pct`): `16.30%` (`positive = 83.70%`, `mixed = 16.10%`, `negative = 0.20%`).
   - KPI 8 (`top_criticized_aspect`): `amenities` (`8.50%`, 85/1000 review).
8. **Lưu ý đối chiếu code và tài liệu:**
   - Kích thước 4 CSV thực tế: `kpi_by_area_and_snapshot.csv` (`36 dòng x 23 cột`), `kpi_by_room_type_and_snapshot.csv` (`72 dòng x 15 cột`), `kpi_llm_aspects_by_area.csv` (`252 dòng x 7 cột`), `kpi_calendar_monthly_trend.csv` (`477 dòng x 7 cột`, gồm 13 tháng cho 3 mốc đầu và 14 tháng `2026-06` đến `2027-07` cho mốc `2026-06-23`).
   - Khác biệt cột `valid_price_count`: Bảng 1 (`kpi.py:L361`) vẫn đếm số giá hợp lệ ở 3 mốc cũ (`944`, `0`, `947`, `980`), còn Bảng 2 (`kpi.py:L716`) gán `0` cho 3 mốc cũ (dù `reports/data_dictionary.md` từng mô tả Bảng 1 để `0`).
   - Trong `run_kpi_pipeline` (`kpi.py:L582`), biến `aspects` đọc từ `porto.yaml` nhưng không được truyền xuống; `compute_llm_kpis` (`L484`) và `generate_aspect_rows` (`L511`) dùng hằng số `STANDARD_ASPECTS`.
