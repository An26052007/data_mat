<!-- covers: qa.py L331-L490 -->
# GIẢI PHẪU QA PHẦN 03: CHÍNH SÁCH LÀM SẠCH VÀ ĐIỀU PHỐI KIỂM TOÁN TOÀN CỤC (L331-L490)

## MỤC ĐÍCH VÀ PHẠM VI TÀI LIỆU
Tài liệu này mổ xẻ chi tiết từ dòng 331 đến dòng 490 trong `src/qa.py`, bao gồm 4 hàm quan trọng nhất của tầng xử lý và tổng hợp:
1. `apply_qa_policy`: Thực thi chính sách làm sạch dữ liệu (Soft-Cleaning Policy), biến các giá trị lỗi thành NaN và loại bỏ dòng trùng lặp tuyệt đối.
2. `kpis`: Tính toán chẩn đoán 4 chỉ số KPI cốt lõi trước và sau khi làm sạch để đánh giá mức độ biến động của dữ liệu.
3. `summarize_flags`: Tổng hợp thống kê số dòng và tỷ lệ phần trăm bị ảnh hưởng bởi từng quy tắc kiểm toán.
4. `run_qa`: Nhạc trưởng điều phối toàn bộ tiến trình kiểm toán qua 4 snapshot, gắn cờ cảnh báo tích cực (`flag_*`), xuất tệp dữ liệu sạch và tạo báo cáo tổng hợp `reports/qa_report.csv`.

---

## 1. Hàm `apply_qa_policy` (L332-L359)
- **Chữ ký và Vai trò (L332-L359)**: `def apply_qa_policy(dataset: str , frame : pd.DataFrame , flags: pd.DataFrame , config: dict[str , Any])`: Hàm áp dụng chính sách làm sạch cho từng tập dữ liệu (`listings`, `calendar`, `reviews`). Triết lý cốt lõi là "Làm sạch nhẹ nhàng" (Soft-cleaning): chỉ gán `NaN` vào các trường thuộc tính bị sai hỏng mà không xóa cả dòng, và chỉ xóa dòng khi trùng lặp hoàn toàn về nội dung hoặc dòng lịch bị hỏng ngày tháng.
- **Mã nguồn thực tế (`src/qa.py` L332-L359)**:

```python
332 | def apply_qa_policy(dataset: str , frame : pd.DataFrame , flags: pd.DataFrame , config: dict[str , Any]):
333 |     result = frame.copy()
334 |     if dataset == "listings":
335 |         result["numeric_price"] = price(result["price"])
336 |         result.loc[flags["missing_price"] | flags["invalid_price"] | flags["invalid_price_domain"] , "price"] = float("nan")
337 |         for col in ("minimum_nights" , "maximum_nights" , "availability_365" , "review_scores_rating") :
338 |             result[col] = number(result[col])
339 |         result.loc[flags["invalid_min_nights"] | flags["inconsistent_nights"] , "minimum_nights"] = float("nan")
340 |         result.loc[flags["inconsistent_nights"], "maximum_nights"] = float("nan")
341 |         result.loc[flags["invalid_rating"] , "review_scores_rating"] = float("nan")
342 |         result.loc[flags["invalid_availability"] | flags["missing_availability"] , "availability_365"] = float("nan")
343 |         result = result.loc[~(frame.drop(columns=["analysis_area"], errors="ignore").duplicated() & id_key(frame["id"]).notna())]
344 |     elif dataset == "calendar":
345 |         result["date"] = _date(result["date"]).dt.strftime("%Y-%m-%d")
346 |         if "price" in result.columns:
347 |             result["price"] = price(result["price"])
348 |             result.loc[flags["missing_calendar_price"] | flags["invalid_calendar_price"] , "price"] = float("nan")
349 |         result["available"] = result["available"].astype("string").str.lower().str.strip()
350 |         result.loc[flags["invalid_calendar_availability"] , "available"] = pd.NA
351 |         result = result.loc[~(flags["missing_calendar_date"] | flags["invalid_calendar_date"])]
352 |         result = result.loc[~(frame.loc[result.index].duplicated() & id_key(frame.loc[result.index , "listing_id"]).notna())]
353 |     elif dataset == "reviews":
354 |         result["comments"] = result["comments"].map(clean_comment)
355 |         result["date"] = _date(result["date"]).dt.strftime("%Y-%m-%d")
356 |         result = result.loc[~(frame.duplicated() & id_key(frame["id"]).notna())]
357 |     else:
358 |         raise ValueError(f"Unknown dataset: {dataset}")
359 |     return result.copy()
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L332 | Khai báo hàm `apply_qa_policy` nhận tên tập dữ liệu, bảng dữ liệu, bảng cờ và từ điển `config`. | Khởi tạo hàm thực thi chính sách làm sạch. | Tập trung toàn bộ logic biến đổi dữ liệu vào một nơi duy nhất. |
| L333 | `result = frame.copy()` | Biến `result` là một bản sao độc lập của DataFrame đầu vào. | Tránh gây lỗi cảnh báo `SettingWithCopyWarning` và không làm biến đổi DataFrame ban đầu. |
| L334 | Kiểm tra nhánh: `if dataset == "listings":`. | Bắt đầu khối xử lý riêng cho bảng listings. | Phân nhánh xử lý chuyên biệt theo schema từng bảng. |
| L335 | `result["numeric_price"] = price(result["price"])` | Tạo cột giá đã làm sạch về số thực `numeric_price`. | Chuẩn bị cột số thực phục vụ tính toán sau này. |
| L336 | `result.loc[flags["missing_price"] &#124; flags["invalid_price"] &#124; flags["invalid_price_domain"], "price"] = float("nan")` | Gán giá trị `NaN` vào cột `price` tại các dòng vi phạm giá thiếu, giá sai chuỗi, hoặc giá <= 0. | Triết lý Soft-Cleaning: xóa giá trị giá hỏng về NaN nhưng vẫn giữ nguyên căn hộ để phân tích các chỉ số khác. |
| L337-L338 | Duyệt qua 4 cột: `minimum_nights`, `maximum_nights`, `availability_365`, `review_scores_rating` và ép kiểu số bằng hàm `number()`. | 4 cột được ép kiểu về số thực float64. | Đảm bảo các cột số học không bị dính chuỗi ký tự lỗi. |
| L339 | Gán `NaN` vào `minimum_nights` nếu bị vi phạm số đêm âm hoặc số đêm tối thiểu > tối đa: `result.loc[flags["invalid_min_nights"] &#124; flags["inconsistent_nights"], "minimum_nights"] = float("nan")`. | Cột `minimum_nights` được làm sạch. | Xóa giá trị số đêm phi lý về mặt toán học. |
| L340 | Gán `NaN` vào `maximum_nights` nếu bị vi phạm `inconsistent_nights`. | Cột `maximum_nights` được làm sạch. | Xóa cả hai đầu biên đêm khi phát hiện sự bất nhất. |
| L341 | Gán `NaN` vào `review_scores_rating` nếu vi phạm `invalid_rating` (điểm ngoài thang 1-5). | Cột điểm đánh giá được làm sạch. | Ngăn điểm đánh giá bất thường làm sai lệch điểm trung bình thành phố. |
| L342 | Gán `NaN` vào `availability_365` nếu vi phạm `invalid_availability` hoặc `missing_availability`. | Cột số ngày trong năm được làm sạch. | Loại bỏ các số ngày phi lý (như âm hoặc > 365 ngày). |
| L343 | Lọc loại bỏ các dòng trùng lặp hoàn toàn về nội dung: `result = result.loc[~(frame.drop(columns=["analysis_area"], errors="ignore").duplicated() & id_key(frame["id"]).notna())]`. | Bảng `result` bị giảm dòng nếu có dòng trùng lặp tuyệt đối (exact duplicates). | Chỉ loại bỏ dòng khi tất cả các trường dữ liệu đều giống nhau y hệt (trừ cột vùng mới gán), bảo vệ tính toàn vẹn của tập mẫu. |
| L344 | Kiểm tra nhánh: `elif dataset == "calendar":`. | Bắt đầu khối xử lý cho bảng calendar. | Xử lý riêng cho dữ liệu lịch phòng 365.000 dòng. |
| L345 | `result["date"] = _date(result["date"]).dt.strftime("%Y-%m-%d")` | Chuẩn hóa cột ngày về chuỗi định dạng `YYYY-MM-DD`. | Đảm bảo 100% ngày tháng đều có định dạng nhất quán. |
| L346-L348 | Kiểm tra nếu có cột `price`: ép kiểu số và gán `NaN` vào các ô giá trên lịch bị thiếu hoặc <= 0: `result.loc[flags["missing_calendar_price"] &#124; flags["invalid_calendar_price"], "price"] = float("nan")`. | Cột giá trên lịch được làm sạch về `NaN`. | Xử lý mềm cho giá lịch phòng. |
| L349 | `result["available"] = result["available"].astype("string").str.lower().str.strip()` | Chuẩn hóa cột available về chuỗi thường `'t'` hoặc `'f'`. | Đồng nhất ký tự logic. |
| L350 | Gán `pd.NA` vào cột `available` nếu vi phạm `invalid_calendar_availability`. | Ô không phải 't'/'f' biến thành giá trị khuyết thiếu NA. | Không xóa dòng lịch mà chỉ gỡ bỏ giá trị trạng thái không xác định. |
| L351 | `result = result.loc[~(flags["missing_calendar_date"] &#124; flags["invalid_calendar_date"])]` | Loại bỏ hoàn toàn các dòng lịch bị thiếu ngày hoặc ngày không hợp lệ. | Đây là ngoại lệ cần xóa dòng: dòng lịch mà không biết là ngày nào thì hoàn toàn vô giá trị. |
| L352 | Loại bỏ các dòng trùng lặp tuyệt đối trên bảng calendar có ID hợp lệ. | Bảng calendar giảm bớt dòng trùng. | Đảm bảo mỗi căn hộ chỉ có 1 dòng lịch cho mỗi ngày. |
| L353 | Kiểm tra nhánh: `elif dataset == "reviews":`. | Bắt đầu khối xử lý cho bảng nhận xét reviews. | Xử lý văn bản và thời gian review. |
| L354 | `result["comments"] = result["comments"].map(clean_comment)` | Làm sạch chuỗi nhận xét của khách: giải mã HTML, bỏ thẻ `<br>`, gom khoảng trắng. | Chuẩn bị văn bản sạch cho NLP. |
| L355 | Chuẩn hóa ngày review về `YYYY-MM-DD`. | Cột ngày review đồng nhất định dạng. | Giúp lọc theo mốc thời gian dễ dàng. |
| L356 | Loại bỏ các dòng review trùng lặp tuyệt đối có ID hợp lệ. | Bảng reviews được loại bỏ bản ghi trùng hoàn toàn. | Ngăn review bị đếm trùng nhiều lần. |
| L357-L358 | `else: raise ValueError(f"Unknown dataset: {dataset}")` | Báo lỗi nếu tên dataset lạ không hợp lệ. | Bắt lỗi gõ sai tên dataset. |
| L359 | `return result.copy()` | Trả về DataFrame đã được làm sạch hoàn tất. | Kết thúc hàm. |

- **Dry-run Minh họa Biến đổi Dữ liệu trong `apply_qa_policy`**:
  - *Giả định*: Bảng listings có 2 dòng căn hộ gặp lỗi:
    - Căn hộ 1 (`id=101`): `price = "-20 EUR"`, `minimum_nights = 5`, `maximum_nights = 2`, `review_scores_rating = 4.8`.
    - Căn hộ 2 (`id=102`): `price = "\$150.00"`, `minimum_nights = 2`, `maximum_nights = 10`, `review_scores_rating = 6.5`.
  - *Trước khi áp dụng policy*:
    - Dòng 1 bị đánh cờ `invalid_price_domain = True` (giá âm), `inconsistent_nights = True` (5 > 2).
    - Dòng 2 bị đánh cờ `invalid_rating = True` (điểm 6.5 vượt trần 5.0).
  - *Sau khi áp dụng policy (Dòng L336-L342)*:
    - Dòng 1: `price` được gán thành `NaN` (không bị xóa dòng!); `minimum_nights` thành `NaN`, `maximum_nights` thành `NaN`; `review_scores_rating` vẫn giữ nguyên `4.8`.
    - Dòng 2: `price` giữ nguyên `150.0`; `minimum_nights = 2`, `maximum_nights = 10` giữ nguyên; `review_scores_rating` được gán thành `NaN`.
  - *Kết quả nghiệp vụ*: Cả 2 căn hộ vẫn còn nguyên vẹn trong tập mẫu 1.000 căn hộ của Porto, chỉ những trường dữ liệu vi phạm mới bị xóa giá trị (set NaN), bảo tồn tối đa kích thước tập mẫu nghiệp vụ.

- **Mẫu chạy thử trên dữ liệu thật (3 dòng `listings` + 2 dòng `calendar` + 2 dòng `reviews` từ `data/raw/` -> `data/processed/`)**:
  - **Nhóm `listings` (`2026-06-23`, lọc 3 dòng mẫu thật):**

| `id` thật | Đầu vào thô (`price`, `min/max_nights`, `rating`, `availability_365`) | Cờ vi phạm đầu vào | Kết quả sau `apply_qa_policy` (`L334-L343`) |
|---|---|---|---|
| `1368894140019715095` | `price="$42.73"`, `3/150`, `rating=NaN`, `avail=364` | Toàn `False` | Giữ dòng; `numeric_price=42.73`, `price="$42.73"`, `rating=NaN` |
| `35304928` | `price=NaN`, `1/1125`, `rating=4.7`, `avail=340` | `missing_price=True` | **Không xóa dòng**; `price=NaN`, `numeric_price=NaN`, giữ nguyên `rating=4.7`, `avail=340.0` |
| `45270999` | `price="$530.00"`, `1/365`, `rating=4.95`, `avail=218` | `price_outlier=True` | **Không xóa và không set NaN**; `price="$530.00"`, `numeric_price=530.0` |

  - **Nhóm `calendar` (2 dòng thật từ `2025-09-21` và `2026-06-23`, `L344-L352`):**
    - `2025-09-21` (`listing_id='7081211', date='2025-09-21', available='f', price=NaN`): `missing_calendar_price=True` -> giữ dòng, cột `price` đặt `NaN`, `available` chuẩn hóa `'f'`, `date='2025-09-21'`.
    - `2026-06-23` (`listing_id='105347', date='2026-06-25', available='f'`, không có cột `price`): nhánh `if "price" in result.columns:` là `False` -> bỏ qua bước gán giá, giữ nguyên dòng và `date='2026-06-25'`.
  - **Nhóm `reviews` (2 dòng thật từ `2026-06-23`, `L353-L356`):**
    - `id='8103561'` (`listing_id='1657483', date='2013-10-15'`) và `id='977456428494521626'` (`listing_id='105347', date='2023-09-10'`): `clean_comment` xóa các thẻ `<br/>` thành `" "`, giữ nguyên đủ 5.000 dòng (0 exact duplicate bị xóa).

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao hệ thống không xóa bỏ dòng căn hộ khi `price <= 0` mà chỉ set `price = NaN`?
    *Đáp án*: Vì nếu xóa cả dòng căn hộ, số lượng căn hộ mẫu của Porto sẽ bị sụt giảm (không còn đủ 1.000 căn hộ được phân công). Hơn nữa, căn hộ đó vẫn có thể có dữ liệu hợp lệ về số lượng phòng trống (availability) hoặc vị trí địa lý để tính các KPI khác.
  - *Câu hỏi 2*: Tại sao trong bảng `calendar`, dòng bị lỗi ngày (`missing_calendar_date` hoặc `invalid_calendar_date`) lại bị xóa hẳn khỏi bảng?
    *Đáp án*: Vì bản chất của bảng lịch phòng là theo dõi biến động giá và phòng trống theo thời gian (Time-series). Nếu một bản ghi lịch không biết xảy ra vào ngày nào thì không thể sắp xếp theo chuỗi thời gian hay tính toán tỷ lệ lấp đầy theo tháng/năm, nên bắt buộc phải xóa bỏ.

---

## 2. Hàm `kpis` (L362-L376)
- **Chữ ký và Vai trò (L362-L376)**: `def kpis(dataset: str , frame: pd.DataFrame , config: dict[str , Any]) -> dict[str , Any]`: Tính toán 4 chỉ số chẩn đoán nhanh trước và sau khi làm sạch để đánh giá mức độ biến động của dữ liệu.
- **Mã nguồn thực tế (`src/qa.py` L362-L376)**:

```python
362 | def kpis(dataset: str , frame: pd.DataFrame , config: dict[str , Any]) -> dict[str , Any]:
363 |     if dataset == "listings":
364 |         n_price = price(frame["price"]).astype("float64")
365 |         rating = number(frame["review_scores_rating"])
366 |         return {
367 |             "unique_listings": float(frame["id"].nunique()),
368 |             "median_price_eur": float(n_price.median()),
369 |             "high_rating_share_pct": float(rating.ge(config["qa"].get("high_rating_threshold", 4.5)).sum() / rating.notna().sum() * 100) if rating.notna().any() else float("nan"),
370 |         }
371 |     if dataset == "calendar":
372 |         valid = frame["available"].astype("string").str.lower().isin(["t" , "f"])
373 |         return {"available_days_share_pct": float(frame.loc[valid, "available"].astype("string").str.lower().eq("t").mean() * 100)}
374 |     if dataset == "reviews":
375 |         return {"review_rows": float(len(frame))}
376 |     raise ValueError(dataset)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L362 | Khai báo hàm `kpis` nhận dataset, frame và `config`. | Khởi tạo hàm tính chỉ số chẩn đoán. | Dùng chung cho cả frame gốc và frame sau làm sạch. |
| L363 | Kiểm tra nhánh: `if dataset == "listings":`. | Tính 3 chỉ số cho tập listings: | Đánh giá toàn diện căn hộ. |
| L364-L365 | Chuyển đổi giá về float64: `n_price = price(frame["price"])` và rating sang số thực: `rating = number(frame["review_scores_rating"])`. | Hai Series số thực. | Chuẩn bị dữ liệu tính toán thống kê. |
| L367 | `"unique_listings": float(frame["id"].nunique())` | Số lượng căn hộ duy nhất. | Phát hiện xem có bị mất căn hộ nào sau khi lọc trùng lặp không. |
| L368 | `"median_price_eur": float(n_price.median())` | Trung vị giá phòng (Euro). | Trung vị ít bị ảnh hưởng bởi giá ngoại lai hơn so với trung bình cộng. |
| L369 | `"high_rating_share_pct": float(rating.ge(config["qa"].get("high_rating_threshold", 4.5)).sum() / rating.notna().sum() * 100) if rating.notna().any() else float("nan")` | Tỷ lệ phòng có điểm đánh giá cao (`>= 4.5`, lấy từ `high_rating_threshold` trong YAML, mặc định `4.5`). | Kiểm tra xem tỷ lệ phòng chất lượng cao thay đổi ra sao trước và sau khi loại bỏ điểm lỗi, đồng thời tránh chia cho 0 nếu toàn bộ rating bị trống. |
| L371-L373 | Kiểm tra nhánh: `if dataset == "calendar":`: lọc các dòng có `available` thuộc `["t", "f"]` và tính tỷ lệ phần trăm số ngày phòng trống: `eq("t").mean() * 100`. | Trả về chỉ số `"available_days_share_pct"`. | Đánh giá tỷ lệ sẵn sàng đón khách của toàn bộ thị trường trên lịch. |
| L374-L375 | Kiểm tra nhánh: `if dataset == "reviews":`: đếm tổng số dòng nhận xét: `len(frame)`. | Trả về chỉ số `"review_rows"`. | Theo dõi sự hao hụt số lượng review nếu có xóa bản ghi trùng lặp. |
| L376 | `raise ValueError(dataset)` | Báo lỗi nếu truyền tên dataset không xác định. | Ngăn chặn lỗi gõ sai tên. |

- **Mẫu chạy thử trên dữ liệu thật (`reports/qa_report.csv` dòng `__overall_kpi_impact__`)**:

| Snapshot | Dataset | `kpi_name` | `kpi_before` (Raw) | `kpi_after` (Cleaned) | `kpi_delta` |
|---|---|---|---:|---:|---:|
| `2025-12-25` | `listings` | `median_price_eur` | `NaN` | `NaN` | `NaN` (trống 1000/1000 giá) |
| `2026-06-23` | `listings` | `unique_listings` | `1000.0` | `1000.0` | `0.0` |
| `2026-06-23` | `listings` | `median_price_eur` | `118.41499999999999` | `118.41499999999999` | `0.0` |
| `2026-06-23` | `listings` | `high_rating_share_pct` | `88.51282051282051` | `88.51282051282051` | `0.0` |
| `2026-06-23` | `calendar` | `available_days_share_pct` | `68.36684931506849` | `68.36684931506849` | `0.0` |
| `2026-06-23` | `reviews` | `review_rows` | `5000.0` | `5000.0` | `0.0` |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Mục đích của việc so sánh `kpis` trước và sau QA là gì?
    *Đáp án*: Giúp chuyên viên kiểm toán dữ liệu đo lường được sự thay đổi (delta = after - before): ví dụ sau khi xóa giá <= 0 thì giá trung vị tăng lên bao nhiêu, tỷ lệ phòng đánh giá cao bị lệch bao nhiêu phần trăm, qua đó chứng minh tính hợp lý của quy tắc làm sạch.

---

## 3. Hàm `summarize_flags` (L378-L389)
- **Chữ ký và Vai trò (L378-L389)**: `def summarize_flags(flags: pd.DataFrame , snapshot_date: str , dataset: str) -> pd.DataFrame`: Tổng hợp số lượng dòng và tỷ lệ phần trăm bị ảnh hưởng bởi từng quy tắc kiểm toán, tạo ra cấu trúc dòng chuẩn **13 cột** để ghi vào `reports/qa_report.csv`.
- **Mã nguồn thực tế (`src/qa.py` L378-L389)**:

```python
378 | def summarize_flags(flags: pd.DataFrame , snapshot_date: str , dataset: str) -> pd.DataFrame:
379 |     total = len(flags)
380 |     rows = []
381 |     for rule , (condition , reason , action ) in RULES[dataset].items():
382 |         affected = flags[rule].sum()
383 |         rows.append({"snapshot_date": snapshot_date, "dataset": dataset, "rule": rule,
384 |                     "condition": condition, "reason": reason, "action": action,
385 |                     "affected_rows": int(affected), "affected_rows_pct": round(affected / total * 100, 2) if total else 0.0,
386 |                     "total_rows": total, "kpi_name": "", "kpi_before": float("nan"),
387 |                     "kpi_after": float("nan"), "kpi_delta": float("nan")})
388 |         
389 |     return pd.DataFrame(rows)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L378 | Khai báo hàm `summarize_flags` nhận bảng cờ, ngày snapshot và tên dataset. | Khởi tạo hàm tổng hợp thống kê. | Thực hiện thống kê định lượng trên các cột cờ. |
| L379 | `total = len(flags)` | Biến số nguyên `total` lưu tổng số dòng dữ liệu của bảng. | Làm mẫu số để tính tỷ lệ phần trăm. |
| L380 | `rows = []` | Danh sách chứa các từ điển dòng báo cáo. | Khởi tạo danh sách tích lũy. |
| L381 | Vòng lặp `for rule, (condition, reason, action) in RULES[dataset].items():`. | Duyệt qua từng quy tắc trong bộ `RULES` của tập dữ liệu tương ứng. | Đảm bảo không bỏ sót bất kỳ quy tắc nào. |
| L382 | `affected = flags[rule].sum()` | Biến số nguyên `affected` đếm số lượng dòng bị đánh cờ `True` cho quy tắc đó. | Tổng hợp số dòng vi phạm trên cả cột. |
| L383-L387 | Thêm từ điển dòng vào `rows` gồm đúng **13 cột**: `snapshot_date`, `dataset`, `rule`, `condition`, `reason`, `action`, `affected_rows`, `affected_rows_pct`, `total_rows`, `kpi_name`, `kpi_before`, `kpi_after`, `kpi_delta` (4 cột KPI để rỗng/`nan` cho dòng rule thường). | Danh sách `rows` được bổ sung dòng thống kê mới. | Tạo bảng tổng hợp có cấu trúc chuẩn 13 cột để xuất báo cáo CSV `reports/qa_report.csv`. |
| L389 | `return pd.DataFrame(rows)` | Trả về DataFrame tổng hợp báo cáo kiểm toán cho snapshot và dataset đó. | Kết thúc hàm. |

- **Mẫu chạy thử trên dữ liệu thật (`2026-06-23`, `listings`, `total = 1000`)**:
  - Với quy tắc `missing_price`: `flags["missing_price"].sum() = 20` -> `affected_rows = 20`, `affected_rows_pct = round(20 / 1000 * 100, 2) = 2.0`, `total_rows = 1000`.
  - Với quy tắc `price_outlier`: `flags["price_outlier"].sum() = 77` -> `affected_rows = 77`, `affected_rows_pct = 7.7`, `total_rows = 1000` (khớp nguyên văn dòng 106 và 109 của `reports/qa_report.csv`).

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Biểu thức `round(affected / total * 100, 2) if total else 0.0` giải quyết trường hợp biến cố nào?
    *Đáp án*: Biểu thức này bảo vệ hệ thống khỏi lỗi chia cho 0 (`ZeroDivisionError`) trong trường hợp một tập dữ liệu bị trống rỗng (`total = 0`).

---

## 4. Hàm `run_qa` (L392-L490)
- **Chữ ký và Vai trò (L392-L490)**: `def run_qa(data_by_snapshot, config, report_path, processed_path) -> pd.DataFrame`: Hàm điều phối tối cao của toàn bộ tiến trình kiểm soát chất lượng dữ liệu:
  - Chạy qua 2 lượt (Two-pass Architecture): Lượt 1 tính toán toàn bộ cờ của 4 snapshot để xác định danh sách các quy tắc có ít nhất một vi phạm trên toàn bộ 4 mốc (`active_rules`); Lượt 2 áp dụng chính sách làm sạch, gắn các cột cờ `flag_{rule}` đồng nhất vào các tệp CSV sạch, tính delta KPI và xuất tệp báo cáo `reports/qa_report.csv`.
- **Mã nguồn thực tế (`src/qa.py` L392-L490)**:

```python
392 | def run_qa(data_by_snapshot: Mapping[str, Mapping[str, pd.DataFrame]],
393 |            config: dict[str, Any], report_path: Path,
394 |            processed_path: Path) -> pd.DataFrame:
395 |     if not data_by_snapshot:
396 |         raise ValueError("No snapshots provided")
397 | 
398 |     cross = check_cross_snapshots(data_by_snapshot)
399 | 
400 |     # Tính toán cờ cảnh báo một lần, sau đó chỉ chọn các quy tắc ảnh hưởng tới ít nhất một dòng
401 |     # trên cả bốn snapshot. Điều này giúp giữ cấu trúc cột các file CSV đã làm sạch được nhất quán.
402 |     flags_by_snapshot = {}
403 |     active_rules = {dataset: set() for dataset in DATASETS}
404 |     for snapshot, datasets in sorted(data_by_snapshot.items()):
405 |         snapshot = str(snapshot)
406 |         if not all(name in datasets for name in DATASETS):
407 |             raise ValueError(f"Snapshot {snapshot} requires: {DATASETS}")
408 |         for dataset in DATASETS:
409 |             raw = datasets[dataset].reset_index(drop=True)
410 |             if dataset == "listings":
411 |                 flags = check_listings(raw, config)
412 |             elif dataset == "calendar":
413 |                 flags = check_calendar(raw)
414 |             else:
415 |                 flags = check_review(raw)
416 |             flags_by_snapshot[(snapshot, dataset)] = flags
417 |             active_rules[dataset].update(rule for rule in RULES[dataset] if flags[rule].any())
418 |     active_cross_rules = {
419 |         rule for rule in RULES["cross_snapshot"]
420 |         if any(df[rule].any() for df in cross.values())
421 |     }
422 | 
423 |     reports = []
424 |     for snapshot, datasets in sorted(data_by_snapshot.items()):
425 |         snapshot = str(snapshot)
426 |         if not all(name in datasets for name in DATASETS):
427 |             raise ValueError(f"Snapshot {snapshot} requires: {DATASETS}")
428 |         for dataset in ("listings", "calendar", "reviews"):
429 |             raw = datasets[dataset].copy().reset_index(drop=True)
430 |             flags = flags_by_snapshot[(snapshot, dataset)]
431 | 
432 |             summary = summarize_flags(flags, snapshot, dataset)
433 |             if dataset == "calendar" and "price" not in raw.columns:
434 |                 summary.loc[len(summary)] = {
435 |                     "snapshot_date": snapshot, "dataset": dataset,
436 |                     "rule": "missing_calendar_price_column",
437 |                     "condition": "Calendar price column absent",
438 |                     "reason": "Price not supplied in this snapshot schema",
439 |                     "action": "Record schema difference; skip row-level price checks",
440 |                     "affected_rows": 0, "affected_rows_pct": 0.0,
441 |                     "total_rows": len(raw), "kpi_name": "",
442 |                     "kpi_before": float("nan"), "kpi_after": float("nan"),
443 |                     "kpi_delta": float("nan")
444 |                 }
445 |             cleaned = apply_qa_policy(dataset, raw, flags, config)
446 |             # Chuẩn hóa ID trong kết quả đầu ra đã xử lý, không chuẩn hóa trực tiếp trên DataFrame gốc.
447 |             if dataset == "listings":
448 |                 cleaned["id"] = id_key(cleaned["id"])
449 |             elif dataset == "calendar":
450 |                 cleaned["listing_id"] = id_key(cleaned["listing_id"])
451 |             else:
452 |                 cleaned["id"] = id_key(cleaned["id"])
453 |                 cleaned["listing_id"] = id_key(cleaned["listing_id"])
454 | 
455 |             before, after = kpis(dataset, raw, config), kpis(dataset, cleaned, config)
456 |             for name in before:
457 |                 old, new = before[name], after[name]
458 |                 summary.loc[len(summary)] = {
459 |                     "snapshot_date": snapshot, "dataset": dataset,
460 |                     "rule": "__overall_kpi_impact__", "condition": "Before vs after QA",
461 |                     "reason": "KPI diagnostic", "action": "Compare", "affected_rows": 0,
462 |                     "affected_rows_pct": 0.0, "total_rows": len(raw),
463 |                     "kpi_name": name, "kpi_before": old, "kpi_after": new,
464 |                     "kpi_delta": new - old
465 |                 }
466 |             if dataset == "reviews" and str(snapshot) in cross:
467 |                 summary = pd.concat([
468 |                     summary,
469 |                     summarize_flags(cross[snapshot], snapshot, "cross_snapshot")
470 |                 ], ignore_index=True)
471 |             reports.append(summary)
472 | 
473 |             # Gắn các cờ QA ban đầu vào các dòng CÒN LẠI sau khi áp dụng chính sách QA.
474 |             # Căn chỉnh chỉ mục là rất quan trọng: các chính sách có thể loại bỏ dòng trùng lặp hoặc ngày không hợp lệ.
475 |             for rule in RULES[dataset]:
476 |                 if rule in active_rules[dataset]:
477 |                     cleaned[f"flag_{rule}"] = flags.loc[cleaned.index, rule].astype(bool)
478 |             if dataset == "reviews" and snapshot in cross:
479 |                 for rule in RULES["cross_snapshot"]:
480 |                     if rule in active_cross_rules:
481 |                         cleaned[f"flag_{rule}"] = cross[snapshot].loc[cleaned.index, rule].astype(bool)
482 | 
483 |             out = Path(processed_path) / str(snapshot)
484 |             out.mkdir(parents=True, exist_ok=True)
485 |             cleaned.to_csv(out / f"{dataset}.csv", index=False)
486 | 
487 |     report = pd.concat(reports, ignore_index=True)
488 |     Path(report_path).parent.mkdir(parents=True, exist_ok=True)
489 |     report.to_csv(report_path, index=False)
490 |     return report
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L392-L394 | Khai báo chữ ký hàm `run_qa` với các tham số dữ liệu, cấu hình và đường dẫn xuất báo cáo. | Khởi tạo hàm điều phối toàn cục. | Điểm tập trung duy nhất để chạy toàn bộ module QA. |
| L395-L396 | Kiểm tra `not data_by_snapshot`: ném lỗi `ValueError("No snapshots provided")`. | Ngăn chặn việc chạy kiểm toán trên tập dữ liệu rỗng. | Bắt lỗi thiếu snapshot. |
| L398 | `cross = check_cross_snapshots(data_by_snapshot)` | Biến `cross` lưu kết quả kiểm toán xuyên snapshot cho reviews. | Thực hiện kiểm toán xuyên không gian - thời gian trước tiên. |
| L402-L403 | Khởi tạo `flags_by_snapshot = {}` và từ điển tập hợp `active_rules` cho cả 3 dataset. | Hai biến lưu trữ cờ và tập hợp các quy tắc thực sự có vi phạm. | Chuẩn bị cho kiến trúc quét 2 lượt (Two-pass). |
| L404-L417 | **Lượt quét 1 (Pass 1)**: Duyệt qua cả 4 snapshot và 3 dataset: gọi các hàm kiểm tra `check_listings`, `check_calendar`, `check_review`, lưu kết quả vào `flags_by_snapshot` và cập nhật `active_rules` bằng `.update()`. | Xác định chính xác những quy tắc nào có phát sinh vi phạm ở ít nhất 1 dòng trên toàn bộ 4 mốc thời gian. | **Điểm nhấn kiến trúc**: Giúp tất cả các tệp CSV xuất ra ở cả 4 snapshot luôn có cùng cấu trúc cột giống nhau 100%, không bị lệch cột giữa các snapshot. |
| L418-L421 | Xác định `active_cross_rules` cho các quy tắc xuyên snapshot có xuất hiện vi phạm. | Tập hợp các cờ xuyên mốc thời gian cần gắn. | Đảm bảo tính đồng nhất của bảng reviews. |
| L423 | `reports = []` | Danh sách chứa các DataFrame báo cáo tổng hợp. | Chuẩn bị gom tất cả báo cáo con. |
| L424-L430 | **Lượt quét 2 (Pass 2)**: Duyệt lại từng snapshot và từng dataset: lấy dữ liệu gốc `raw` và lấy bảng cờ đã tính sẵn từ `flags_by_snapshot`. | Tái sử dụng cờ đã tính ở Lượt 1. | Tránh việc phải tính toán lại cờ hai lần, tiết kiệm thời gian thực thi. |
| L432 | `summary = summarize_flags(flags, snapshot, dataset)` | Bảng thống kê vi phạm cho dataset này. | Tạo dòng thống kê tỷ lệ vi phạm. |
| L433-L444 | Kiểm tra nếu dataset là calendar mà schema không có cột `price`: thêm dòng thống kê đặc biệt `missing_calendar_price_column` vào báo cáo. | Báo cáo ghi nhận sự khác biệt schema của calendar. | Ghi nhận rõ ràng về mặt kiểm toán mà không làm dừng quy trình. |
| L445 | `cleaned = apply_qa_policy(dataset, raw, flags, config)` | Bảng dữ liệu đã được áp dụng chính sách làm sạch. | Thực thi biến đổi dữ liệu, xóa lỗi về NaN và gỡ trùng lặp. |
| L447-L453 | Chuẩn hóa ID trên bảng đã làm sạch bằng hàm `id_key`: ép cột `id` và `listing_id` về chuỗi số nguyên thuần túy. | Tất cả ID trong tệp đầu ra đều được chuẩn hóa hoàn hảo. | Khắc phục triệt để lỗi định dạng float `.0` trên tệp kết quả. |
| L455-L465 | Tính `before` và `after` KPI bằng hàm `kpis`: thêm dòng chẩn đoán `__overall_kpi_impact__` vào `summary` gồm giá trị cũ, mới và `kpi_delta`. | Báo cáo bổ sung thông tin so sánh trước và sau làm sạch. | Giúp người đọc báo cáo đánh giá trực quan tác động của QA. |
| L466-L470 | Nếu là tập reviews: ghép thêm bảng thống kê cờ xuyên snapshot từ `cross[snapshot]`. | Báo cáo reviews có đầy đủ cả cờ nội tại lẫn cờ xuyên snapshot. | Hoàn tất báo cáo cho reviews. |
| L471 | `reports.append(summary)` | Tích lũy báo cáo của dataset này vào danh sách chung. | Gom báo cáo. |
| L475-L477 | Gắn các cột cờ tích cực vào bảng đã làm sạch: `cleaned[f"flag_{rule}"] = flags.loc[cleaned.index, rule].astype(bool)`. Căn chỉnh chỉ mục dùng `.loc[cleaned.index]`. | Bảng `cleaned` được bổ sung các cột cờ `flag_*`. | Căn chỉnh chỉ mục chính xác vì `apply_qa_policy` có thể đã xóa bớt một số dòng trùng lặp hoặc ngày hỏng. |
| L478-L481 | Nếu là reviews: gắn tiếp các cột cờ xuyên snapshot vào `cleaned`. | Bảng reviews có thêm `flag_repeated_review_id_cross_snapshot`. | Cung cấp dấu vết phân tích xuyên mốc cho các bước sau. |
| L483-L485 | Tạo thư mục `data/processed/{snapshot}` và lưu tệp CSV đã làm sạch bằng `.to_csv(..., index=False)`. | 3 tệp CSV sạch được ghi xuống ổ đĩa cho mỗi snapshot. | Cung cấp nguồn dữ liệu sạch nhất quán duy nhất cho toàn bộ pipeline. |
| L487-L490 | Gộp toàn bộ `reports` thành DataFrame `report`, tạo thư mục cha và ghi ra `reports/qa_report.csv`, trả về `report`. | Tệp báo cáo kiểm toán toàn diện được lưu xuống ổ đĩa. | Hoàn thành 100% tiến trình kiểm soát chất lượng. |

- **Mẫu chạy thử trên dữ liệu thật (Luồng Two-pass trên 2 mốc thật `2025-09-21` và `2026-06-23`)**:
  1. **Tiền xử lý (`L398`):** `check_cross_snapshots` gom 5.000 `reviews` qua các mốc -> tìm ra `5.000` ID lặp lại (`repeated_review_id_cross_snapshot`) và `0` ID xung đột.
  2. **Lượt quét 1 (Pass 1, `L404-L421`):**
     - Tại `2025-09-21`: `listings` bật `missing_price` (`56`) và `price_outlier` (`77`); `calendar` có cột `price` rỗng nên bật `missing_calendar_price` (`365.000` dòng).
     - Tại `2026-06-23`: `listings` bật `missing_price` (`20`) và `price_outlier` (`77`); `calendar` không có cột `price` nên bật `0` cờ.
     - Kết thúc Pass 1: `active_rules["listings"] = {"missing_price", "price_outlier"}`, `active_rules["calendar"] = {"missing_calendar_price"}`, `active_cross_rules = {"repeated_review_id_cross_snapshot"}`.
  3. **Lượt quét 2 (Pass 2, `L424-L485`):**
     - Tại `2026-06-23/calendar.csv`: dù Pass 1 có 0 vi phạm giá lịch, Pass 2 vẫn gắn cột `flag_missing_calendar_price` (toàn `False`) để khớp schema `8/6` cột với `2025-09-21/calendar.csv`, đồng thời ghi thêm dòng `missing_calendar_price_column` vào `qa_report.csv`.
     - Xuất đồng bộ 3 file sạch cho mỗi snapshot và gộp `138` dòng thống kê ra `reports/qa_report.csv`.

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao hàm `run_qa` phải thiết kế theo kiến trúc 2 lượt (Two-pass) thay vì làm sạch và ghi tệp ngay ở lượt đầu tiên?
    *Đáp án*: Nếu chỉ chạy 1 lượt, giả sử ở snapshot 1 có căn hộ bị lỗi `suspicious_min_nights` nhưng snapshot 2 không có, thì tệp CSV của snapshot 1 sẽ có thêm cột `flag_suspicious_min_nights` còn snapshot 2 lại không có cột này, làm lệch số lượng cột giữa các tệp CSV đã xử lý. Kiến trúc 2 lượt quét toàn bộ 4 snapshot trước để lấy tập hợp `active_rules` chung, đảm bảo tất cả các tệp CSV đầu ra ở cả 4 snapshot đều có chung một bộ cột giống nhau tuyệt đối.
  - *Câu hỏi 2*: Tại sao ở dòng 477 phải dùng `.loc[cleaned.index, rule]` khi gắn cờ?
    *Đáp án*: Vì trong hàm `apply_qa_policy`, một số dòng bị trùng lặp tuyệt đối hoặc dòng lịch bị hỏng ngày đã bị xóa bỏ, khiến DataFrame `cleaned` có ít dòng hơn so với DataFrame `flags` ban đầu. Dùng `.loc[cleaned.index]` giúp căn chỉnh chỉ mục chính xác theo các dòng còn lại, ngăn ngừa lỗi lệch dòng hoặc ném ngoại lệ của Pandas.

---

## 5. Đối chiếu Số liệu Thực tế trong `reports/qa_report.csv` (138 dòng dữ liệu, 13 cột)

Khi đối chiếu trực tiếp kết quả chạy thực tế trên dữ liệu Porto tại `full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/qa_report.csv` và `data/processed/{snapshot}/*.csv`:
- **Tổng kích thước báo cáo**: 138 dòng dữ liệu (139 dòng gồm header), đúng **13 cột** (`snapshot_date`, `dataset`, `rule`, `condition`, `reason`, `action`, `affected_rows`, `affected_rows_pct`, `total_rows`, `kpi_name`, `kpi_before`, `kpi_after`, `kpi_delta`).
- **Tỷ lệ vi phạm thực tế trên 4 snapshot**:
  - `listings` (`total_rows = 1000` mỗi mốc):
    - `missing_price`: `2025-09-21` = `56` (`5.6%`), `2025-12-25` = `1000` (`100.0%`), `2026-03-26` = `53` (`5.3%`), `2026-06-23` = `20` (`2.0%`).
    - `price_outlier`: `2025-09-21` = `77` (`7.7%`), `2025-12-25` = `0` (`0.0%`), `2026-03-26` = `64` (`6.4%`), `2026-06-23` = `77` (`7.7%`).
    - 12 quy tắc còn lại của `listings` đều có `0` dòng vi phạm (`0.0%`).
  - `calendar` (`total_rows = 365000` mỗi mốc):
    - `missing_calendar_price`: `365000` (`100.0%`) ở `2025-09-21` và `2025-12-25` (có cột `price` nhưng trống 100%); `0` (`0.0%`) ở `2026-03-26` và `2026-06-23` kèm dòng ghi nhận khác biệt schema `missing_calendar_price_column`.
  - `reviews` & `cross_snapshot` (`total_rows = 5000` mỗi mốc):
    - 6 quy tắc nội tại `reviews`: `0` dòng vi phạm (`0.0%`).
    - `repeated_review_id_cross_snapshot`: `5000` (`100.0%`) ở cả 4 mốc; `conflicting_identity_cross_snapshot`: `0` (`0.0%`).
- **KPI chẩn đoán (`__overall_kpi_impact__`)**: Toàn bộ `kpi_delta = 0.0` (mốc `2025-12-25` có `median_price_eur` là `NaN` trước và sau QA); `median_price_eur` ở 3 mốc còn lại là `91.0` (`2025-09-21`), `110.67` (`2026-03-26`), `118.415` (`2026-06-23`); `available_days_share_pct` lần lượt là `70.39%`, `74.03%`, `68.32%`, `68.37%`.
- **Bộ cột cờ đồng nhất sau Pass 1 & Pass 2**: cả 4 snapshot đều xuất `flag_missing_price`, `flag_price_outlier` (trên `listings.csv`), `flag_missing_calendar_price` (trên `calendar.csv`), và `flag_repeated_review_id_cross_snapshot` (trên `reviews.csv`).
