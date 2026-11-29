<!-- covers: viz.py L261-L365 -->

[<- Về tổng quan module](README.md)

# Phần 02: Cụm biểu đồ Giá lưu trú và Phân khúc giá tương đối thấp

Tài liệu giải phẫu chi tiết mã nguồn từ dòng 261 đến dòng 365 trong `src/viz.py`, bao gồm 4 hàm tạo ra các biểu đồ:
- `plot_price_overview` (xuất `fig01_1_price_overview.png`)
- `plot_median_price` (xuất `fig01_2_median_price.png`)
- `plot_low_price_share` (xuất `fig02_1_low_price_share.png`)
- `plot_low_price_by_room` (xuất `fig02_2_low_price_by_room.png`)

---

## 1. Hàm `plot_price_overview` (L261-L315)

### Chữ ký và Vai trò (L261-L315)
- **Chữ ký:** `plot_price_overview(data, output_dir)`
- **Vai trò:** Xuất file ảnh `fig01_1_price_overview.png` gồm hai ô biểu đồ thanh ngang độc lập đặt cạnh nhau trên cùng một bức tranh (1 hàng, 2 cột):
  * Ô bên trái: So sánh giá trung vị giữa các khu vực phân tích A01-A08 (gộp chung các loại phòng).
  * Ô bên phải: So sánh giá trung vị giữa hai loại phòng (Nguyên căn và Phòng riêng) tính trên toàn mẫu thành phố Porto.
  * Tự động sinh tiêu đề nhận định dữ liệu thực tế cho từng ô dựa trên mức độ chênh lệch giữa nhóm cao nhất và thấp nhất.
  * Tuân thủ nghiêm ngặt nguyên lý thống kê: Giá theo loại phòng là giá trị trung vị toàn mẫu đã tính sẵn từ bảng `room`, tuyệt đối không lấy trung bình cộng các giá trị trung vị của từng vùng.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển chứa 4 bảng dữ liệu hợp lệ do hàm `load_data` cung cấp.
  * `output_dir` (`Path`): Thư mục lưu file ảnh biểu đồ.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig01_1_price_overview.png`.

### Mã nguồn thực tế (`src/viz.py:L262-L314`)

```python
262 | def plot_price_overview(data, output_dir):
263 |     """Tách giá trung vị theo vùng và theo loại phòng thành hai ô độc lập."""
264 |     date = pd.Timestamp(PRICE_DATE)
265 |     areas = data["area"]
266 |     rooms = data["room"]
267 |     areas = areas[(areas["snapshot_date"] == date) & (areas["analysis_area"] != TOTAL)]
268 |     # Dùng median toàn mẫu đã tính sẵn, không lấy trung bình median của các vùng.
269 |     rooms = rooms[(rooms["snapshot_date"] == date) & (rooms["analysis_area"] == TOTAL)]
270 |     fig, axes = plt.subplots(1, 2, figsize=(14, 6))
271 |     fig.suptitle("Giá lưu trú trung vị • " + date.strftime("%d/%m/%Y"), fontsize=15)
272 |     maximum = pd.concat([areas["median_price_eur"], rooms["median_price_eur"]]).max()
273 |     limit = maximum * 1.4 if pd.notna(maximum) and maximum > 0 else 1
274 |     panels = [
275 |         (areas, "analysis_area", "Theo khu vực - gộp các loại phòng", "Khu vực"),
276 |         (rooms, "room_type", "Theo loại phòng - toàn mẫu phân tích", "Loại phòng"),
277 |     ]
278 |     valid_areas = areas.dropna(subset=["median_price_eur"]).sort_values("median_price_eur")
279 |     area_title = "Theo khu vực - gộp các loại phòng"
280 |     if len(valid_areas) >= 2 and valid_areas.iloc[0]["median_price_eur"] > 0:
281 |         low, high = valid_areas.iloc[0], valid_areas.iloc[-1]
282 |         difference = (high["median_price_eur"] / low["median_price_eur"] - 1) * 100
283 |         area_title = f"{high['analysis_area']} cao hơn {low['analysis_area']} {difference:.0f}%"
284 |     room_title = "Theo loại phòng - toàn mẫu"
285 |     prices = rooms.set_index("room_type")["median_price_eur"]
286 |     if {"Entire home/apt", "Private room"}.issubset(prices.index):
287 |         entire, private = prices["Entire home/apt"], prices["Private room"]
288 |         if pd.notna(entire) and pd.notna(private) and entire > 0 and private < entire:
289 |             room_title = f"Giá phòng riêng thấp hơn nguyên căn {(1 - private / entire) * 100:.0f}%"
290 |     panels[0] = (areas, "analysis_area", area_title, "Khu vực")
291 |     panels[1] = (rooms, "room_type", room_title, "Loại phòng")
292 |     for ax, (frame, category, title, ylabel) in zip(axes, panels):
293 |         ax.set_title(title)
294 |         frame = frame.sort_values("median_price_eur", ascending=False, na_position="last")
295 |         if not frame["median_price_eur"].notna().any():
296 |             unavailable(ax)
297 |             continue
298 |         labels = frame[category].replace(ROOM_LABELS) if category == "room_type" else frame[category]
299 |         colors = [ROOM_COLORS.get(name, CONTEXT) for name in frame[category]] if category == "room_type" else [
300 |             HIGHLIGHT if value == frame["median_price_eur"].max() else CONTRAST if value == frame["median_price_eur"].min() else CONTEXT
301 |             for value in frame["median_price_eur"]]
302 |         ax.barh(labels, frame["median_price_eur"], color=colors)
303 |         for position, (_, row) in enumerate(frame.iterrows()):
304 |             price, count = row["median_price_eur"], row["valid_price_count"]
305 |             label = "N/A" if pd.isna(price) else f"{price:.2f}"
306 |             if pd.notna(price) and pd.notna(count):
307 |                 label += f" (n={int(count)})"
308 |             ax.text(0 if pd.isna(price) else price, position, " " + label, va="center", fontsize=9)
309 |         ax.invert_yaxis()
310 |         ax.set_xlim(0, limit)
311 |         ax.set_xlabel(f"Giá trung vị ({CURRENCY}/đêm)")
312 |         ax.set_ylabel(ylabel)
313 |     return save_figure(fig, output_dir, "fig01_1_price_overview.png",
314 |                        "n: listing có giá hợp lệ. Giá khu vực gộp loại phòng, có thể chịu ảnh hưởng cơ cấu phòng.\nGiá theo loại phòng là trung vị của toàn mẫu.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L262-L263 | Khai báo chữ ký hàm và chuỗi tài liệu: Tách giá trung vị theo vùng và theo loại phòng thành hai ô độc lập. | Định nghĩa chữ ký hàm. | Làm rõ bố cục 2 ô đồ thị song song trên cùng một khung hình. |
| L264 | Chuyển đổi chuỗi ngày giá chuẩn sang kiểu Timestamp: `date = pd.Timestamp(PRICE_DATE)`. | `date` lưu mốc thời gian khảo sát giá chuẩn. | Đảm bảo lọc chuẩn xác định dạng thời gian với cột `snapshot_date`. |
| L265-L266 | Trích xuất hai bảng dữ liệu: `areas = data["area"]` và `rooms = data["room"]`. | `areas`, `rooms` lưu DataFrame tương ứng. | Chuẩn bị dữ liệu cho 2 ô biểu đồ độc lập. |
| L267 | Lọc dữ liệu ô bên trái: chỉ lấy đúng ngày `date` và loại bỏ dòng tổng toàn thành phố (`analysis_area != TOTAL`). | `areas` chỉ giữ lại các khu vực A01-A08 tại mốc giá chuẩn. | Ô bên trái chuyên biệt cho việc so sánh giữa các phân vùng địa lý. |
| L268-L269 | Lọc dữ liệu ô bên phải: chỉ lấy đúng ngày `date` và bắt buộc lấy dòng toàn thành phố (`analysis_area == TOTAL`). | `rooms` chỉ giữ lại 2 dòng loại phòng của toàn mẫu Porto. | Giá theo loại phòng phải là trung vị của toàn bộ listing toàn thành phố; cấm tính trung bình cộng median các vùng. |
| L270 | Tạo khung tranh gồm 1 hàng và 2 cột: `fig, axes = plt.subplots(1, 2, figsize=(14, 6))`. | `fig` là Figure; `axes` là mảng 1 chiều chứa 2 ô con. | Bố cục song song giúp người đọc đối chiếu trực tiếp giữa góc nhìn địa lý và góc nhìn phân khúc phòng. |
| L271 | Thiết lập tiêu đề tổng trên cùng: `fig.suptitle("Giá lưu trú trung vị • " + date.strftime("%d/%m/%Y"), fontsize=15)`. | Tiêu đề tổng xuất hiện trên đỉnh bức tranh. | Cung cấp chủ đề và mốc thời gian khảo sát giá cho người xem. |
| L272-L273 | Tính toán giá trị lớn nhất chung cho cả 2 ô: `maximum = pd.concat([...]).max()`, thiết lập `limit = maximum * 1.4`. | `limit` là độ dài tối đa trục hoành chung. | Đồng bộ thước đo trục X cho cả 2 ô để so sánh giá trị ngang hàng mà không bị lệch tỷ lệ thị giác. |
| L274-L277 | Khởi tạo danh sách cấu hình 2 ô đồ thị: gồm bảng dữ liệu, cột danh mục, tiêu đề tạm thời và nhãn trục Y. | `panels` là danh sách 2 tuple thiết lập. | Cấu trúc hóa dữ liệu giúp dùng vòng lặp vẽ gọn gàng, không lặp lại mã nguồn. |
| L278-L283 | Tính toán tiêu đề tự động cho ô khu vực: lọc bỏ `NaN`, tính độ chênh lệch phần trăm `(high / low - 1) * 100` và tạo tiêu đề nhấn mạnh vùng cao nhất cao hơn vùng thấp nhất bao nhiêu phần trăm. | Cập nhật `area_title` thành câu kết luận số liệu thực tế. | Áp dụng Data-driven headline: người đọc nắm bắt ngay chênh lệch cực trị mà không cần tự làm tính nhẩm. |
| L284-L290 | Tính toán tiêu đề tự động cho ô loại phòng: kiểm tra nếu có cả Nguyên căn và Phòng riêng thì tính tỷ lệ phòng riêng rẻ hơn bao nhiêu phần trăm `(1 - private / entire) * 100`. | Cập nhật `room_title` thành kết luận so sánh 2 loại phòng. | Chỉ ra rõ ràng lợi thế về giá của phòng riêng so với nguyên căn trên toàn thị trường. |
| L291 | Gán tiêu đề vừa tính toán vào hai phần tử của `panels`. | `panels[0]` và `panels[1]` cập nhật tiêu đề mới. | Chuyển tiêu đề động vào vòng lặp vẽ đồ thị. |
| L292-L293 | Vòng lặp qua 2 ô đồ thị: `for ax, (frame, category, title, ylabel) in zip(axes, panels):`. | Duyệt qua từng ô `ax` và bộ tham số. | Tiến hành vẽ chi tiết từng ô. |
| L294 | Đặt tiêu đề riêng cho ô con: `ax.set_title(title)`. | Ô con hiển thị tiêu đề so sánh thực tế. | Định hướng người xem vào thông điệp của từng góc nhìn. |
| L295 | Sắp xếp bảng dữ liệu giảm dần theo giá trung vị: `frame = frame.sort_values("median_price_eur", ascending=False, na_position="last")`. | Dữ liệu được sắp xếp từ giá cao nhất xuống thấp nhất. | Nhóm đắt đỏ nhất lên trên cùng, nhóm rẻ nhất xuống dưới cùng. |
| L296-L297 | Kiểm tra nếu không có giá trị giá nào hợp lệ: gọi `unavailable(ax)` và bỏ qua. | Xử lý an toàn khi không có dữ liệu. | Tránh lỗi chương trình khi dữ liệu trống rỗng. |
| L298 | Chuyển đổi nhãn loại phòng sang tiếng Việt nếu ô đó là `room_type`: dùng `.replace(ROOM_LABELS)`. | `labels` lưu danh sách nhãn trục Y. | Nhãn trục hiển thị "Nguyên căn" và "Phòng riêng" chuẩn xác. |
| L299-L301 | Xác định màu sắc các thanh ngang: nếu là loại phòng dùng màu cố định từ `ROOM_COLORS`, nếu là khu vực dùng `HIGHLIGHT` cho max, `CONTRAST` cho min, `CONTEXT` cho ở giữa. | `colors` là danh sách mã màu của từng thanh bar. | Nhất quán màu thương hiệu cho loại phòng và màu nhấn cực trị cho địa lý. |
| L302 | Vẽ biểu đồ thanh ngang: `ax.barh(labels, frame["median_price_eur"], color=colors)`. | Các thanh giá trung vị được dựng trên `ax`. | Hiển thị độ dài tương ứng với số tiền đêm của từng nhóm. |
| L303-L308 | Duyệt từng thanh bar để in nhãn số tiền (lấy 2 chữ số thập phân) kèm cỡ mẫu `(n=...)` các listing có giá hợp lệ. | In nhãn tại đầu mỗi thanh bar. | Minh bạch hóa số liệu giá và số lượng mẫu khảo sát thực tế. |
| L309-L312 | Đảo ngược trục Y, set giới hạn hoành độ `(0, limit)`, thêm nhãn trục X (`EUR/đêm`) và nhãn trục Y. | Hoàn thiện hệ trục tọa độ của ô. | Đảm bảo tính thẩm mỹ và chuẩn mực trực quan hóa. |
| L313-L314 | Gọi `save_figure` lưu ảnh `fig01_1_price_overview.png` kèm chú thích: `n: listing có giá hợp lệ...` và trả về đường dẫn. | Xuất file ảnh và giải phóng bộ nhớ. | Lưu kết quả cuối cùng ra thư mục `figures/`. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Dữ liệu thật tại mốc `2026-06-23` trích từ `kpi_by_area_and_snapshot.csv` (ô trái) và `kpi_by_room_type_and_snapshot.csv` (ô phải):

| Nguồn & Nhóm | `median_price_eur` | `valid_price_count` | Kết quả xử lý tiêu đề & trục (`L272-L290`) |
|---|---|---|---|
| `area`: `A02` (cao nhất) | `131.50` | `117` | `(131.50 / 103.00 - 1) * 100 = 27.67%` -> `"A02 cao hơn A08 28%"` |
| `area`: `A08` (thấp nhất) | `103.00` | `129` | Thanh thấp nhất ô trái, tô màu `CONTRAST` (`#D55E00`) |
| `room` (`ALL_PORTO`): `Entire home/apt` | `125.00` | `856` | `(1 - 67.50 / 125.00) * 100 = 46.0%` -> `"Giá phòng riêng thấp hơn nguyên căn 46%"` |
| `room` (`ALL_PORTO`): `Private room` | `67.50` | `124` | Giới hạn trục X chung cho cả 2 ô: `limit = 131.50 * 1.4 = 184.10 EUR/đêm` |

### Ví dụ Dry-run mini Trước -> Sau (giả định) cho `plot_price_overview`

Giả sử bảng dữ liệu đầu vào cho ô bên phải (loại phòng toàn mẫu ALL_PORTO):

```text
Bảng đầu vào rooms tại snapshot 2026-06-23 (giả định):
| analysis_area | room_type       | median_price_eur | valid_price_count |
|---------------|-----------------|------------------|-------------------|
| ALL_PORTO     | Entire home/apt | 100.0            | 700               |
| ALL_PORTO     | Private room    | 50.0             | 300               |
```

Quá trình xử lý tiêu đề động và trực quan hóa:
1. **Tính tiêu đề động:** `entire = 100.0`, `private = 50.0`.
   Độ chênh lệch: `(1 - 50.0 / 100.0) * 100 = 50%`.
   Tiêu đề sinh ra: `"Giá phòng riêng thấp hơn nguyên căn 50%"`.
2. **Sắp xếp và tô màu:**
   - Dòng 1: `Entire home/apt` (100.0 EUR) -> Nhãn: `"Nguyên căn"`, Màu: `HIGHLIGHT` (#0072B2).
   - Dòng 2: `Private room` (50.0 EUR) -> Nhãn: `"Phòng riêng"`, Màu: `CONTRAST` (#D55E00).
3. **In nhãn đầu thanh ngang:**
   - Thanh Nguyên căn: In `" 100.00 (n=700)"` tại `x = 100.0`.
   - Thanh Phòng riêng: In `" 50.00 (n=300)"` tại `x = 50.0`.

```text
Kết quả trực quan hóa ô loại phòng (giả định):
Tiêu đề: "Giá phòng riêng thấp hơn nguyên căn 50%"
Trục Y:
[Nguyên căn]  |========================================  100.00 (n=700) (màu xanh)
[Phòng riêng] |====================  50.00 (n=300) (màu cam)
              +----------------------------------------------------> Trục X (EUR/đêm)
```

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao ở dòng 269, khi vẽ giá theo loại phòng, ta lại phải lọc `analysis_area == TOTAL` từ bảng `room` mà không lấy trung bình cộng các cột `median_price_eur` của 8 khu vực A01-A08?
- **Đáp án:** Trong thống kê học, trung vị (median) không có tính chất cộng hay tuyến tính: trung vị của toàn bộ tổng thể hoàn toàn không bằng trung bình cộng của các trung vị từng phân vùng. Hơn nữa, mỗi khu vực có quy mô số phòng khác nhau (trọng số khác nhau). Lấy trung bình cộng của các median sẽ vi phạm nghiêm trọng nguyên lý toán học thống kê; do đó bắt buộc phải dùng giá trị trung vị toàn mẫu đã được tính trực tiếp trên toàn bộ tập dữ liệu gốc ở bước KPI.
- **Câu hỏi:** Tại sao ở dòng 272-273 ta phải gộp cả hai cột `median_price_eur` để tính `limit = maximum * 1.4` dùng chung cho cả 2 ô?
- **Đáp án:** Dùng chung một thước đo trục hoành (common scale) giúp người đọc có thể so sánh trực quan ngay lập tức giá của một khu vực bất kỳ với mức giá chung của nguyên căn hoặc phòng riêng toàn thành phố mà không bị ảo giác thị giác do độ co giãn trục khác nhau gây ra.

---

## 2. Hàm `plot_median_price` (L317-L329)

### Chữ ký và Vai trò (L317-L329)
- **Chữ ký:** `plot_median_price(data, output_dir)`
- **Vai trò:** Trực quan hóa KPI 1 của đề tài Inside Airbnb Porto: So sánh giá trung vị điển hình theo từng khu vực địa lý và phân tổ chi tiết theo hai loại phòng (Nguyên căn vs Phòng riêng).
  * Kiểm tra giả thuyết nghiệp vụ: Giá trung vị nguyên căn có luôn cao hơn phòng riêng tại tất cả các khu vực hay không.
  * Tự động sinh tiêu đề nhận định số lượng khu vực có giá nguyên căn vượt trội hơn phòng riêng.
  * Gọi hàm nền `room_panels` với tùy chọn `price_only=True` để vẽ biểu đồ thanh ngang song song tại đúng mốc ngày khảo sát giá chuẩn `PRICE_DATE`.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig01_2_median_price.png`.

### Mã nguồn thực tế (`src/viz.py:L317-L328`)

```python
317 | def plot_median_price(data, output_dir):
318 |     """KPI 1: so sánh giá điển hình theo vùng và phân khúc."""
319 |     rooms = data["room"]
320 |     selected = rooms[(rooms["snapshot_date"] == pd.Timestamp(PRICE_DATE)) & (rooms["analysis_area"] != TOTAL)]
321 |     pairs = selected.pivot(index="analysis_area", columns="room_type", values="median_price_eur")
322 |     title = "Giá trung vị theo vùng và loại phòng"
323 |     if {"Entire home/apt", "Private room"}.issubset(pairs.columns):
324 |         valid = pairs[["Entire home/apt", "Private room"]].dropna()
325 |         if len(valid) and valid["Entire home/apt"].gt(valid["Private room"]).all():
326 |             title = f"Giá trung vị nguyên căn cao hơn phòng riêng tại {len(valid)} vùng có đủ dữ liệu"
327 |     return room_panels(rooms, "median_price_eur", title, output_dir,
328 |                        "fig01_2_median_price.png", "Chỉ dùng " + PRICE_DATE + "; n: listing có giá hợp lệ. Nhóm n nhỏ chỉ mang tính mô tả, không suy rộng.", True)
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L317-L318 | Khai báo hàm và chuỗi tài liệu: KPI 1: so sánh giá điển hình theo vùng và phân khúc. | Định nghĩa chữ ký hàm. | Nhận diện đây là biểu đồ thể hiện KPI cốt lõi số 1. |
| L319 | Lấy bảng dữ liệu phòng: `rooms = data["room"]`. | `rooms` lưu DataFrame phòng. | Chuẩn bị bảng chứa phân tổ khu vực và loại phòng. |
| L320 | Lọc dữ liệu tại mốc ngày giá chuẩn và bỏ dòng tổng toàn thành phố: `selected = rooms[(rooms["snapshot_date"] == Timestamp(PRICE_DATE)) & (rooms["analysis_area"] != TOTAL)]`. | `selected` chỉ giữ các dòng hợp lệ của 8 khu vực tại mốc giá. | Giá chỉ được so sánh tại mốc khảo sát giá hợp lệ nhất để đảm bảo tính đồng nhất. |
| L321 | Xoay bảng (pivot) để tạo ma trận so sánh: hàng là khu vực, cột là 2 loại phòng, giá trị là giá trung vị `median_price_eur`. | `pairs` là DataFrame dạng Pivot Table. | Giúp đối chiếu trực tiếp giá giữa 2 loại phòng trên cùng một dòng khu vực. |
| L322 | Khởi tạo tiêu đề mặc định: `title = "Giá trung vị theo vùng và loại phòng"`. | `title` lưu chuỗi tiêu đề. | Phòng trường hợp dữ liệu không đủ 2 loại phòng để so sánh. |
| L323-L326 | Kiểm tra nếu có đủ cả 2 loại phòng: lọc các vùng có đủ giá trị (`dropna()`), kiểm tra điều kiện `Entire home/apt > Private room` trên tất cả các vùng (`.all()`). Nếu đúng, sinh tiêu đề khẳng định: `"Giá trung vị nguyên căn cao hơn phòng riêng tại {len(valid)} vùng có đủ dữ liệu"`. | `title` cập nhật thành câu khẳng định dữ liệu thực tế. | Cung cấp kết luận thống kê chuẩn xác ngay trên tiêu đề biểu đồ. |
| L327-L328 | Gọi hàm `room_panels` truyền vào các tham số: chỉ số `"median_price_eur"`, tiêu đề `title`, file `"fig01_2_median_price.png"`, chú thích cảnh báo cỡ mẫu `n` nhỏ và `price_only=True`. | Biểu đồ thanh ngang kép được tạo và lưu ra đĩa. | Tái sử dụng bộ khung `room_panels`, giảm thiểu trùng lặp mã nguồn. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Trích 3 vùng đại diện tại `2026-06-23` từ `kpi_by_room_type_and_snapshot.csv` sau bước `pairs.pivot(...)` (`L321`):

| `analysis_area` | `Entire home/apt` (`median_price_eur`, `n`) | `Private room` (`median_price_eur`, `n`) | So sánh `Entire > Private` (`L325`) |
|---|---|---|---|
| `A01` | `130.25 EUR` (`n=118`) | `72.50 EUR` (`n=4`, mẫu rất nhỏ) | `True` (`130.25 > 72.50`) |
| `A02` | `136.50 EUR` (`n=109`) | `93.50 EUR` (`n=8`, mẫu nhỏ) | `True` (`136.50 > 93.50`) |
| `A08` | `113.00 EUR` (`n=103`) | `62.66 EUR` (`n=26`) | `True` (`113.00 > 62.66`) |

- **Output:** Điều kiện `.all()` đạt trên toàn bộ 8/8 vùng (`A06 Entire` cao nhất `137.00 EUR` quyết định `limit = 137.0 * 1.3 = 178.1`), sinh tiêu đề `"Giá trung vị nguyên căn cao hơn phòng riêng tại 8 vùng có đủ dữ liệu"` và lưu `fig01_2_median_price.png`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao trong hàm `plot_median_price` lại phải có bước `pairs.pivot(...)` ở dòng 321 trước khi sinh tiêu đề?
- **Đáp án:** Bảng dữ liệu ban đầu ở dạng dọc (long format, mỗi loại phòng nằm trên một dòng riêng). Phép `pivot` chuyển bảng về dạng ngang (wide format) với 2 cột riêng biệt là `Entire home/apt` và `Private room`, giúp ta thực hiện phép so sánh vector `valid["Entire home/apt"].gt(valid["Private room"]).all()` trên tất cả các khu vực cùng một lúc một cách cực kỳ nhanh chóng mà không cần dùng vòng lặp `for`.
- **Câu hỏi:** Ghi chú chân trang của fig01_2 nhấn mạnh điều gì về cỡ mẫu `n` nhỏ?
- **Đáp án:** Ghi chú cảnh báo rằng tại các khu vực có số lượng phòng ít (cỡ mẫu `n` nhỏ), chỉ số giá trung vị dễ bị biến động mạnh bởi một vài căn hộ cá biệt và chỉ mang tính chất mô tả tập mẫu quan sát, không đủ độ tin cậy thống kê để suy rộng ra toàn bộ thị trường bất động sản của khu vực đó.

---

## 3. Hàm `plot_low_price_share` (L331-L345)

### Chữ ký và Vai trò (L331-L345)
- **Chữ ký:** `plot_low_price_share(data, output_dir)`
- **Vai trò:** Trực quan hóa KPI 2 của dự án Inside Airbnb Porto: Tỷ lệ listing có giá tương đối thấp theo từng khu vực địa lý (gộp chung các loại phòng).
  * Khái niệm nghiệp vụ: "Giá tương đối thấp" được định nghĩa là các listing có đơn giá nhỏ hơn hoặc bằng giá trung vị của toàn mẫu theo từng loại phòng tương ứng.
  * Tự động sinh tiêu đề so sánh chênh lệch điểm phần trăm giữa vùng có tỷ lệ cao nhất và vùng thấp nhất thông qua hàm `comparison_title`.
  * Hiển thị đường gióng đứt nét tham chiếu tỷ lệ của toàn mẫu `ALL_PORTO` để phân định rõ vùng nào có nhiều phòng giá dễ tiếp cận hơn mức bình quân.
  * Xuất file ảnh `fig02_1_low_price_share.png`.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển chứa 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig02_1_low_price_share.png`.

### Mã nguồn thực tế (`src/viz.py:L331-L344`)

```python
331 | def plot_low_price_share(data, output_dir):
332 |     """KPI 2: tỷ lệ giá tương đối thấp, nhấn chênh lệch giữa các vùng."""
333 |     metric = "low_price_listing_share_pct"
334 |     frame = data["area"]
335 |     frame = frame[frame["snapshot_date"] == pd.Timestamp(PRICE_DATE)]
336 |     regions = frame[frame["analysis_area"] != TOTAL]
337 |     fig, ax = plt.subplots(figsize=(11, 6))
338 |     fig.suptitle(comparison_title(regions, metric, "analysis_area", "Tỷ lệ giá tương đối thấp"), fontsize=15)
339 |     ax.set_title("Listing giá tương đối thấp • Gộp loại phòng • " + PRICE_DATE)
340 |     overall = frame.loc[frame["analysis_area"] == TOTAL, metric]
341 |     rate_bars(ax, regions, metric, reference=overall.iloc[0] if len(overall) else None,
342 |               full_scale=True, count_column="valid_price_count")
343 |     return save_figure(fig, output_dir, "fig02_1_low_price_share.png",
344 |                        "Giá ≤ trung vị toàn mẫu cùng loại phòng; n là số listing có giá hợp lệ. Không phải chuẩn giá rẻ tuyệt đối.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L331-L332 | Khai báo hàm và chuỗi tài liệu: KPI 2: tỷ lệ giá tương đối thấp, nhấn chênh lệch giữa các vùng. | Định nghĩa chữ ký hàm. | Xác định rõ mục tiêu của biểu đồ thể hiện KPI 2. |
| L333 | Gán tên cột chỉ số: `metric = "low_price_listing_share_pct"`. | `metric` lưu chuỗi tên cột tỷ lệ. | Tránh gõ lặp lại chuỗi ký tự dài nhiều lần, giảm thiểu lỗi chính tả. |
| L334-L335 | Lấy bảng `area` và lọc dữ liệu tại đúng ngày giá chuẩn: `frame = frame[frame["snapshot_date"] == Timestamp(PRICE_DATE)]`. | `frame` chỉ giữ lại các bản ghi của mốc giá chuẩn. | Đảm bảo chỉ số giá được đối chiếu tại cùng một thời điểm khảo sát. |
| L336 | Lọc tách riêng các khu vực: `regions = frame[frame["analysis_area"] != TOTAL]`. | `regions` chứa danh sách 8 khu vực A01-A08. | Chuẩn bị tập dữ liệu để vẽ các thanh ngang của từng vùng. |
| L337 | Tạo khung tranh 1 ô vẽ: `fig, ax = plt.subplots(figsize=(11, 6))`. | `fig` và `ax` được khởi tạo với kích thước chuẩn 11x6 inch. | Khung hình rộng rãi giúp các thanh ngang và chú thích hiển thị thoải mái. |
| L338 | Sinh tiêu đề tổng bằng hàm `comparison_title`: truyền `regions`, `metric`, `"analysis_area"` và chủ đề `"Tỷ lệ giá tương đối thấp"`. | Tiêu đề tổng được gán cho bức tranh. | Tự động công bố chênh lệch điểm phần trăm giữa vùng cao nhất và thấp nhất. |
| L339 | Đặt tiêu đề phụ cho ô vẽ: `ax.set_title("Listing giá tương đối thấp • Gộp loại phòng • " + PRICE_DATE)`. | Tiêu đề ô hiển thị phạm vi và ngày khảo sát. | Cung cấp bối cảnh rõ ràng cho người đọc. |
| L340 | Lấy giá trị tỷ lệ tham chiếu của toàn thành phố: `overall = frame.loc[frame["analysis_area"] == TOTAL, metric]`. | `overall` là Series chứa 1 giá trị tỷ lệ toàn mẫu. | Trích xuất giá trị mốc bình quân để kẻ đường gióng tham chiếu. |
| L341-L342 | Gọi hàm `rate_bars`: vẽ biểu đồ thanh ngang cho `regions`, mốc tham chiếu `reference=overall.iloc[0]`, `full_scale=True` (0-100%) và kèm cỡ mẫu `count_column="valid_price_count"`. | Các thanh ngang được vẽ hoàn chỉnh kèm nhãn `(n=...)` và đường gióng đứt nét. | Hoàn thiện toàn bộ chi tiết trực quan cho KPI 2. |
| L343-L344 | Gọi `save_figure` lưu ảnh `fig02_1_low_price_share.png` kèm ghi chú định nghĩa: `Giá ≤ trung vị toàn mẫu cùng loại phòng...` và trả về đường dẫn. | Xuất file ảnh và giải phóng bộ nhớ. | Lưu biểu đồ ra thư mục kết quả. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Input từ `kpi_by_area_and_snapshot.csv` tại mốc `2026-06-23`:
- **Toàn mẫu (`ALL_PORTO`):** `low_price_listing_share_pct = 50.51%` (`n=980`) -> vẽ đường gióng đứt nét dọc `reference = 50.51`.
- **Top vùng cao & thấp trong `regions`:** `A08` = `60.47% (n=129)` (xanh `#0072B2`), `A07` = `58.54% (n=123)` (xám), `A06` = `43.90% (n=123)` (xám), và `A02` = `42.74% (n=117)` (cam `#D55E00`).
- **Output (`fig02_1_low_price_share.png`):** `comparison_title` xuất `"A08 cao hơn A02 17.73 điểm phần trăm"` (`60.47 - 42.74 = 17.73`), trục X khóa `0-100%` (`full_scale=True`).

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** "Tỷ lệ giá tương đối thấp" trong KPI 2 khác gì so với "Giá rẻ tuyệt đối"?
- **Đáp án:** "Giá tương đối thấp" không phải là một mức giá rẻ tuyệt đối (như phòng dưới 20 EUR), mà là tỷ lệ các listing có giá không vượt quá giá trung vị của toàn bộ thị trường trong cùng loại phòng đó. Chỉ số này phản ánh mức độ tập trung của các căn hộ có giá dễ tiếp cận trong từng khu vực so với mặt bằng chung của thành phố Porto.
- **Câu hỏi:** Tại sao ở dòng 342 lại cần tham số `full_scale=True` khi gọi hàm `rate_bars`?
- **Đáp án:** Tham số `full_scale=True` ép buộc trục hoành X phải hiển thị trọn vẹn từ 0% đến 100%. Điều này giúp người xem nhận thức đúng tỉ lệ phần trăm tổng thể mà không bị phóng đại sự khác biệt thị giác giữa các khu vực khi các giá trị chỉ dao động quanh mức 40-60%.

---

## 4. Hàm `plot_low_price_by_room` (L347-L365)

### Chữ ký và Vai trò (L347-L365)
- **Chữ ký:** `plot_low_price_by_room(data, output_dir)`
- **Vai trò:** Biểu đồ bổ trợ quan trọng cho KPI 2 (xuất `fig02_2_low_price_by_room.png`):
  * Phân rã tỷ lệ giá tương đối thấp theo từng loại phòng (Nguyên căn vs Phòng riêng) tại từng khu vực địa lý.
  * **Quy tắc bắt buộc về độ nhất quán:** Giữ nguyên thứ tự sắp xếp các khu vực giống hệt như biểu đồ `fig02_1_low_price_share.png` (lấy thứ tự từ bảng `area` đã sort giảm dần).
  * Tính toán khoảng cách chênh lệch tỷ lệ giữa hai loại phòng tại mỗi khu vực, tự động tìm ra khu vực có độ lệch lớn nhất và đưa lên tiêu đề biểu đồ.
  * Gọi hàm `room_panels` để vẽ thanh ngang kép.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển chứa 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig02_2_low_price_by_room.png`.

### Mã nguồn thực tế (`src/viz.py:L347-L364`)

```python
347 | def plot_low_price_by_room(data, output_dir):
348 |     """Bổ trợ fig 2: so loại phòng trong từng vùng, giữ thứ tự vùng của fig 2."""
349 |     metric = "low_price_listing_share_pct"
350 |     date = pd.Timestamp(PRICE_DATE)
351 |     area = data["area"]
352 |     order = area[(area["snapshot_date"] == date) & (area["analysis_area"] != TOTAL)].sort_values(metric, ascending=False)["analysis_area"].tolist()
353 |     rooms = data["room"]
354 |     selected = rooms[(rooms["snapshot_date"] == date) & (rooms["analysis_area"] != TOTAL)]
355 |     pairs = selected.pivot(index="analysis_area", columns="room_type", values=metric)
356 |     title = "Tỷ lệ giá tương đối thấp theo khu vực và loại phòng"
357 |     if {"Entire home/apt", "Private room"}.issubset(pairs.columns):
358 |         gaps = (pairs["Entire home/apt"] - pairs["Private room"]).dropna().abs()
359 |         if len(gaps) and gaps.max() > 0 and gaps.eq(gaps.max()).sum() == 1:
360 |             title = f"{gaps.idxmax()}: hai loại phòng chênh {gaps.max():.2f} điểm phần trăm - lớn nhất trong các vùng đủ dữ liệu"
361 |     return room_panels(rooms, metric, title, output_dir, "fig02_2_low_price_by_room.png",
362 |                        "Tỷ lệ giá tương đối thấp: giá ≤ trung vị toàn mẫu cùng loại phòng. Thứ tự vùng khớp fig 2.\n"
363 |                        "n: số listing có giá hợp lệ trong từng nhóm. Nhóm n nhỏ cần thận trọng; khác biệt chỉ mô tả mẫu.",
364 |                        price_only=True, area_order=order)
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L347-L348 | Khai báo hàm và chuỗi tài liệu: Bổ trợ fig 2: so loại phòng trong từng vùng, giữ thứ tự vùng của fig 2. | Định nghĩa chữ ký hàm. | Nhấn mạnh mục tiêu bổ trợ và nguyên tắc giữ nguyên thứ tự sắp xếp. |
| L349-L350 | Gán tên cột chỉ số `metric` và chuyển `date = pd.Timestamp(PRICE_DATE)`. | `metric`, `date` khởi tạo giá trị chuẩn. | Đồng bộ biến chỉ số và thời gian. |
| L351-L352 | Trích xuất thứ tự sắp xếp khu vực từ bảng `area`: lọc theo ngày giá chuẩn, bỏ dòng `TOTAL`, sắp xếp giảm dần theo `metric` và lấy danh sách tên vùng `order`. | `order` là danh sách tên các khu vực (A01-A08) đã sắp xếp theo đúng fig02_1. | Cực kỳ quan trọng: Giúp người đọc khi xem từ fig02_1 sang fig02_2 không bị xáo trộn thứ tự các vùng, giữ mạch theo dõi liền mạch. |
| L353 | Lấy bảng dữ liệu phòng: `rooms = data["room"]`. | `rooms` lưu dữ liệu phân tổ loại phòng. | Chuẩn bị nguồn dữ liệu vẽ thanh ngang kép. |
| L354 | Lọc dữ liệu phòng tại ngày giá chuẩn và bỏ dòng tổng toàn thành phố: `selected = rooms[...]`. | `selected` chỉ giữ các dòng của 8 vùng tại mốc giá. | Chuẩn bị cho bước pivot so sánh chênh lệch. |
| L355 | Xoay bảng (pivot): hàng là khu vực, cột là loại phòng, giá trị là tỷ lệ giá thấp `metric`. | `pairs` là ma trận so sánh tỷ lệ 2 loại phòng. | Giúp tính toán chênh lệch giữa Nguyên căn và Phòng riêng. |
| L356 | Khởi tạo tiêu đề mặc định: `title = "Tỷ lệ giá tương đối thấp theo khu vực và loại phòng"`. | `title` lưu tiêu đề dự phòng. | Dùng khi dữ liệu thiếu một trong hai loại phòng. |
| L357-L360 | Kiểm tra nếu có đủ cả 2 loại phòng: tính khoảng cách chênh lệch tuyệt đối `gaps = abs(pairs["Entire home/apt"] - pairs["Private room"])`. Nếu tồn tại duy nhất một vùng có độ chênh lớn nhất, sinh tiêu đề: `"{vùng}: hai loại phòng chênh {max} điểm phần trăm - lớn nhất trong các vùng đủ dữ liệu"`. | `title` cập nhật thành câu phát hiện nghiệp vụ nổi bật nhất. | Chỉ ra ngay lập tức điểm bất thường hoặc sự phân hóa sâu sắc nhất giữa 2 loại phòng. |
| L361-L364 | Gọi hàm `room_panels` với `price_only=True` và `area_order=order`: truyền chú thích ghi rõ ngưỡng giá tính riêng cho từng loại phòng và trả về đường dẫn ảnh. | Biểu đồ thanh kép được xuất ra `fig02_2_low_price_by_room.png`. | Hoàn tất biểu đồ bổ trợ số 2 đúng tiêu chuẩn nghiệp vụ. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

- **Thứ tự vùng lấy từ `fig02_1` (`L352`):** `order = ["A08", "A07", "A05", "A04", "A03", "A01", "A06", "A02"]`.
- **Bảng `pairs` sau `pivot` (`L355`) và khoảng chênh tuyệt đối (`L358`) cho 3 vùng có chênh lệch lớn nhất tại `2026-06-23`:**

| `analysis_area` | `Entire home/apt` (%) | `Private room` (%) | Độ chênh tuyệt đối (`điểm phần trăm`) |
|---|---|---|---|
| `A02` | `44.95` (`n=109`) | `12.50` (`n=8`) | **`32.45`** (lớn nhất) |
| `A03` | `46.43` (`n=112`) | `53.85` (`n=13`) | `7.42` |
| `A01` | `45.76` (`n=118`) | `50.00` (`n=4`) | `4.24` |

- **Output (`fig02_2_low_price_by_room.png`):** Tiêu đề tự động sinh `"A02: hai loại phòng chênh 32.45 điểm phần trăm - lớn nhất trong các vùng đủ dữ liệu"`, trục Y giữ nguyên thứ tự `A08` trên cùng đến `A02` dưới cùng khớp `fig02_1`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao trong hàm `plot_low_price_by_room`, biến `order` ở dòng 352 lại phải lấy từ bảng `area` của fig02_1 mà không tự sắp xếp theo số liệu của bảng `room`?
- **Đáp án:** Biểu đồ fig02_2 là biểu đồ bổ trợ trực tiếp cho fig02_1. Nếu fig02_2 tự sắp xếp lại theo số liệu của riêng nó, vị trí các khu vực trên trục Y sẽ bị đảo lộn hoàn toàn so với fig02_1, khiến người đọc rất khó đối chiếu từng vùng xem loại phòng nào đóng góp vào tỷ lệ giá thấp chung của vùng đó. Giữ nguyên `area_order=order` đảm bảo tính liên tục của câu chuyện dữ liệu.
- **Câu hỏi:** Trong biểu đồ fig02_2, ta có thể lấy trung bình cộng tỷ lệ giá thấp của Nguyên căn và Phòng riêng để tính ra tỷ lệ giá thấp chung của khu vực đó không?
- **Đáp án:** Không được. Tỷ lệ chung của khu vực phụ thuộc vào tỷ trọng số lượng listing của từng loại phòng (số nguyên căn thường nhiều gấp nhiều lần số phòng riêng). Lấy trung bình cộng giản đơn của hai tỷ lệ sẽ bỏ qua quy mô mẫu và làm lệch hoàn toàn bức tranh thực tế của toàn khu vực.
