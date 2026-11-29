<!-- covers: viz.py L537-L695 -->

[<- Về tổng quan module](README.md)

# Phần 04: Cụm biểu đồ Review LLM, Xu hướng lịch tháng và Hàm điều phối

Tài liệu giải phẫu chi tiết mã nguồn từ dòng 537 đến dòng 695 trong `src/viz.py`, bao gồm 6 khối hàm:
- `latest_snapshot` (hàm tiện ích trích xuất snapshot mới nhất)
- `plot_dissatisfaction` (xuất `fig07_negative_reviews.png`)
- `plot_aspect_complaints` (xuất `fig08_aspect_complaints.png`)
- `plot_calendar_monthly` (xuất `fig09_calendar_monthly.png`)
- `main` (hàm điều phối toàn bộ luồng trực quan hóa)
- `__main__` (khối thực thi chương trình)

---

## 1. Hàm `latest_snapshot` (L537-L542)

### Chữ ký và Vai trò (L537-L542)
- **Chữ ký:** `latest_snapshot(frame)`
- **Vai trò:** Lọc và trích xuất toàn bộ các bản ghi thuộc về mốc snapshot có thời gian lớn nhất (mới nhất) trong DataFrame.
  * Nguyên tắc thống kê bắt buộc: Tập mẫu đánh giá được phân loại bởi mô hình ngôn ngữ lớn (LLM) là tập mẫu tĩnh dùng chung giữa các đợt khảo sát, tuyệt đối không được cộng dồn hoặc tính trung bình cộng giữa các snapshot vì sẽ gây lỗi đếm lặp đánh giá (double counting).
- **Tham số:** `frame` (`pd.DataFrame`): Bảng dữ liệu đầu vào có chứa cột `snapshot_date`.
- **Đầu ra:** `pd.DataFrame`: Bản sao độc lập (`.copy()`) chứa các dòng của snapshot mới nhất.

### Mã nguồn thực tế (`src/viz.py:L538-L540`)

```python
538 | def latest_snapshot(frame):
539 |     """Chọn một snapshot, không cộng lặp mẫu LLM giữa các mốc."""
540 |     return frame[frame["snapshot_date"] == frame["snapshot_date"].max()].copy()
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L538-L539 | Khai báo chữ ký hàm và chuỗi tài liệu: Chọn một snapshot, không cộng lặp mẫu LLM giữa các mốc. | Định nghĩa chữ ký hàm. | Nhấn mạnh nguyên tắc chống đếm trùng mẫu đánh giá. |
| L540 | Lọc các dòng có `snapshot_date` bằng với giá trị lớn nhất và tạo bản sao: `return frame[frame["snapshot_date"] == frame["snapshot_date"].max()].copy()`. | Trả về DataFrame con đã sao chép. | Dùng `.copy()` để không bị cảnh báo `SettingWithCopyWarning` của pandas khi sửa đổi dữ liệu ở các bước sau. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

- **Input (`data["area"]`):** Gồm `36` dòng (`4` snapshot `2025-09-21`, `2025-12-25`, `2026-03-26`, `2026-06-23` x `9` vùng `ALL_PORTO`, `A01-A08`), trong đó các chỉ số LLM (như `16.30%` toàn mẫu hay `20.89%` tại `A03`) lặp giống hệt nhau ở cả 4 mốc.
- **Xử lý (`L540`):** `frame["snapshot_date"].max()` cho `2026-06-23`.
- **Output:** Trả về DataFrame bản sao chỉ gồm đúng **`9` dòng** của mốc `2026-06-23`, loại bỏ hoàn toàn nguy cơ đếm trùng 4 lần 1.000 review LLM.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao khi phân tích các chỉ số đánh giá từ LLM trong bảng `area` và bảng `aspects`, hàm `latest_snapshot` chỉ lấy đúng một snapshot mới nhất mà không gộp cả 4 snapshot lại?
- **Đáp án:** Trong dự án Porto, tập 1.000 đánh giá được gửi cho LLM gắn nhãn được trích xuất một lần cho toàn bộ nghiên cứu và được lưu ghép vào các snapshot. Nếu ta cộng dồn hoặc tính trung bình qua 4 snapshot, một review sẽ bị đếm lặp lại 4 lần, làm sai lệch nghiêm trọng quy mô mẫu và gây hiểu nhầm rằng đây là xu hướng biến động theo thời gian.

---

## 2. Hàm `plot_dissatisfaction` (L543-L566)

### Chữ ký và Vai trò (L543-L566)
- **Chữ ký:** `plot_dissatisfaction(data, output_dir)`
- **Vai trò:** Trực quan hóa KPI 7 của đề tài: Tỷ lệ phản hồi có yếu tố tiêu cực (bao gồm cả nhãn Negative và nhãn Mixed do LLM phân loại) tại từng khu vực so với mốc tham chiếu toàn thành phố ALL_PORTO.
  * Tự động sinh tiêu đề nhận định khu vực có tỷ lệ review tiêu cực cao nhất.
  * Gọi hàm `rate_bars` để vẽ biểu đồ thanh ngang kèm đường gióng tham chiếu toàn mẫu và cỡ mẫu `llm_review_count`.
  * Xuất file ảnh `fig07_negative_reviews.png`.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển chứa 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig07_negative_reviews.png`.

### Mã nguồn thực tế (`src/viz.py:L543-L564`)

```python
543 | def plot_dissatisfaction(data, output_dir):
544 |     """KPI 7: tỷ lệ negative + mixed so với tham chiếu toàn mẫu."""
545 |     metric = "llm_dissatisfaction_rate_pct"
546 |     frame = latest_snapshot(data["area"])
547 |     regions = frame[frame["analysis_area"] != TOTAL]
548 |     overall = frame.loc[frame["analysis_area"] == TOTAL, metric]
549 |     reference = overall.iloc[0] if len(overall) else None
550 |     valid = regions.dropna(subset=[metric])
551 |     title = "Tỷ lệ phản hồi có yếu tố tiêu cực theo khu vực"
552 |     if len(valid) and reference is not None and pd.notna(reference):
553 |         top = valid.loc[valid[metric].idxmax()]
554 |         tied = valid[metric].eq(top[metric]).sum() > 1
555 |         title = f"{'Nhóm cao nhất' if tied else top['analysis_area']}: {top[metric]:.2f}% review negative hoặc mixed, toàn mẫu {reference:.2f}%"
556 |     fig, ax = plt.subplots(figsize=(11, 6))
557 |     fig.suptitle(title, fontsize=15)
558 |     ax.set_title("Có yếu tố tiêu cực gộp • Mẫu review được LLM phân loại")
559 |     count_column = "llm_review_count" if "llm_review_count" in regions.columns else None
560 |     rate_bars(ax, regions, metric, reference=reference, count_column=count_column)
561 |     sample_note = ("n: số review được LLM phân loại hợp lệ tại từng khu vực."
562 |                    if count_column else "CSV chưa có llm_review_count nên chưa thể hiển thị cỡ mẫu review theo vùng.")
563 |     return save_figure(fig, output_dir, "fig07_negative_reviews.png",
564 |                        "Tỷ lệ review có yếu tố tiêu cực gộp: (số review negative + mixed) / số review phân loại hợp lệ.\nMixed chứa cả khen và chê; không phải hoàn toàn tiêu cực. Nhãn LLM có sai số.\n" + sample_note + "\nMẫu LLM dùng chung giữa các snapshot, không phải xu hướng thời gian.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L543-L544 | Khai báo hàm và chuỗi tài liệu: KPI 7: tỷ lệ negative + mixed so với tham chiếu toàn mẫu. | Định nghĩa chữ ký hàm. | Nhận diện đây là biểu đồ thể hiện KPI 7. |
| L545 | Gán tên cột chỉ số: `metric = "llm_dissatisfaction_rate_pct"`. | `metric` lưu tên cột tỷ lệ review tiêu cực gộp. | Đồng nhất tên cột chỉ số xuyên suốt hàm. |
| L546 | Lọc bảng `area` tại snapshot mới nhất: `frame = latest_snapshot(data["area"])`. | `frame` chỉ giữ các dòng của mốc snapshot gần nhất. | Đảm bảo chỉ phân tích trên 1 tập mẫu review duy nhất. |
| L547 | Tách riêng 8 khu vực: `regions = frame[frame["analysis_area"] != TOTAL]`. | `regions` lưu các khu vực địa lý A01-A08. | Chuẩn bị tập dữ liệu vẽ các thanh ngang. |
| L548-L549 | Lấy giá trị tham chiếu của toàn thành phố: `overall = frame.loc[..., metric]`, trích `reference = overall.iloc[0]`. | `reference` là số thực lưu tỷ lệ tiêu cực toàn mẫu. | Làm căn cứ kẻ đường gióng tham chiếu so sánh. |
| L550 | Lọc bỏ các dòng bị rỗng: `valid = regions.dropna(subset=[metric])`. | `valid` lưu các khu vực có số liệu tiêu cực hợp lệ. | Chuẩn bị cho bước tìm khu vực có tỷ lệ cao nhất. |
| L551 | Khởi tạo tiêu đề mặc định: `title = "Tỷ lệ phản hồi có yếu tố tiêu cực theo khu vực"`. | `title` lưu chuỗi tiêu đề gốc. | Dùng khi không có đủ dữ liệu để so sánh. |
| L552-L555 | Nếu có dữ liệu và có mốc tham chiếu: tìm khu vực có tỷ lệ cao nhất `top = valid.loc[valid[metric].idxmax()]`, kiểm tra đồng hạng `tied`. Nếu không đồng hạng, sinh tiêu đề: `"{khu_vực}: {tỷ lệ}% review negative hoặc mixed, toàn mẫu {reference}%"`. | `title` cập nhật thành câu kết luận sắc bén. | Giúp người quản lý du lịch biết ngay khu vực nào đang gặp nhiều phàn nàn nhất. |
| L556 | Tạo khung tranh: `fig, ax = plt.subplots(figsize=(11, 6))`. | Khởi tạo Figure và Axes kích thước 11x6 inch. | Bố cục phù hợp cho biểu đồ thanh ngang. |
| L557 | Đặt tiêu đề tổng trên đỉnh hình: `fig.suptitle(title, fontsize=15)`. | Tiêu đề tổng xuất hiện trên biểu đồ. | Thông báo thông điệp cảnh báo chất lượng dịch vụ. |
| L558 | Đặt tiêu đề phụ: `ax.set_title("Có yếu tố tiêu cực gộp • Mẫu review được LLM phân loại")`. | Tiêu đề phụ hiển thị trên hệ trục. | Giải thích rõ định nghĩa chỉ số gộp. |
| L559 | Kiểm tra sự hiện diện của cột cỡ mẫu: `count_column = "llm_review_count" if ... else None`. | `count_column` lưu tên cột đếm review (hoặc `None`). | Hỗ trợ hiển thị `(n=...)` nếu CSV có cột này; thực tế `src/kpi.py` chưa xuất `llm_review_count` trong `kpi_by_area_and_snapshot.csv`, nên biểu đồ dùng ghi chú dự phòng ở L562. |
| L560 | Gọi hàm `rate_bars`: truyền `ax`, `regions`, `metric`, `reference=reference`, `count_column=count_column`. | Biểu đồ thanh ngang được vẽ kèm đường đứt nét toàn mẫu và nhãn số liệu. | Hoàn tất biểu diễn đồ họa cho KPI 7. |
| L561-L562 | Tạo dòng ghi chú về cỡ mẫu: kiểm tra nếu có cột đếm thì in giải thích cỡ mẫu, nếu không thì ghi chú CSV chưa cung cấp. | `sample_note` lưu chuỗi giải thích mẫu số. | Minh bạch hóa nguồn gốc cỡ mẫu thống kê. |
| L563-L564 | Gọi `save_figure` lưu ảnh `fig07_negative_reviews.png` kèm chú thích: `Tỷ lệ tiêu cực gộp = (negative + mixed) / tổng hợp lệ... Mixed chứa cả khen và chê... Nhãn LLM có sai số...` và trả về đường dẫn. | Xuất file ảnh và giải phóng bộ nhớ. | Lưu kết quả biểu đồ vào thư mục `figures/`. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Input từ `kpi_by_area_and_snapshot.csv` sau `latest_snapshot` (`2026-06-23`):
- **Tham chiếu toàn mẫu (`ALL_PORTO`):** `llm_dissatisfaction_rate_pct = 16.30%` (`mixed = 16.10%`, `negative = 0.20%`) -> `reference = 16.30`.
- **Các vùng tiêu biểu trong `regions`:** `A03 = 20.89%` (cao nhất, xanh `#0072B2`), `A05 = 20.20%` (xám), `A02 = 17.07%` (xám), và `A01 = 12.70%` (thấp nhất, cam `#D55E00`).
- **Kiểm tra cột cỡ mẫu (`L559-L562`):** `"llm_review_count" in regions.columns` là `False` -> `count_column = None`, nhãn thanh chỉ in `"20.89%"` (không có `(n=...)`) và chân trang chèn chuỗi fallback *"CSV chưa có llm_review_count nên chưa thể hiển thị cỡ mẫu review theo vùng."*.
- **Output (`fig07_negative_reviews.png`):** Tiêu đề `"A03: 20.89% review negative hoặc mixed, toàn mẫu 16.30%"`, `limit = ceil(20.89 * 1.25 / 5) * 5 = 30%`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao trong KPI 7, chỉ số "Có yếu tố tiêu cực" lại gộp cả nhãn `Negative` và nhãn `Mixed`, và tại sao ta không thể coi `Mixed` là tiêu cực hoàn toàn?
- **Đáp án:** Nhãn `Mixed` là những phản hồi chứa đồng thời cả yếu tố khen ngợi và yếu tố phàn nàn (ví dụ: "phòng rất đẹp nhưng tiếng ồn ban đêm quá lớn"). Việc gộp cả `Negative` và `Mixed` giúp hệ thống không bỏ sót bất kỳ dấu hiệu bất mãn nào của du khách. Tuy nhiên, cần ghi chú rõ ràng rằng `Mixed` không phải là hoàn toàn tiêu cực để tránh đánh giá quá khắc nghiệt về cơ sở lưu trú.
- **Câu hỏi:** Ghi chú chân trang của fig07 nhắc nhở điều gì về nhãn của LLM?
- **Đáp án:** Ghi chú cảnh báo rằng các nhãn do mô hình ngôn ngữ lớn (LLM) gán luôn có một tỷ lệ sai số nhất định (trên 100 mẫu nhãn tay ở `reports/ket_qua_evaluate.md`, LLM đạt Sentiment Overall Accuracy `0.9400`, Macro F1 `0.5958`, Aspect Positive Micro F1 `0.8275` và Aspect Negative Micro F1 `0.7442`). Do đó, các con số này chỉ mang tính định hướng giám sát chứ không thể coi là chân lý tuyệt đối để xử phạt chủ nhà.

---

## 3. Hàm `plot_aspect_complaints` (L567-L612)

### Chữ ký và Vai trò (L567-L612)
- **Chữ ký:** `plot_aspect_complaints(data, output_dir)`
- **Vai trò:** Trực quan hóa KPI 8 của đề tài: Phân tích chi tiết các khía cạnh dịch vụ bị khách hàng phàn nàn trong mẫu review.
  * Bố cục 1 hàng 2 ô:
    - Ô bên trái: Biểu đồ thanh ngang thể hiện tỷ lệ phàn nàn theo 7 khía cạnh toàn thành phố ALL_PORTO (tô màu xanh `HIGHLIGHT` cho 2 khía cạnh bị chê nhiều nhất, còn lại màu xám `CONTEXT`).
    - Ô bên phải: Bản đồ nhiệt (heatmap) ma trận Khu vực x Khía cạnh thể hiện sự khác biệt về vấn đề dịch vụ tại từng phân vùng địa lý, với các cột khía cạnh được sắp xếp theo đúng thứ tự giảm dần của toàn mẫu.
  * Tự động sinh tiêu đề chỉ ra 2 khía cạnh dịch vụ bị phàn nàn nhiều nhất.
  * Nguyên tắc thống kê bắt buộc: Một review có thể phàn nàn cùng lúc nhiều khía cạnh; tuyệt đối không cộng dồn các tỷ lệ lại với nhau để suy ra số review riêng biệt.
  * Xuất file ảnh `fig08_aspect_complaints.png`.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển chứa 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig08_aspect_complaints.png`.

### Mã nguồn thực tế (`src/viz.py:L567-L610`)

```python
567 | def plot_aspect_complaints(data, output_dir):
568 |     """KPI 8: ưu tiên vấn đề dịch vụ và xác định vùng liên quan."""
569 |     frame = latest_snapshot(data["aspects"])
570 |     overall = frame[frame["analysis_area"] == TOTAL].sort_values("criticized_rate_pct")
571 |     regions = frame[frame["analysis_area"] != TOTAL]
572 |     fig, (left, right) = plt.subplots(1, 2, figsize=(15, 7))
573 |     top = overall.dropna(subset=["criticized_rate_pct"]).nlargest(2, "criticized_rate_pct")
574 |     title = "Khía cạnh được phàn nàn trong mẫu review"
575 |     if len(top) == 2 and top["criticized_rate_pct"].min() > 0:
576 |         names = [ASPECT_LABELS.get(name, name) for name in top["aspect"]]
577 |         title = f"{names[0]} và {names[1].lower()} có tỷ lệ phàn nàn cao nhất mẫu"
578 |         cutoff = top["criticized_rate_pct"].min()
579 |         if overall["criticized_rate_pct"].ge(cutoff).sum() > 2:
580 |             title = "Nhiều khía cạnh đồng hạng về tỷ lệ phàn nàn trong mẫu"
581 |     fig.suptitle(title, fontsize=15)
582 |     if overall["criticized_rate_pct"].notna().any():
583 |         colors = [HIGHLIGHT if name in top["aspect"].values else CONTEXT for name in overall["aspect"]]
584 |         left.barh(overall["aspect"].replace(ASPECT_LABELS), overall["criticized_rate_pct"], color=colors)
585 |         for i, (_, row) in enumerate(overall.iterrows()):
586 |             rate, count = row["criticized_rate_pct"], row["criticized_count"]
587 |             label = " N/A" if pd.isna(rate) else f" {rate:.2f}%" + (f" ({int(count)} review)" if pd.notna(count) else "")
588 |             left.text(0 if pd.isna(rate) else rate, i, label, va="center", fontsize=9)
589 |         left.set_xlim(0, max(1, overall["criticized_rate_pct"].max() * 1.6))
590 |         left.set_xlabel("Review phàn nàn / review phân loại hợp lệ (%)")
591 |         left.set_title("Toàn mẫu phân tích")
592 |     else:
593 |         unavailable(left)
594 |     matrix = regions.pivot(index="analysis_area", columns="aspect", values="criticized_rate_pct")
595 |     if not matrix.empty and matrix.notna().any().any():
596 |         ordered = overall.sort_values("criticized_rate_pct", ascending=False)["aspect"].tolist()
597 |         if ordered:
598 |             matrix = matrix.reindex(columns=ordered)
599 |         matrix = matrix.rename(columns=ASPECT_LABELS)
600 |         right.set_facecolor("#dddddd")
601 |         sns.heatmap(matrix, annot=True, fmt=".2f", cmap="YlOrRd", vmin=0,
602 |                     cbar_kws={"label": "Tỷ lệ (%)"}, ax=right)
603 |         right.set_xlabel("Khía cạnh")
604 |         right.set_ylabel("Vùng phân tích")
605 |         right.tick_params(axis="x", rotation=35)
606 |         right.set_title("Khác biệt giữa các vùng")
607 |     else:
608 |         unavailable(right)
609 |     return save_figure(fig, output_dir, "fig08_aspect_complaints.png",
610 |                        "Một review có thể chê nhiều khía cạnh: không cộng tỷ lệ để suy ra số review riêng biệt. Ô xám: thiếu dữ liệu.\nChỉ mô tả mẫu LLM; cần kiểm chứng nhãn và cỡ mẫu theo vùng trước khi quyết định ưu tiên can thiệp.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L567-L568 | Khai báo hàm và chuỗi tài liệu: KPI 8: ưu tiên vấn đề dịch vụ và xác định vùng liên quan. | Định nghĩa chữ ký hàm. | Nhận diện đây là biểu đồ thể hiện KPI 8. |
| L569 | Lọc bảng `aspects` tại snapshot mới nhất: `frame = latest_snapshot(data["aspects"])`. | `frame` lưu dữ liệu khía cạnh của snapshot gần nhất. | Tránh cộng dồn lặp giữa các mốc thời gian. |
| L570 | Lọc dữ liệu toàn mẫu thành phố và sắp xếp tăng dần: `overall = frame[frame["analysis_area"] == TOTAL].sort_values("criticized_rate_pct")`. | `overall` lưu 7 khía cạnh của toàn mẫu ALL_PORTO. | Sắp xếp tăng dần để khi vẽ `barh` khía cạnh cao nhất sẽ nằm ở trên đỉnh. |
| L571 | Lọc tách riêng 8 khu vực: `regions = frame[frame["analysis_area"] != TOTAL]`. | `regions` lưu dữ liệu của các khu vực A01-A08. | Chuẩn bị dữ liệu cho bản đồ nhiệt ở bên phải. |
| L572 | Tạo khung tranh gồm 1 hàng và 2 cột: `fig, (left, right) = plt.subplots(1, 2, figsize=(15, 7))`. | `fig` là Figure; `left`, `right` là 2 ô Axes con. | Bố cục song song đối chiếu giữa bức tranh toàn cảnh và phân rã địa lý. |
| L573 | Tìm 2 khía cạnh có tỷ lệ phàn nàn cao nhất toàn mẫu: `top = overall.dropna(...).nlargest(2, "criticized_rate_pct")`. | `top` lưu 2 dòng có tỷ lệ phàn nàn cao nhất. | Xác định 2 vấn đề nóng nhất cần ưu tiên can thiệp. |
| L574 | Khởi tạo tiêu đề mặc định: `title = "Khía cạnh được phàn nàn trong mẫu review"`. | `title` lưu tiêu đề gốc. | Dùng khi không đủ 2 khía cạnh để so sánh. |
| L575-L580 | Nếu có đủ 2 khía cạnh: dịch sang tiếng Việt bằng `ASPECT_LABELS` và sinh tiêu đề: `"{khía cạnh 1} và {khía cạnh 2} có tỷ lệ phàn nàn cao nhất mẫu"`. Kiểm tra nếu đồng hạng đỉnh thì đổi thành `"Nhiều khía cạnh đồng hạng về tỷ lệ phàn nàn trong mẫu"`. | `title` cập nhật thành câu kết luận nghiệp vụ sắc sảo. | Thu hút ngay sự chú ý của ban quản lý du lịch vào các yếu kém hàng đầu. |
| L581 | Thiết lập tiêu đề tổng: `fig.suptitle(title, fontsize=15)`. | Tiêu đề tổng xuất hiện trên đỉnh bức tranh. | Định hướng toàn bộ nội dung báo cáo. |
| L582 | Kiểm tra nếu bảng `overall` có dữ liệu hợp lệ. | Điều kiện if bảo vệ ô bên trái. | Tránh lỗi vẽ khi bảng trống. |
| L583 | Tạo danh sách màu sắc cho ô trái: `HIGHLIGHT` (xanh) cho 2 khía cạnh top đầu, `CONTEXT` (xám) cho các khía cạnh còn lại. | `colors` lưu mã màu của 7 thanh barh. | Thực hiện quy tắc Storytelling: chỉ tô màu nhấn vào 2 vấn đề nghiêm trọng nhất. |
| L584 | Vẽ biểu đồ thanh ngang ở bên trái: `left.barh(overall["aspect"].replace(ASPECT_LABELS), overall["criticized_rate_pct"], color=colors)`. | Các thanh khía cạnh được vẽ lên ô `left`. | Hiển thị trực quan thứ tự các khía cạnh từ thấp lên cao (trên cùng là cao nhất). |
| L585-L588 | Duyệt từng thanh barh: in nhãn giá trị tỷ lệ `%` kèm số lượng review bị chê `({count} review)` ở đầu thanh ngang. | In nhãn số liệu và số review tại đầu thanh. | Cung cấp số liệu tuyệt đối và tương đối trực quan. |
| L589-L591 | Set giới hạn trục X `(0, max * 1.6)`, đặt nhãn trục X (`Review phàn nàn / review phân loại hợp lệ (%)`) và tiêu đề ô `"Toàn mẫu phân tích"`. | Hoàn thiện ô bên trái. | Bố cục rõ ràng và khoa học. |
| L592-L593 | Nếu không có dữ liệu: gọi `unavailable(left)`. | Xử lý ô trống rỗng. | Tránh lỗi chương trình. |
| L594 | Xoay bảng `regions` thành ma trận 2 chiều: hàng là khu vực, cột là khía cạnh, giá trị là tỷ lệ bị chê `criticized_rate_pct`. | `matrix` là ma trận kích thước 8x7. | Chuẩn bị dữ liệu vẽ bản đồ nhiệt ở bên phải. |
| L595 | Kiểm tra nếu `matrix` không rỗng và có ít nhất một giá trị hợp lệ. | Điều kiện if bảo vệ ô bên phải. | Tránh crash khi không có dữ liệu vùng. |
| L596-L598 | Sắp xếp các cột khía cạnh của ma trận theo đúng thứ tự tỷ lệ giảm dần của toàn mẫu: dùng `.reindex(columns=ordered)`. | Các cột trong `matrix` được sắp xếp lại. | Cực kỳ quan trọng: Giúp 2 khía cạnh nghiêm trọng nhất của toàn mẫu nằm ngay ở 2 cột đầu tiên bên trái của heatmap. |
| L599 | Đổi tên cột khía cạnh sang tiếng Việt bằng `.rename(columns=ASPECT_LABELS)`. | Tên cột trên heatmap chuyển thành tiếng Việt. | Đồng bộ ngôn ngữ với ô bên trái. |
| L600 | Đặt màu nền của hệ trục là màu xám: `right.set_facecolor("#dddddd")`. | Đổi nền sang màu xám. | Làm nổi bật các ô khuyết dữ liệu `NaN`. |
| L601-L602 | Vẽ bản đồ nhiệt bằng `sns.heatmap`: truyền `matrix`, `annot=True`, định dạng 2 chữ số `fmt=".2f"`, bảng màu vàng-cam-đỏ `"YlOrRd"`, mốc bắt đầu `vmin=0` và nhãn thanh màu. | Bản đồ nhiệt thể hiện mức độ phàn nàn theo vùng xuất hiện tại ô `right`. | Màu đỏ thể hiện khu vực có tỷ lệ phàn nàn cao báo động, màu vàng nhạt là an toàn. |
| L603-L606 | Thiết lập nhãn trục X (`Khía cạnh`), trục Y (`Vùng phân tích`), xoay nhãn X 35 độ và đặt tiêu đề ô `"Khác biệt giữa các vùng"`. | Hoàn thiện hệ trục ở bên phải. | Dễ đọc và thẩm mỹ cao. |
| L607-L608 | Nếu không có dữ liệu hợp lệ cho vùng: gọi `unavailable(right)`. | Xử lý an toàn khi thiếu dữ liệu. | Tránh lỗi đồ họa. |
| L609-L611 | Gọi `save_figure` lưu ảnh `fig08_aspect_complaints.png` kèm chú thích cảnh báo: `Một review có thể chê nhiều khía cạnh: không cộng tỷ lệ để suy ra số review riêng biệt...` và trả về đường dẫn. | Xuất file ảnh và giải phóng bộ nhớ. | Hoàn tất biểu đồ số 11 trong bộ báo cáo. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Input thực tế từ `kpi_llm_aspects_by_area.csv` tại `2026-06-23`:
- **Ô trái (`ALL_PORTO`, sắp tăng dần để thanh cao nhất nằm trên cùng):**
  - Top 2 nhận màu xanh `#0072B2`: `amenities` -> `"Tiện nghi"` (`8.50% (85 review)`) và `noise` -> `"Tiếng ồn"` (`6.00% (60 review)`).
  - 5 khía cạnh còn lại nhận màu xám `#B8C0C8`: `cleanliness` (`2.50%`, `25`), `location` (`1.90%`, `19`), `host` (`1.10%`, `11`), `value` (`0.70%`, `7`), `safety` (`0.40%`, `4`).
  - Tiêu đề (`L577`): `"Tiện nghi và tiếng ồn có tỷ lệ phàn nàn cao nhất mẫu"`. Giới hạn trục X (`L589`): `8.50 * 1.6 = 13.6%`.
- **Ô phải (Heatmap `YlOrRd` 8 vùng x 7 khía cạnh, cột xếp theo thứ tự `ordered` từ ô trái):**
  - Cột 1 `Tiện nghi`: cao nhất ở `A03` (`12.66%`), `A05` (`11.11%`), `A02` (`10.24%`), `A08` (`8.86%`).
  - Cột 2 `Tiếng ồn`: nổi bật ở `A02` (`9.27%`), `A03` (`7.59%`), và dẫn đầu tại `A01` (`5.29%` > `4.23%` Tiện nghi).
  - Cột 4 `Vị trí`: nổi bật tại ngoại ô `A06` (`7.32%`, cao nhất trong các khía cạnh của `A06`).

### Ví dụ Dry-run mini Trước -> Sau (giả định) cho `plot_aspect_complaints`

Giả sử bảng dữ liệu đầu vào cho bảng toàn mẫu `overall` gồm 2 khía cạnh giả định:

```text
Bảng đầu vào overall tại snapshot mới nhất (giả định):
| analysis_area | aspect      | criticized_count | criticized_rate_pct |
|---------------|-------------|------------------|---------------------|
| ALL_PORTO     | cleanliness | 45               | 15.00               |
| ALL_PORTO     | noise       | 75               | 25.00               |
```

Quá trình xử lý sắp xếp, tô màu và sinh tiêu đề:
1. **Xác định Top 2:**
   - Hàng 1: `noise` (25.00%, nhãn: "Tiếng ồn").
   - Hàng 2: `cleanliness` (15.00%, nhãn: "Vệ sinh").
2. **Sinh tiêu đề động:**
   - Tiêu đề sinh ra: `"Tiếng ồn và vệ sinh có tỷ lệ phàn nàn cao nhất mẫu"`.
3. **Sắp xếp và tô màu thanh ngang (ô trái):**
   - Sắp xếp tăng dần: `cleanliness` (15.00) xếp dưới, `noise` (25.00) xếp trên.
   - Cả 2 khía cạnh đều nằm trong Top 2 nên đều nhận màu `HIGHLIGHT` (#0072B2).
   - In nhãn đầu thanh:
     * Thanh Tiếng ồn: `" 25.00% (75 review)"` tại `x = 25.0`.
     * Thanh Vệ sinh: `" 15.00% (45 review)"` tại `x = 15.0`.
4. **Sắp xếp cột ma trận Heatmap (ô phải):**
   - Thứ tự cột được sắp giảm dần theo toàn mẫu: Cột 1 là `Tiếng ồn`, Cột 2 là `Vệ sinh`.

```text
Kết quả trực quan hóa ô trái và ô phải (giả định):
[Ô bên trái: Toàn mẫu phân tích]
Trục Y:
[Tiếng ồn] |=========================  25.00% (75 review) (màu xanh)
[Vệ sinh]  |===============  15.00% (45 review) (màu xanh)
           +---------------------------------------------> Trục X (%)

[Ô bên phải: Khác biệt giữa các vùng]
Khu vực \ Cột | Tiếng ồn | Vệ sinh |
[A01]         |  28.00%  |  12.00% |  (màu đỏ/cam)
[A02]         |  18.00%  |  16.00% |  (màu cam/vàng)
```

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao ở dòng 610, ghi chú chân trang của fig08 lại nhấn mạnh: "Một review có thể chê nhiều khía cạnh: không cộng tỷ lệ để suy ra số review riêng biệt"?
- **Đáp án:** Trong bài toán phân loại văn bản đa nhãn (multi-label classification), một vị khách có thể viết nhận xét phàn nàn về cả vệ sinh bẩn và tiếng ồn ồn ào trong cùng một bài review. Do đó, hai biến cố này không xung khắc nhau (non-mutually exclusive). Nếu ta cộng dồn các tỷ lệ lại (ví dụ 25% + 15% = 40%), phép tính đó sẽ bị tính trùng lặp và không thể suy ra rằng có 40% số review bị chê.
- **Câu hỏi:** Tại sao ở dòng 596-598, tác giả lại phải lấy danh sách `ordered` từ bảng toàn mẫu để `reindex` lại các cột của ma trận heatmap ở bên phải?
- **Đáp án:** Mặc định khi thực hiện `pivot`, các cột khía cạnh sẽ được xếp theo thứ tự bảng chữ cái (alphabetical order). Việc sắp xếp lại theo đúng thứ tự tỷ lệ giảm dần của toàn mẫu giúp người đọc quan sát ngay 2 vấn đề nóng nhất ở hai cột đầu tiên bên trái của heatmap, tạo sự đồng bộ hoàn hảo giữa biểu đồ thanh ngang bên trái và bản đồ nhiệt bên phải.

---

## 4. Hàm `plot_calendar_monthly` (L613-L645)

### Chữ ký và Vai trò (L613-L645)
- **Chữ ký:** `plot_calendar_monthly(data, output_dir)`
- **Vai trò:** Biểu đồ bổ trợ cho KPI 3 (xuất `fig09_calendar_monthly.png`):
  * Thể hiện đường xu hướng tỷ lệ ngày mở bán khả dụng trên lịch của 12 tháng tương lai nhìn từ snapshot mới nhất.
  * Sử dụng màu cam `CONTRAST` để nhấn mạnh đây là góc nhìn tương lai bổ sung.
  * Tự động đánh dấu hai tháng biên (tháng đầu tiên và tháng cuối cùng của chu kỳ lịch) bằng mũi tên `annotate` và chú thích cảnh báo: "*Tháng biên có thể không đủ ngày quan sát".
  * Cảnh báo khoa học: Khoảng cách đến ngày lưu trú ảnh hưởng rất lớn đến lịch mở bán; không thể suy ra tính quy luật mùa vụ (seasonality) hay tỷ lệ lấp đầy chỉ từ một biểu đồ lịch mở bán đơn lẻ.
- **Tham số:**
  * `data` (`dict[str, pd.DataFrame]`): Từ điển 4 bảng dữ liệu KPI.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
- **Đầu ra:** `Path`: Đường dẫn tới file `fig09_calendar_monthly.png`.

### Mã nguồn thực tế (`src/viz.py:L613-L643`)

```python
613 | def plot_calendar_monthly(data, output_dir):
614 |     """Hình bổ trợ: lịch tương lai nhìn từ snapshot mới nhất."""
615 |     frame = latest_snapshot(data["calendar"])
616 |     frame = frame[frame["analysis_area"] == TOTAL].sort_values("year_month")
617 |     fig, ax = plt.subplots(figsize=(11, 6))
618 |     title = "Bổ trợ: lịch mở bán nhìn từ snapshot mới nhất"
619 |     rates = frame["calendar_available_rate_pct"].dropna()
620 |     if len(rates):
621 |         title = f"Lịch mở bán: {rates.min():.1f}%-{rates.max():.1f}% ngày khả dụng ở các tháng quan sát"
622 |     fig.suptitle(title, fontsize=15)
623 |     if frame["calendar_available_rate_pct"].notna().any():
624 |         series = frame.set_index("year_month")["calendar_available_rate_pct"]
625 |         series = series.reindex(pd.date_range(series.index.min(), series.index.max(), freq="MS"))
626 |         ax.plot(series.index, series, marker="o", color=CONTRAST)
627 |         for index, align in [(0, "left"), (-1, "right")]:
628 |             point = frame.iloc[index]
629 |             if pd.notna(point["calendar_available_rate_pct"]):
630 |                 ax.annotate("Tháng biên*", (point["year_month"], point["calendar_available_rate_pct"]),
631 |                             xytext=(0, -24), textcoords="offset points", ha=align, va="top", fontsize=9,
632 |                             bbox=dict(facecolor="white", edgecolor="none", pad=2),
633 |                             arrowprops=dict(arrowstyle="-", color="#777777", lw=0.8, shrinkB=6))
634 |         ax.set_title("Toàn mẫu • Snapshot " + frame["snapshot_date"].iloc[0].strftime("%d/%m/%Y"))
635 |         ax.set_ylim(0, 100)
636 |         ax.xaxis.set_tick_params(rotation=35)
637 |         ax.yaxis.set_major_formatter(PercentFormatter(100))
638 |         ax.set_xlabel("Tháng lưu trú")
639 |         ax.set_ylabel("Tỷ lệ ngày khả dụng (%)")
640 |     else:
641 |         unavailable(ax)
642 |     return save_figure(fig, output_dir, "fig09_calendar_monthly.png",
643 |                        "*Tháng biên có thể không đủ ngày; cần kiểm tra độ phủ lịch trước khi diễn giải.\nKhoảng cách đến ngày lưu trú ảnh hưởng lịch mở bán. Không suy ra mùa vụ hay tỷ lệ lấp đầy từ hình này.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L613-L614 | Khai báo hàm và chuỗi tài liệu: Hình bổ trợ: lịch tương lai nhìn từ snapshot mới nhất. | Định nghĩa chữ ký hàm. | Nhận diện đây là biểu đồ bổ trợ cuối cùng (fig09). |
| L615-L616 | Lọc bảng `calendar` tại snapshot mới nhất, lọc toàn thành phố (`analysis_area == TOTAL`) và sắp xếp theo `year_month`. | `frame` lưu chuỗi thời gian các tháng của toàn mẫu. | Chuẩn bị dữ liệu xu hướng lịch 12 tháng tới. |
| L617 | Tạo khung tranh 1 ô: `fig, ax = plt.subplots(figsize=(11, 6))`. | Khởi tạo Figure và Axes kích thước 11x6 inch. | Bố cục chuẩn cho biểu đồ chuỗi thời gian. |
| L618-L621 | Khởi tạo tiêu đề mặc định; nếu có dữ liệu tỷ lệ, tìm giá trị min và max, sau đó tạo tiêu đề: `"Lịch mở bán: {min}%-{max}% ngày khả dụng ở các tháng quan sát"`. | `title` cập nhật dải tỷ lệ mở bán thực tế. | Không khẳng định mùa vụ, chỉ mô tả đúng dải biến động thực tế. |
| L622 | Đặt tiêu đề tổng cho bức tranh: `fig.suptitle(title, fontsize=15)`. | Tiêu đề tổng xuất hiện trên biểu đồ. | Thông báo thông điệp khách quan cho người đọc. |
| L623 | Kiểm tra nếu có ít nhất một giá trị hợp lệ trong cột tỷ lệ. | Điều kiện if bảo vệ hệ trục. | Tránh lỗi vẽ trên tập dữ liệu rỗng. |
| L624-L625 | Đặt `year_month` làm chỉ mục và `.reindex` theo dải ngày đầu tháng liên tục `freq="MS"` để chèn `NaN` vào tháng thiếu. | `series` là Series thời gian liên tục có thể có `NaN`. | Đảm bảo đường đồ thị bị ngắt quãng nếu bị khuyết tháng. |
| L626 | Vẽ đường đồ thị bằng `ax.plot`: truyền chỉ mục thời gian, giá trị tỷ lệ, điểm tròn và màu cam `CONTRAST`. | Đường xu hướng mở bán màu cam được vẽ lên hệ trục. | Hiển thị trực quan biên độ mở bán phòng theo từng tháng. |
| L627-L633 | Duyệt qua 2 vị trí biên: vị trí đầu tiên (`index=0`, căn lề trái) và vị trí cuối cùng (`index=-1`, căn lề phải). Nếu có giá trị hợp lệ, dùng `ax.annotate` vẽ mũi tên trỏ vào điểm và in chữ `"Tháng biên*"`. | Hai chú thích kèm mũi tên xuất hiện tại 2 đầu mút của đường đồ thị. | Cảnh báo ngay cho người xem chú ý đến sự không trọn vẹn của hai tháng đầu và cuối kỳ lịch. |
| L634 | Đặt tiêu đề cho hệ trục: ghi rõ toàn mẫu và ngày snapshot khảo sát đã format. | Tiêu đề ô con xuất hiện trên hệ trục. | Cung cấp thời điểm chụp dữ liệu cho biểu đồ. |
| L635-L639 | Khóa trục Y từ 0 đến 100%, xoay nhãn ngày tháng trục X 35 độ, định dạng `PercentFormatter(100)`, đặt nhãn trục X (`Tháng lưu trú`) và nhãn trục Y (`Tỷ lệ ngày khả dụng (%)`). | Hoàn thiện thẩm mỹ trục tọa độ. | Đảm bảo tính chuẩn mực và dễ đọc. |
| L640-L641 | Nếu không có dữ liệu: gọi `unavailable(ax)`. | Xử lý an toàn khi thiếu dữ liệu. | Tránh lỗi chương trình. |
| L642-L644 | Gọi `save_figure` lưu ảnh `fig09_calendar_monthly.png` kèm chú thích: `*Tháng biên có thể không đủ ngày... Khoảng cách đến ngày lưu trú ảnh hưởng lịch mở bán. Không suy ra mùa vụ hay tỷ lệ lấp đầy từ hình này` và trả về đường dẫn. | Xuất file ảnh và giải phóng bộ nhớ. | Hoàn tất biểu đồ số 12 trong bộ tài liệu. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Input sau `latest_snapshot(data["calendar"])` và lọc `ALL_PORTO` gồm **14 dòng** của mốc `2026-06-23` trong `kpi_calendar_monthly_trend.csv` (trích 5 dòng đầu/đỉnh/cuối):

| `year_month` | `total_calendar_days` | `available_days` | `calendar_available_rate_pct` | Vai trò trên `fig09_calendar_monthly.png` |
|---|---|---|---|---|
| `2026-06` | `6572` | `1987` | `30.23%` | Điểm đầu (`index=0`) -> gắn mũi tên `"Tháng biên*"`, `ha="left"` |
| `2026-07` | `30970` | `13370` | `43.17%` | Tháng gần đầu tiên đầy đủ quan sát |
| `2026-11` | `30000` | `24783` | **`82.61%`** | Giá trị cao nhất (`rates.max()`) |
| `2027-06` | `23428` | `14912` | `63.65%` | Tháng cuối gần đủ ngày |
| `2027-07` | `30` | `6` | **`20.00%`** | Điểm cuối (`index=-1`, `rates.min()`) -> gắn mũi tên `"Tháng biên*"`, `ha="right"` |

- **Output:** Tiêu đề tự động (`L621`): `"Lịch mở bán: 20.0%-82.6% ngày khả dụng ở các tháng quan sát"`. Nhãn `"Tháng biên*"` ở `2027-07` cảnh báo trực tiếp rằng mức `20.00%` chỉ dựa trên `30` ngày lịch chứ không phải sụt giảm nhu cầu.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** "Tháng biên" được đánh dấu dấu hoa thị (*) trên biểu đồ fig09 mang ý nghĩa gì và tại sao phải cẩn trọng khi phân tích?
- **Đáp án:** Dữ liệu lịch được chụp quanh một ngày giữa/cuối tháng (mốc chuẩn `23/06/2026`) và kéo dài 365 ngày tới. Trong `kpi_calendar_monthly_trend.csv`, hai tháng biên của mốc `2026-06-23` là `2026-06` (chỉ có `6.572` ngày quan sát cuối tháng, tỷ lệ `30,23%`) và `2027-07` (chỉ có vỏn vẹn `30` ngày quan sát đầu tháng do một số ít listing quét sang đầu tháng 7, tỷ lệ `20,00%`, tổng cộng 14 tháng từ `2026-06` đến `2027-07`). Vì không đủ trọn vẹn 30-31 ngày cho cả 1.000 phòng, tỷ lệ mở bán tại hai tháng biên này dễ bị lệch mạnh và không thể so sánh tương đương với các tháng trọn vẹn ở giữa.
- **Câu hỏi:** Tại sao ghi chú chân trang của fig09 khẳng định không thể suy ra tính quy luật mùa vụ (seasonality) từ biểu đồ này?
- **Đáp án:** Lịch mở bán của tương lai phụ thuộc rất lớn vào "Khoảng cách thời gian đặt trước" (booking lead time): các tháng ở gần ngày khảo sát thường đã được đặt gần hết nên tỷ lệ mở bán thấp, còn các tháng ở xa (8-10 tháng sau) chủ nhà chưa kịp mở bán hoặc khách chưa đặt nên tỷ lệ mở bán có thể rất cao hoặc rất thấp tùy thói quen chủ nhà. Đây là hiện tượng kỹ thuật đặt phòng, không phải là bằng chứng thể hiện nhu cầu du lịch theo mùa vụ thực tế của thành phố Porto.

---

## 5. Hàm `main` (L646-L692)

### Chữ ký và Vai trò (L646-L692)
- **Chữ ký:** `main(argv=None)`
- **Vai trò:** Hàm điều phối trung tâm (Orchestrator) của module `viz.py`:
  * Phân tích các tham số dòng lệnh thông qua thư viện `argparse` (`--config`, `--input-dir`, `--output-dir`).
  * Thiết lập cấu hình ghi nhật ký hệ thống và giao diện Seaborn (`whitegrid`).
  * Nạp 4 bảng dữ liệu CSV thông qua hàm `load_data`.
  * Đọc và xử lý cấu hình linh hoạt từ file YAML (`configs/porto.yaml`), thiết lập các biến toàn cục `TOTAL`, `PRICE_DATE`, `CITY_NAME`, `CURRENCY`.
  * Cơ chế phục hồi tự động (Auto-fallback): Nếu không có file cấu hình YAML, hàm tự động quét bảng `area` để nhận diện nhãn tổng bắt đầu bằng chuỗi `ALL_` và tự động trích xuất ngày khảo sát giá hợp lệ đầu tiên.
  * Chạy tuần tự đầy đủ 12 hàm vẽ biểu đồ để xuất trọn bộ 12 file ảnh PNG vào thư mục `figures/`.
  * Bắt mọi ngoại lệ hệ thống (`ValueError`, `OSError`) để ghi log và trả về mã thoát `1` nếu gặp sự cố, hoặc trả về `0` khi hoàn thành thành công.
- **Tham số:** `argv` (`list[str]`, tùy chọn): Danh sách tham số truyền vào từ dòng lệnh hoặc từ test script.
- **Đầu ra:** `int`: Mã thoát chương trình (`0` là thành công, `1` là thất bại).

### Mã nguồn thực tế (`src/viz.py:L646-L691`)

```python
646 | def main(argv=None):
647 |     """Chạy độc lập hoặc được pipeline gọi với danh sách tham số."""
648 |     parser = argparse.ArgumentParser(description=__doc__)
649 |     parser.add_argument("--config", type=Path, default=None, help="Đường dẫn file cấu hình YAML")
650 |     parser.add_argument("--input-dir", type=Path, default=ROOT / "data" / "processed")
651 |     parser.add_argument("--output-dir", type=Path, default=ROOT / "figures")
652 |     args = parser.parse_args(argv)
653 |     logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
654 |     sns.set_theme(style="whitegrid", font="DejaVu Sans")
655 |     try:
656 |         global TOTAL, PRICE_DATE, CITY_NAME, CURRENCY
657 |         data = load_data(args.input_dir)
658 | 
659 |         if args.config and args.config.is_file():
660 |             cfg = yaml.safe_load(args.config.read_text(encoding="utf-8")) or {}
661 |             city = str(cfg.get("city", "Porto")).strip()
662 |             CITY_NAME = city.capitalize()
663 |             CURRENCY = str(cfg.get("currency", DEFAULT_CURRENCY)).strip().upper()
664 |             TOTAL = str(cfg.get("kpi", {}).get("total_area_label", f"ALL_{city.upper()}"))
665 |             snapshots = [str(s) for s in cfg.get("snapshots", [])]
666 |             PRICE_DATE = str(cfg.get("primary_snapshot",
667 |                              cfg.get("kpi", {}).get("primary_price_snapshot",
668 |                              snapshots[-1] if snapshots else DEFAULT_PRICE_DATE)))
669 |         else:
670 |             # Tự động nhận diện nhãn tổng toàn thành phố từ dữ liệu
671 |             detected_totals = [str(a) for a in data["area"]["analysis_area"].unique() if str(a).startswith("ALL_")]
672 |             TOTAL = detected_totals[0] if detected_totals else DEFAULT_TOTAL
673 |             CITY_NAME = TOTAL.replace("ALL_", "").capitalize()
674 |             # Tự động nhận diện mốc ngày giá chuẩn từ dữ liệu
675 |             valid_prices = data["area"].dropna(subset=["median_price_eur"])
676 |             if not valid_prices.empty:
677 |                 PRICE_DATE = str(pd.Timestamp(valid_prices["snapshot_date"].iloc[0]).strftime("%Y-%m-%d"))
678 |             else:
679 |                 PRICE_DATE = DEFAULT_PRICE_DATE
680 |         LOGGER.info("Configured Visualizations: TOTAL=%s, PRICE_DATE=%s, CITY=%s, CURRENCY=%s", TOTAL, PRICE_DATE, CITY_NAME, CURRENCY)
681 | 
682 |         LOGGER.warning("LLM: chưa có phân tổ loại phòng/mẫu số review. Không diễn giải thành xu hướng theo snapshot.")
683 |         for plot in [plot_median_price, plot_low_price_share, plot_availability,
684 |                      plot_low_availability, plot_high_rating, plot_unrated,
685 |                      plot_dissatisfaction, plot_aspect_complaints, plot_calendar_monthly,
686 |                      plot_price_overview, plot_low_price_by_room, plot_availability_by_area]:
687 |             plot(data, args.output_dir)
688 |     except (ValueError, OSError) as exc:
689 |         LOGGER.error("Không thể tạo đầy đủ biểu đồ: %s", exc)
690 |         return 1
691 |     return 0
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L646-L647 | Khai báo chữ ký hàm và chuỗi tài liệu: Chạy độc lập hoặc được pipeline gọi với danh sách tham số. | Định nghĩa chữ ký hàm. | Cung cấp giao diện gọi hàm linh hoạt cả từ CLI lẫn từ script Python khác. |
| L648-L652 | Khởi tạo `ArgumentParser` và thêm 3 tham số: `--config` (file YAML), `--input-dir` (thư mục processed) và `--output-dir` (thư mục figures). Phân tích tham số bằng `parse_args(argv)`. | `args` lưu đối tượng chứa 3 tham số cấu hình. | Cho phép tùy biến đường dẫn linh hoạt khi tích hợp vào pipeline tự động hóa. |
| L653 | Cấu hình hệ thống ghi log: mức `INFO`, định dạng `LEVEL: message`. | Thiết lập `logging.basicConfig`. | Giúp in các thông tin tiến trình rõ ràng ra màn hình terminal. |
| L654 | Thiết lập giao diện seaborn: kiểu nền lưới trắng `style="whitegrid"` và font `DejaVu Sans`. | Cập nhật `sns.set_theme`. | Tạo phong cách đồ họa hiện đại, trang nhã và nhất quán cho cả 12 hình. |
| L655 | Mở khối `try...except` bảo vệ toàn bộ quá trình chạy. | Khối bắt lỗi hệ thống. | Tránh để chương trình ném lỗi đỏ loang lổ ra ngoài terminal. |
| L656 | Khai báo sử dụng các biến toàn cục: `global TOTAL, PRICE_DATE, CITY_NAME, CURRENCY`. | Cho phép hàm ghi đè giá trị vào 4 biến toàn cục. | Đồng bộ các biến cấu hình cho toàn bộ các hàm vẽ phía sau. |
| L657 | Gọi hàm `load_data(args.input_dir)` để đọc và kiểm tra 4 file CSV. | `data` lưu từ điển 4 DataFrame hợp lệ. | Bước tiên quyết trước khi vẽ bất kỳ biểu đồ nào. |
| L659-L660 | Kiểm tra nếu có truyền tham số `--config` và file tồn tại trên đĩa: đọc và phân tích YAML bằng `yaml.safe_load`. | `cfg` lưu từ điển cấu hình đọc từ file YAML. | Nạp thông tin cấu hình nghiệp vụ đặc thù của từng thành phố. |
| L661-L664 | Trích xuất các thông số từ `cfg`: tên thành phố `city`, viết hoa `CITY_NAME`, đơn vị tiền tệ `CURRENCY` và nhãn tổng `TOTAL` (mặc định là `ALL_{CITY}`). | Cập nhật 4 biến cấu hình toàn cục. | Giúp mã nguồn thích ứng linh hoạt với bất kỳ thành phố nào chứ không chỉ Porto. |
| L665-L668 | Trích xuất mốc ngày giá chuẩn `PRICE_DATE`: ưu tiên lấy `primary_snapshot`, nếu không có lấy từ `kpi.primary_price_snapshot`, nếu không có lấy snapshot cuối cùng trong danh sách. | `PRICE_DATE` lưu chuỗi ngày mốc giá chuẩn. | Đảm bảo tìm được đúng mốc thời gian khảo sát giá hợp lệ nhất. |
| L669-L673 | Nếu không có file cấu hình YAML (nhánh else): tự động nhận diện `TOTAL` từ cột `analysis_area` có tiền tố `"ALL_"`, suy ra `CITY_NAME`. | Tự động phát hiện nhãn toàn thành phố từ dữ liệu thực tế. | Tính năng Auto-discovery giúp code vẫn chạy tốt dù người dùng quên truyền file YAML. |
| L674-L679 | Tự động nhận diện `PRICE_DATE`: lọc bảng `area` loại bỏ `NaN` ở cột `median_price_eur` và lấy mốc ngày của dòng hợp lệ đầu tiên; nếu không có dùng `DEFAULT_PRICE_DATE`. | Tự động xác định mốc ngày giá có dữ liệu. | Tránh lỗi vẽ biểu đồ giá trên một ngày không có số liệu. |
| L680 | Ghi log thông tin cấu hình đã thiết lập: `LOGGER.info("Configured Visualizations: ...")`. | In log thông báo các giá trị cấu hình cuối cùng. | Giúp người vận hành xác nhận lại các thông số trước khi vẽ. |
| L682 | In cảnh báo ghi nhớ: `LLM: chưa có phân tổ loại phòng/mẫu số review. Không diễn giải thành xu hướng theo snapshot.` | Ghi log cảnh báo nghiệp vụ. | Cảnh tỉnh thành viên nhóm không thổi phồng kết quả LLM. |
| L683-L687 | Vòng lặp gọi tuần tự 12 hàm vẽ biểu đồ: truyền `data` và `args.output_dir`. | 12 file ảnh PNG được tạo và lưu vào thư mục `figures/`. | Thực thi trọn vẹn toàn bộ nhiệm vụ trực quan hóa của đề tài. |
| L688-L690 | Bắt các ngoại lệ `(ValueError, OSError)`: ghi log lỗi chi tiết bằng `LOGGER.error` và trả về `return 1`. | Xử lý sự cố an toàn và trả về mã lỗi. | Báo hiệu cho pipeline biết bước vẽ bị thất bại để dừng quy trình. |
| L691 | Trả về mã thoát thành công: `return 0`. | Kết thúc hàm với kết quả hoàn hảo. | Báo hiệu bước trực quan hóa đã hoàn tất 100%. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Cơ chế nhận diện tự động (Auto-fallback) ở dòng 670-679 trong hàm `main` giải quyết tình huống nào trong thực tế?
- **Đáp án:** Trong thực tế triển khai, một thành viên có thể chạy lệnh `python src/viz.py` đơn lẻ mà quên truyền tham số `--config configs/porto.yaml`. Cơ chế này giúp chương trình tự động phân tích trực tiếp bảng `kpi_by_area_and_snapshot.csv`, tự động nhận diện nhãn `ALL_PORTO` và tự động tìm ra ngày có số liệu giá hợp lệ mà không bị sập chương trình đột ngột.
- **Câu hỏi:** Tại sao ở dòng 683-687, danh sách 12 hàm vẽ biểu đồ lại được đặt trong một vòng lặp duyệt danh sách hàm thay vì gọi từng dòng lệnh rời rạc?
- **Đáp án:** Trong Python, hàm là đối tượng hạng nhất (first-class object) nên có thể được đưa vào danh sách. Việc đặt 12 hàm vào danh sách giúp mã nguồn cực kỳ ngắn gọn, dễ quản lý thứ tự thực thi, đồng thời giúp hàm `main` áp dụng chung một khối `try...except` duy nhất để bắt mọi lỗi phát sinh từ bất kỳ biểu đồ nào.

---

## 6. Khối thực thi `__main__` (L694-L695)

### Chữ ký và Vai trò (L694-L695)
- **Chữ ký:** `if __name__ == "__main__": raise SystemExit(main())`
- **Vai trò:** Điểm khởi động tiêu chuẩn của file Python khi được chạy trực tiếp từ giao diện dòng lệnh (Terminal/Command Prompt). Hàm gọi `main()` và chuyển trực tiếp mã thoát (`0` hoặc `1`) cho hệ điều hành thông qua lệnh `raise SystemExit(...)`.

### Mã nguồn thực tế (`src/viz.py:L694-L695`)

```python
694 | if __name__ == "__main__":
695 |     raise SystemExit(main())
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L694 | Kiểm tra biến đặc biệt: `if __name__ == "__main__":`. | Kiểm tra ngữ cảnh thực thi. | Chỉ chạy đoạn mã bên trong khi file được gọi trực tiếp; nếu file được import bởi module khác hoặc pytest thì không tự động chạy `main()`. |
| L695 | Chuyển mã thoát cho hệ thống: `raise SystemExit(main())`. | Thoát chương trình và trả về mã exit code cho hệ điều hành. | Giúp pipeline điều phối `run_pipeline.py` biết chính xác bước vẽ biểu đồ chạy thành công (code 0) hay thất bại (code 1) để quyết định đi tiếp hay dừng lại. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao phải dùng `raise SystemExit(main())` ở dòng 695 thay vì chỉ gọi đơn giản `main()`?
- **Đáp án:** Khi viết code cho quy trình tự động hóa (pipeline), script điều phối bên ngoài (như Bash script hoặc `run_pipeline.py`) cần đọc được mã trạng thái thoát (exit code) của tiến trình con. Nếu chỉ gọi `main()`, chương trình sẽ luôn trả về mã thoát 0 ngay cả khi hàm `main()` gặp lỗi và trả về `1`. Dùng `raise SystemExit(main())` đảm bảo mã lỗi `1` được chuyển giao nguyên vẹn cho hệ điều hành để báo dừng pipeline.
