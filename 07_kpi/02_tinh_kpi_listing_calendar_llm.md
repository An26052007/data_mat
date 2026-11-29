<!-- covers: kpi.py L305-L500 -->

# Phần 02: Tính Toán KPI Cấp Độ Listing, Calendar Và LLM (`kpi.py:L305-L500`)

[← Về tổng quan module](README.md)

Tài liệu này đi sâu giải phẫu 3 hàm tính toán cốt lõi chịu trách nhiệm sản sinh toàn bộ Bộ 8 KPI Kinh doanh Chuẩn của Porto cùng các chỉ số cơ cấu bổ trợ thị trường lưu trú.

---

## 1. Hàm `compute_listing_kpis` (`L306-L406`)

### Chữ ký & Vai trò (`L306-L406`)
- **Chữ ký:**
  ```python
  compute_listing_kpis(
      sub_df: pd.DataFrame,
      is_price_snapshot: bool,
      citywide_medians: dict[str, float]
  ) -> dict[str, Any]
  ```
- **Vai trò:** Tính toán các chỉ số kinh doanh cấp độ căn hộ (listing) cho một tập hợp phòng (theo từng khu vực địa lý hoặc toàn thành phố):
  + **Nhóm 1 (Giá cả):** KPI 1 (`median_price_eur`), giá trung bình (`mean_price_eur`), khoảng phân vị IQR (`iqr_price_eur`), và KPI 2 (`low_price_listing_share_pct` - Tỷ lệ phòng có giá tương đối thấp so với trung vị thành phố theo từng loại phòng). **Lưu ý nghiệp vụ:** Các chỉ số giá chỉ tính trên mốc chuẩn `2026-06-23` (`is_price_snapshot = True`); các mốc khác nhận `NaN`.
  + **Nhóm 3 (Chất lượng & Đánh giá):** KPI 5 (`high_rating_share_pct` - Tỷ lệ listing có điểm đánh giá >= 4.5/5), điểm trung vị rating (`median_rating_score`), và KPI 6 (`unrated_listing_share_pct` - Tỷ lệ listing chưa từng nhận đánh giá).
  + **Các chỉ số cơ cấu bổ trợ:** Tổng số phòng hoạt động (`active_listings`), số phòng đã có review (`reviewed_active_listings`), tỷ trọng phòng toàn bộ căn hộ (`entire_home_share_pct`), tỷ trọng phòng riêng (`private_room_share_pct`), tỷ lệ chủ nhà đa căn hộ (`multi_listing_host_share_pct`), và số ngày mở bán trung bình trong năm (`mean_available_days_365`).
- **Đầu vào:**
  + `sub_df`: Bảng dữ liệu listings của phân vùng hoặc loại phòng đang xét.
  + `is_price_snapshot`: Cờ boolean xác định xem mốc hiện tại có phải mốc giá chuẩn duy nhất hay không.
  + `citywide_medians`: Từ điển chứa giá trung vị toàn thành phố cho từng loại phòng (`{"Entire home/apt": float, "Private room": float}`).
- **Đầu ra:** Từ điển chứa 14 chỉ số tính toán chi tiết.

### Mã nguồn thực tế (`src/kpi.py:L306-L406`)

```python
306 | def compute_listing_kpis(
307 |     sub_df: pd.DataFrame,
308 |     is_price_snapshot: bool,
309 |     citywide_medians: dict[str, float]
310 | ) -> dict[str, Any]:
311 |     """
312 |     Tính toán các KPI cấp độ listing theo quy ước thống nhất của nhóm:
313 |     - Nhóm 1 (Giá cả): KPI 1 (Median price), KPI 2 (Tỷ lệ listing giá tương đối thấp).
314 |       * Chú ý: Chỉ tính trên snapshot 2026-06-23; các snapshot khác để NaN theo đúng quy ước.
315 |     - Nhóm 3 (Chất lượng): KPI 5 (Rating >= 4.5/5), KPI 6 (Listing chưa có đánh giá).
316 |     - Các chỉ số cơ cấu bổ trợ: active_listings, reviewed_active_listings, room_type shares, multi-host share.
317 |     """
318 |     active_listings = int(sub_df["id"].nunique())
319 |     if active_listings == 0:
320 |         return {
321 |             "active_listings": 0,
322 |             "reviewed_active_listings": 0,
323 |             "median_price_eur": np.nan,
324 |             "mean_price_eur": np.nan,
325 |             "iqr_price_eur": np.nan,
326 |             "valid_price_count": 0,
327 |             "low_price_listing_share_pct": np.nan,
328 |             "mean_available_days_365": np.nan,
329 |             "entire_home_share_pct": 0.0,
330 |             "private_room_share_pct": 0.0,
331 |             "multi_listing_host_share_pct": 0.0,
332 |             "high_rating_share_pct": np.nan,
333 |             "median_rating_score": np.nan,
334 |             "unrated_listing_share_pct": np.nan,
335 |         }
336 | 
337 |     reviewed_active = int((sub_df["number_of_reviews"] > 0).sum())
338 | 
339 |     if is_price_snapshot:
340 |         valid_prices = sub_df["numeric_price"].dropna()
341 |         valid_count = int(len(valid_prices))
342 |         if valid_count > 0:
343 |             median_price = round(float(valid_prices.median()), 2)
344 |             mean_price = round(float(valid_prices.mean()), 2)
345 |             q25 = float(valid_prices.quantile(0.25))
346 |             q75 = float(valid_prices.quantile(0.75))
347 |             iqr_price = round(q75 - q25, 2)
348 | 
349 |             low_price_mask = (
350 |                 ((sub_df["room_type"] == "Entire home/apt") & (sub_df["numeric_price"] <= citywide_medians.get("Entire home/apt", 0.0))) |
351 |                 ((sub_df["room_type"] == "Private room") & (sub_df["numeric_price"] <= citywide_medians.get("Private room", 0.0)))
352 |             )
353 |             low_price_count = int((low_price_mask & sub_df["numeric_price"].notna()).sum())
354 |             low_price_share = round((low_price_count / valid_count) * 100, 2)
355 |         else:
356 |             median_price = np.nan
357 |             mean_price = np.nan
358 |             iqr_price = np.nan
359 |             low_price_share = np.nan
360 |     else:
361 |         valid_count = int(sub_df["numeric_price"].notna().sum())
362 |         median_price = np.nan
363 |         mean_price = np.nan
364 |         iqr_price = np.nan
365 |         low_price_share = np.nan
366 | 
367 |     valid_avail = sub_df["availability_365"].dropna()
368 |     mean_avail_days = round(float(valid_avail.mean()), 2) if len(valid_avail) > 0 else np.nan
369 | 
370 |     entire_count = int((sub_df["room_type"] == "Entire home/apt").sum())
371 |     private_count = int((sub_df["room_type"] == "Private room").sum())
372 |     entire_share = round((entire_count / active_listings) * 100, 2)
373 |     private_share = round((private_count / active_listings) * 100, 2)
374 | 
375 |     multi_host_count = int((sub_df["calculated_host_listings_count"] > 1).sum())
376 |     multi_host_share = round((multi_host_count / active_listings) * 100, 2)
377 | 
378 |     rated_listings = sub_df["review_scores_rating"].dropna()
379 |     rated_count = len(rated_listings)
380 |     if rated_count > 0:
381 |         high_rating_count = int((rated_listings >= 4.5).sum())
382 |         high_rating_share = round((high_rating_count / rated_count) * 100, 2)
383 |         median_rating = round(float(rated_listings.median()), 2)
384 |     else:
385 |         high_rating_share = np.nan
386 |         median_rating = np.nan
387 | 
388 |     unrated_count = int(sub_df["review_scores_rating"].isna().sum())
389 |     unrated_share = round((unrated_count / active_listings) * 100, 2)
390 | 
391 |     return {
392 |         "active_listings": active_listings,
393 |         "reviewed_active_listings": reviewed_active,
394 |         "median_price_eur": median_price,
395 |         "mean_price_eur": mean_price,
396 |         "iqr_price_eur": iqr_price,
397 |         "valid_price_count": valid_count,
398 |         "low_price_listing_share_pct": low_price_share,
399 |         "mean_available_days_365": mean_avail_days,
400 |         "entire_home_share_pct": entire_share,
401 |         "private_room_share_pct": private_share,
402 |         "multi_listing_host_share_pct": multi_host_share,
403 |         "high_rating_share_pct": high_rating_share,
404 |         "median_rating_score": median_rating,
405 |         "unrated_listing_share_pct": unrated_share,
406 |     }
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L306-L310` | Định nghĩa hàm `compute_listing_kpis` kèm các tham số đầu vào. | Khởi tạo hàm tính toán KPI listings. | Đóng gói toàn bộ logic tính KPI 1, 2, 5, 6 vào một hàm duy nhất. |
| `L318` | `active_listings = int(sub_df["id"].nunique())` | Biến nguyên `active_listings` lưu số căn hộ không trùng lặp. | Dùng `nunique()` để đếm đúng số căn hộ duy nhất, phòng ngừa bảng dữ liệu bị nhân bản dòng. |
| `L319-L336` | Kiểm tra nếu `active_listings == 0`: trả về từ điển chứa số đếm bằng 0 và các tỷ lệ/chỉ số là `np.nan` hoặc `0.0`. | Trả về từ điển mặc định an toàn khi không có phòng. | Ngăn ngừa lỗi chia cho 0 (`ZeroDivisionError`) khi một phân vùng địa lý không có căn hộ nào. |
| `L337` | `reviewed_active = int((sub_df["number_of_reviews"] > 0).sum())` | Biến `reviewed_active` lưu số phòng đã có ít nhất 1 bài đánh giá. | Phục vụ phân tích cơ cấu chất lượng phòng và khả năng tạo dữ liệu đánh giá. |
| `L339` | `if is_price_snapshot:` | Rẽ nhánh kiểm tra mốc thời gian chuẩn tính giá. | Tuân thủ tuyệt đối quy ước thỏa thuận của nhóm: Chỉ tính KPI giá trên mốc 2026-06-23. |
| `L340-L342` | Lọc bỏ giá rỗng `numeric_price.dropna()`, lấy số lượng giá hợp lệ `valid_count`. | Series `valid_prices` và số nguyên `valid_count`. | Đảm bảo các phép toán thống kê giá không bị sai lệch bởi các ô dữ liệu bị khuyết thiếu. |
| `L343-L344` | Tính giá trung vị (`median()`) và giá trung bình (`mean()`), làm tròn 2 chữ số thập phân. | Biến `median_price` (KPI 1) và `mean_price`. | Cặp chỉ số đo lường xu hướng tập trung của giá thuê phòng tại Porto. |
| `L345-L347` | Tính phân vị 25% (`q25`), phân vị 75% (`q75`) và khoảng biến thiên phân vị `iqr_price = round(q75 - q25, 2)`. | Biến `iqr_price`. | Thước đo độ biến động giá thuê; khoảng IQR không bị ảnh hưởng bởi các mức giá ảo hoặc phòng siêu sang. |
| `L349-L352` | Tạo mặt nạ boolean `low_price_mask`: so sánh giá của từng căn hộ với trung vị toàn thành phố tương ứng của từng loại phòng (`Entire home/apt` hoặc `Private room`). | Mặt nạ boolean `low_price_mask` trên toàn bộ bảng. | **Quy tắc tính KPI 2 tương đối**: Không dùng một ngưỡng giá cứng cho tất cả các loại phòng, vì giá thuê nguyên căn luôn cao hơn nhiều so với thuê phòng riêng. |
| `L353` | Đếm số lượng căn hộ thỏa mãn mặt nạ và có giá hợp lệ: `low_price_count`. | Biến nguyên `low_price_count`. | Đảm bảo chỉ đếm các căn hộ có số liệu giá thực tế. |
| `L354` | Tính tỷ lệ phần trăm phòng giá tương đối thấp: `(low_price_count / valid_count) * 100`. | Biến `low_price_share` (KPI 2). | Chỉ số phản ánh độ bình dân và khả năng tiếp cận giá của du khách tại từng khu vực. |
| `L355-L360` | Khối `else` (khi `valid_count == 0`): gán các chỉ số giá bằng `np.nan`. | Các biến giá trị nhận `NaN`. | Xử lý an toàn khi khu vực không có phòng nào có dữ liệu giá. |
| `L361-L366` | Khối `else` (khi `is_price_snapshot` là `False`): chỉ đếm số giá hợp lệ, toàn bộ chỉ số giá gán `np.nan`. | `median_price`, `mean_price`, `iqr_price`, `low_price_share` đều là `NaN`. | Triển khai đúng cam kết nghiệp vụ: các mốc snapshot khác 2026-06-23 không được tính KPI giá. |
| `L367-L368` | Tính số ngày mở bán trung bình trong năm: `availability_365.dropna().mean()`. | Biến `mean_avail_days`. | Cho biết mức độ hoạt động dài hạn của các căn hộ trong vòng 1 năm. |
| `L370-L373` | Đếm số phòng nguyên căn (`Entire home/apt`) và phòng riêng (`Private room`), tính tỷ lệ phần trăm trên tổng `active_listings`. | Biến `entire_share` và `private_share`. | Phản ánh cơ cấu hình thức lưu trú phục vụ du lịch trên địa bàn. |
| `L375-L376` | Đếm số phòng thuộc các chủ nhà sở hữu nhiều hơn 1 căn hộ (`calculated_host_listings_count > 1`) và tính tỷ lệ. | Biến `multi_host_share`. | Chỉ báo quan trọng về mức độ thương mại hóa / chuyên nghiệp hóa của thị trường Airbnb Porto. |
| `L378-L380` | Lọc các phòng đã có điểm đánh giá (`review_scores_rating.dropna()`), lấy `rated_count`. | Series `rated_listings` và biến `rated_count`. | Tách riêng tập các phòng đã có người đánh giá để tính chất lượng. |
| `L381-L382` | Đếm số phòng có điểm đánh giá từ 4.5 trở lên (`rated_listings >= 4.5`) và tính tỷ lệ phần trăm: `(high_rating_count / rated_count) * 100`. | Biến `high_rating_share` (KPI 5). | Đo lường tỷ lệ lưu trú chất lượng cao theo chuẩn đã thống nhất của Porto. |
| `L383` | Tính trung vị điểm đánh giá: `round(float(rated_listings.median()), 2)`. | Biến `median_rating`. | Phản ánh mức độ hài lòng điển hình của khách lưu trú đối với các phòng đã đánh giá. |
| `L384-L386` | Khối `else` (khi `rated_count == 0`): gán `high_rating_share` và `median_rating` là `np.nan`. | Nhận giá trị `NaN`. | Tránh lỗi chia cho 0 khi khu vực chưa có căn hộ nào nhận điểm đánh giá. |
| `L388-L389` | Đếm số phòng chưa có đánh giá (`review_scores_rating.isna().sum()`) và tính tỷ lệ phần trăm trên tổng `active_listings`. | Biến `unrated_share` (KPI 6). | Đo lường tỷ lệ căn hộ mới tham gia thị trường hoặc không có khách ghé thăm. |
| `L391-L406` | Trả về từ điển tổng hợp đủ 14 chỉ số đã được làm tròn 2 chữ số thập phân. | Trả về từ điển kết quả. | Cung cấp toàn bộ các trường dữ liệu listing cho bảng tổng hợp. |

### Ví dụ Dry-run dạng bảng mini Trước -> Sau (Giả định)

Dưới đây là ví dụ mô phỏng quá trình tính toán trên tập mẫu 2 căn hộ giả định tại mốc chuẩn `2026-06-23`:

**Dữ liệu đầu vào giả định (`sub_df` gồm 2 dòng):**
| id | room_type | numeric_price | review_scores_rating | availability_365 | calculated_host_listings_count |
|---|---|---|---|---|---|
| `"P01"` | `"Entire home/apt"` | `80.0` | `4.8` | `180` | `1` |
| `"P02"` | `"Private room"` | `45.0` | `NaN` | `90` | `3` |

**Thông số tham chiếu toàn thành phố:**
- `citywide_medians = {"Entire home/apt": 85.0, "Private room": 40.0}`
- `is_price_snapshot = True`

**Diễn giải các bước tính toán logic:**
1. `active_listings` = 2, `reviewed_active_listings` = 1 (do chỉ P01 có rating).
2. KPI 1: Giá trung vị = `median([80.0, 45.0])` = `62.50 EUR`.
3. KPI 2:
   + P01 (`Entire home/apt`): giá 80.0 <= trung vị thành phố 85.0 -> Thỏa mãn (giá thấp).
   + P02 (`Private room`): giá 45.0 > trung vị thành phố 40.0 -> Không thỏa mãn.
   + Tỷ lệ phòng giá thấp = 1 / 2 = 50.00%.
4. KPI 5: Phòng có rating (chỉ có P01 với điểm 4.8 >= 4.5) -> Tỷ lệ đánh giá cao = 1 / 1 = 100.00%.
5. KPI 6: Phòng chưa có rating (P02 mang giá trị `NaN`) -> Tỷ lệ phòng chưa đánh giá = 1 / 2 = 50.00%.
6. Chỉ số phụ: Tỷ lệ chủ nhà đa phòng = 1 / 2 = 50.00% (chỉ P02 có host count = 3 > 1).

**Kết quả từ điển đầu ra:**
```python
{
    "active_listings": 2,
    "reviewed_active_listings": 1,
    "median_price_eur": 62.50,
    "mean_price_eur": 62.50,
    "iqr_price_eur": 17.50,
    "valid_price_count": 2,
    "low_price_listing_share_pct": 50.00,
    "mean_available_days_365": 135.00,
    "entire_home_share_pct": 50.00,
    "private_room_share_pct": 50.00,
    "multi_listing_host_share_pct": 50.00,
    "high_rating_share_pct": 100.00,
    "median_rating_score": 4.80,
    "unrated_listing_share_pct": 50.00
}
```

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

Xét tập con thực tế **`A04` - `Private room`** (`16` căn hộ trong `listings.csv`, với tham chiếu `citywide_medians = {"Entire home/apt": 125.00, "Private room": 67.50}`) so sánh giữa hai mốc **`2026-06-23`** (`is_price_snapshot=True`) và **`2025-12-25`** (`is_price_snapshot=False`):

| Chỉ số | Mốc `2026-06-23` (`is_price_snapshot=True`) | Mốc `2025-12-25` (`is_price_snapshot=False`) | Cách tính thực tế từ code (`L339-L389`) |
|---|---|---|---|
| `active_listings` | `16` | `16` | `sub_df["id"].nunique()` (`L318`) |
| `valid_price_count` | `16` | `0` | `2026-06-23` đủ 16 giá hợp lệ; `2025-12-25` khuyết 100% giá (`L341`, `L361`) |
| `median_price_eur` (KPI 1) | `72.00` | `NaN` | `2026-06-23`: trung vị 16 giá hợp lệ (`L343`); mốc cũ gán `np.nan` (`L362`) |
| `low_price_listing_share_pct` (KPI 2) | `50.00%` | `NaN` | Có `8/16` phòng có `numeric_price <= 67.50` -> `8 / 16 * 100 = 50.00%` (`L349-L354`) |
| `high_rating_share_pct` (KPI 5) | `72.73%` | `72.73%` | `rated_count = 11` (bỏ 5 ô `NaN`), có `8` phòng `>= 4.5` -> `8 / 11 * 100 = 72.73%` (`L378-L382`) |
| `unrated_listing_share_pct` (KPI 6) | `31.25%` | `31.25%` | `unrated_count = 5` (tính trên `active_listings = 16`) -> `5 / 16 * 100 = 31.25%` (`L388-L389`) |

*(Đối chiếu chéo: toàn bộ các số liệu trên khớp 100% với 2 dòng tương ứng của `A04` `Private room` trong `data/processed/kpi_by_room_type_and_snapshot.csv`).*

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Tại sao khi tính KPI 2 (`low_price_listing_share_pct`), nhóm không đặt một ngưỡng cố định (ví dụ phòng dưới 50 EUR là giá rẻ) mà lại so sánh với trung vị toàn thành phố theo từng loại phòng?
- **Đáp án chốt:** Vì mức giá căn hộ nguyên căn (`Entire home/apt`) và phòng riêng (`Private room`) có sự chênh lệch tự nhiên rất lớn (nguyên căn thường đắt gấp 2-3 lần phòng riêng). Nếu dùng một ngưỡng cố định, toàn bộ phòng riêng sẽ bị phân loại là giá rẻ còn nguyên căn thành giá đắt; việc so sánh tương đối theo trung vị từng loại phòng giúp phản ánh đúng mức độ cạnh tranh giá của từng phân khúc trong khu vực.
- **Câu hỏi xoáy 2:** Mẫu số của KPI 5 (`high_rating_share_pct`) là `rated_count` hay là `active_listings`?
- **Đáp án chốt:** Mẫu số bắt buộc phải là `rated_count` (số căn hộ đã có điểm đánh giá), tuyệt đối không dùng tổng `active_listings`. Nếu chia cho tổng số căn hộ, những căn hộ mới chưa có đánh giá sẽ bị đánh đồng là chất lượng thấp, làm bóp méo chỉ số đo lường sự hài lòng của du khách.

---

## 2. Hàm `compute_calendar_kpis_fast` (`L409-L445`)

### Chữ ký & Vai trò (`L409-L445`)
- **Chữ ký:**
  ```python
  compute_calendar_kpis_fast(
      cal_sub: pd.DataFrame,
      sub_listing_ids: set[str],
      low_avail_set: set[str],
      all_cal_listings: set[str]
  ) -> dict[str, Any]
  ```
- **Vai trò:** Tính toán tối ưu hóa ma trận tốc độ cao cho 2 chỉ số KPI cấp độ lịch phòng:
  + **KPI 3:** `calendar_available_rate_pct`: Tỷ lệ phần trăm số ngày phòng còn mở bán khả dụng (`available == 't'`) trên tổng số ngày hợp lệ của các căn hộ thuộc khu vực trong dữ liệu lịch 365 ngày tới.
  + **KPI 4:** `low_availability_listing_share_pct`: Tỷ lệ phần trăm căn hộ có độ khả dụng thấp (tỷ lệ ngày mở bán < 20% trong suốt cả năm).
- **Kỹ thuật tối ưu hiệu năng (Fast Matrix / Pre-computed Sets):**
  + Thay vì với mỗi khu vực lại phải chạy hàm gom nhóm `groupby("listing_id")` trên bảng lịch hàng trăm nghìn dòng, hệ thống tính toán trước một lần duy nhất danh sách căn hộ khả dụng thấp trên toàn thành phố (`low_avail_set`).
  + Khi tính cho từng khu vực, hàm chỉ cần thực hiện phép giao tập hợp `set` với độ phức tạp O(1), giúp tăng tốc độ xử lý lên gấp hàng chục lần.
- **Đầu vào:**
  + `cal_sub`: DataFrame các dòng lịch thuộc khu vực/loại phòng đang xét.
  + `sub_listing_ids`: Tập hợp mã phòng thuộc khu vực.
  + `low_avail_set`: Tập hợp mã phòng toàn thành phố có tỷ lệ mở bán < 20% (đã tính trước).
  + `all_cal_listings`: Tập hợp toàn bộ mã phòng có xuất hiện trong dữ liệu lịch.
- **Đầu ra:** Từ điển chứa 2 chỉ số `calendar_available_rate_pct` và `low_availability_listing_share_pct`.

### Mã nguồn thực tế (`src/kpi.py:L409-L445`)

```python
409 | def compute_calendar_kpis_fast(
410 |     cal_sub: pd.DataFrame,
411 |     sub_listing_ids: set[str],
412 |     low_avail_set: set[str],
413 |     all_cal_listings: set[str]
414 | ) -> dict[str, Any]:
415 |     """
416 |     Tính toán tối ưu hóa ma trận (vectorized) các KPI cấp độ calendar:
417 |     - KPI 3: Tỷ lệ ngày còn khả dụng (available = 't' / tổng ngày hợp lệ).
418 |     - KPI 4: Tỷ lệ listing có khả dụng thấp (< 20% ngày mở bán).
419 |     """
420 |     if len(cal_sub) == 0:
421 |         return {
422 |             "calendar_available_rate_pct": np.nan,
423 |             "low_availability_listing_share_pct": np.nan,
424 |         }
425 | 
426 |     valid_avail = cal_sub["available"].isin(["t", "f"])
427 |     total_valid_days = valid_avail.sum()
428 |     if total_valid_days > 0:
429 |         avail_count = (cal_sub.loc[valid_avail, "available"] == "t").sum()
430 |         avail_rate = round(float(avail_count / total_valid_days * 100), 2)
431 |     else:
432 |         avail_rate = np.nan
433 | 
434 |     listings_in_cal = [lid for lid in sub_listing_ids if lid in all_cal_listings]
435 |     total_in_cal = len(listings_in_cal)
436 |     if total_in_cal > 0:
437 |         low_avail_count = sum(1 for lid in listings_in_cal if lid in low_avail_set)
438 |         low_avail_share = round((low_avail_count / total_in_cal) * 100, 2)
439 |     else:
440 |         low_avail_share = np.nan
441 | 
442 |     return {
443 |         "calendar_available_rate_pct": avail_rate,
444 |         "low_availability_listing_share_pct": low_avail_share,
445 |     }
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L409-L414` | Định nghĩa hàm `compute_calendar_kpis_fast` với các tham số tập hợp tối ưu. | Khởi tạo hàm tính toán KPI lịch phòng nhanh. | Tận dụng cấu trúc dữ liệu `set` để tra cứu cực nhanh. |
| `L420-L425` | Kiểm tra nếu dữ liệu lịch `cal_sub` bị rỗng: trả về từ điển với 2 giá trị `np.nan`. | Trả về `NaN` an toàn. | Tránh lỗi khi một khu vực không có dữ liệu lịch hoặc file calendar bị thiếu. |
| `L426` | `valid_avail = cal_sub["available"].isin(["t", "f"])` | Tạo mặt nạ boolean `valid_avail` lọc đúng các ngày có trạng thái `'t'` hoặc `'f'`. | Loại bỏ các dòng bị khuyết trạng thái hoặc mang ký tự dị thường trong bảng lịch. |
| `L427` | `total_valid_days = valid_avail.sum()` | Biến nguyên `total_valid_days` lưu tổng số ngày lịch hợp lệ. | Xác định mẫu số chính xác cho việc tính tỷ lệ ngày mở bán. |
| `L428-L430` | Đếm số ngày mở bán (`available == 't'`) và tính tỷ lệ phần trăm: `(avail_count / total_valid_days) * 100`, làm tròn 2 chữ số. | Biến `avail_rate` (KPI 3). | Đo lường mức độ mở cửa đón khách của thị trường lưu trú trong tương lai. |
| `L431-L432` | Khối `else` (khi `total_valid_days == 0`): gán `avail_rate = np.nan`. | Gán `NaN`. | Tránh lỗi chia cho 0 khi không có ngày lịch hợp lệ. |
| `L434-L435` | Lọc danh sách các mã phòng của khu vực thực sự có xuất hiện trong bảng calendar: `listings_in_cal`. | Danh sách `listings_in_cal` và biến đếm `total_in_cal`. | Đảm bảo mẫu số của KPI 4 chỉ tính trên những căn hộ có dữ liệu lịch thực tế. |
| `L436-L438` | Duyệt qua `listings_in_cal`, kiểm tra mã phòng có nằm trong `low_avail_set` hay không bằng phép toán `lid in low_avail_set`, sau đó tính tỷ lệ phần trăm: `(low_avail_count / total_in_cal) * 100`. | Biến `low_avail_share` (KPI 4). | **Tối ưu tốc độ vượt bậc**: Tìm kiếm trong Python `set` chỉ mất O(1) thời gian so với việc lọc bảng mất O(N). |
| `L439-L440` | Khối `else` (khi `total_in_cal == 0`): gán `low_avail_share = np.nan`. | Gán `NaN`. | Xử lý an toàn khi khu vực không có căn hộ nào trong dữ liệu lịch. |
| `L442-L445` | Trả về từ điển chứa 2 chỉ số KPI lịch phòng đã làm tròn. | Trả về kết quả cho hàm điều phối. | Hoàn tất tính toán KPI 3 và KPI 4. |

### Ví dụ Dry-run dạng bảng mini Trước -> Sau (Giả định)

Dưới đây là ví dụ mô phỏng quá trình tính toán trên 2 căn hộ giả định:

**Tập hợp tham chiếu đã tính trước:**
- `all_cal_listings = {"L01", "L02"}`
- `low_avail_set = {"L02"}` (Do L02 chỉ mở bán 10% số ngày, < 20%)

**Dữ liệu lịch đầu vào (`cal_sub` gồm 4 dòng ngày):**
| listing_id | date | available |
|---|---|---|
| `"L01"` | `"2026-07-01"` | `"t"` |
| `"L01"` | `"2026-07-02"` | `"f"` |
| `"L02"` | `"2026-07-01"` | `"f"` |
| `"L02"` | `"2026-07-02"` | `"f"` |

**Tập hợp căn hộ khu vực xét:** `sub_listing_ids = {"L01", "L02"}`

**Các bước tính toán:**
1. Tổng số ngày hợp lệ: `total_valid_days` = 4 dòng.
2. Số ngày `available == 't'`: 1 ngày (L01 ngày 01/07).
3. KPI 3: Tỷ lệ ngày mở bán khả dụng = 1 / 4 x 100 = 25.00%.
4. Danh sách phòng trong calendar: `listings_in_cal` = `["L01", "L02"]` (tổng số: 2 phòng).
5. Số phòng trong `low_avail_set`: chỉ có `"L02"` (1 phòng).
6. KPI 4: Tỷ lệ phòng có độ khả dụng thấp = 1 / 2 x 100 = 50.00%.

**Kết quả đầu ra:**
```python
{
    "calendar_available_rate_pct": 25.00,
    "low_availability_listing_share_pct": 50.00
}
```

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

**Ví dụ 2 `listing_id` thật thuộc khu vực `A06` tại mốc `2026-06-23` (`data/processed/2026-06-23/calendar.csv`):**

| `listing_id` thật (`A06`) | Tổng số dòng hợp lệ (`t`/`f`) | Số ngày `available == 't'` | Tỷ lệ mở bán cả năm (`mean`) | Thành viên `low_avail_set` (`mean < 0.20`) |
|---|---|---|---|---|
| `"1008152262329675597"` | `365` | `23` | `0.0630` (`6.30%`) | `True` (thuộc `low_avail_set`) |
| `"1000119467459051306"` | `365` | `286` | `0.7836` (`78.36%`) | `False` (không thuộc `low_avail_set`) |

- **Chạy thử qua `compute_calendar_kpis_fast` trên 2 căn này (`730` ngày):**
  + `calendar_available_rate_pct = (23 + 286) / 730 * 100 = 42.33%` (`L428-L430`).
  + `low_availability_listing_share_pct = 1 / 2 * 100 = 50.00%` (`L436-L438`).
- **Kết quả thực tế khi chạy đủ cả `127` listing của `A06` ở mốc `2026-06-23`:**
  + Trong `kpi_by_area_and_snapshot.csv` (dòng `A06`, `2026-06-23`), toàn bộ `127` căn (`46.355` ngày) cho **`calendar_available_rate_pct = 59.05%`** và **`low_availability_listing_share_pct = 11.02%`** (`14/127` căn thuộc `low_avail_set`).

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** KPI 3 `calendar_available_rate_pct` có phải là tỷ lệ phòng được thuê (Occupancy Rate) không?
- **Đáp án chốt:** Tuyệt đối không! Inside Airbnb cung cấp trạng thái `available = 't'` (true - còn mở bán/chưa có người đặt) và `'f'` (false - đóng lịch). Trạng thái `'f'` có thể do khách đã thuê hoặc do chủ nhà tự chủ động khóa lịch không bán. Do đó, hệ thống gọi chuẩn xác đây là "Tỷ lệ ngày mở bán khả dụng", không thể suy diễn ngược thành tỷ lệ lấp đầy du lịch nếu không có giả định phụ trợ.

---

## 3. Hàm `compute_llm_kpis` (`L448-L498`)

### Chữ ký & Vai trò (`L448-L498`)
- **Chữ ký:** `compute_llm_kpis(llm_sub: pd.DataFrame) -> dict[str, Any]`
- **Vai trò:** Tính toán các chỉ số kinh doanh phản ánh chất lượng trải nghiệm của khách du lịch dựa trên kết quả phân tích ngôn ngữ tự nhiên từ mô hình LLM:
  + Tỷ lệ tích cực (`llm_positive_rate_pct`), lẫn lộn (`llm_mixed_rate_pct`), và tiêu cực (`llm_negative_rate_pct`).
  + **KPI 7:** `llm_dissatisfaction_rate_pct`: Tỷ lệ khách hàng không hài lòng (tổng tỷ lệ của review `mixed` và `negative`).
  + **KPI 8:** `top_criticized_aspect`: Khía cạnh nhận nhiều phàn nàn nhất trong 7 khía cạnh chuẩn (`cleanliness`, `location`, `noise`, `host`, `amenities`, `value`, `safety`).
- **Đầu vào:** `llm_sub` (DataFrame các bài đánh giá thuộc khu vực hoặc loại phòng đang xét).
- **Đầu ra:** Từ điển chứa 5 chỉ số trải nghiệm khách hàng.

### Mã nguồn thực tế (`src/kpi.py:L448-L498`)

```python
448 | def compute_llm_kpis(llm_sub: pd.DataFrame) -> dict[str, Any]:
449 |     """
450 |     Tính toán các KPI cấp độ trải nghiệm từ LLM:
451 |     - KPI 7: Tỷ lệ phản hồi tiêu cực (negative review rate & dissatisfaction rate).
452 |     - KPI 8: Khía cạnh bị phàn nàn nhiều nhất (top criticized aspect).
453 |     """
454 |     if len(llm_sub) == 0:
455 |         return {
456 |             "llm_positive_rate_pct": np.nan,
457 |             "llm_mixed_rate_pct": np.nan,
458 |             "llm_negative_rate_pct": np.nan,
459 |             "llm_dissatisfaction_rate_pct": np.nan,
460 |             "top_criticized_aspect": "",
461 |         }
462 | 
463 |     valid_sentiment = llm_sub[llm_sub["sentiment"].isin(["positive", "mixed", "negative"])]
464 |     total_classified = len(valid_sentiment)
465 |     if total_classified == 0:
466 |         return {
467 |             "llm_positive_rate_pct": np.nan,
468 |             "llm_mixed_rate_pct": np.nan,
469 |             "llm_negative_rate_pct": np.nan,
470 |             "llm_dissatisfaction_rate_pct": np.nan,
471 |             "top_criticized_aspect": "",
472 |         }
473 | 
474 |     pos = int((valid_sentiment["sentiment"] == "positive").sum())
475 |     mix = int((valid_sentiment["sentiment"] == "mixed").sum())
476 |     neg = int((valid_sentiment["sentiment"] == "negative").sum())
477 | 
478 |     pos_rate = round(pos / total_classified * 100, 2)
479 |     mix_rate = round(mix / total_classified * 100, 2)
480 |     neg_rate = round(neg / total_classified * 100, 2)
481 |     dissat_rate = round((mix + neg) / total_classified * 100, 2)
482 | 
483 |     aspect_criticized_counts = {}
484 |     for aspect in STANDARD_ASPECTS:
485 |         cnt = valid_sentiment["criticized_aspects"].apply(lambda arr: aspect in arr).sum()
486 |         aspect_criticized_counts[aspect] = cnt
487 | 
488 |     top_aspect = max(aspect_criticized_counts, key=aspect_criticized_counts.get)
489 |     if aspect_criticized_counts[top_aspect] == 0:
490 |         top_aspect = "none"
491 | 
492 |     return {
493 |         "llm_positive_rate_pct": pos_rate,
494 |         "llm_mixed_rate_pct": mix_rate,
495 |         "llm_negative_rate_pct": neg_rate,
496 |         "llm_dissatisfaction_rate_pct": dissat_rate,
497 |         "top_criticized_aspect": top_aspect,
498 |     }
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L448` | Định nghĩa hàm `compute_llm_kpis`. | Khởi tạo hàm tính toán KPI LLM. | Đóng gói logic phân tích cảm xúc và khía cạnh. |
| `L454-L461` | Kiểm tra nếu `llm_sub` rỗng: trả về từ điển với các tỷ lệ là `np.nan` và `top_criticized_aspect` là chuỗi rỗng `""`. | Trả về từ điển mặc định an toàn. | Hỗ trợ cơ chế Graceful Fallback khi chưa có dữ liệu LLM mà không làm sập pipeline. |
| `L463` | Lọc các bản ghi có nhãn cảm xúc hợp lệ: `llm_sub["sentiment"].isin(["positive", "mixed", "negative"])`. | DataFrame `valid_sentiment`. | Loại bỏ các dòng bị lỗi gọi API hoặc trả về nhãn dị thường. |
| `L464` | `total_classified = len(valid_sentiment)` | Biến nguyên `total_classified` lưu tổng số review đã phân loại hợp lệ. | Làm mẫu số chuẩn xác cho việc tính các tỷ lệ cảm xúc. |
| `L465-L472` | Nếu không có bản ghi nào hợp lệ (`total_classified == 0`), trả về từ điển `np.nan` an toàn. | Trả về giá trị rỗng. | Ngăn ngừa lỗi chia cho 0. |
| `L474-L476` | Đếm số lượng review mang cảm xúc tích cực (`positive`), lẫn lộn (`mixed`), và tiêu cực (`negative`). | Các biến nguyên `pos`, `mix`, `neg`. | Thu thập số đếm tuyệt đối cho từng nhóm cảm xúc. |
| `L478-L480` | Tính tỷ lệ phần trăm tích cực, lẫn lộn, tiêu cực trên tổng `total_classified`, làm tròn 2 chữ số. | Các biến `pos_rate`, `mix_rate`, `neg_rate`. | Cung cấp bức tranh phân bổ cảm xúc chi tiết của khách hàng. |
| `L481` | Tính tỷ lệ không hài lòng: `dissat_rate = round((mix + neg) / total_classified * 100, 2)`. | Biến `dissat_rate` (KPI 7). | Đo lường tỷ lệ các bài đánh giá có chứa trải nghiệm thất vọng của du khách. |
| `L483-L487` | Khởi tạo từ điển đếm khía cạnh; lặp qua 7 khía cạnh trong `STANDARD_ASPECTS` và đếm số lần xuất hiện trong mảng `criticized_aspects` bằng `apply(lambda arr: aspect in arr).sum()`. | Từ điển `aspect_criticized_counts` chứa số lượt chê cho 7 khía cạnh. | Đo lường mức độ phàn nàn trên từng khía cạnh chất lượng dịch vụ. |
| `L488` | Tìm khía cạnh có số lượt chê nhiều nhất: `max(aspect_criticized_counts, key=aspect_criticized_counts.get)`. | Biến chuỗi `top_aspect` (KPI 8). | Xác định tâm điểm khiếu nại của khách du lịch tại khu vực. |
| `L489-L490` | Nếu khía cạnh đứng đầu có số lượt chê bằng 0, gán `top_aspect = "none"`. | Biến `top_aspect` đổi thành `"none"`. | Tránh chỉ định nhầm một khía cạnh khi thực tế khu vực không hề có bất kỳ lời phàn nàn nào. |
| `L492-L498` | Trả về từ điển chứa đầy đủ 5 chỉ số đánh giá trải nghiệm khách hàng. | Trả về kết quả cho hàm điều phối. | Hoàn tất tính toán KPI 7 và KPI 8. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

**Input thật:** Tập con `llm_sub` gồm toàn bộ **`41` review** của khu vực **`A06`** trong `data/processed/llm_results.csv` (trong đó có các review như `98163780`, `106624182`, `516310349` mang nhãn `mixed` và `78050141`, `100401596` mang nhãn `positive`).

**Xử lý từng bước (`L463-L498`):**
1. Đếm phân bố cảm xúc (`total_classified = 41`): `positive = 35`, `mixed = 6`, `negative = 0`.
2. Tính 4 tỷ lệ cảm xúc (`L478-L481`):
   - `llm_positive_rate_pct = 35 / 41 * 100 = 85.37%`
   - `llm_mixed_rate_pct = 6 / 41 * 100 = 14.63%`
   - `llm_negative_rate_pct = 0 / 41 * 100 = 0.00%`
   - **KPI 7 (`llm_dissatisfaction_rate_pct`):** `(6 + 0) / 41 * 100 = 14.63%`
3. Đếm lượt chê từng khía cạnh trong `STANDARD_ASPECTS` (`L483-L487`): `location: 3`, `noise: 2`, `cleanliness: 1`, `amenities: 1`, `host: 0`, `value: 0`, `safety: 0`.
4. **KPI 8 (`top_criticized_aspect`, `L488-L490`):** Khía cạnh lớn nhất là `"location"` (`3 > 0`), khớp hoàn toàn với dòng `A06` trong `data/processed/kpi_by_area_and_snapshot.csv`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Tại sao KPI 7 (`llm_dissatisfaction_rate_pct`) lại cộng cả review `mixed` (lẫn lộn) vào với `negative` (tiêu cực) mà không tính riêng mỗi `negative`?
- **Đáp án chốt:** Về mặt nghiệp vụ quản lý du lịch, khách hàng để lại đánh giá `mixed` là những người đã trải nghiệm dịch vụ có sự cố gây thất vọng (ví dụ: phòng đẹp nhưng quá ồn hoặc nước nóng hỏng). Hiệp hội Du lịch Porto coi bất kỳ trải nghiệm có tì vết nào cũng là "không hài lòng trọn vẹn", do đó gộp cả `mixed` và `negative` giúp bộ phận vận hành phát hiện sớm rủi ro chất lượng trước khi khách hàng quay lưng hoàn toàn.
