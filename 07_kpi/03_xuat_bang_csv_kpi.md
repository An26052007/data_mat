<!-- covers: kpi.py L501-L570 -->

# Phần 03: Xuất Các Bảng Dữ Liệu KPI Khía Cạnh Và Xu Hướng Lịch Tháng (`kpi.py:L501-L570`)

[← Về tổng quan module](README.md)

Tài liệu này giải phẫu chi tiết 2 hàm sinh dữ liệu phục vụ xuất ra 2 tệp CSV chuyên đề: `kpi_llm_aspects_by_area.csv` (Bảng 3 - Phân tích chi tiết 7 khía cạnh dịch vụ) và `kpi_calendar_monthly_trend.csv` (Bảng 4 - Phân tích chuỗi thời gian xu hướng mở bán theo từng tháng).

---

## 1. Hàm `generate_aspect_rows` (`L501-L532`)

### Chữ ký & Vai trò (`L501-L532`)
- **Chữ ký:**
  ```python
  generate_aspect_rows(
      snapshot: str,
      area: str,
      llm_sub: pd.DataFrame
  ) -> list[dict[str, Any]]
  ```
- **Vai trò:** Sinh ra các hàng dữ liệu chi tiết cho toàn bộ 7 khía cạnh chất lượng (`cleanliness`, `location`, `noise`, `host`, `amenities`, `value`, `safety`) của một khu vực phân tích cụ thể (hoặc toàn thành phố `ALL_PORTO`) tại một mốc snapshot.
- **Tệp dữ liệu đích:** Các bản ghi này được gom lại để tạo nên bảng `data/processed/kpi_llm_aspects_by_area.csv`.
- **Đầu vào:**
  + `snapshot`: Chuỗi mốc thời gian snapshot (ví dụ `"2026-06-23"`).
  + `area`: Tên phân vùng địa lý (ví dụ `"A01"` hoặc `"ALL_PORTO"`).
  + `llm_sub`: DataFrame chứa các bài đánh giá LLM của khu vực đó.
- **Đầu ra:** Danh sách đúng 7 từ điển (tương ứng với 7 khía cạnh chuẩn), mỗi từ điển chứa số đếm và tỷ lệ phần trăm khen (`praised`), chê (`criticized`).

### Mã nguồn thực tế (`src/kpi.py:L501-L532`)

```python
501 | def generate_aspect_rows(
502 |     snapshot: str,
503 |     area: str,
504 |     llm_sub: pd.DataFrame
505 | ) -> list[dict[str, Any]]:
506 |     """Sinh các dòng chi tiết KPI 8 cho 7 khía cạnh của một vùng/toàn thành phố."""
507 |     valid_sentiment = llm_sub[llm_sub["sentiment"].isin(["positive", "mixed", "negative"])] if len(llm_sub) > 0 else pd.DataFrame()
508 |     total_classified = len(valid_sentiment)
509 | 
510 |     rows = []
511 |     for aspect in STANDARD_ASPECTS:
512 |         if total_classified > 0:
513 |             praised_cnt = int(valid_sentiment["praised_aspects"].apply(lambda arr: aspect in arr).sum())
514 |             criticized_cnt = int(valid_sentiment["criticized_aspects"].apply(lambda arr: aspect in arr).sum())
515 |             praised_pct = round(praised_cnt / total_classified * 100, 2)
516 |             criticized_pct = round(criticized_cnt / total_classified * 100, 2)
517 |         else:
518 |             praised_cnt = 0
519 |             criticized_cnt = 0
520 |             praised_pct = np.nan
521 |             criticized_pct = np.nan
522 | 
523 |         rows.append({
524 |             "snapshot_date": snapshot,
525 |             "analysis_area": area,
526 |             "aspect": aspect,
527 |             "praised_count": praised_cnt,
528 |             "praised_rate_pct": praised_pct,
529 |             "criticized_count": criticized_cnt,
530 |             "criticized_rate_pct": criticized_pct,
531 |         })
532 |     return rows
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L501-L505` | Định nghĩa hàm `generate_aspect_rows` với các tham số đầu vào. | Khởi tạo hàm sinh dòng khía cạnh LLM. | Đóng gói logic phân tích chi tiết từng khía cạnh trải nghiệm. |
| `L507` | Lọc các bản ghi có nhãn cảm xúc hợp lệ (`"positive"`, `"mixed"`, `"negative"`) nếu bảng `llm_sub` có dữ liệu, ngược lại tạo DataFrame rỗng. | DataFrame `valid_sentiment`. | Đảm bảo tính toán an toàn, tránh lỗi khi bảng dữ liệu đầu vào bị rỗng. |
| `L508` | `total_classified = len(valid_sentiment)` | Biến nguyên `total_classified` lưu tổng số review hợp lệ. | Dùng làm mẫu số chuẩn để tính tỷ lệ phần trăm khen và chê cho từng khía cạnh. |
| `L510` | Khởi tạo danh sách rỗng: `rows = []`. | Biến danh sách `rows`. | Chứa kết quả 7 dòng dữ liệu sẽ sinh ra. |
| `L511` | Duyệt qua từng khía cạnh trong `STANDARD_ASPECTS`: `for aspect in STANDARD_ASPECTS:`. | Vòng lặp chạy 7 lần qua 7 khía cạnh chuẩn. | Đảm bảo kết quả đầu ra luôn có đầy đủ 7 khía cạnh theo đúng thứ tự quy ước. |
| `L512` | `if total_classified > 0:` | Kiểm tra có ít nhất 1 bài đánh giá hợp lệ. | Phân nhánh xử lý giữa trường hợp có dữ liệu và trường hợp không có review nào. |
| `L513` | Đếm số lượt khen: `praised_cnt = int(valid_sentiment["praised_aspects"].apply(lambda arr: aspect in arr).sum())`. | Biến nguyên `praised_cnt`. | Duyệt qua cột danh sách mảng và đếm tổng số bài đánh giá có nhắc tới lời khen cho khía cạnh đang xét. |
| `L514` | Đếm số lượt chê: `criticized_cnt = int(valid_sentiment["criticized_aspects"].apply(lambda arr: aspect in arr).sum())`. | Biến nguyên `criticized_cnt`. | Đếm tổng số bài đánh giá có chứa lời phàn nàn về khía cạnh này. |
| `L515` | Tính tỷ lệ khen: `praised_pct = round(praised_cnt / total_classified * 100, 2)`. | Biến thực `praised_pct`. | Tỷ lệ phần trăm khách hàng khen ngợi khía cạnh trên tổng số bài đánh giá. |
| `L516` | Tính tỷ lệ chê: `criticized_pct = round(criticized_cnt / total_classified * 100, 2)`. | Biến thực `criticized_pct`. | Tỷ lệ phần trăm khách hàng phàn nàn khía cạnh trên tổng số bài đánh giá. |
| `L517-L521` | Khối `else` (khi `total_classified == 0`): gán số đếm bằng `0` và tỷ lệ bằng `np.nan`. | Các biến số nhận `0` và `NaN`. | Ngăn ngừa lỗi chia cho 0 khi khu vực chưa có đánh giá nào. |
| `L523-L531` | Tạo từ điển đại diện cho 1 hàng dữ liệu gồm 7 cột: `snapshot_date`, `analysis_area`, `aspect`, `praised_count`, `praised_rate_pct`, `criticized_count`, `criticized_rate_pct` và thêm vào `rows`. | Danh sách `rows` nhận thêm 1 phần tử từ điển. | Chuẩn hóa cấu trúc bản ghi đúng theo lược đồ của tệp CSV Bảng 3. |
| `L532` | Trả về danh sách `rows` gồm đúng 7 bản ghi. | Trả về kết quả cho hàm điều phối. | Hoàn tất sinh dữ liệu khía cạnh cho một khu vực tại một mốc. |

### Ví dụ Dry-run dạng bảng mini Trước -> Sau (Giả định)

Dưới đây là ví dụ mô phỏng quá trình sinh dòng khía cạnh của hàm `generate_aspect_rows`:

**Dữ liệu đầu vào giả định (`llm_sub` gồm 2 đánh giá của khu vực `"A01"` tại mốc `"2026-06-23"`):**
| review_id | sentiment | praised_aspects | criticized_aspects |
|---|---|---|---|
| `"R01"` | `"positive"` | `["cleanliness", "location"]` | `[]` |
| `"R02"` | `"mixed"` | `["host"]` | `["noise"]` |

**Tổng số review hợp lệ:** `total_classified` = 2

**Kết quả sau khi chạy hàm (Trích đoạn 3/7 khía cạnh tiêu biểu trong danh sách `rows` trả về):**
| snapshot_date | analysis_area | aspect | praised_count | praised_rate_pct | criticized_count | criticized_rate_pct |
|---|---|---|---|---|---|---|
| `"2026-06-23"` | `"A01"` | `"cleanliness"` | `1` | `50.00` | `0` | `0.00` |
| `"2026-06-23"` | `"A01"` | `"location"` | `1` | `50.00` | `0` | `0.00` |
| `"2026-06-23"` | `"A01"` | `"noise"` | `0` | `0.00` | `1` | `50.00` |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

**Input thật (3 review `mixed` có lời chê thuộc vùng `A06` trong `data/processed/llm_results.csv`):**

| `review_id` | `listing_id` | `sentiment` | `praised_aspects` (sau parse) | `criticized_aspects` (sau parse) |
|---|---|---|---|---|
| `"98163780"` | `"13694428"` | `"mixed"` | `["cleanliness", "value"]` | `["noise", "location"]` |
| `"106624182"` | `"13694428"` | `"mixed"` | `["host", "cleanliness", "amenities"]` | `["noise", "location"]` |
| `"516310349"` | `"29035190"` | `"mixed"` | `["host", "cleanliness", "location", "amenities"]` | `["location"]` |

**Xử lý & Đối chiếu Output thật trong `data/processed/kpi_llm_aspects_by_area.csv` (toàn bộ `41` review của `A06`):**
Khi chạy `generate_aspect_rows("2026-06-23", "A06", llm_sub)` với `total_classified = 41`, vòng lặp `STANDARD_ASPECTS` (`L511-L531`) sinh đúng 7 dòng khớp với `kpi_llm_aspects_by_area.csv`:

| `aspect` | `praised_count` | `praised_rate_pct` | `criticized_count` | `criticized_rate_pct` |
|---|---|---|---|---|
| `cleanliness` | `18` | `43.90` | `1` | `2.44` |
| `location` | `28` | `68.29` | `3` | `7.32` |
| `noise` | `3` | `7.32` | `2` | `4.88` |
| `host` | `30` | `73.17` | `0` | `0.00` |
| `amenities` | `29` | `70.73` | `1` | `2.44` |
| `value` | `7` | `17.07` | `0` | `0.00` |
| `safety` | `0` | `0.00` | `0` | `0.00` |

*(Ghi chú: 3 review trích ở trên đóng góp toàn bộ 3 lượt chê `location` và 2 lượt chê `noise` của vùng `A06`; lưu ý cộng tỷ lệ khen vượt 100% vì 1 review khen nhiều khía cạnh).*

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Trong một bài đánh giá, tổng tỷ lệ `praised_rate_pct` và `criticized_rate_pct` của 7 khía cạnh cộng lại có bắt buộc phải bằng 100% không?
- **Đáp án chốt:** Tuyệt đối không! Đây là bài toán phân loại đa nhãn (Multi-label classification), không phải phân loại loại trừ lẫn nhau (Mutually exclusive). Một bài đánh giá có thể đồng thời khen nhiều khía cạnh (vừa sạch vừa gần trung tâm) hoặc không nhắc đến khía cạnh nào cả, do đó tổng các tỷ lệ không bao giờ bằng 100%.

---

## 2. Hàm `generate_monthly_trend_rows` (`L535-L568`)

### Chữ ký & Vai trò (`L535-L568`)
- **Chữ ký:**
  ```python
  generate_monthly_trend_rows(
      snapshot: str,
      area: str,
      cal_sub: pd.DataFrame
  ) -> list[dict[str, Any]]
  ```
- **Vai trò:** Phân tích chuỗi thời gian lịch mở bán theo từng tháng năm (`year_month`), tính toán chi tiết mức độ sẵn sàng đón khách và nhận diện các căn hộ có nguy cơ bị đóng lịch (độ khả dụng thấp) trong tương lai.
- **Tệp dữ liệu đích:** Các bản ghi này được gom lại để tạo nên bảng `data/processed/kpi_calendar_monthly_trend.csv`.
- **Đầu vào:**
  + `snapshot`: Chuỗi mốc thời gian snapshot.
  + `area`: Tên phân vùng địa lý.
  + `cal_sub`: DataFrame dữ liệu lịch calendar của khu vực đó.
- **Đầu ra:** Danh sách các từ điển, mỗi từ điển đại diện cho một tháng trong tương lai (thường là 12 đến 13 tháng tới kể từ ngày cào dữ liệu).

### Mã nguồn thực tế (`src/kpi.py:L535-L568`)

```python
535 | def generate_monthly_trend_rows(
536 |     snapshot: str,
537 |     area: str,
538 |     cal_sub: pd.DataFrame
539 | ) -> list[dict[str, Any]]:
540 |     """Sinh các dòng xu hướng mở bán theo tháng từ calendar (tối ưu hóa ma trận nhanh)."""
541 |     if len(cal_sub) == 0:
542 |         return []
543 | 
544 |     rows = []
545 |     cal_valid = cal_sub[cal_sub["available"].isin(["t", "f"])].copy()
546 |     if len(cal_valid) == 0:
547 |         return []
548 | 
549 |     cal_valid["is_avail"] = (cal_valid["available"] == "t").astype(int)
550 | 
551 |     for ym, ym_df in cal_valid.groupby("year_month"):
552 |         total_days = len(ym_df)
553 |         avail_cnt = int(ym_df["is_avail"].sum())
554 |         avail_rate = round(avail_cnt / total_days * 100, 2) if total_days > 0 else np.nan
555 | 
556 |         m_rates = ym_df.groupby("listing_id")["is_avail"].mean()
557 |         low_avail_cnt = int((m_rates < 0.20).sum())
558 | 
559 |         rows.append({
560 |             "snapshot_date": snapshot,
561 |             "analysis_area": area,
562 |             "year_month": str(ym),
563 |             "total_calendar_days": total_days,
564 |             "available_days": avail_cnt,
565 |             "calendar_available_rate_pct": avail_rate,
566 |             "low_availability_listing_count": low_avail_cnt,
567 |         })
568 |     return rows
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L535-L539` | Định nghĩa hàm `generate_monthly_trend_rows`. | Khởi tạo hàm phân tích xu hướng lịch tháng. | Đóng gói logic phân tích chuỗi thời gian calendar. |
| `L541-L542` | Kiểm tra nếu `cal_sub` rỗng thì trả về danh sách rỗng `[]`. | Trả về `[]` an toàn. | Tránh lỗi khi khu vực không có dữ liệu lịch. |
| `L544` | Khởi tạo danh sách rỗng: `rows = []`. | Biến danh sách `rows`. | Chứa các hàng dữ liệu xu hướng tháng. |
| `L545-L547` | Lọc dữ liệu có `available` hợp lệ trong `['t', 'f']` và sao chép (`.copy()`). Nếu sau khi lọc không còn dòng nào thì trả về `[]`. | DataFrame `cal_valid` độc lập. | Dùng `.copy()` để tránh cảnh báo `SettingWithCopyWarning` khi thêm cột mới ở dòng sau. |
| `L549` | `cal_valid["is_avail"] = (cal_valid["available"] == "t").astype(int)` | Tạo cột số nguyên `is_avail` mang giá trị 1 (mở bán) hoặc 0 (đóng lịch). | Chuyển đổi trạng thái chữ thành số nguyên 0/1 để tính tổng và giá trị trung bình cực nhanh bằng hàm số học. |
| `L551` | `for ym, ym_df in cal_valid.groupby("year_month"):` | Gom nhóm dữ liệu theo từng tháng năm (ví dụ `"2026-07"`). | Hoạt động tương tự Pivot Table trong Excel với trường Filter là tháng năm. |
| `L552` | `total_days = len(ym_df)` | Biến nguyên `total_days` lưu tổng số ngày lịch trong tháng của toàn bộ căn hộ trong vùng. | Xác định mẫu số tính tỷ lệ mở bán của tháng. |
| `L553` | `avail_cnt = int(ym_df["is_avail"].sum())` | Biến nguyên `avail_cnt` lưu tổng số ngày phòng mở bán trong tháng. | Tính tổng các giá trị 1 trong cột `is_avail`. |
| `L554` | Tính tỷ lệ mở bán trong tháng: `round(avail_cnt / total_days * 100, 2)` nếu `total_days > 0`. | Biến thực `avail_rate`. | Phản ánh độ mở cửa đón khách của thị trường lưu trú trong từng tháng cụ thể. |
| `L556` | Gom nhóm theo từng căn hộ và tính tỷ lệ mở bán của riêng căn hộ đó trong tháng: `m_rates = ym_df.groupby("listing_id")["is_avail"].mean()`. | Series `m_rates` chứa tỷ lệ mở bán (từ 0.0 đến 1.0) của từng căn hộ trong tháng đang xét. | Đánh giá hành vi mở bán chi tiết của từng chủ nhà trong từng tháng. |
| `L557` | Đếm số lượng căn hộ có tỷ lệ mở bán < 20% trong tháng: `low_avail_cnt = int((m_rates < 0.20).sum())`. | Biến nguyên `low_avail_cnt`. | Nhận diện số lượng căn hộ bị đóng lịch hoặc kín khách trong tháng đó. |
| `L559-L567` | Tạo từ điển gồm 7 trường thông tin: `snapshot_date`, `analysis_area`, `year_month`, `total_calendar_days`, `available_days`, `calendar_available_rate_pct`, `low_availability_listing_count` và đưa vào danh sách `rows`. | Thêm 1 bản ghi tháng vào danh sách `rows`. | Định dạng đúng chuẩn lược đồ dữ liệu Bảng 4. |
| `L568` | Trả về danh sách các hàng dữ liệu `rows`. | Trả về kết quả cho hàm điều phối. | Cung cấp dữ liệu vẽ biểu đồ đường xu hướng thời gian (fig09) cho module trực quan hóa. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

Xét tháng biên **`2027-07`** tại snapshot **`2026-06-23`** cho toàn mẫu **`ALL_PORTO`** (đọc từ `data/processed/2026-06-23/calendar.csv`):

**Input thật (trích 5 dòng đầu trong tổng số 30 dòng có `year_month == "2027-07"`):**

| `listing_id` | `date` | `available` | `is_avail` (`L549`) | `analysis_area` |
|---|---|---|---|---|
| `"6116557"` | `"2027-07-01"` | `"t"` | `1` | `"A06"` |
| `"14073819"` | `"2027-07-01"` | `"f"` | `0` | `"A07"` |
| `"15232934"` | `"2027-07-01"` | `"f"` | `0` | `"A03"` |
| `"23041014"` | `"2027-07-01"` | `"f"` | `0` | `"A03"` |
| `"23769711"` | `"2027-07-01"` | `"f"` | `0` | `"A06"` |

**Xử lý trong `generate_monthly_trend_rows` (`L551-L567`) cho nhóm `ym = "2027-07"`:**
1. `total_days = len(ym_df) = 30` dòng (chỉ có 30/1.000 căn có lịch bước sang ngày `2027-07-01`).
2. `avail_cnt = ym_df["is_avail"].sum() = 6` ngày mở bán (`"t"`), 24 ngày đóng (`"f"`).
3. `avail_rate = round(6 / 30 * 100, 2) = 20.00%`.
4. `m_rates = ym_df.groupby("listing_id")["is_avail"].mean()`: trong 30 listing duy nhất, có 6 listing đạt `1.0` (`>= 0.20`) và **24 listing đạt `0.0` (`< 0.20`)** -> `low_avail_cnt = 24`.

**Output thật trong `data/processed/kpi_calendar_monthly_trend.csv`:**
`2026-06-23, ALL_PORTO, 2027-07, 30, 6, 20.0, 24` (đây chính là điểm cuối bên phải bị đánh dấu `"Tháng biên*"` trên biểu đồ `fig09_calendar_monthly.png`).

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Tại sao ở dòng `L545` bắt buộc phải có lệnh `.copy()` sau khi lọc điều kiện `cal_sub[...]`?
- **Đáp án chốt:** Vì nếu không có `.copy()`, biến `cal_valid` chỉ là một góc nhìn (view) tham chiếu tới bảng dữ liệu gốc `cal_sub`. Khi ta thực hiện gán cột mới `cal_valid["is_avail"] = ...` ở dòng L549, thư viện Pandas sẽ ném cảnh báo `SettingWithCopyWarning` và có nguy cơ ghi đè dữ liệu ngoài ý muốn vào DataFrame cha.
