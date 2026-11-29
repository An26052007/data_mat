<!-- covers: viz.py L366-L536 -->

[<- Về tổng quan module](README.md)

# Phần 03: Cụm biểu đồ Khả dụng và Đánh giá Rating

Tài liệu giải phẫu chi tiết mã nguồn từ dòng 366 đến dòng 536 trong `src/viz.py`, bao gồm 6 hàm:
- `plot_availability` (xuất `fig03_1_availability.png`)
- `plot_availability_by_area` (xuất `fig03_2_availability_by_area.png`)
- `room_snapshot_heatmaps` (hàm dùng chung cho 2 heatmap phân tổ)
- `plot_low_availability` (xuất `fig04_low_availability.png`)
- `plot_high_rating` (xuất `fig05_high_rating.png`)
- `plot_unrated` (xuất `fig06_unrated.png`)

---

## 1. Hàm `plot_availability` (L366-L424)

### Chữ ký và Vai trò (L366-L424)
- **Chữ ký:** `plot_availability(data, output_dir)`
- **Vai trò:** Trực quan hóa KPI 3 của đề tài: Tỷ lệ ngày mở bán khả dụng trên lịch của toàn mẫu thành phố Porto theo từng tháng lưu trú, đối chiếu giữa 4 lần quét dữ liệu (snapshot).
  * Chọn tháng quan sát để đối chiếu: là tháng đầy đủ kế tiếp snapshot mới nhất (`snapshot_date.max() + MonthBegin(1)`).
  * Chọn cặp snapshot so sánh: Lấy snapshot sớm nhất và muộn nhất có dữ liệu của tháng đó (`before`, `after`), tuyệt đối không chọn cặp có chênh lệch lớn nhất để tránh thổi phồng câu chuyện (chống data cherry-picking).
  * Vẽ các đường xu hướng cho từng snapshot bằng `ax.plot`, chèn `NaN` vào tháng thiếu để đường bị ngắt quãng thay vì tự nối qua khoảng trống.
  * Đánh dấu điểm đối chiếu bằng `ax.scatter` và chú thích `ax.annotate` rõ ràng.
  * Xuất file ảnh `fig03_1_availability.png`.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển chứa 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig03_1_availability.png`.

### Mã nguồn thực tế (`src/viz.py:L367-L422`)

```python
367 | def plot_availability(data, output_dir):
368 |     """KPI 3: lịch khả dụng toàn mẫu theo tháng, mỗi snapshot một đường."""
369 |     frame = data["calendar"]
370 |     frame = frame[frame["analysis_area"] == TOTAL]
371 |     fig, ax = plt.subplots(figsize=(12, 6))
372 |     title = "Tỷ lệ ngày khả dụng khác nhau giữa các lần chụp lịch"
373 |     focus = pd.DataFrame()
374 |     if not frame.empty:
375 |         # So cùng tháng: tháng đầy đủ kế tiếp snapshot mới nhất; dùng mốc đầu/cuối,
376 |         # không chọn cặp có chênh lệch lớn nhất để làm nổi câu chuyện.
377 |         month = frame["snapshot_date"].max() + pd.offsets.MonthBegin(1)
378 |         month = month.normalize()
379 |         focus = frame[frame["year_month"] == month].dropna(subset=["calendar_available_rate_pct"]).sort_values("snapshot_date")
380 |         if len(focus) >= 2:
381 |             before, after = focus.iloc[0], focus.iloc[-1]
382 |             title = (f"Lịch tháng {month:%m/%Y}: {before['calendar_available_rate_pct']:.2f}% và "
383 |                      f"{after['calendar_available_rate_pct']:.2f}% khả dụng ở hai lần chụp")
384 |     fig.suptitle(title, fontsize=15)
385 |     subtitle = "Toàn mẫu phân tích"
386 |     if len(focus) >= 2:
387 |         subtitle += f" • So snapshot {before['snapshot_date']:%d/%m/%Y} với {after['snapshot_date']:%d/%m/%Y}"
388 |     ax.set_title(subtitle, fontsize=11)
389 |     if frame["calendar_available_rate_pct"].notna().any():
390 |         groups = list(frame.groupby("snapshot_date", sort=True))
391 |         for snapshot, group in groups:
392 |             color = CONTEXT
393 |             if len(focus) >= 2:
394 |                 if snapshot == before["snapshot_date"]:
395 |                     color = HIGHLIGHT
396 |                 elif snapshot == after["snapshot_date"]:
397 |                     color = CONTRAST
398 |             group = group.sort_values("year_month").set_index("year_month")
399 |             # Chèn tháng thiếu thành NaN để đường bị ngắt, không nối qua khoảng trống.
400 |             months = pd.date_range(group.index.min(), group.index.max(), freq="MS")
401 |             values = group["calendar_available_rate_pct"].reindex(months)
402 |             ax.plot(months, values, marker="o", markersize=4, linewidth=2,
403 |                     color=color, alpha=0.65 if color == CONTEXT else 1,
404 |                     label=snapshot.strftime("%d/%m/%Y"))
405 |         if len(focus) >= 2:
406 |             for row, offset, color in [(before, 18, HIGHLIGHT), (after, -28, CONTRAST)]:
407 |                 value = row["calendar_available_rate_pct"]
408 |                 ax.scatter([month], [value], color=color, s=75, zorder=5)
409 |                 ax.annotate(f"{value:.2f}%", (month, value), xytext=(10, offset), textcoords="offset points",
410 |                             color=color, weight="bold", bbox=dict(facecolor="white", edgecolor="none", alpha=0.9))
411 |         ax.set_ylim(0, 100)
412 |         ax.yaxis.set_major_formatter(PercentFormatter(100))
413 |         ax.xaxis.set_major_locator(mdates.MonthLocator())
414 |         ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
415 |         plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
416 |         ax.set_xlabel("Tháng lưu trú")
417 |         ax.set_ylabel("Tỷ lệ ngày khả dụng (%)")
418 |         ax.legend(title="Snapshot", fontsize=9, loc="upper left", bbox_to_anchor=(1.01, 1))
419 |     else:
420 |         unavailable(ax)
421 |     return save_figure(fig, output_dir, "fig03_1_availability.png",
422 |                        "Mỗi đường: một snapshot; mẫu số: ngày có trạng thái hợp lệ. Tháng đầu/cuối có thể không đủ ngày.\nLịch đóng có thể do đặt phòng hoặc chủ nhà khóa lịch; chênh lệch không đo số lượt đặt hay chứng minh mùa vụ.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L367-L368 | Khai báo chữ ký hàm và chuỗi tài liệu: KPI 3: lịch khả dụng toàn mẫu theo tháng, mỗi snapshot một đường. | Định nghĩa chữ ký hàm. | Nhận diện biểu đồ thể hiện KPI 3. |
| L369-L370 | Lấy bảng `calendar` và lọc lấy bản ghi toàn thành phố: `frame = frame[frame["analysis_area"] == TOTAL]`. | `frame` chỉ giữ lại dữ liệu xu hướng lịch của toàn mẫu ALL_PORTO. | Tập trung phân tích bức tranh tổng thể của toàn thị trường. |
| L371 | Tạo khung tranh 1 ô vẽ: `fig, ax = plt.subplots(figsize=(12, 6))`. | Khởi tạo Figure và Axes kích thước 12x6 inch. | Bố cục rộng giúp trục thời gian 12 tháng không bị chen chúc. |
| L372-L373 | Khởi tạo tiêu đề mặc định và khởi tạo DataFrame rỗng `focus = pd.DataFrame()`. | `title` lưu chuỗi tiêu đề mặc định; `focus` dùng lọc tháng cần nhấn mạnh. | Chuẩn bị biến trước khi kiểm tra dữ liệu. |
| L374-L378 | Nếu bảng không rỗng, xác định tháng đối chiếu: lấy snapshot mới nhất cộng thêm 1 tháng đầu tiên: `month = max() + MonthBegin(1)`, sau đó chuẩn hóa giờ bằng `.normalize()`. | `month` lưu đối tượng Timestamp của ngày đầu tháng đối chiếu. | Chọn tháng đầy đủ đầu tiên sau mốc khảo sát gần nhất để đảm bảo có đủ thời gian quan sát. |
| L379 | Lọc bảng `focus`: chỉ lấy các dòng có `year_month == month`, loại bỏ `NaN` và sắp xếp tăng dần theo ngày snapshot. | `focus` lưu các lần chụp cùng quan sát tháng `month`. | Thu thập dữ liệu của cùng một tháng lưu trú qua nhiều góc nhìn thời gian khác nhau. |
| L380-L383 | Nếu có ít nhất 2 mốc chụp quan sát tháng đó: lấy mốc đầu tiên `before` và mốc cuối cùng `after`, sinh tiêu đề ghi rõ tỷ lệ khả dụng giữa 2 lần chụp. | `before`, `after` lưu 2 Series cực trị về thời gian; `title` được cập nhật. | So sánh mốc sớm nhất và muộn nhất một cách khách quan, không chọn cặp chênh lệch lớn nhất để làm màu. |
| L384 | Thiết lập tiêu đề tổng trên đỉnh hình: `fig.suptitle(title, fontsize=15)`. | Tiêu đề tổng xuất hiện trên biểu đồ. | Thông báo thông điệp so sánh lịch khả dụng cho người xem. |
| L385-L388 | Tạo tiêu đề phụ `subtitle`: ghi chú toàn mẫu phân tích và ngày tháng của 2 snapshot được so sánh, sau đó gán cho `ax.set_title`. | Tiêu đề phụ hiển thị ngay bên trên hệ trục. | Giúp người xem biết chính xác hai snapshot nào đang được đối chiếu. |
| L389 | Kiểm tra nếu có ít nhất một giá trị tỷ lệ hợp lệ trong bảng `frame`. | Điều kiện if kiểm tra tính sẵn sàng của dữ liệu. | Tránh thực hiện vẽ trên khung hình không có dữ liệu. |
| L390 | Gom nhóm dữ liệu theo ngày snapshot và sắp xếp: `groups = list(frame.groupby("snapshot_date", sort=True))`. | `groups` là danh sách các cặp (snapshot, DataFrame con). | Tách dữ liệu thành từng đường biểu diễn riêng biệt cho mỗi mốc khảo sát. |
| L391-L397 | Duyệt từng nhóm snapshot: xác định màu sắc (Highlight xanh cho mốc `before`, Contrast cam cho `after`, Context xám cho các snapshot còn lại). | `color` lưu mã màu hex của từng đường vẽ. | Chỉ tô màu nổi bật cho 2 đường được so sánh trực tiếp, giữ các đường khác màu xám làm nền. |
| L398 | Sắp xếp nhóm con theo `year_month` và đặt làm chỉ mục: `group = group.sort_values("year_month").set_index("year_month")`. | `group` được sắp xếp theo dòng thời gian. | Chuẩn bị cho việc vẽ đường liên tục theo trục X. |
| L399-L401 | Tạo dải tháng đầy đủ bằng `pd.date_range` với tần suất đầu tháng (`freq="MS"`), sau đó `.reindex(months)` chèn `NaN` vào tháng thiếu. | `months` là chỉ mục thời gian liên tục; `values` chứa giá trị có thể có `NaN`. | Cực kỳ quan trọng: Chèn `NaN` giúp đường vẽ bị ngắt quãng tại các tháng khuyết, không tự tiện nối thẳng qua khoảng trống thời gian. |
| L402-L404 | Vẽ đường đồ thị bằng `ax.plot`: truyền `months`, `values`, điểm tròn `marker="o"`, độ mờ `alpha=0.65` cho đường xám và nhãn `label`. | Đường xu hướng của snapshot được vẽ lên hệ trục. | Hiển thị trực quan độ mở bán trên lịch 365 ngày tới. |
| L405-L410 | Nếu có đối chiếu: vẽ 2 điểm nhấn bằng `ax.scatter` và chú thích số liệu bằng `ax.annotate` kèm mũi tên độ lệch trên/dưới để không bị che chữ. | Hai chấm tròn lớn và nhãn số liệu % xuất hiện tại tháng `month`. | Hút ánh nhìn của người xem vào sự thay đổi tỷ lệ mở bán giữa hai thời điểm khảo sát. |
| L411-L412 | Thiết lập giới hạn trục Y từ 0 đến 100% và định dạng `PercentFormatter(100)`. | Trục tung được khóa chặt trong thang đo 0-100%. | Tránh hiện tượng trục Y tự co giãn làm phóng đại biên độ biến động. |
| L413-L415 | Định vị trục X theo từng tháng bằng `mdates.MonthLocator()`, định dạng `%m/%Y` bằng `mdates.DateFormatter` và xoay chữ 45 độ. | Trục thời gian hiển thị rõ ràng từng tháng lưu trú. | Dễ đọc và không bị chồng chéo chữ ngày tháng. |
| L416-L418 | Gán nhãn trục X (`Tháng lưu trú`), trục Y (`Tỷ lệ ngày khả dụng (%)`) và đặt hộp chú giải `ax.legend` ở góc ngoài bên phải. | Hoàn thiện hệ trục tọa độ. | Bố cục hộp chú giải bên ngoài tránh đè lên các đường biểu đồ. |
| L419-L420 | Nếu không có dữ liệu hợp lệ: gọi `unavailable(ax)`. | Xử lý ô trống rỗng. | Tránh lỗi chương trình. |
| L421-L423 | Gọi `save_figure` lưu file `fig03_1_availability.png` kèm chú thích cảnh báo: `Lịch đóng có thể do đặt phòng hoặc chủ nhà khóa lịch...` và trả về đường dẫn. | Xuất file ảnh và giải phóng bộ nhớ. | Lưu kết quả biểu đồ vào thư mục `figures/`. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Xác định tháng đối chiếu (`L377-L378`): `snapshot_date.max() = 2026-06-23` -> `month = 2026-07-01` (`07/2026`). Bảng `focus` lọc từ `kpi_calendar_monthly_trend.csv` cho `ALL_PORTO` tại `year_month = 2026-07`:

| `snapshot_date` | `total_calendar_days` | `available_days` | `calendar_available_rate_pct` | Vai trò & Màu vẽ (`L381, L391-L397`) |
|---|---|---|---|---|
| `2025-09-21` | `31000` | `20664` | **`66.66%`** | `before` (`iloc[0]`) -> xanh `#0072B2` |
| `2025-12-25` | `31000` | `23837` | `76.89%` | đường nền -> xám `#B8C0C8` |
| `2026-03-26` | `31000` | `21577` | `69.60%` | đường nền -> xám `#B8C0C8` |
| `2026-06-23` | `30970` | `13370` | **`43.17%`** | `after` (`iloc[-1]`) -> cam `#D55E00` |

- **Output (`fig03_1_availability.png`):** Tiêu đề `"Lịch tháng 07/2026: 66.66% và 43.17% khả dụng ở hai lần chụp"`, tiêu đề phụ `"Toàn mẫu phân tích • So snapshot 21/09/2025 với 23/06/2026"`, chấm điểm `scatter` và gắn `annotate` `66.66%` / `43.17%` tại `07/2026`. Mỗi đường dùng `reindex(pd.date_range(..., freq="MS"))` để nếu có tháng khuyết sẽ chèn `NaN` làm ngắt nét thay vì nối thẳng.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao ở dòng 380-381, tác giả lại chọn snapshot sớm nhất và muộn nhất có dữ liệu của tháng đó (`before, after = focus.iloc[0], focus.iloc[-1]`) mà không chọn cặp có độ chênh lệch tỷ lệ lớn nhất để làm nổi bật câu chuyện?
- **Đáp án:** Trong nghiên cứu và trình bày dữ liệu khoa học, việc chọn cặp có chênh lệch lớn nhất được coi là hành vi thổi phồng câu chuyện (data cherry-picking) và làm méo mó tính khách quan. Việc chọn mốc sớm nhất và muộn nhất phản ánh đúng tiến trình thay đổi tự nhiên theo thời gian khảo sát (ví dụ cách nhau 9 tháng) giúp người đọc quan sát sự thu hẹp lịch phòng trống thực tế.
- **Câu hỏi:** Đoạn mã `.reindex(months)` ở dòng 401 có tác dụng kỹ thuật gì đặc biệt?
- **Đáp án:** Mặc định trong `matplotlib`, nếu vẽ một chuỗi thời gian có các tháng bị khuyết dữ liệu, lệnh `plot` sẽ tự động nối một đường thẳng từ tháng trước đó sang tháng tiếp theo, tạo ra ảo giác rằng dữ liệu diễn ra liên tục đều đặn. Khi dùng `reindex(months)` để chèn các tháng thiếu với giá trị `NaN`, `matplotlib` sẽ chủ động ngắt quãng đường vẽ tại vị trí đó, phản ánh trung thực rằng giai đoạn đó không có dữ liệu quan sát.

---

## 2. Hàm `plot_availability_by_area` (L425-L462)

### Chữ ký và Vai trò (L425-L462)
- **Chữ ký:** `plot_availability_by_area(data, output_dir)`
- **Vai trò:** Biểu đồ bổ trợ cho KPI 3 (xuất `fig03_2_availability_by_area.png`):
  * Tạo hai bản đồ nhiệt (heatmap) đặt cạnh nhau: một bên cho Nguyên căn và một bên cho Phòng riêng.
  * Trục hoành X là các ngày chụp dữ liệu (snapshot), trục tung Y là danh sách 8 khu vực A01-A08.
  * Lấy trực tiếp tỷ lệ `calendar_available_rate_pct` đã tổng hợp trên cả kỳ lịch của từng snapshot từ bảng `room` (`kpi_by_room_type_and_snapshot.csv`), tuyệt đối không tính trung bình cộng các tỷ lệ tháng.
  * Ô xám có chữ `N/A` thể hiện trạng thái thiếu dữ liệu, không phải 0%.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển chứa 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig03_2_availability_by_area.png`.

### Mã nguồn thực tế (`src/viz.py:L425-L460`)

```python
425 | def plot_availability_by_area(data, output_dir):
426 |     """Hai heatmap vùng × snapshot, tách nguyên căn và phòng riêng."""
427 |     metric = "calendar_available_rate_pct"
428 |     source = data["room"]
429 |     snapshots = sorted(source["snapshot_date"].unique())
430 |     frame = source[source["analysis_area"] != TOTAL]
431 |     areas = sorted(frame["analysis_area"].unique())
432 |     room_types = ["Entire home/apt", "Private room"]
433 |     fig, axes = plt.subplots(1, 2, figsize=(14, 7), squeeze=False)
434 |     fig.suptitle("Tỷ lệ ngày khả dụng theo khu vực, snapshot và loại phòng", fontsize=16)
435 |     for ax, room_type in zip(axes.flat, room_types):
436 |         subset = frame[frame["room_type"] == room_type]
437 |         ax.set_title(ROOM_LABELS[room_type], weight="bold")
438 |         if subset.empty or not subset[metric].notna().any():
439 |             unavailable(ax, "Không có dữ liệu hợp lệ cho " + ROOM_LABELS[room_type].lower())
440 |             continue
441 |         # Dùng KPI đã tổng hợp cho cả kỳ lịch, không lấy trung bình tỷ lệ các tháng.
442 |         matrix = subset.pivot(index="analysis_area", columns="snapshot_date", values=metric)
443 |         matrix = matrix.reindex(index=areas, columns=snapshots)
444 |         ax.set_facecolor("#D9D9D9")
445 |         sns.heatmap(matrix, ax=ax, annot=True, fmt=".2f", annot_kws={"fontsize": 10},
446 |                     cmap="Blues", vmin=0, vmax=100, linewidths=0.6, linecolor="white",
447 |                     xticklabels=[pd.Timestamp(date).strftime("%d/%m/%Y") for date in snapshots],
448 |                     cbar_kws={"label": "Ngày khả dụng (%)", "ticks": [0, 20, 40, 60, 80, 100]})
449 |         for row in range(len(matrix)):
450 |             for column in range(len(matrix.columns)):
451 |                 if pd.isna(matrix.iloc[row, column]):
452 |                     ax.text(column + 0.5, row + 0.5, "N/A", ha="center", va="center", fontsize=9, color="#555555")
453 |         ax.set_xlabel("Ngày chụp dữ liệu (snapshot)")
454 |         ax.set_ylabel("Vùng phân tích")
455 |         plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
456 |         ax.tick_params(axis="y", rotation=0)
457 |     return save_figure(fig, output_dir, "fig03_2_availability_by_area.png",
458 |                        "Nguồn: kpi_by_room_type_and_snapshot.csv; số trong ô là calendar_available_rate_pct (%). Cùng thang màu 0-100%.\n"
459 |                        "Mẫu số: ngày có trạng thái hợp lệ trong kỳ lịch của từng snapshot; các kỳ không nhất thiết trùng nhau.\n"
460 |                        "Ô xám N/A: thiếu dữ liệu, không phải 0%. Lịch đóng không đồng nghĩa đã được đặt; không phải tỷ lệ lấp đầy.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L425-L426 | Khai báo hàm và chuỗi tài liệu: Hai heatmap vùng x snapshot, tách nguyên căn và phòng riêng. | Định nghĩa chữ ký hàm. | Làm rõ bố cục 2 bản đồ nhiệt song song. |
| L427-L432 | Thiết lập chỉ số `metric = "calendar_available_rate_pct"`, trích xuất bảng `room`, lấy danh sách snapshot, lọc bỏ vùng `TOTAL` và lấy danh sách khu vực `areas`. | Các biến danh sách mốc ngày, khu vực và DataFrame được chuẩn bị. | Chuẩn hóa kích thước ma trận hai chiều cho cả 2 heatmap. |
| L433 | Tạo khung tranh gồm 1 hàng và 2 cột: `fig, axes = plt.subplots(1, 2, figsize=(14, 7), squeeze=False)`. | `fig` và mảng 2 chiều `axes` được khởi tạo. | Bố cục 2 ô rộng rãi để chứa đủ 8 hàng khu vực và 4 cột snapshot. |
| L434 | Thiết lập tiêu đề tổng: `fig.suptitle("Tỷ lệ ngày khả dụng theo khu vực, snapshot và loại phòng", fontsize=16)`. | Tiêu đề tổng xuất hiện trên đỉnh bức tranh. | Định hướng chủ đề cho toàn bộ hình ảnh. |
| L435-L436 | Duyệt từng ô `ax` và từng loại phòng: lọc bảng con `subset = frame[frame["room_type"] == room_type]`. | `ax` là ô vẽ; `subset` là dữ liệu của loại phòng đó. | Tiến hành vẽ riêng biệt từng bản đồ nhiệt. |
| L437 | Đặt tiêu đề cho ô con là tên loại phòng đã dịch sang tiếng Việt bằng `ROOM_LABELS`: chữ in đậm `weight="bold"`. | Ô con hiển thị chữ "Nguyên căn" hoặc "Phòng riêng". | Phân biệt rõ ràng phạm vi phòng khảo sát của từng ô. |
| L438-L440 | Kiểm tra nếu `subset` rỗng hoặc không có giá trị số hợp lệ: gọi `unavailable(ax, ...)` và bỏ qua. | Xử lý an toàn khi thiếu dữ liệu. | Tránh sập chương trình khi vẽ heatmap rỗng. |
| L441-L443 | Xoay bảng tạo ma trận 2 chiều: `matrix = subset.pivot(...)`, sau đó `.reindex(index=areas, columns=snapshots)`. | `matrix` là DataFrame 2 chiều kích thước 8x4. | Dùng `reindex` đảm bảo cả 2 heatmap đều có chung đúng 8 hàng khu vực và 4 cột snapshot kể cả khi có ô bị thiếu. |
| L444 | Thiết lập màu nền của ô đồ thị là màu xám nhạt: `ax.set_facecolor("#D9D9D9")`. | Nền ô đồ thị đổi thành màu xám. | Giúp các ô khuyết dữ liệu (`NaN`) tự động lộ ra màu xám thay vì màu trắng. |
| L445-L448 | Vẽ bản đồ nhiệt bằng `sns.heatmap`: truyền `matrix`, `annot=True`, định dạng số 2 chữ số `fmt=".2f"`, bảng màu `"Blues"`, thang đo cố định `vmin=0, vmax=100`, vách ngăn màu trắng và nhãn cột snapshot đã format ngày tháng. | Bản đồ nhiệt được tô màu xanh đậm dần theo tỷ lệ phần trăm từ 0 đến 100%. | Sử dụng thang màu chung 0-100% giúp người đọc so sánh trực tiếp độ xanh giữa nguyên căn và phòng riêng. |
| L449-L452 | Duyệt từng tọa độ ma trận: nếu giá trị là `NaN`, in chữ `"N/A"` màu xám tại tâm ô `(column + 0.5, row + 0.5)`. | Chữ N/A xuất hiện tại các ô khuyết số liệu. | Phân biệt rõ ràng giữa thiếu dữ liệu (N/A) với mức 0.00%. |
| L453-L456 | Thiết lập nhãn trục X, nhãn trục Y, xoay nhãn snapshot 30 độ và giữ nhãn khu vực nằm ngang (`rotation=0`). | Hoàn thiện hệ trục tọa độ. | Giúp người đọc không bị mỏi cổ khi đọc tên khu vực. |
| L457-L460 | Gọi `save_figure` lưu ảnh `fig03_2_availability_by_area.png` kèm chú thích: `Số trong ô là calendar_available_rate_pct... Ô xám N/A là thiếu dữ liệu, không phải 0%...` và trả về đường dẫn. | Xuất file ảnh và giải phóng bộ nhớ. | Hoàn tất biểu đồ bổ trợ cho KPI 3. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Trích 3 vùng tương phản tại cột snapshot `2026-06-23` từ `kpi_by_room_type_and_snapshot.csv` sau bước `pivot` (`L442-L443`):

| `analysis_area` | Ô Heatmap trái: `Nguyên căn` (`%`) | Ô Heatmap phải: `Phòng riêng` (`%`) | Sắc độ trên thang chung `"Blues"` (`0-100%`) |
|---|---|---|---|
| `A02` | `74.89` | `85.58` | Xanh đậm (độ mở bán cao nhất ở cả 2 phân khúc) |
| `A06` | `59.32` | `58.19` | Xanh trung bình nhạt (thấp đều cả 2 phân khúc) |
| `A08` | `71.92` | `52.19` | Phân hóa mạnh giữa Nguyên căn và Phòng riêng |

- **Output (`fig03_2_availability_by_area.png`):** Hai ma trận `8x4` dùng chung thanh màu `0-100%`, giữ nền `#D9D9D9` cho ô `NaN` (nếu có) và hiển thị đúng giá trị tổng hợp cả kỳ lịch mà không lấy trung bình các tháng.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao ở dòng 444 lại phải gọi `ax.set_facecolor("#D9D9D9")` trước khi gọi `sns.heatmap`?
- **Đáp án:** Trong `seaborn`, các ô có giá trị `NaN` trong ma trận sẽ không được tô màu bởi `heatmap` mà để lộ lớp nền của hệ trục `Axes`. Mặc định nền của `Axes` là màu trắng, rất dễ khiến người đọc nhầm lẫn là giá trị 0% (vì màu trắng là mốc bắt đầu của bảng màu `"Blues"`). Thiết lập nền màu xám giúp các ô `NaN` tự động lộ rõ màu xám khác biệt hoàn toàn với dải màu xanh.
- **Câu hỏi:** Khi nhìn vào biểu đồ fig03_2, nếu một khu vực có tỷ lệ khả dụng thấp (màu xanh rất nhạt), ta có thể kết luận ngay là khu vực đó có tỷ lệ lấp đầy (occupancy rate) cao không?
- **Đáp án:** Không thể kết luận như vậy. Ngày trên lịch không mở bán (không khả dụng) có thể do 2 nguyên nhân hoàn toàn khác nhau: (1) khách đã đặt phòng trước, hoặc (2) chủ nhà chủ động khóa lịch phòng không đón khách (vì sửa chữa, nghỉ lễ hoặc ngừng kinh doanh). Dữ liệu Inside Airbnb không phân biệt được 2 trạng thái này, nên tỷ lệ khả dụng thấp không đồng nghĩa với tỷ lệ lấp đầy cao.

---

## 3. Hàm `room_snapshot_heatmaps` (L463-L499)

### Chữ ký và Vai trò (L463-L499)
- **Chữ ký:** `room_snapshot_heatmaps(data, metric, title, color_label, upper=None)`
- **Vai trò:** Hàm khung nền tảng dùng chung chuyên vẽ 2 bản đồ nhiệt song song cho hai loại phòng (Nguyên căn và Phòng riêng) theo ma trận Khu vực x Snapshot.
  * Tính toán mốc giới hạn trên của thang màu `upper` một lần duy nhất trên toàn bộ tập dữ liệu để cả hai hình đều dùng chung một thước đo màu.
  * Định dạng giá trị trong từng ô thành chuỗi `X.XX%` bằng hàm `.map(...)` thay vì số thuần túy.
  * In chữ `N/A` lên các ô thiếu dữ liệu trên nền xám `#D9D9D9`.
  * Trả về đối tượng `Figure` để các hàm nghiệp vụ phía sau tự lưu kèm chú thích riêng biệt.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển 4 bảng dữ liệu KPI.
  * `metric` (`str`): Tên cột chỉ số cần vẽ (ví dụ: `low_availability_listing_share_pct` hoặc `high_rating_share_pct`).
  * `title` (`str`): Tiêu đề tổng của bức tranh.
  * `color_label` (`str`): Nhãn chú giải cho thanh đo màu (colorbar).
  * `upper` (`float`, tùy chọn): Mốc giá trị trên cùng của thang đo màu (mặc định tự động làm tròn lên bội số của 5).
- **Đầu ra:** `matplotlib.figure.Figure`: Khung tranh đồ họa chứa 2 heatmap.

### Mã nguồn thực tế (`src/viz.py:L463-L498`)

```python
463 | def room_snapshot_heatmaps(data, metric, title, color_label, upper=None):
464 |     """Vẽ cùng bố cục vùng × snapshot và thang màu cho hai loại phòng."""
465 |     source = data["room"]
466 |     dates = sorted(source["snapshot_date"].unique())
467 |     room_types = ["Entire home/apt", "Private room"]
468 |     frame = source[(source["analysis_area"] != TOTAL) & source["room_type"].isin(room_types)]
469 |     areas = sorted(frame["analysis_area"].unique())
470 |     # Tính giới hạn một lần để cùng một màu mang cùng ý nghĩa ở cả hai hình.
471 |     maximum = frame[metric].max()
472 |     if upper is None:
473 |         upper = min(100, max(5, math.ceil(maximum / 5) * 5)) if pd.notna(maximum) else 5
474 |     fig, axes = plt.subplots(1, 2, figsize=(16, 8))
475 |     fig.suptitle(title, fontsize=15)
476 |     for ax, room_type in zip(axes, room_types):
477 |         ax.set_title(ROOM_LABELS[room_type], weight="bold")
478 |         subset = frame[frame["room_type"] == room_type]
479 |         matrix = subset.pivot(index="analysis_area", columns="snapshot_date", values=metric)
480 |         matrix = matrix.reindex(index=areas, columns=dates)
481 |         if matrix.empty or not matrix.notna().any().any():
482 |             unavailable(ax)
483 |             continue
484 |         labels = matrix.map(lambda value: f"{value:.2f}%" if pd.notna(value) else "")
485 |         ax.set_facecolor("#D9D9D9")
486 |         sns.heatmap(matrix, ax=ax, annot=labels, fmt="", cmap="Blues",
487 |                     vmin=0, vmax=upper, linewidths=0.8, linecolor="white",
488 |                     xticklabels=[pd.Timestamp(date).strftime("%d/%m/%Y") for date in dates],
489 |                     cbar_kws={"label": color_label})
490 |         for row in range(len(matrix)):
491 |             for column in range(len(matrix.columns)):
492 |                 if pd.isna(matrix.iloc[row, column]):
493 |                     ax.text(column + 0.5, row + 0.5, "N/A", ha="center", va="center", color="#555555")
494 |         ax.set_xlabel("Ngày chụp dữ liệu (snapshot)")
495 |         ax.set_ylabel("Khu vực")
496 |         plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
497 |         ax.tick_params(axis="y", rotation=0)
498 |     return fig
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L463-L464 | Khai báo chữ ký hàm và chuỗi tài liệu: Vẽ cùng bố cục vùng x snapshot và thang màu cho hai loại phòng. | Định nghĩa chữ ký hàm. | Hàm tiện ích tái sử dụng cho cả KPI 4 và KPI 5. |
| L465-L468 | Lấy bảng `room`, trích danh sách các ngày snapshot đã sắp xếp, lọc loại bỏ `TOTAL` và chỉ giữ 2 loại phòng tiêu chuẩn. | `frame` lưu DataFrame con của 8 vùng và 2 loại phòng. | Chuẩn bị dữ liệu đồng nhất cho cả 2 bản đồ nhiệt. |
| L469 | Lấy danh sách các khu vực đã sắp xếp: `areas = sorted(frame["analysis_area"].unique())`. | `areas` lưu danh sách 8 khu vực. | Đồng nhất danh sách hàng trên cả hai heatmap. |
| L470-L473 | Tính toán mốc trên `upper` của thang đo màu nếu không được truyền vào: tìm `maximum`, làm tròn lên bội số của 5 `math.ceil(maximum / 5) * 5` và không vượt quá 100. | `upper` lưu giá trị tối đa của thang màu. | Cực kỳ quan trọng: Tính giới hạn chung một lần giúp một sắc độ xanh mang đúng một giá trị tỷ lệ ở cả hai hình. |
| L474-L475 | Tạo khung tranh gồm 1 hàng và 2 cột: `fig, axes = plt.subplots(1, 2, figsize=(16, 8))`, gán tiêu đề tổng `fig.suptitle`. | Khởi tạo Figure rộng rãi 16x8 inch. | Bố cục cân đối giúp người đọc quan sát 2 heatmap cùng lúc. |
| L476-L477 | Duyệt qua từng ô `ax` và loại phòng: đặt tiêu đề ô con bằng chữ in đậm `ROOM_LABELS[room_type]`. | Tiêu đề ô con hiển thị rõ "Nguyên căn" hoặc "Phòng riêng". | Định hướng rõ nội dung cho người xem. |
| L478-L480 | Lọc dữ liệu `subset` cho loại phòng đó, xoay bảng `pivot` và `.reindex(index=areas, columns=dates)`. | `matrix` là DataFrame kích thước 8x4. | Đảm bảo ma trận đầy đủ các hàng khu vực và cột snapshot. |
| L481-L483 | Kiểm tra nếu ma trận rỗng hoặc toàn bộ là `NaN`: gọi `unavailable(ax)` và bỏ qua vòng lặp. | Xử lý an toàn khi không có dữ liệu. | Tránh lỗi làm sập chương trình. |
| L484 | Tạo ma trận nhãn văn bản: `labels = matrix.map(lambda value: f"{value:.2f}%" if pd.notna(value) else "")`. | `labels` là ma trận chứa các chuỗi đã định dạng kèm dấu `%`. | Giúp trên từng ô heatmap luôn có dấu `%` rõ ràng, không gây hiểu nhầm là số lượng listing. |
| L485 | Thiết lập màu nền hệ trục là màu xám: `ax.set_facecolor("#D9D9D9")`. | Đổi nền sang màu xám. | Làm nổi bật các ô khuyết dữ liệu `NaN`. |
| L486-L489 | Vẽ bản đồ nhiệt bằng `sns.heatmap`: truyền `matrix`, `annot=labels`, chuỗi rỗng `fmt=""`, thang màu `vmin=0, vmax=upper`, viền trắng `linewidths=0.8` và nhãn thanh màu. | Bản đồ nhiệt được tô màu hoàn chỉnh kèm nhãn tỷ lệ trong từng ô. | Trình bày trực quan chuyên nghiệp và sáng sủa. |
| L490-L493 | Duyệt từng tọa độ trong ma trận: nếu là `NaN`, in chữ `"N/A"` màu xám ở tâm ô. | Chữ N/A xuất hiện tại các ô khuyết số liệu. | Thông báo rõ ràng trạng thái thiếu thông tin. |
| L494-L497 | Thiết lập nhãn trục X, trục Y, xoay nhãn snapshot 30 độ và giữ nhãn khu vực nằm ngang. | Hoàn thiện hệ trục tọa độ. | Dễ đọc và thẩm mỹ cao. |
| L498 | Trả về đối tượng `fig`: `return fig`. | Trả về Figure cho hàm gọi. | Để hàm gọi chủ động truyền chú thích `note` và lưu file qua `save_figure`. |

### Ví dụ Dry-run mini Trước -> Sau (giả định) cho `room_snapshot_heatmaps`

Giả sử bảng dữ liệu đầu vào gồm 2 dòng tại 2 snapshot cho vùng `A01` của loại phòng `Entire home/apt`:

```text
Bảng đầu vào frame (giả định):
| snapshot_date | analysis_area | room_type       | low_availability_listing_share_pct |
|---------------|---------------|-----------------|-----------------------------------|
| 2025-09-21    | A01           | Entire home/apt | 12.50                             |
| 2026-06-23    | A01           | Entire home/apt | 24.00                             |
Tham số: upper = None
```

Quá trình xử lý ma trận và thang màu:
1. **Tính mốc trên thang màu:** `maximum = 24.00`. `upper = min(100, max(5, ceil(24 / 5) * 5)) = ceil(4.8) * 5 = 5 * 5 = 25`. Thang đo màu từ 0% đến 25%.
2. **Xoay ma trận pivot và tạo nhãn text:**
   - Ô `(A01, 2025-09-21)`: Giá trị = 12.50 -> Nhãn: `"12.50%"`. Tô màu xanh trung bình (12.5/25 = 50% dải màu).
   - Ô `(A01, 2026-06-23)`: Giá trị = 24.00 -> Nhãn: `"24.00%"`. Tô màu xanh đậm (24/25 = 96% dải màu).
   - Các ô khác chưa có dữ liệu: Nhãn rỗng `""`, hiện màu nền xám `#D9D9D9` kèm chữ `"N/A"`.

```text
Kết quả trực quan hóa trên một ô Heatmap (giả định):
Khu vực \ Snapshot | 21/09/2025 | 23/06/2026 |
[A01]             |   12.50%   |   24.00%   |  (cột phải xanh đậm hơn cột trái)
Thang màu (Colorbar): [0% = trắng  -------------------->  25% = xanh đậm]
```

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao ở dòng 473, công thức tính `upper = min(100, max(5, math.ceil(maximum / 5) * 5))` lại phải được tính một lần duy nhất cho toàn bộ DataFrame `frame` trước vòng lặp vẽ hai ô?
- **Đáp án:** Nếu để mỗi ô tự động tính `vmax` theo dữ liệu riêng của nó, thì ví dụ ô Nguyên căn có max là 20% và ô Phòng riêng có max là 80%. Khi đó, một ô màu xanh đậm ở Nguyên căn chỉ là 20% nhưng lại nhìn đậm giống hệt như ô 80% của Phòng riêng, khiến người đọc đánh giá sai lệch sự chênh lệch giữa hai loại phòng. Tính `upper` chung đảm bảo cùng một sắc độ xanh luôn biểu thị đúng một giá trị tỷ lệ như nhau ở cả hai hình.
- **Câu hỏi:** Tại sao trong lệnh `sns.heatmap` ở dòng 486, tác giả lại truyền `annot=labels` và để `fmt=""` thay vì dùng `annot=True` và `fmt=".2f"`?
- **Đáp án:** Nếu dùng `annot=True, fmt=".2f"`, các ô khuyết dữ liệu (`NaN`) sẽ bị máy in ra dòng chữ `"nan"` rất mất thẩm mỹ. Dùng `labels` đã được tạo qua hàm `map` cho phép điền ký hiệu phần trăm `X.XX%` trực tiếp vào số, đồng thời trả về chuỗi rỗng `""` cho các ô `NaN`, sau đó ta chủ động in chữ `"N/A"` màu xám vào tâm ô rất trang nhã và chuyên nghiệp.

---

## 4. Hàm `plot_low_availability` (L501-L512)

### Chữ ký và Vai trò (L501-L512)
- **Chữ ký:** `plot_low_availability(data, output_dir)`
- **Vai trò:** Trực quan hóa KPI 4 của đề tài: Tỷ lệ listing có độ khả dụng thấp (mở bán dưới 20% số ngày hợp lệ trên lịch) theo khu vực, snapshot và loại phòng.
  * Gọi hàm `room_snapshot_heatmaps` để tạo 2 bản đồ nhiệt song song.
  * Xuất file ảnh `fig04_low_availability.png` kèm chú thích cảnh báo nghiệp vụ về sự khác nhau của kỳ lịch giữa các snapshot.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig04_low_availability.png`.

### Mã nguồn thực tế (`src/viz.py:L501-L510`)

```python
501 | def plot_low_availability(data, output_dir):
502 |     """KPI 4: tỷ lệ listing khả dụng thấp theo vùng, snapshot và loại phòng."""
503 |     fig = room_snapshot_heatmaps(
504 |         data, "low_availability_listing_share_pct",
505 |         "Tỷ lệ listing khả dụng thấp theo khu vực, snapshot và loại phòng",
506 |         "Listing có khả dụng thấp (%)")
507 |     return save_figure(fig, output_dir, "fig04_low_availability.png",
508 |                        "Nguồn: kpi_by_room_type_and_snapshot.csv. Khả dụng thấp: còn mở bán dưới 20% số ngày hợp lệ.\n"
509 |                        "Mẫu số: listing đủ dữ liệu calendar của từng vùng và loại phòng. Hai hình dùng chung thang màu; ô xám N/A là thiếu dữ liệu.\n"
510 |                        "Các snapshot có kỳ lịch khác nhau; tỷ lệ khả dụng thấp không đồng nghĩa tỷ lệ lấp đầy.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L501-L502 | Khai báo chữ ký hàm và chuỗi tài liệu: KPI 4: tỷ lệ listing khả dụng thấp theo vùng, snapshot và loại phòng. | Định nghĩa chữ ký hàm. | Nhận diện đây là biểu đồ thể hiện KPI 4. |
| L503-L506 | Gọi hàm `room_snapshot_heatmaps`: truyền cột `"low_availability_listing_share_pct"`, tiêu đề đầy đủ và nhãn thanh màu `"Listing có khả dụng thấp (%)"`. | `fig` nhận đối tượng Figure gồm 2 heatmap đã được vẽ hoàn chỉnh. | Tái sử dụng hàm khung giúp giữ chặt chẽ tính nhất quán của bộ giao diện. |
| L507-L510 | Gọi `save_figure` lưu ảnh `fig04_low_availability.png` kèm chú thích: định nghĩa khả dụng thấp là còn mở bán dưới 20% số ngày, mẫu số là listing đủ dữ liệu calendar và nhắc nhở kỳ lịch các snapshot không nhất thiết giống nhau. | Xuất file ảnh và giải phóng bộ nhớ. | Lưu biểu đồ ra ổ đĩa với đầy đủ lưu ý khoa học. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Khi `plot_low_availability` gọi `room_snapshot_heatmaps` trên `kpi_by_room_type_and_snapshot.csv` (toàn bộ 8 vùng x 4 snapshot x 2 loại phòng):
- **Tính giới hạn thang màu chung (`L471-L473`):** Giá trị lớn nhất trong toàn bộ 64 ô là `30.77%` tại `(A08, 2026-06-23, Private room)`. Công thức `min(100, max(5, math.ceil(30.77 / 5) * 5))` cho `upper = 35`.
- **Các ô điển hình tại `2026-06-23`:** `A08 Private room = 30.77%` (đậm nhất, sát đỉnh `35%`), `A06 Entire home/apt = 11.34%`, `A02 Entire home/apt = 2.68%`, `A02 Private room = 0.00%` (trắng nhạt đáy thang màu).

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** "Listing có khả dụng thấp" trong KPI 4 được quy định như thế nào và con số 20% có ý nghĩa gì?
- **Đáp án:** Một listing được xem là có khả dụng thấp nếu số ngày mở bán tiếp nhận khách trên lịch nhỏ hơn 20% tổng số ngày quan sát hợp lệ trong năm (ví dụ mở bán dưới 73 ngày trong 365 ngày). Đây là dấu hiệu cho thấy căn hộ gần như đã kín lịch hoặc chủ nhà chủ yếu khóa phòng không kinh doanh trên Airbnb.

---

## 5. Hàm `plot_high_rating` (L514-L524)

### Chữ ký và Vai trò (L514-L524)
- **Chữ ký:** `plot_high_rating(data, output_dir)`
- **Vai trò:** Trực quan hóa KPI 5 của đề tài: Tỷ lệ listing đạt đánh giá cao (rating >= 4.5/5) theo khu vực, snapshot và loại phòng.
  * Ép cố định mốc trên của thang màu là 100% (`upper=100`) để phản ánh trọn vẹn quy mô tỷ lệ phần trăm tuyệt đối.
  * Xuất file ảnh `fig05_high_rating.png` kèm chú thích cảnh báo không suy diễn chất lượng dịch vụ khi chưa khảo sát cỡ mẫu đánh giá.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig05_high_rating.png`.

### Mã nguồn thực tế (`src/viz.py:L514-L523`)

```python
514 | def plot_high_rating(data, output_dir):
515 |     """KPI 5: tỷ lệ listing đánh giá cao theo vùng, snapshot và loại phòng."""
516 |     fig = room_snapshot_heatmaps(
517 |         data, "high_rating_share_pct",
518 |         "Tỷ lệ listing đạt rating ≥4,5/5 theo khu vực, snapshot và loại phòng",
519 |         "Listing có đánh giá cao (%)", upper=100)
520 |     return save_figure(fig, output_dir, "fig05_high_rating.png",
521 |                        "Nguồn: kpi_by_room_type_and_snapshot.csv. Mẫu số: listing có rating hợp lệ của từng vùng và loại phòng.\n"
522 |                        "Hai hình dùng chung thang màu 0-100%; ô xám N/A là thiếu dữ liệu, không phải 0%. CSV chưa cung cấp trực tiếp cỡ mẫu rating.\n"
523 |                        "Chênh lệch có thể liên quan cơ cấu listing và người đánh giá; chưa chứng minh khác biệt chất lượng dịch vụ.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L514-L515 | Khai báo hàm và chuỗi tài liệu: KPI 5: tỷ lệ listing đánh giá cao theo vùng, snapshot và loại phòng. | Định nghĩa chữ ký hàm. | Nhận diện biểu đồ thể hiện KPI 5. |
| L516-L519 | Gọi hàm `room_snapshot_heatmaps`: truyền cột `"high_rating_share_pct"`, tiêu đề biểu đồ, nhãn thanh màu `"Listing có đánh giá cao (%)"` và ép mốc `upper=100`. | `fig` nhận Figure gồm 2 heatmap có thang đo màu 0-100%. | Ép mốc 100% giúp nhìn rõ tỷ lệ đạt tiêu chuẩn trên thang đo tổng thể toàn diện. |
| L520-L523 | Gọi `save_figure` lưu ảnh `fig05_high_rating.png` kèm chú thích: mẫu số là listing có rating hợp lệ, CSV chưa có cỡ mẫu rating và nhắc nhở chênh lệch chưa chứng minh khác biệt chất lượng dịch vụ. | Xuất file ảnh và giải phóng bộ nhớ. | Cung cấp đầy đủ giới hạn nghiệp vụ để người đọc không đưa ra kết luận chủ quan. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Trích số liệu `high_rating_share_pct` tại `2026-06-23` từ `kpi_by_room_type_and_snapshot.csv` với `upper=100` (`L519`):
- **Nguyên căn:** `A02 = 96.26%`, `A04 = 91.89%`, `A08 = 81.37%`.
- **Phòng riêng:** `A01 = 100.00%`, `A08 = 95.83%`, `A02 = 71.43%`, `A03 = 66.67%`, `A07 = 66.67%`.
- **Output (`fig05_high_rating.png`):** Cả hai ô đều hiển thị nhãn `X.XX%` trên thang màu cố định `0-100%` và chèn ghi chú ở chân trang rằng CSV chưa cung cấp trực tiếp cỡ mẫu rating (`rated_count`).

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao ở dòng 519 khi gọi `room_snapshot_heatmaps` cho KPI 5, ta lại phải truyền `upper=100` thay vì để hàm tự động tính `upper`?
- **Đáp án:** Tỷ lệ listing đạt rating cao ở hầu hết các khu vực của Porto đều rất cao (thường trên 70-80%). Nếu để hàm tự tính, `upper` có thể bị đẩy lên 85% hoặc 90%, làm cho thang màu bị co giãn và màu xanh bị bóp méo. Đặt `upper=100` giúp biểu đồ thể hiện trung thực tỷ lệ tuyệt đối trên thang điểm 100% chuẩn.
- **Câu hỏi:** Ghi chú chân trang của fig05 nhấn mạnh điều gì về mối quan hệ giữa rating và chất lượng dịch vụ?
- **Đáp án:** Rating cao chỉ phản ánh sự hài lòng của những khách hàng thực tế đã để lại đánh giá trên hệ thống và có thể bị chi phối mạnh bởi thói quen đánh giá dễ dãi hoặc cơ cấu phòng; nó chưa đủ bằng chứng thống kê để chứng minh khác biệt chất lượng dịch vụ tuyệt đối giữa các khu vực.

---

## 6. Hàm `plot_unrated` (L526-L536)

### Chữ ký và Vai trò (L526-L536)
- **Chữ ký:** `plot_unrated(data, output_dir)`
- **Vai trò:** Trực quan hóa KPI 6 của đề tài: Tỷ lệ listing chưa có điểm đánh giá (unrated) theo khu vực và loại phòng.
  * Chỉ khảo sát tại mốc snapshot mới nhất thông qua hàm `latest_snapshot`.
  * Gọi hàm `room_panels` để vẽ thanh ngang kép so sánh giữa Nguyên căn và Phòng riêng.
  * Xuất file ảnh `fig06_unrated.png`.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig06_unrated.png`.

### Mã nguồn thực tế (`src/viz.py:L526-L535`)

```python
526 | def plot_unrated(data, output_dir):
527 |     """KPI 6: so sánh tỷ lệ chưa có rating theo khu vực và loại phòng."""
528 |     frame = latest_snapshot(data["room"])
529 |     return room_panels(
530 |         frame, "unrated_listing_share_pct",
531 |         "Tỷ lệ listing chưa có điểm đánh giá theo khu vực và loại phòng",
532 |         output_dir, "fig06_unrated.png",
533 |         "Nguồn: kpi_by_room_type_and_snapshot.csv; snapshot mới nhất. n là tổng listing của từng vùng và loại phòng.\n"
534 |         "Tỷ lệ chưa có điểm = listing chưa có rating / tổng listing. Nhóm có ít listing dễ có tỷ lệ biến động lớn.\n"
535 |         "Thiếu điểm là thiếu thông tin; không đồng nghĩa chất lượng thấp.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L526-L527 | Khai báo hàm và chuỗi tài liệu: KPI 6: so sánh tỷ lệ chưa có rating theo khu vực và loại phòng. | Định nghĩa chữ ký hàm. | Nhận diện biểu đồ thể hiện KPI 6. |
| L528 | Lọc bảng `room` tại đúng mốc snapshot mới nhất: `frame = latest_snapshot(data["room"])`. | `frame` chỉ giữ dữ liệu của mốc khảo sát gần nhất. | KPI 6 phản ánh hiện trạng đánh giá gần nhất của thị trường. |
| L529-L535 | Gọi hàm `room_panels`: truyền `frame`, chỉ số `"unrated_listing_share_pct"`, tiêu đề, file `"fig06_unrated.png"`, chú thích giải thích tỷ lệ chưa có điểm và nhắc nhở thiếu điểm là thiếu thông tin, không phải chất lượng thấp. | Biểu đồ thanh ngang kép được tạo và lưu ra đĩa. | Hoàn tất biểu đồ số 9 trong danh mục. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Sau khi `latest_snapshot(data["room"])` lọc đúng mốc `2026-06-23` (16 dòng của `A01-A08`), trích 3 vùng tiêu biểu:

| `analysis_area` | `Entire home/apt` (`unrated_listing_share_pct`, `listing_count`) | `Private room` (`unrated_listing_share_pct`, `listing_count`) | Nhãn in trên `fig06_unrated.png` |
|---|---|---|---|
| `A04` | `0.00%` (`n=111`) | `31.25%` (`n=16`) | `"0.00% (n=111)"` / `"31.25% (n=16)"` |
| `A07` | `0.00%` (`n=117`) | `14.29%` (`n=7`) | `"0.00% (n=117)"` / `"14.29% (n=7)"` |
| `A01` | `1.69%` (`n=118`) | `0.00%` (`n=4`) | `"1.69% (n=118)"` / `"0.00% (n=4)"` |

- **Output:** Vì `latest_snapshot` chỉ trả về 1 mốc ngày nên lưới `room_panels` có đúng 1 ô duy nhất (`23/06/2026`), trục X khóa `0-100%`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** "Listing chưa có điểm đánh giá" (unrated) mang ý nghĩa gì và tại sao không thể coi những listing này là phòng có chất lượng kém?
- **Đáp án:** Listing chưa có rating là những căn hộ mới tham gia hệ thống Airbnb hoặc chưa phát sinh lượt khách lưu trú hoàn tất để để lại đánh giá. Thiếu điểm đơn thuần là "thiếu thông tin quan sát", hoàn toàn không đồng nghĩa với chất lượng thấp hay kém uy tín.
