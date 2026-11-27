<!-- covers: overview-only -->
# TỔNG QUAN MODULE 03: KIỂM SOÁT CHẤT LƯỢNG DỮ LIỆU (QA - DATA QUALITY ASSURANCE)

## KHUNG A: TỔNG QUAN MODULE
- Mục tiêu module: Thiết lập hệ thống kiểm soát toàn diện chất lượng dữ liệu (QA) Inside Airbnb Porto qua 4 snapshot, thực thi bộ 29 quy tắc kiểm toán nghiệp vụ, áp dụng chính sách làm sạch nhẹ (soft-cleaning) và phân vùng không gian 8 khu vực nghiệp vụ.
- Tệp đầu vào: Dữ liệu thô `data/raw/{snapshot}/{listings,calendar,reviews}.csv.gz`, tệp cấu hình `configs/porto.yaml` và các tệp phân công `configs/assignments/{porto_listings.csv, porto_reviews.csv, porto_areas.csv}`.
- Tệp đầu ra: Các tệp CSV đã làm sạch và bổ sung cột phân vùng, cờ cảnh báo tại `data/processed/{snapshot}/{listings,calendar,reviews}.csv` cùng báo cáo kiểm toán toàn diện `reports/qa_report.csv`.
- Lệnh thực thi: `python src/qa.py --config configs/porto.yaml`.

---

## KHUNG B: TOP CÚ PHÁP CỐT LÕI DÙNG TRONG MODULE
| STT | Cú pháp Python / Pandas | Ý nghĩa kỹ thuật và ứng dụng thực tế |
|---|---|---|
| 1 | `s.isna() &#124; s.astype("string").str.strip().eq("")` | Phát hiện toàn diện cả giá trị rỗng vật lý (NaN/None) lẫn chuỗi trống không có nội dung (" "). |
| 2 | `pd.to_numeric(s, errors="coerce")` | Ép kiểu về số; những giá trị không thể chuyển đổi được (như chữ, lỗi ký tự) sẽ tự động biến thành `NaN` mà không làm crash chương trình. |
| 3 | `re.sub(r"[^\d.,]", "", text)` | Biểu thức chính quy (Regex) loại bỏ toàn bộ ký hiệu tiền tệ (\$, EUR, VND) và khoảng trắng, chỉ giữ lại chữ số cùng dấu chấm phẩy. |
| 4 | `df.loc[boolean_mask, column] = float("nan")` | Tạo điều kiện lọc Đúng/Sai trên cả cột cùng lúc không cần vòng lặp for để gán giá trị `NaN` vào các dòng vi phạm quy tắc QA. |
| 5 | `df.duplicated(subset=..., keep=False)` | Xác định tất cả các bản ghi bị trùng lặp khóa chính để phục vụ gắn cờ cảnh báo vi phạm tính duy nhất. |
| 6 | `df.groupby("id")["snapshot"].nunique()` | Gom nhóm tương tự Pivot Table để đếm số lượng snapshot mà một đánh giá xuất hiện, phục vụ kiểm toán xuyên snapshot. |
| 7 | `df.drop(columns=[...]).duplicated()` | Phát hiện các dòng trùng lặp hoàn toàn về mặt nội dung (exact duplicates) trừ cột phân vùng để loại bỏ an toàn. |
| 8 | `df.set_index("listing_id")["analysis_area"]` | Chuyển cột khóa thành chỉ mục để thực hiện ánh xạ nhanh (Map/Lookup) vùng phân tích vào bảng listing tương tự như VLOOKUP trong Excel. |
| 9 | `s.where(valid_mask)` | Giữ nguyên giá trị nếu thỏa mãn điều kiện hợp lệ; nếu không thỏa mãn thì thay thế bằng giá trị khuyết thiếu (NA). |
| 10 | `pd.concat(list_of_dfs, axis="columns")` | Ghép nối nhiều bảng cờ kết quả kiểm tra lại với nhau theo chiều ngang thành một bảng cờ tổng hợp nhất quán. |

---

## LIÊN KẾT HỆ THỐNG VÀ TÀI LIỆU LIÊN QUAN
- Trở về trang chủ tài liệu hệ thống: [README.md](../README.md)
- Xem hướng dẫn trích xuất đánh giá bằng Notebook: [09_extract_reviews/README.md](../09_extract_reviews/README.md)
- Xem từ điển dữ liệu chuẩn hóa toàn bộ các trường: [reports/data_dictionary.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/data_dictionary.md)
- Xem mã nguồn thực tế module QA: [src/qa.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/src/qa.py)
- Xem báo cáo kiểm toán thực tế (138 dòng, 13 cột): [reports/qa_report.csv](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/qa_report.csv)

---

## MỤC LỤC CHI TIẾT CÁC TÀI LIỆU GIẢI PHẪU NHÁNH QA

Module QA được chia thành 4 phần chuyên sâu tương ứng với 4 tệp tài liệu:

1. **[01_config_va_helpers.md](01_config_va_helpers.md)**:
   - Thiết lập 29 quy tắc QA tập trung trong `RULES`.
   - Hàm đọc và kiểm tra cấu hình: `load_config`.
   - Bộ 10 hàm tiện ích cơ bản: `blank`, `number`, `parse_price_value` (bộ bóc tách tiền tệ đa quốc gia), `price`, `_date`, `require`, `outlier`, `id_key`, `standardize`, `clean_comment`.
   - Có ví dụ Dry-run chi tiết cho `parse_price_value`.

2. **[02_cac_ham_kiem_tra.md](02_cac_ham_kiem_tra.md)**:
   - Bộ 9 hàm kiểm tra logic và gắn cờ cảnh báo vi phạm:
     - `check_price`: Kiểm tra giá thiếu, giá không hợp lệ, giá <= 0, giá ngoại lai (outlier).
     - `check_nights`: Kiểm tra số đêm tối thiểu âm, bất nhất với tối đa, vượt ngưỡng 365 đêm.
     - `check_rating`: Kiểm tra điểm đánh giá ngoài thang 1-5, có review nhưng không có rating.
     - `check_availability`: Kiểm tra số ngày trong năm ngoài khoảng 0-365 ngày.
     - `check_duplicate`: Kiểm tra trùng lặp khóa listing.
     - `check_listings`: Tổng hợp kiểm tra bảng căn hộ (Listings).
     - `check_calendar`: Kiểm tra giá, tình trạng sẵn sàng, ngày hợp lệ và khóa lịch phòng.
     - `check_review`: Kiểm tra ngày, nội dung comment, ID đánh giá và khóa review.
     - `check_cross_snapshots`: Kiểm tra đánh giá lặp lại và xung đột định danh xuyên 4 snapshot.

3. **[03_chinh_sach_va_dieu_phoi.md](03_chinh_sach_va_dieu_phoi.md)**:
   - Hàm áp dụng chính sách QA: `apply_qa_policy` (Chính sách làm sạch nhẹ: xóa bỏ giá trị lỗi về NaN, loại bỏ dòng trùng lặp tuyệt đối và dòng lịch không có ngày hợp lệ).
   - Hàm chẩn đoán KPI trước và sau làm sạch: `kpis`.
   - Hàm tổng hợp thống kê quy tắc: `summarize_flags`.
   - Hàm điều phối tiến trình kiểm toán toàn cục: `run_qa`.
   - Có ví dụ Dry-run minh họa biến đổi dữ liệu trong `apply_qa_policy`.

4. **[04_nap_du_lieu_phan_cong.md](04_nap_du_lieu_phan_cong.md)**:
   - Hàm phân tích tham số dòng lệnh: `parse_arg`.
   - Cơ chế Phân giải kép (Dual-Resolution) tổng quát: `resolve_assignment_file`, `resolve_assignment_files`.
   - Bộ 3 hàm nạp và lọc dữ liệu phân công theo mẫu dự án:
     - `load_assignment_listings`: Nạp đúng 1.000 listing và gán 8 khu vực `analysis_area` (`A01`-`A08`).
     - `load_assignment_reviews`: Nạp đúng 5.000 review (chứa 1.000 mẫu LLM và 100 nhãn tay đánh giá).
     - `load_assignment_areas`: Nạp và chuẩn hóa tọa độ hộp giới hạn bounding box 8 phân vùng.
   - Luồng thực thi hàm `main()` và khối khởi chạy `__main__`.
   - Có ví dụ Dry-run minh họa cơ chế Dual-Resolution và lọc hộp giới hạn tọa độ trong `load_assignment_areas`.

---

## SƠ ĐỒ LUỒNG DỮ LIỆU MODULE QA

```text
       configs/porto.yaml ───► load_config()
                                      │
configs/assignments/*.csv             │
           │                          ▼
           ├──────────────► Dual-Resolution Loaders
           │                - load_assignment_listings()  ──► Lọc đúng 1.000 listings
           │                - load_assignment_reviews()   ──► Lọc đúng 5.000 reviews
           │                - load_assignment_areas()     ──► Lấy 8 vùng A01-A08
           ▼
data/raw/{snapshot}/*.csv.gz
           │
           ▼
   Nạp dữ liệu theo Snapshot & Gán analysis_area
           │
           ├──────────────────────────────────────────────┐
           ▼                                              ▼
   Kiểm tra 29 Quy tắc (RULES)                   check_cross_snapshots()
   - check_listings()                                     │
   - check_calendar()                                     │ (Xuyên 4 snapshot)
   - check_review()                                       │
           │                                              ▼
           ▼                                      Phát hiện xung đột
   Bảng Cờ Cảnh báo (flags)                               │
           │                                              │
           ├──────────────────────────────┐               │
           ▼                              ▼               │
   apply_qa_policy()              summarize_flags()       │
   (Chính sách làm sạch)                  │               │
           │                              ▼               ▼
           │                      Báo cáo Kiểm toán Tổng hợp
           │                      reports/qa_report.csv
           ▼
   Gắn cờ hoạt động (flag_*)
           │
           ▼
Dữ liệu Sạch xuất ra:
data/processed/{snapshot}/
├── listings.csv  (1.000 căn hộ + analysis_area + numeric_price + cờ QA)
├── calendar.csv  (365.000 dòng lịch + cờ QA)
└── reviews.csv   (5.000 đánh giá + clean comment + cờ QA)
```

---

## NGUYÊN TẮC CỐT LÕI CỦA NHÁNH QA (TRIẾT LÝ "SOFT-CLEANING")
1. **Bảo tồn số lượng dòng tối đa**: Không tùy tiện xóa dòng (Drop row) khi gặp lỗi ở các trường thuộc tính. Ví dụ: Nếu giá phòng bị âm hoặc sai ký tự, hệ thống chỉ set `price = NaN` để bảo tồn căn hộ đó cho các phân tích khác (như tình trạng phòng trống hoặc vị trí).
2. **Chỉ xóa dòng khi vi phạm nghiêm trọng**: Chỉ gỡ bỏ các dòng khi không xác định được thời gian (ngày lịch thiếu/hỏng trong calendar) hoặc các bản ghi trùng lặp hoàn toàn về mặt nội dung (exact duplicates).
3. **Minh bạch và dễ dàng truy vết (Traceability)**: Mỗi dòng dữ liệu sau khi làm sạch đều được gắn các cột cờ `flag_{rule}` (ví dụ `flag_price_outlier`, `flag_missing_rating_with_reviews`). Điều này giúp các thành viên ở module sau (như KPI và Viz) dễ dàng lọc bỏ hoặc giữ lại tùy theo yêu cầu nghiệp vụ.
