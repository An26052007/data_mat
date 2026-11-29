<!-- covers: viz.py L1-L260 -->

[<- Về tổng quan module](README.md)

# Phần 01: Các hàm tiện ích dùng chung và Nạp dữ liệu kiểm định

Tài liệu giải phẫu chi tiết mã nguồn từ dòng 1 đến dòng 260 trong `src/viz.py`.

---

## 1. Khối cấu hình đồ họa, hằng số và bảng màu (L1-L70)

### Chữ ký và Vai trò (L1-L70)
Khối khởi tạo toàn cục của module:
- Nạp các thư viện xử lý dữ liệu và vẽ biểu đồ: `argparse`, `logging`, `pathlib.Path`, `textwrap`, `math`, `yaml`, `matplotlib`, `pandas`, `seaborn`.
- Cấu hình backend đồ họa không tương tác (`Agg`) và danh sách font chữ sans-serif quốc tế tương thích đa nền tảng.
- Thiết lập các hằng số mặc định cho toàn bộ luồng trực quan hóa: mã thành phố (`Porto`), đơn vị tiền tệ (`EUR`), mốc ngày tính giá chuẩn (`2026-06-23`), nhãn toàn mẫu (`ALL_PORTO`).
- Định nghĩa từ điển tên file CSV (`FILES`), danh sách khóa chính (`KEYS`), các cột chỉ số cần kiểm tra (`METRICS`), nhãn hiển thị loại phòng/khía cạnh (`ROOM_LABELS`, `ASPECT_LABELS`) và bảng màu chuẩn (`HIGHLIGHT`, `CONTRAST`, `CONTEXT`, `ROOM_COLORS`).

### Mã nguồn thực tế (`src/viz.py:L1-L68`)

```python
  1 | """Vẽ tám KPI Porto từ CSV tổng hợp; không tính lại KPI từ dữ liệu thô."""
  2 | 
  3 | import argparse
  4 | import logging
  5 | from pathlib import Path
  6 | import textwrap
  7 | import math
  8 | import yaml
  9 | 
 10 | import matplotlib
 11 | 
 12 | matplotlib.use("Agg")
 13 | import matplotlib.pyplot as plt
 14 | import matplotlib.dates as mdates
 15 | from matplotlib.ticker import PercentFormatter
 16 | import pandas as pd
 17 | import seaborn as sns
 18 | 
 19 | 
 20 | ROOT = Path(__file__).resolve().parents[1]
 21 | LOGGER = logging.getLogger(__name__)
 22 | DEFAULT_TOTAL = "ALL_PORTO"
 23 | DEFAULT_PRICE_DATE = "2026-06-23"
 24 | DEFAULT_CURRENCY = "EUR"
 25 | TOTAL = DEFAULT_TOTAL
 26 | PRICE_DATE = DEFAULT_PRICE_DATE
 27 | CURRENCY = DEFAULT_CURRENCY
 28 | CITY_NAME = "Porto"
 29 | 
 30 | plt.rcParams['font.sans-serif'] = [
 31 |     'Hiragino Sans', 'Yu Gothic', 'Meiryo', 'Takao',
 32 |     'Noto Sans CJK JP', 'Noto Sans CJK SC', 'Noto Sans CJK KR',
 33 |     'DejaVu Sans', 'sans-serif'
 34 | ]
 35 | plt.rcParams['axes.unicode_minus'] = False
 36 | FILES = {
 37 |     "area": "kpi_by_area_and_snapshot.csv",
 38 |     "room": "kpi_by_room_type_and_snapshot.csv",
 39 |     "aspects": "kpi_llm_aspects_by_area.csv",
 40 |     "calendar": "kpi_calendar_monthly_trend.csv",
 41 | }
 42 | KEYS = {
 43 |     "area": ["snapshot_date", "analysis_area"],
 44 |     "room": ["snapshot_date", "analysis_area", "room_type"],
 45 |     "aspects": ["snapshot_date", "analysis_area", "aspect"],
 46 |     "calendar": ["snapshot_date", "analysis_area", "year_month"],
 47 | }
 48 | METRICS = {
 49 |     "area": ["active_listings", "llm_dissatisfaction_rate_pct", "median_price_eur", "valid_price_count",
 50 |              "low_price_listing_share_pct", "low_availability_listing_share_pct", "high_rating_share_pct"],
 51 |     "room": [
 52 |         "listing_count", "valid_price_count", "median_price_eur",
 53 |         "low_price_listing_share_pct", "calendar_available_rate_pct",
 54 |         "low_availability_listing_share_pct", "high_rating_share_pct",
 55 |         "unrated_listing_share_pct",
 56 |     ],
 57 |     "aspects": ["criticized_count", "criticized_rate_pct"],
 58 |     "calendar": ["available_days", "total_calendar_days", "calendar_available_rate_pct"],
 59 | }
 60 | ROOM_LABELS = {"Entire home/apt": "Nguyên căn", "Private room": "Phòng riêng"}
 61 | ASPECT_LABELS = {
 62 |     "cleanliness": "Vệ sinh", "location": "Vị trí", "noise": "Tiếng ồn",
 63 |     "host": "Chủ nhà", "amenities": "Tiện nghi", "value": "Giá trị", "safety": "An toàn",
 64 | }
 65 | HIGHLIGHT = "#0072B2"
 66 | CONTRAST = "#D55E00"
 67 | CONTEXT = "#B8C0C8"
 68 | ROOM_COLORS = {"Entire home/apt": HIGHLIGHT, "Private room": CONTRAST}
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L1 | Chuỗi tài liệu (docstring) mô tả mục tiêu module: Vẽ tám KPI Porto từ CSV tổng hợp, không tính lại KPI từ dữ liệu thô. | Không đổi biến. | Thông báo rõ ràng phạm vi trách nhiệm và nguyên tắc thiết kế cho người đọc mã nguồn. |
| L3-L8 | Nạp các thư viện tiện ích chuẩn của Python: `argparse`, `logging`, `pathlib.Path`, `textwrap`, `math`, `yaml`. | Nạp các module hệ thống vào không gian tên. | Thiếu các thư viện này sẽ phát sinh lỗi `NameError` khi phân tích tham số dòng lệnh, ghi nhật ký hoặc tính toán. |
| L10-L12 | Nạp `matplotlib` và kích hoạt backend sang chế độ `"Agg"`. | `matplotlib.use("Agg")` được áp dụng. | Bắt buộc phải gọi trước khi import `pyplot`; nếu chạy trên máy chủ không có màn hình (headless) mà không có `"Agg"` sẽ văng lỗi đồ họa. |
| L13-L15 | Nạp `pyplot`, `dates` và `PercentFormatter` từ `matplotlib`. | Nạp công cụ dựng hình và định dạng trục tọa độ. | Cung cấp các hàm tạo Figure, Axes, định dạng ngày tháng và tự động gắn ký hiệu phần trăm (%). |
| L16-L17 | Nạp `pandas` và `seaborn`. | Nạp hai thư viện bảng dữ liệu và bản đồ nhiệt. | Không có pandas thì không thao tác được DataFrame; không có seaborn thì không vẽ được heatmap. |
| L20-L21 | Xác định thư mục gốc dự án `ROOT` bằng cách lùi 2 cấp thư mục từ file hiện tại và tạo đối tượng `LOGGER`. | `ROOT` lưu đường dẫn thư mục gốc; `LOGGER` ghi nhật ký tiến trình. | Tránh dùng đường dẫn tuyệt đối dạng chuỗi cứng, giúp chương trình vận hành linh hoạt trên mọi máy tính. |
| L22-L28 | Khai báo các hằng số mặc định toàn cục: `DEFAULT_TOTAL = "ALL_PORTO"`, `DEFAULT_PRICE_DATE = "2026-06-23"`, `DEFAULT_CURRENCY = "EUR"`, `CITY_NAME = "Porto"`. | Khởi tạo các biến chuỗi cấu hình dự phòng. | Cung cấp giá trị an toàn trong trường hợp người dùng chạy file trực tiếp mà không truyền file cấu hình YAML. |
| L30-L34 | Cấu hình danh sách font chữ `sans-serif` ưu tiên hỗ trợ ký tự quốc tế và Unicode tiếng Việt. | Cập nhật từ điển `plt.rcParams['font.sans-serif']`. | Tránh lỗi hiển thị ký tự hình ô vuông (tofu) khi tiêu đề hoặc nhãn biểu đồ chứa tiếng Việt có dấu. |
| L35 | Thiết lập `axes.unicode_minus = False`. | Tắt dấu trừ Unicode trên các trục tọa độ. | Tránh lỗi mất dấu âm (-) trên thước đo đồ thị khi font chữ hệ thống thiếu ký tự trừ chuẩn Unicode. |
| L36-L41 | Định nghĩa từ điển `FILES` ánh xạ định danh (`area`, `room`, `aspects`, `calendar`) sang tên 4 file CSV đầu vào. | Từ điển chứa 4 cặp khóa và tên file CSV. | Tập trung hóa quản lý tên file; nếu đổi tên bảng thì chỉ cần sửa tại một vị trí duy nhất. |
| L42-L47 | Định nghĩa từ điển `KEYS` quy định danh sách các cột khóa chính cho từng bảng dữ liệu CSV. | Quy định bộ khóa duy nhất cho 4 bảng. | Dùng làm căn cứ để kiểm tra tính duy nhất và sắp xếp thứ tự dữ liệu sau khi nạp. |
| L48-L59 | Định nghĩa từ điển `METRICS` chứa danh sách các cột chỉ số định lượng bắt buộc phải có ở từng file CSV. | Danh sách cột chỉ số thống kê cần thẩm định. | Dùng để xác thực kiểu dữ liệu số, kiểm tra miền giá trị không âm và giới hạn thang đo tỷ lệ phần trăm. |
| L60 | Định nghĩa `ROOM_LABELS = {"Entire home/apt": "Nguyên căn", "Private room": "Phòng riêng"}`. | Từ điển dịch tên loại phòng sang tiếng Việt. | Giúp nhãn hiển thị trên trục biểu đồ thân thiện và đúng chuẩn thuật ngữ nghiệp vụ báo cáo. |
| L61-L64 | Định nghĩa `ASPECT_LABELS` dịch 7 khía cạnh phản hồi từ tiếng Anh sang tiếng Việt. | Từ điển chuyển ngữ 7 khía cạnh chất lượng. | Đồng nhất ngôn ngữ hiển thị trên các trục biểu đồ đánh giá NLP/LLM. |
| L65-L67 | Định nghĩa bảng mã màu Okabe-Ito thân thiện với người khiếm thị màu: `HIGHLIGHT = "#0072B2"` (xanh dương), `CONTRAST = "#D55E00"` (cam đậm), `CONTEXT = "#B8C0C8"` (xám nhạt). | 3 biến chuỗi chứa mã màu hex thân thiện với người khiếm thị màu. | Thực hiện nguyên tắc kể chuyện dữ liệu: chỉ tô màu nhấn vào điểm cực trị, các nhóm còn lại dùng màu xám làm nền. |
| L68 | Định nghĩa `ROOM_COLORS = {"Entire home/apt": HIGHLIGHT, "Private room": CONTRAST}`. | Ánh xạ cố định loại phòng sang màu thương hiệu. | Đảm bảo tính nhất quán xuyên suốt: Nguyên căn luôn mang màu xanh, Phòng riêng luôn mang màu cam. |

---

## 2. Hàm `comparison_title` (L71-L85)

### Chữ ký và Vai trò (L71-L85)
- **Chữ ký:** `comparison_title(frame, metric, category, topic)`
- **Vai trò:** Tự động tính toán và sinh tiêu đề nhận định dữ liệu thực tế (Data-driven headline). Hàm phát hiện mức chênh lệch điểm phần trăm giữa nhóm cao nhất và thấp nhất, đồng thời kiểm soát chặt chẽ các trường hợp đồng hạng (tie) hoặc thiếu dữ liệu để không phát biểu sai lệch bản chất thống kê.
- **Tham số:**
  * `frame` (`pd.DataFrame`): Bảng chứa dữ liệu cần so sánh.
  * `metric` (`str`): Tên cột chỉ số so sánh (ví dụ: `low_price_listing_share_pct`).
  * `category` (`str`): Cột phân loại danh mục (ví dụ: `analysis_area` hoặc `room_type`).
  * `topic` (`str`): Chủ đề gốc của biểu đồ (dùng làm tiêu đề mặc định khi không đủ điều kiện so sánh).
- **Đầu ra:** Chuỗi (`str`) chứa câu kết luận hoàn chỉnh cho tiêu đề biểu đồ.

### Mã nguồn thực tế (`src/viz.py:L71-L84`)

```python
 71 | def comparison_title(frame, metric, category, topic):
 72 |     """Tạo kết luận từ số thật; không khẳng định thứ hạng khi thiếu hoặc đồng mức."""
 73 |     valid = frame.dropna(subset=[metric]).sort_values(metric, ascending=False)
 74 |     if len(valid) < 2:
 75 |         return topic
 76 |     high, low = valid.iloc[0], valid.iloc[-1]
 77 |     if high[metric] == low[metric]:
 78 |         return f"{topic}: các nhóm cùng mức {high[metric]:.2f}%"
 79 |     high_name = str(high[category])
 80 |     low_name = str(low[category])
 81 |     if valid[metric].eq(high[metric]).sum() > 1 or valid[metric].eq(low[metric]).sum() > 1:
 82 |         return f"{topic}: từ {low[metric]:.2f}% đến {high[metric]:.2f}%"
 83 |     return (f"{high_name} cao hơn {low_name} {high[metric] - low[metric]:.2f} điểm phần trăm"
 84 |             + (" trong các nhóm có dữ liệu" if len(valid) < len(frame) else ""))
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L71-L72 | Khai báo hàm và chuỗi tài liệu: Tạo kết luận từ số thật; không khẳng định thứ hạng khi thiếu hoặc đồng mức. | Định nghĩa chữ ký hàm. | Giúp người bảo trì nắm chắc nguyên tắc bảo vệ tính khách quan của số liệu báo cáo. |
| L73 | Loại bỏ dòng có chỉ số bị rỗng và sắp xếp giảm dần: `valid = frame.dropna(subset=[metric]).sort_values(metric, ascending=False)`. | `valid` là DataFrame con đã lọc sạch `NaN` và sắp xếp từ cao xuống thấp. | Nếu giữ `NaN` thì việc trích xuất phần tử đầu tiên và cuối cùng sẽ bị sai lệch hoặc phát sinh lỗi tính toán. |
| L74-L75 | Kiểm tra nếu số nhóm hợp lệ nhỏ hơn 2: `if len(valid) < 2: return topic`. | Trả về chủ đề gốc nếu chỉ có 0 hoặc 1 nhóm dữ liệu. | Không thể thực hiện so sánh đối đầu hơn kém nếu không có từ hai nhóm độc lập trở lên. |
| L76 | Lấy bản ghi có chỉ số cao nhất và thấp nhất: `high, low = valid.iloc[0], valid.iloc[-1]`. | `high` là Series dòng đầu; `low` là Series dòng cuối cùng. | Trích xuất hai cực trị để tính toán biên độ chênh lệch. |
| L77-L78 | Kiểm tra trường hợp tất cả các nhóm bằng nhau: `if high[metric] == low[metric]: return f"{topic}: các nhóm cùng mức {high[metric]:.2f}%"`. | Trả về chuỗi thông báo các nhóm có cùng mức giá trị. | Tránh kết luận vụng về kiểu "Nhóm A cao hơn Nhóm B 0.00 điểm phần trăm". |
| L79-L80 | Ép kiểu tên nhóm sang chuỗi ký tự: `high_name = str(high[category])`, `low_name = str(low[category])`. | `high_name`, `low_name` là chuỗi tên nhóm cực trị. | Đảm bảo định dạng an toàn khi đưa vào f-string ngay cả khi nhãn danh mục là dạng số. |
| L81-L82 | Kiểm tra đồng hạng ở đỉnh hoặc đáy: nếu có nhiều hơn 1 nhóm đạt giá trị cực đại hoặc cực tiểu thì trả về thông báo dải biên độ từ min đến max. | Trả về câu thông báo khoảng giá trị từ min đến max. | Không thể khẳng định đơn phương "A cao nhất" nếu B cũng đạt đúng giá trị đó (đồng hạng đỉnh). |
| L83-L84 | Tính độ lệch và ghép chuỗi kết luận: `f"{high_name} cao hơn {low_name} {high[metric] - low[metric]:.2f} điểm phần trăm"`, kèm ghi chú nếu tập hợp bị khuyết nhóm. | Trả về tiêu đề chứa số liệu chênh lệch điểm phần trăm. | Trình bày chuẩn xác chênh lệch theo điểm phần trăm (percentage points), không nhầm với phần trăm tương đối (%). |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Lấy 3 dòng vùng phân tích từ `data/processed/kpi_by_area_and_snapshot.csv` tại mốc `2026-06-23` (sau khi đã loại `ALL_PORTO`):

| `analysis_area` | `low_price_listing_share_pct` | `valid_price_count` |
|---|---|---|
| `A08` | `60.47` | `129` |
| `A07` | `58.54` | `123` |
| `A02` | `42.74` | `117` |

- **Bước 1 (`L73`):** `dropna` và `sort_values("low_price_listing_share_pct", ascending=False)` giữ cả 3 dòng, xếp `A08` lên đầu và `A02` xuống cuối.
- **Bước 2 (`L76-L81`):** `high = A08 (60.47)`, `low = A02 (42.74)`. Kiểm tra `high != low` và không có đồng hạng ở đỉnh/đáy (`eq().sum() == 1`).
- **Bước 3 (`L83-L84`):** Tính `60.47 - 42.74 = 17.73`. Chuỗi đầu ra cho tiêu đề `fig02_1`: `"A08 cao hơn A02 17.73 điểm phần trăm"`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao khi so sánh hai tỷ lệ phần trăm (ví dụ 60% và 45%), tiêu đề bắt buộc phải dùng cụm từ "điểm phần trăm" mà không được nói là "cao hơn 15%"?
- **Đáp án:** Chênh lệch giữa hai tỷ lệ phần trăm (60% - 45% = 15) là 15 điểm phần trăm (percentage points). Nếu phát biểu "cao hơn 15%", người nghe sẽ hiểu nhầm là lấy 45% nhân với 1.15 (= 51.75%), gây ra sai lệch bản chất toán học nghiêm trọng trong thống kê.
- **Câu hỏi:** Đoạn mã `valid[metric].eq(high[metric]).sum() > 1` có vai trò gì trong việc phòng tránh lỗi diễn giải dữ liệu?
- **Đáp án:** Đoạn mã này đếm xem có bao nhiêu nhóm cùng đạt giá trị cao nhất; nếu có từ 2 nhóm trở lên cùng đứng đầu (đồng hạng đỉnh), hệ thống không được phép nêu đích danh một nhóm duy nhất mà phải chuyển sang công bố dải giá trị từ thấp nhất đến cao nhất.

---

## 3. Hàm `rate_bars` (L87-L120)

### Chữ ký và Vai trò (L87-L120)
- **Chữ ký:** `rate_bars(ax, frame, metric, category="analysis_area", reference=None, full_scale=False, count_column=None)`
- **Vai trò:** Vẽ biểu đồ thanh ngang thể hiện tỷ lệ phần trăm, tự động tô màu nhấn (Highlight xanh cho cực đại, Contrast cam cho cực tiểu, Context xám cho các nhóm trung gian), hiển thị nhãn số liệu kèm cỡ mẫu `(n=...)`, kẻ đường tham chiếu toàn mẫu và xử lý nhãn thông minh ở mép trong hoặc ngoài thanh bar.
- **Tham số:**
  * `ax` (`matplotlib.axes.Axes`): Ô tọa độ cần vẽ.
  * `frame` (`pd.DataFrame`): Bảng dữ liệu đầu vào chứa cột phân loại và cột chỉ số.
  * `metric` (`str`): Tên cột chỉ số cần vẽ (ví dụ: `low_price_listing_share_pct`).
  * `category` (`str`, mặc định `"analysis_area"`): Cột phân loại danh mục (khu vực hoặc loại phòng).
  * `reference` (`float`, tùy chọn): Giá trị tham chiếu toàn mẫu để vẽ đường đứt nét thẳng đứng (`axvline`).
  * `full_scale` (`bool`, mặc định `False`): Nếu `True` thì trục hoành cố định từ 0% đến 100%; nếu `False` thì tự động co giãn linh hoạt theo giá trị cực đại.
  * `count_column` (`str`, tùy chọn): Tên cột cỡ mẫu (ví dụ: `valid_price_count`) để in thêm `(n=...)` vào nhãn giá trị.

### Mã nguồn thực tế (`src/viz.py:L87-L119`)

```python
 87 | def rate_bars(ax, frame, metric, category="analysis_area", reference=None, full_scale=False, count_column=None):
 88 |     """Thanh tỷ lệ có nhãn, màu nhấn cực trị và gốc 0; giữ nhóm thiếu dữ liệu."""
 89 |     frame = frame.sort_values(metric, ascending=False)
 90 |     values = frame[metric]
 91 |     if not values.notna().any():
 92 |         unavailable(ax)
 93 |         return
 94 |     high, low = values.max(), values.min()
 95 |     colors = [HIGHLIGHT if value == high else CONTRAST if value == low else CONTEXT for value in values]
 96 |     if category == "room_type":
 97 |         colors = [CONTRAST if name == "Phòng riêng" else HIGHLIGHT if name == "Nguyên căn" else CONTEXT
 98 |                   for name in frame[category]]
 99 |     ax.barh(frame[category], values, color=colors)
100 |     maximum = max(high, reference) if reference is not None and pd.notna(reference) else high
101 |     limit = 100 if full_scale else min(100, max(5, math.ceil(maximum * 1.25 / 5) * 5))
102 |     for i, value in enumerate(values):
103 |         label = "N/A" if pd.isna(value) else f"{value:.2f}%"
104 |         if count_column is not None and pd.notna(frame.iloc[i][count_column]):
105 |             label += f" (n={int(frame.iloc[i][count_column])})"
106 |         inside = pd.notna(value) and value > limit * 0.88
107 |         ax.text(0.01 * limit if pd.isna(value) else value + (-0.01 if inside else 0.01) * limit,
108 |                 i, label, ha="right" if inside else "left", va="center", fontsize=10,
109 |                 color="white" if inside and colors[i] != CONTEXT else "#222222",
110 |                 bbox=None if inside else dict(facecolor="white", edgecolor="none", pad=0.5))
111 |     if reference is not None and pd.notna(reference):
112 |         ax.axvline(reference, color="#555555", linestyle="--", label=f"Toàn mẫu: {reference:.2f}%", zorder=1)
113 |         ax.legend(loc="lower right", fontsize=9)
114 |     ax.invert_yaxis()
115 |     ax.set_xlim(0, limit)
116 |     ax.xaxis.set_major_formatter(PercentFormatter(100))
117 |     ax.set_xlabel("Tỷ lệ (%)")
118 |     ax.set_ylabel("Khu vực" if category == "analysis_area" else "Loại phòng")
119 |     ax.grid(axis="y", visible=False)
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L87-L88 | Khai báo hàm và chuỗi tài liệu: Thanh tỷ lệ có nhãn, màu nhấn cực trị và gốc 0; giữ nhóm thiếu dữ liệu. | Định nghĩa chữ ký hàm. | Nêu bật các tiêu chuẩn thiết kế đồ họa chất lượng cao. |
| L89 | Sắp xếp bảng dữ liệu giảm dần theo chỉ số: `frame = frame.sort_values(metric, ascending=False)`. | `frame` được sắp xếp lại từ lớn nhất đến nhỏ nhất. | Giúp người xem dễ dàng đối chiếu thứ tự xếp hạng các khu vực từ trên xuống dưới. |
| L90 | Trích xuất cột chỉ số: `values = frame[metric]`. | `values` là Series chứa các giá trị cần biểu diễn. | Tạo biến trung gian để tái sử dụng trong các phép tính bên dưới. |
| L91-L93 | Kiểm tra nếu không có bất kỳ giá trị nào hợp lệ: gọi `unavailable(ax)` và dừng hàm. | Trục `ax` chuyển sang hiển thị thông báo thiếu dữ liệu. | Tránh lỗi chương trình khi cố vẽ đồ thị trên một cột toàn giá trị `NaN`. |
| L94 | Tìm giá trị lớn nhất và nhỏ nhất: `high, low = values.max(), values.min()`. | `high`, `low` lưu giá trị cực đại và cực tiểu. | Làm căn cứ để phân bổ màu sắc trực quan nổi bật. |
| L95 | Tạo danh sách màu sắc mặc định: `HIGHLIGHT` cho giá trị max, `CONTRAST` cho min, và `CONTEXT` cho các giá trị ở giữa. | `colors` là danh sách mã màu hex tương ứng với từng thanh ngang. | Áp dụng đúng nguyên tắc Visual Storytelling: làm nổi bật hai thái cực, giảm tải nhận thức cho người đọc. |
| L96-L98 | Nếu phân loại theo `room_type`, gán màu cố định: Cam cho Phòng riêng, Xanh cho Nguyên căn, Xám cho nhóm khác. | Ghi đè `colors` theo danh mục loại phòng. | Đảm bảo tính nhất quán nhận diện màu sắc giữa các biểu đồ phân tích loại phòng. |
| L99 | Vẽ các thanh ngang: `ax.barh(frame[category], values, color=colors)`. | Các thanh ngang được dựng trên hệ trục tọa độ `ax`. | Thanh ngang là lựa chọn tối ưu khi nhãn tên danh mục dài, tránh tình trạng chữ bị đè chồng chéo. |
| L100 | Xác định mốc giá trị cao nhất giữa cực đại và đường tham chiếu: `maximum = max(high, reference) if ... else high`. | `maximum` lưu giá trị mốc lớn nhất. | Đảm bảo khung nhìn đủ rộng để bao quát cả vạch tham chiếu toàn mẫu. |
| L101 | Tính giới hạn trục hoành: Nếu `full_scale` thì lấy 100, ngược lại làm tròn lên bội số của 5 cao hơn 25% giá trị `maximum`. | `limit` là số nguyên xác định độ dài trục X. | Giúp biểu đồ không bị sát mép phải, chừa khoảng trống hiển thị nhãn số liệu rõ ràng. |
| L102-L105 | Duyệt từng thanh ngang để tạo chuỗi nhãn: Nếu `NaN` ghi `"N/A"`, nếu có số thì lấy 2 chữ số thập phân kèm theo `(n=...)` nếu có. | `label` lưu chuỗi văn bản ở đầu thanh ngang. | Cung cấp đầy đủ giá trị tỷ lệ và cỡ mẫu trực quan mà không cần tra cứu bảng phụ lục. |
| L106 | Xác định vị trí đặt nhãn: `inside = pd.notna(value) and value > limit * 0.88`. | `inside` nhận `True` nếu thanh bar quá dài chạm sát biên phải. | Nếu thanh bar chiếm trên 88% trục hoành thì nhãn phải đưa vào lòng thanh để không bị tràn mép ảnh. |
| L107-L110 | In văn bản nhãn bằng `ax.text`: Đặt tọa độ, căn lề `ha`, màu chữ (trắng nếu nằm trong lòng thanh, đen nếu ở ngoài) và hộp nền `bbox`. | Nhãn giá trị được in chính xác tại đầu thanh. | Đảm bảo độ tương phản cao nhất giữa chữ và nền, giúp người đọc luôn nhìn rõ số liệu. |
| L111-L113 | Vẽ đường thẳng đứng tham chiếu toàn mẫu nếu có: `ax.axvline(reference, linestyle="--", ...)` kèm chú giải `ax.legend`. | Đường đứt nét màu xám xuất hiện tại mốc `reference`. | Cung cấp ngay điểm tựa trung bình để nhận biết vùng nào cao hơn hoặc thấp hơn toàn thành phố. |
| L114 | Đảo ngược trục Y bằng `ax.invert_yaxis()`. | Thứ tự trục tung được đảo: nhóm cao nhất nằm ở trên cùng. | Phù hợp với thói quen đọc từ trên xuống dưới, đưa khu vực quan trọng nhất vào tầm mắt trước tiên. |
| L115-L119 | Thiết lập giới hạn trục X `(0, limit)`, định dạng phần trăm `PercentFormatter(100)`, nhãn trục và tắt lưới trục Y. | Hoàn thiện thẩm mỹ trục tọa độ. | Giữ biểu đồ thanh thoát, tập trung vào độ dài thanh mà không bị rối mắt bởi các đường kẻ ngang. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Đầu vào thực tế từ `kpi_by_area_and_snapshot.csv` tại `2026-06-23` khi `plot_low_price_share` gọi `rate_bars` với `reference = 50.51` (`ALL_PORTO`), `full_scale = True`, `count_column = "valid_price_count"`:

| `analysis_area` (đã sort giảm dần) | `low_price_listing_share_pct` | `valid_price_count` | Màu gán (`L95`) | Nhãn đầu thanh (`L103-L105`) | Vị trí `inside` (`value > 88.0`) |
|---|---|---|---|---|---|
| `A08` | `60.47` | `129` | `#0072B2` (`HIGHLIGHT`) | `"60.47% (n=129)"` | `False` (ngoài phải) |
| `A07` | `58.54` | `123` | `#B8C0C8` (`CONTEXT`) | `"58.54% (n=123)"` | `False` (ngoài phải) |
| `A02` | `42.74` | `117` | `#D55E00` (`CONTRAST`) | `"42.74% (n=117)"` | `False` (ngoài phải) |

- **Output vẽ hình:** Trục X khóa `0-100%` (`limit = 100`), vẽ đường đứt nét xám `"Toàn mẫu: 50.51%"` tại `x = 50.51`, đảo trục Y để `A08` nằm trên cùng.
- **Minh họa edge case `(giả định)`:** Nếu một vùng đạt `91.00%` trên `limit = 100`, điều kiện `91.00 > 100 * 0.88 (= 88.0)` trả `True` -> `inside = True`, nhãn dịch vào trong thanh (`x = 90.0`), `ha="right"` và đổi sang chữ trắng.

### Ví dụ Dry-run mini Trước -> Sau (giả định) cho `rate_bars`

Giả sử bảng DataFrame đầu vào gồm 2 dòng dữ liệu tự dựng cho chỉ số giá thấp:

```text
Bảng đầu vào frame (giả định):
| analysis_area | low_price_listing_share_pct | valid_price_count |
|---------------|-----------------------------|-------------------|
| A01           | 40.00                       | 150               |
| A02           | 65.00                       | 80                |
Tham số: reference = 50.00, full_scale = False, count_column = "valid_price_count"
```

Quá trình xử lý nội bộ và biến đổi đồ họa:
1. **Sắp xếp:** `A02` (65.00) xếp trên, `A01` (40.00) xếp dưới.
2. **Màu sắc:** `high = 65.00` nhận màu `HIGHLIGHT` (#0072B2), `low = 40.00` nhận màu `CONTRAST` (#D55E00).
3. **Giới hạn trục X:** `maximum = max(65.00, 50.00) = 65.00`. `limit = ceil(65 * 1.25 / 5) * 5 = ceil(16.25) * 5 = 17 * 5 = 85`.
4. **Vị trí nhãn:**
   - Dòng 1 (A02, 65%): `65 <= 85 * 0.88 (= 74.8)` -> `inside = False`. Nhãn đặt tại `x = 65 + 0.01 * 85 = 65.85`, căn lề `left`, nội dung: `"65.00% (n=80)"`, chữ đen hộp nền trắng.
   - Dòng 2 (A01, 40%): `40 <= 74.8` -> `inside = False`. Nhãn đặt tại `x = 40 + 0.85 = 40.85`, nội dung: `"40.00% (n=150)"`.
5. **Đường tham chiếu:** Kẻ đường đứt nét tại `x = 50.00` với nhãn `"Toàn mẫu: 50.00%"`.

```text
Kết quả trực quan hóa trên Axes (giả định):
Trục Y (Trên xuống):
[A02] |============================== (màu xanh)  65.00% (n=80)
      :                      | (đường đứt nét toàn mẫu 50.00%)
[A01] |================== (màu cam)               40.00% (n=150)
      +--------------------------------------------------------> Trục X (0% đến 85%)
```

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao trong hàm `rate_bars` lại phải có dòng `ax.invert_yaxis()` sau khi vẽ `ax.barh`?
- **Đáp án:** Mặc định trong `matplotlib`, lệnh `barh` sẽ xếp hàng đầu tiên dưới đáy và hàng cuối cùng ở trên đỉnh (theo trục tọa độ Descartes tăng dần từ dưới lên). Lệnh `ax.invert_yaxis()` đảo ngược trục tung để nhóm có giá trị cao nhất (đã sort lên đầu) hiển thị ở trên cùng theo thói quen đọc văn bản tự nhiên.
- **Câu hỏi:** Mục đích của việc kiểm tra điều kiện `value > limit * 0.88` để chuyển `inside = True` là gì?
- **Đáp án:** Khi thanh ngang quá dài (chiếm trên 88% chiều rộng khung vẽ), nếu tiếp tục in nhãn số liệu ở mép ngoài bên phải thì chữ sẽ bị tràn ra khỏi khung hình và bị cắt mất; việc kiểm tra này giúp tự động đưa nhãn vào trong thân thanh bar và đổi màu chữ sang màu trắng tương phản để bảo đảm tính rõ đọc.

---

## 4. Hàm `load_data` (L122-L176)

### Chữ ký và Vai trò (L122-L176)
- **Chữ ký:** `load_data(input_dir: Path) -> dict[str, pd.DataFrame]`
- **Vai trò:** Đọc và kiểm định nghiêm ngặt toàn bộ 4 file CSV đầu ra của module KPI. Hàm thực hiện kiểm toán toàn vẹn dữ liệu (Data Auditing) trước khi cho phép vẽ biểu đồ: bắt lỗi thiếu cột khóa, trùng lặp khóa chính, giá trị vô hạn/số âm, sai định dạng ngày tháng, và đặc biệt là kiểm tra tính nhất quán logic toán học giữa số ngày khả dụng và tổng số ngày lịch với dung sai 0.011 điểm phần trăm.
- **Tham số:** `input_dir` (`Path`): Đường dẫn thư mục chứa các file CSV (mặc định là `data/processed/`).
- **Đầu ra:** Từ điển (`dict[str, pd.DataFrame]`) chứa 4 bảng dữ liệu hợp lệ đã được ép kiểu và sắp xếp theo khóa chính.

### Mã nguồn thực tế (`src/viz.py:L122-L175`)

```python
122 | def load_data(input_dir: Path) -> dict[str, pd.DataFrame]:
123 |     """Đọc và kiểm tra bốn CSV; giữ NaN để phân biệt thiếu dữ liệu với số 0."""
124 |     tables = {}
125 |     for name, filename in FILES.items():
126 |         path = Path(input_dir) / filename
127 |         try:
128 |             frame = pd.read_csv(path)
129 |         except FileNotFoundError as exc:
130 |             raise ValueError(f"Không tìm thấy {path}. Kiểm tra tên file hoặc chạy bước KPI.") from exc
131 |         except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeError) as exc:
132 |             raise ValueError(f"Không đọc được CSV {path}: {exc}") from exc
133 |         required = KEYS[name] + METRICS[name]
134 |         missing = sorted(set(required) - set(frame.columns))
135 |         if missing:
136 |             raise ValueError(f"{filename}: thiếu cột {missing}; hiện có {list(frame.columns)}.")
137 |         if frame.empty:
138 |             raise ValueError(f"{filename}: không có dòng dữ liệu.")
139 |         for column in KEYS[name]:
140 |             if frame[column].isna().any() or frame[column].astype(str).str.strip().eq("").any():
141 |                 raise ValueError(f"{filename}: khóa {column} bị thiếu.")
142 |         try:
143 |             frame["snapshot_date"] = pd.to_datetime(frame["snapshot_date"], format="%Y-%m-%d", errors="raise")
144 |             if name == "calendar":
145 |                 frame["year_month"] = pd.to_datetime(frame["year_month"], format="%Y-%m", errors="raise")
146 |         except ValueError as exc:
147 |             raise ValueError(f"{filename}: ngày/tháng không hợp lệ: {exc}") from exc
148 |         if frame.duplicated(KEYS[name]).any():
149 |             raise ValueError(f"{filename}: trùng khóa {KEYS[name]}; không tự lấy trung bình dòng trùng.")
150 |         numeric_columns = list(METRICS[name])
151 |         if name == "area" and "llm_review_count" in frame.columns:
152 |             numeric_columns.append("llm_review_count")
153 |         for column in numeric_columns:
154 |             try:
155 |                 values = pd.to_numeric(frame[column], errors="raise")
156 |             except (ValueError, TypeError) as exc:
157 |                 raise ValueError(f"{filename}: cột {column} phải là số.") from exc
158 |             if values.isin([float("inf"), float("-inf")]).any() or values.lt(0).any():
159 |                 raise ValueError(f"{filename}: {column} chứa số âm hoặc vô hạn.")
160 |             if column.endswith("_pct") and values.gt(100).any():
161 |                 raise ValueError(f"{filename}: {column} phải thuộc thang 0-100%.")
162 |             if column.endswith(("_count", "_days")) or column == "active_listings":
163 |                 if values.dropna().mod(1).ne(0).any():
164 |                     raise ValueError(f"{filename}: {column} phải là số nguyên.")
165 |             frame[column] = values
166 |             if values.isna().any():
167 |                 LOGGER.warning("%s: %s thiếu %d giá trị; không điền 0.", filename, column, values.isna().sum())
168 |         tables[name] = frame.sort_values(KEYS[name]).reset_index(drop=True)
169 |     calendar = tables["calendar"]
170 |     if calendar["available_days"].gt(calendar["total_calendar_days"]).any():
171 |         raise ValueError("Calendar: available_days lớn hơn total_calendar_days.")
172 |     expected = calendar["available_days"].div(calendar["total_calendar_days"].replace(0, float("nan"))) * 100
173 |     if expected.sub(calendar["calendar_available_rate_pct"]).abs().gt(0.011).any():
174 |         raise ValueError("Calendar: tỷ lệ không khớp tử số/mẫu số (dung sai 0,011 điểm %).")
175 |     return tables
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L122-L123 | Khai báo chữ ký hàm và chuỗi tài liệu: Đọc và kiểm tra bốn CSV; giữ NaN để phân biệt thiếu dữ liệu với số 0. | Định nghĩa chữ ký hàm. | Nhấn mạnh nguyên tắc bất di bất dịch: không được tự tiện điền số 0 vào vị trí khuyết dữ liệu. |
| L124 | Khởi tạo từ điển chứa các bảng kết quả: `tables = {}`. | `tables` khởi tạo rỗng. | Dùng để thu thập 4 DataFrame sau khi đã kiểm định đạt chuẩn. |
| L125-L126 | Duyệt qua từng cặp tên gọi và file trong từ điển `FILES`: tạo đường dẫn `path`. | `name`, `filename`, `path` được thiết lập cho từng vòng lặp. | Tự động hóa quy trình kiểm định lặp lại cho cả 4 file CSV. |
| L127-L132 | Khối `try...except` đọc file bằng `pd.read_csv(path)`: bắt lỗi không tìm thấy file (`FileNotFoundError`), file rỗng (`EmptyDataError`), lỗi cú pháp parse hoặc lỗi mã hóa font (`UnicodeError`). | `frame` lưu DataFrame vừa đọc từ đĩa. | Bảo vệ chương trình không bị sập đột ngột; đưa ra thông báo lỗi tiếng Việt tường minh để người vận hành biết cần chạy lại bước KPI nào. |
| L133-L136 | Kiểm tra sự hiện diện của các cột bắt buộc: lấy tập hợp `required` trừ đi tập hợp các cột thực tế trong `frame`. | Nếu `missing` không rỗng thì ném lỗi `ValueError`. | Tránh lỗi chương trình ở các bước sau khi truy cập vào cột không tồn tại. |
| L137-L138 | Kiểm tra bảng có bị trống rỗng hay không: `if frame.empty: raise ValueError(...)`. | Ném lỗi nếu bảng không có dòng nào. | Không thể vẽ biểu đồ nếu file CSV chỉ có mỗi dòng tiêu đề cột mà không có số liệu thực tế. |
| L139-L141 | Kiểm tra các cột khóa chính có bị thiếu giá trị (`NaN`) hoặc chứa chuỗi rỗng (`""`) hay không. | Ném lỗi `ValueError` nếu khóa chính bị khuyết. | Khóa chính bị khuyết sẽ làm sai lệch toàn bộ logic gom nhóm, pivot hoặc hợp nhất dữ liệu về sau. |
| L142-L147 | Chuyển đổi cột ngày tháng sang kiểu `datetime`: `snapshot_date` sang `%Y-%m-%d`, riêng bảng `calendar` chuyển `year_month` sang `%Y-%m`. | Các cột thời gian được chuyển sang kiểu `pd.Timestamp`. | Đảm bảo tính toán thời gian chuẩn xác, lọc đúng mốc snapshot và định dạng trục thời gian với `mdates`. |
| L148-L149 | Kiểm tra trùng lặp trên tổ hợp cột khóa chính: `if frame.duplicated(KEYS[name]).any(): raise ValueError(...)`. | Ném lỗi nếu phát hiện dòng trùng khóa. | Tuyệt đối không tự ý lấy trung bình cộng các dòng trùng; bắt buộc bước KPI phải xử lý triệt để tính duy nhất. |
| L150-L153 | Xây dựng danh sách cột số cần kiểm tra: nạp `METRICS[name]`, bổ sung thêm cột tùy chọn `llm_review_count` nếu có trong bảng `area` (lưu ý: `src/kpi.py` hiện chưa xuất cột `llm_review_count` trong `kpi_by_area_and_snapshot.csv`, đây là kiểm tra tương thích dự phòng). | `numeric_columns` lưu danh sách cột kiểu số. | Chuẩn bị danh sách trường để quét kiểm tra kiểu dữ liệu và miền giá trị. |
| L154-L157 | Ép kiểu các cột sang kiểu số bằng `pd.to_numeric(..., errors="raise")`. | Chuyển đổi an toàn sang dạng số thực hoặc số nguyên. | Bắt lỗi ngay nếu cột số bị lẫn ký tự lạ hoặc chuỗi văn bản không thể tính toán. |
| L158-L159 | Kiểm tra giá trị bất thường: phát hiện số vô hạn (`inf`, `-inf`) hoặc giá trị nhỏ hơn 0. | Ném lỗi nếu có số âm hoặc vô hạn. | Số liệu KPI như đơn giá, tỷ lệ phần trăm hay số đêm không thể mang giá trị âm hoặc chia cho 0 ra vô hạn. |
| L160-L161 | Kiểm tra miền giá trị tỷ lệ phần trăm: nếu cột có hậu tố `_pct` mà lớn hơn 100 thì báo lỗi. | Ném lỗi nếu tỷ lệ vượt quá 100%. | Đảm bảo tỷ lệ phần trăm phải nằm trong khoảng xác suất chuẩn [0, 100]. |
| L162-L164 | Kiểm tra tính nguyên của các cột đếm: các cột có hậu tố `_count`, `_days` hoặc `active_listings` phải là số nguyên bằng cách kiểm tra `mod(1).ne(0)`. | Ném lỗi nếu số đếm bị lẻ thập phân. | Số lượng căn hộ hay số ngày lịch bắt buộc phải là số nguyên rời rạc, không thể có số lẻ thập phân. |
| L165 | Lưu cột đã ép kiểu hợp lệ vào DataFrame: `frame[column] = values`. | Cột trong `frame` được cập nhật kiểu chuẩn. | Đồng nhất kiểu dữ liệu trong toàn bộ bộ nhớ RAM. |
| L166-L167 | Cảnh báo nếu có giá trị bị khuyết (`NaN`): ghi thông tin qua `LOGGER.warning`. | In nhật ký cảnh báo số lượng giá trị khuyết. | Giữ nguyên `NaN` để đánh dấu thiếu dữ liệu (hiển thị N/A trên hình), tuyệt đối không được điền 0 làm sai lệch thống kê. |
| L168 | Sắp xếp bảng theo khóa chính và đặt lại chỉ mục: `frame.sort_values(KEYS[name]).reset_index(drop=True)`. | Bảng được sắp xếp nhất quán và đưa vào `tables`. | Đảm bảo thứ tự dữ liệu đồng nhất tuyệt đối giữa các lần chạy. |
| L169-L171 | Kiểm tra logic nội bộ bảng calendar: `available_days` không được phép lớn hơn `total_calendar_days`. | Ném lỗi nếu số ngày mở bán vượt quá tổng số ngày quan sát. | Bắt lỗi phi logic nghiệp vụ: số ngày phòng trống không thể vượt quá tổng số ngày của tháng đó. |
| L172-L174 | Kiểm tra dung sai tỷ lệ mở bán: tính `expected = (available_days / total_calendar_days) * 100`, so sánh với cột `calendar_available_rate_pct`. Nếu độ lệch lớn hơn 0.011 thì ném `ValueError`. | Ném lỗi nếu tỷ lệ phần trăm không khớp với tử số chia mẫu số. | Chốt chặt sự ăn khớp giữa các cột trong bảng, chặn đứng lỗi làm tròn quá tay hoặc sai sót logic bên module KPI. |
| L175 | Trả về từ điển 4 bảng dữ liệu hoàn chỉnh: `return tables`. | Trả về kết quả cho hàm gọi. | Cung cấp nguồn dữ liệu an toàn tuyệt đối cho 12 hàm vẽ biểu đồ phía sau. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Kiểm toán 7 lớp của `load_data()` trên các dòng thật của `kpi_calendar_monthly_trend.csv` và `kpi_by_area_and_snapshot.csv`:

| Bảng CSV & Dòng thật | Giá trị đầu vào trong CSV | Phép kiểm toán trong `load_data` (`L158-L174`) | Kết quả |
|---|---|---|---|
| `calendar` (`2026-06-23`, `ALL_PORTO`, `2026-06`) | `total_calendar_days=6572`, `available_days=1987`, `calendar_available_rate_pct=30.23` | `expected = 1987 / 6572 * 100 = 30.234327%`; `abs(30.234327 - 30.23) = 0.004327 <= 0.011` | Đạt chuẩn |
| `calendar` (`2026-06-23`, `ALL_PORTO`, `2027-07`) | `total_calendar_days=30`, `available_days=6`, `calendar_available_rate_pct=20.0` | `expected = 6 / 30 * 100 = 20.000000%`; `abs(20.0 - 20.0) = 0.0 <= 0.011` | Đạt chuẩn |
| `area` (`2025-12-25`, `ALL_PORTO`) | `median_price_eur=NaN`, `low_price_listing_share_pct=NaN`, `valid_price_count=0` | Không âm, không vô hạn; ghi `LOGGER.warning` 27 giá trị thiếu cho 3 mốc cũ (`L166-167`), giữ nguyên `NaN` | Đạt chuẩn (không điền 0) |

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao hàm `load_data` lại chọn mức dung sai là `0.011` điểm phần trăm ở dòng 173 khi kiểm tra cột `calendar_available_rate_pct`?
- **Đáp án:** Dung sai `0.011` điểm phần trăm được thiết kế để chấp nhận sai số làm tròn thông thường đến 2 chữ số thập phân của máy tính (ví dụ 1/3 = 33.33% lệch với 33.3333% là 0.0033%), nhưng sẽ lập tức kích hoạt lỗi nếu phát hiện sai lệch thực sự lớn hơn 0.01 điểm phần trăm do lỗi công thức tính toán.
- **Câu hỏi:** Nếu trong file CSV có một giá trị bị trống, tại sao hàm không dùng `fillna(0)` mà lại giữ nguyên `NaN`?
- **Đáp án:** Trong khoa học dữ liệu, `NaN` biểu thị trạng thái "Khuyết thông tin / Chưa thu thập được", còn số `0` là một giá trị đo lường thực tế (ví dụ: giá thuê bằng 0 EUR hoặc tỷ lệ đánh giá bằng 0%). Nếu tự tiện điền số 0 vào chỗ trống sẽ làm sai lệch nghiêm trọng các phép tính trung vị, trung bình và biến một khu vực chưa khảo sát thành một khu vực có dịch vụ kém nhất.

---

## 5. Hàm `save_figure` (L178-L196)

### Chữ ký và Vai trò (L178-L196)
- **Chữ ký:** `save_figure(fig, output_dir: Path, filename: str, note: str) -> Path`
- **Vai trò:** Xuất đối tượng `Figure` thành file ảnh PNG trên đĩa, tự động tạo thư mục chứa nếu chưa có, đóng gói chú thích giới hạn phân tích nghiệp vụ vào chân trang (footer), tự động bẻ dòng chú thích dựa theo chiều rộng thực tế của hình, căn chỉnh bố cục `tight_layout` chống tràn viền và giải phóng bộ nhớ đồ họa (`plt.close(fig)`).
- **Tham số:**
  * `fig` (`matplotlib.figure.Figure`): Khung hình đồ họa cần xuất.
  * `output_dir` (`Path`): Thư mục lưu ảnh (mặc định là `figures/`).
  * `filename` (`str`): Tên file ảnh cần lưu (ví dụ: `fig01_1_price_overview.png`).
  * `note` (`str`): Ghi chú nghiệp vụ và giới hạn dữ liệu đặc thù của biểu đồ.
- **Đầu ra:** `Path`: Đường dẫn tới file ảnh vừa được ghi thành công trên đĩa.

### Mã nguồn thực tế (`src/viz.py:L178-L195`)

```python
178 | def save_figure(fig, output_dir: Path, filename: str, note: str) -> Path:
179 |     """Lưu ảnh và đóng hình; dành chỗ riêng cho giới hạn diễn giải."""
180 |     output_dir.mkdir(parents=True, exist_ok=True)
181 |     footer = f"Nguồn: Inside Airbnb, KPI sau QA - Mẫu phân tích {CITY_NAME}, không đại diện mặc nhiên toàn thành phố.\n" + note
182 |     footer = "\n".join(textwrap.fill(line, width=int(fig.get_figwidth() * 12))
183 |                        for line in footer.splitlines())
184 |     bottom = (len(footer.splitlines()) * 11 + 16) / (fig.get_figheight() * 72)
185 |     fig.text(0.02, 0.02, footer,
186 |              fontsize=9, va="bottom")
187 |     if fig._suptitle is not None:
188 |         title = textwrap.fill(fig._suptitle.get_text(), width=int(fig.get_figwidth() * 9))
189 |         fig._suptitle.set_text(title)
190 |     fig.tight_layout(rect=(0, bottom, 1, 0.92))
191 |     path = output_dir / filename
192 |     fig.savefig(path, dpi=220, facecolor="white")
193 |     plt.close(fig)
194 |     LOGGER.info("Đã lưu %s", path)
195 |     return path
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L178-L179 | Khai báo hàm và chuỗi tài liệu: Lưu ảnh và đóng hình; dành chỗ riêng cho giới hạn diễn giải. | Định nghĩa chữ ký hàm. | Nhấn mạnh trách nhiệm khoa học: mỗi biểu đồ phải đi kèm lời cảnh báo giới hạn dữ liệu. |
| L180 | Tạo thư mục đầu ra nếu chưa tồn tại: `output_dir.mkdir(parents=True, exist_ok=True)`. | Tạo thư mục trên đĩa nếu thiếu. | Tránh lỗi `FileNotFoundError` khi hệ thống chưa kịp tạo sẵn thư mục `figures/`. |
| L181 | Khởi tạo nội dung chân trang (footer) chuẩn hóa: Ghi rõ nguồn Inside Airbnb, mẫu phân tích Porto và ghép thêm `note` riêng. | `footer` lưu toàn bộ văn bản chú thích chân trang. | Đảm bảo tính minh bạch về nguồn gốc dữ liệu trên từng hình ảnh xuất bản. |
| L182-L183 | Tự động bẻ dòng văn bản footer dựa vào chiều rộng của hình: dùng `textwrap.fill` với độ rộng `fig.get_figwidth() * 12`. | Chuỗi `footer` được chèn các dấu xuống dòng hợp lý. | Tránh tình trạng dòng chú thích quá dài bị chạy tràn ra ngoài mép ảnh hoặc bị cắt cụt. |
| L184 | Tính toán tọa độ lề đáy `bottom` dành riêng cho footer: dựa trên số dòng của chú thích và chiều cao hình `fig.get_figheight() * 72`. | `bottom` là tỷ lệ tọa độ từ 0.0 đến 1.0. | Xác định chính xác khoảng trống cần thiết ở đáy ảnh để footer không đè lên trục biểu đồ. |
| L185-L186 | In văn bản footer lên góc dưới bên trái của `Figure`: `fig.text(0.02, 0.02, footer, fontsize=9, va="bottom")`. | Footer xuất hiện tại góc dưới hình vẽ. | Đặt chú thích vào vị trí tiêu chuẩn để người đọc dễ dàng theo dõi. |
| L187-L189 | Nếu hình có tiêu đề tổng (`suptitle`), tự động bẻ dòng tiêu đề bằng `textwrap.fill(..., width=fig.get_figwidth() * 9)`. | Tiêu đề tổng được định dạng gọn gàng. | Tránh tình trạng tiêu đề phân tích quá dài bị tràn khỏi mép ảnh. |
| L190 | Căn chỉnh bố cục biểu đồ: `fig.tight_layout(rect=(0, bottom, 1, 0.92))`. | Toàn bộ các Axes con được co giãn vừa vặn trong khoảng từ `bottom` đến `0.92`. | Chừa 8% trên cùng cho tiêu đề và khoảng `bottom` ở đáy cho chú thích, các trục không bị đè lên nhau. |
| L191 | Xác định đường dẫn file đích: `path = output_dir / filename`. | `path` là đối tượng đường dẫn file ảnh. | Chuẩn bị địa chỉ ghi file. |
| L192 | Ghi ảnh xuống đĩa: `fig.savefig(path, dpi=220, facecolor="white")`. | File PNG được tạo trên đĩa với độ phân giải 220 DPI. | 220 DPI đảm bảo độ sắc nét cao khi chèn vào báo cáo PDF và in ấn. |
| L193 | Giải phóng bộ nhớ đồ họa: `plt.close(fig)`. | Xóa đối tượng `Figure` khỏi RAM. | Tránh tràn bộ nhớ RAM (memory leak) khi hệ thống vẽ liên tục 12 biểu đồ có độ phân giải cao. |
| L194-L195 | Ghi nhật ký thông báo thành công và trả về đường dẫn: `LOGGER.info(...)`, `return path`. | In thông điệp và trả về kết quả. | Cung cấp dấu vết vận hành (audit trail) cho người quản lý pipeline. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao phải gọi `plt.close(fig)` sau khi lưu ảnh ở dòng 193? Nếu bỏ qua lệnh này thì chương trình bị ảnh hưởng gì?
- **Đáp án:** `matplotlib` duy trì tất cả các đối tượng Figure đã tạo trong bộ nhớ RAM cho đến khi được yêu cầu đóng một cách tường minh. Nếu vẽ 12 biểu đồ độ nét cao mà không gọi `plt.close(fig)`, chương trình sẽ bị chiếm dụng RAM tăng dần, gây hiện tượng rò rỉ bộ nhớ (memory leak) và làm chậm hoặc treo đứng tiến trình.
- **Câu hỏi:** Thông số `rect=(0, bottom, 1, 0.92)` trong `fig.tight_layout()` có ý nghĩa gì?
- **Đáp án:** Tham số `rect` xác định hình chữ nhật tọa độ tương đối `[left, bottom, right, top]` mà các đồ thị con được phép co giãn bên trong đó. Ở đây ta giới hạn đỉnh ở `0.92` (dành 8% trên cùng cho `suptitle`) và đáy ở `bottom` (dành khoảng trống tính toán động cho chú thích footer), giúp tiêu đề và chú thích không bao giờ bị đè lấn lên biểu đồ.

---

## 6. Hàm `unavailable` (L198-L202)

### Chữ ký và Vai trò (L198-L202)
- **Chữ ký:** `unavailable(ax, message="Không đủ dữ liệu hợp lệ")`
- **Vai trò:** Xử lý tình huống ô đồ thị hoặc khung biểu đồ không có dữ liệu thực tế (toàn bộ là `NaN` hoặc bảng rỗng). Thay vì để đồ thị trắng trơn hoặc vẽ mốc 0 gây hiểu nhầm, hàm sẽ ẩn toàn bộ các vạch trục tọa độ và in dòng thông báo trang nhã ở chính giữa tâm ô.
- **Tham số:**
  * `ax` (`matplotlib.axes.Axes`): Ô tọa độ cần xử lý.
  * `message` (`str`, mặc định `"Không đủ dữ liệu hợp lệ"`): Chuỗi thông điệp hiển thị cho người đọc.
- **Đầu ra:** `None`.

### Mã nguồn thực tế (`src/viz.py:L198-L201`)

```python
198 | def unavailable(ax, message="Không đủ dữ liệu hợp lệ"):
199 |     """Ghi rõ trạng thái thiếu dữ liệu thay vì vẽ giá trị 0."""
200 |     ax.text(0.5, 0.5, message, ha="center", va="center", transform=ax.transAxes)
201 |     ax.set_axis_off()
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L198-L199 | Khai báo hàm và chuỗi tài liệu: Ghi rõ trạng thái thiếu dữ liệu thay vì vẽ giá trị 0. | Định nghĩa chữ ký hàm. | Nhấn mạnh nguyên tắc trung thực của trực quan hóa dữ liệu. |
| L200 | In dòng thông báo ở tâm hệ trục: `ax.text(0.5, 0.5, message, ha="center", va="center", transform=ax.transAxes)`. | Chữ xuất hiện chính giữa ô đồ thị. | `transform=ax.transAxes` dùng hệ tọa độ tương đối (0 đến 1), đảm bảo chữ luôn nằm đúng tâm bất kể kích thước trục. |
| L201 | Ẩn toàn bộ các vạch trục tọa độ và khung viền: `ax.set_axis_off()`. | Xóa bỏ trục X, trục Y, các vạch chia và viền khung. | Giúp ô biểu đồ gọn gàng, nhìn giống một thông báo trạng thái rõ ràng thay vì một đồ thị bị lỗi kỹ thuật. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Tại sao phải dùng `transform=ax.transAxes` trong lệnh `ax.text` ở dòng 200?
- **Đáp án:** Tọa độ trục mặc định là tọa độ dữ liệu (data coordinates). Khi không có dữ liệu, trục có thể ở thang đo bất kỳ hoặc chưa được khởi tạo. Dùng `ax.transAxes` giúp chuyển sang hệ tọa độ tỉ lệ của ô vẽ (0,0 là góc trái dưới, 1,1 là góc phải trên), do đó tọa độ `(0.5, 0.5)` luôn luôn là tâm chính giữa của ô đồ thị.

---

## 7. Hàm `room_panels` (L204-L260)

### Chữ ký và Vai trò (L204-L260)
- **Chữ ký:** `room_panels(frame, metric, title, output_dir, filename, note, price_only=False, area_order=None)`
- **Vai trò:** Khung tạo lưới biểu đồ thanh ngang đa ô (multi-panel bar chart) rất mạnh mẽ và linh hoạt:
  * Tự động chia lưới các ô đồ thị dựa theo số lượng mốc snapshot thực tế có trong dữ liệu (tối đa 2 cột mỗi hàng).
  * Tại mỗi snapshot và mỗi khu vực, vẽ hai thanh ngang song song sát nhau đại diện cho hai loại phòng (Nguyên căn màu xanh và Phòng riêng màu cam).
  * Tự động căn chỉnh độ rộng thanh ngang (`width = 0.8 / len(room_types)`), độ lệch vị trí để các thanh không đè lấn lên nhau.
  * Hiển thị nhãn số liệu linh hoạt theo từng loại chỉ số: giá thuê kèm cỡ mẫu `(n=...)`, hoặc tỷ lệ phần trăm có nhãn N/A nếu khuyết số liệu.
  * Đồng bộ chung một thang đo trục hoành giữa tất cả các mốc snapshot để người đọc dễ dàng so sánh trực quan.
- **Tham số:**
  * `frame` (`pd.DataFrame`): Dữ liệu phòng từ bảng `room` (`kpi_by_room_type_and_snapshot.csv`).
  * `metric` (`str`): Tên cột chỉ số cần vẽ (ví dụ: `median_price_eur`, `low_price_listing_share_pct`, `unrated_listing_share_pct`).
  * `title` (`str`): Tiêu đề chính của toàn bộ bức tranh.
  * `output_dir` (`Path`): Thư mục lưu ảnh.
  * `filename` (`str`): Tên file ảnh PNG xuất ra.
  * `note` (`str`): Ghi chú nghiệp vụ chân trang.
  * `price_only` (`bool`, mặc định `False`): Nếu `True` thì chỉ lọc đúng duy nhất mốc ngày giá chuẩn `PRICE_DATE`.
  * `area_order` (`list`, tùy chọn): Danh sách thứ tự sắp xếp các khu vực ưu tiên (ví dụ: giữ đúng thứ tự sắp xếp theo tỷ lệ của một biểu đồ khác).
- **Đầu ra:** `Path`: Đường dẫn tới file ảnh đã lưu qua hàm `save_figure`.

### Mã nguồn thực tế (`src/viz.py:L204-L259`)

```python
204 | def room_panels(frame, metric, title, output_dir, filename, note, price_only=False, area_order=None):
205 |     """Vẽ cùng một chỉ số theo vùng/loại phòng, tách ô theo snapshot."""
206 |     data = frame[frame["analysis_area"] != TOTAL].copy()
207 |     if price_only:
208 |         data = data[data["snapshot_date"] == pd.Timestamp(PRICE_DATE)]
209 |     dates = sorted(data["snapshot_date"].unique())
210 |     columns = min(2, max(1, len(dates)))
211 |     rows = max(1, (len(dates) + columns - 1) // columns)
212 |     fig, axes = plt.subplots(rows, columns, figsize=(10 * columns, 6 * rows), squeeze=False)
213 |     fig.suptitle(title, fontsize=15)
214 |     if not dates:
215 |         unavailable(axes[0, 0], "Không có dữ liệu tại mốc giá quy định: " + PRICE_DATE)
216 |     areas = sorted(data["analysis_area"].unique())
217 |     if area_order is not None:
218 |         areas = [area for area in area_order if area in areas] + [area for area in areas if area not in area_order]
219 |     room_types = sorted(data["room_type"].unique())
220 |     colors = {room: ROOM_COLORS.get(room, CONTEXT) for room in room_types}
221 |     maximum = data[metric].max()
222 |     limit = 100 if metric.endswith("_pct") else (maximum * 1.3 if pd.notna(maximum) and maximum > 0 else 1)
223 |     for ax, date in zip(axes.flat, dates):
224 |         subset = data[data["snapshot_date"] == date]
225 |         ax.set_title(pd.Timestamp(date).strftime("%d/%m/%Y"))
226 |         if subset[metric].notna().sum() == 0:
227 |             unavailable(ax)
228 |             continue
229 |         width = 0.8 / len(room_types)
230 |         for index, room in enumerate(room_types):
231 |             group = subset[subset["room_type"] == room].set_index("analysis_area").reindex(areas)
232 |             positions = [i - 0.4 + width / 2 + index * width for i in range(len(areas))]
233 |             ax.barh(positions, group[metric], height=width, color=colors[room], label=ROOM_LABELS.get(room, room))
234 |             for position, (_, row) in zip(positions, group.iterrows()):
235 |                 value = row[metric]
236 |                 if pd.isna(value):
237 |                     ax.text(1, position, "N/A", va="center", fontsize=8)
238 |                 elif metric == "median_price_eur":
239 |                     count = row["valid_price_count"]
240 |                     label = f"{value:.1f}" + (f" (n={int(count)})" if pd.notna(count) else "")
241 |                     ax.text(value + limit * 0.01, position, label, va="center", fontsize=8)
242 |                 elif metric in ("low_price_listing_share_pct", "unrated_listing_share_pct"):
243 |                     count = row["listing_count" if metric == "unrated_listing_share_pct" else "valid_price_count"]
244 |                     label = f"{value:.2f}%" + (f" (n={int(count)})" if pd.notna(count) else "")
245 |                     inside = value > 78
246 |                     ax.text(value - 1 if inside else value + 1, position, label,
247 |                             ha="right" if inside else "left", va="center", fontsize=8,
248 |                             color="white" if inside else "#222222")
249 |         ax.set_yticks(range(len(areas)), areas)
250 |         ax.invert_yaxis()
251 |         ax.set_xlim(0, limit)
252 |         ax.set_ylabel("Vùng phân tích")
253 |         ax.set_xlabel(f"{CURRENCY}/đêm" if metric == "median_price_eur" else "Tỷ lệ (%)")
254 |         if metric.endswith("_pct"):
255 |             ax.xaxis.set_major_formatter(PercentFormatter(100))
256 |         ax.legend(loc="lower right", fontsize=8)
257 |     for ax in list(axes.flat)[max(1, len(dates)):]:
258 |         ax.set_axis_off()
259 |     return save_figure(fig, output_dir, filename, note + "\nN/A: thiếu dữ liệu; cùng màu loại phòng và thang đo giữa các mốc.")
```

### Bảng giải thích từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L204-L205 | Khai báo hàm và chuỗi tài liệu: Vẽ cùng một chỉ số theo vùng/loại phòng, tách ô theo snapshot. | Định nghĩa chữ ký hàm. | Nhấn mạnh tính tổng quát của hàm dùng lại cho nhiều biểu đồ phân tổ loại phòng. |
| L206 | Loại bỏ dòng tổng toàn thành phố: `data = frame[frame["analysis_area"] != TOTAL].copy()`. | `data` chỉ giữ lại các khu vực thực tế (A01-A08) và sao chép ra vùng nhớ mới. | Dùng `.copy()` tránh sửa nhầm bảng gốc; không đưa toàn thành phố vào biểu đồ phân tổ chi tiết các vùng. |
| L207-L208 | Nếu `price_only=True`: chỉ giữ lại các dòng có `snapshot_date == Timestamp(PRICE_DATE)`. | `data` được lọc còn đúng 1 mốc thời gian. | Dùng cho fig01_2 và fig02_2 vì chỉ số giá chỉ được tính toán tại mốc khảo sát giá chuẩn. |
| L209 | Lấy danh sách các mốc snapshot duy nhất đã sắp xếp: `dates = sorted(data["snapshot_date"].unique())`. | `dates` là danh sách các mốc thời gian. | Làm cơ sở để phân bổ số lượng ô đồ thị trên hình. |
| L210-L211 | Tính toán số cột và số hàng của lưới đồ thị: số cột tối đa là 2; số hàng tính bằng công thức chia làm tròn lên `(len(dates) + columns - 1) // columns`. | `columns`, `rows` là số lượng trục tọa độ con. | Tự động thiết lập bố cục lưới đẹp mắt cho 1, 2 hoặc 4 snapshot. |
| L212 | Tạo lưới đồ thị: `fig, axes = plt.subplots(rows, columns, figsize=(10 * columns, 6 * rows), squeeze=False)`. | `fig` và mảng 2 chiều `axes` được khởi tạo. | `squeeze=False` bắt buộc `axes` luôn là mảng 2 chiều, giúp code truy cập đồng bộ mà không bị lỗi khi chỉ có 1 ô. |
| L213 | Thiết lập tiêu đề tổng cho bức tranh: `fig.suptitle(title, fontsize=15)`. | Tiêu đề tổng được in trên cùng. | Thông báo chủ đề và thông điệp chính của toàn bộ các ô con. |
| L214-L215 | Kiểm tra nếu danh sách `dates` rỗng: gọi `unavailable(axes[0, 0], ...)` thông báo không có dữ liệu tại mốc giá quy định. | Xử lý ngoại lệ không có dữ liệu. | Tránh làm sập chương trình khi lọc không ra dòng nào. |
| L216-L218 | Xác định danh sách khu vực: sắp xếp khu vực theo `area_order` nếu có truyền vào, còn lại xếp theo bảng chữ cái. | `areas` lưu thứ tự các khu vực trên trục tung. | Giúp đồng bộ thứ tự các khu vực giữa các biểu đồ bổ trợ (ví dụ fig02_2 theo đúng thứ tự của fig02_1). |
| L219-L220 | Lấy danh sách loại phòng và ánh xạ màu sắc từ `ROOM_COLORS`. | `room_types`, `colors` xác định nhãn và màu cho từng loại phòng. | Đảm bảo màu xanh cho Nguyên căn và màu cam cho Phòng riêng. |
| L221-L222 | Tính toán giới hạn trục hoành chung cho tất cả các ô: nếu cột tỷ lệ (`_pct`) thì lấy 100, nếu cột giá lấy `max * 1.3`. | `limit` là giá trị tối đa trên trục X của mỗi ô con. | Giữ nguyên thước đo (common scale) giữa các ô snapshot giúp người đọc so sánh biên độ thay đổi một cách trung thực. |
| L223-L224 | Duyệt đồng thời từng ô `ax` trên lưới và từng ngày `date` trong danh sách: lọc `subset` theo ngày đó. | `ax` là ô tọa độ con; `subset` là dữ liệu của snapshot đó. | Tiến hành vẽ từng ô đồ thị độc lập cho từng mốc thời gian. |
| L225 | Đặt tiêu đề cho ô con là ngày snapshot đã định dạng: `ax.set_title(date.strftime("%d/%m/%Y"))`. | Tiêu đề ô con hiển thị ngày tháng. | Giúp người xem nhận biết ngay đây là dữ liệu của đợt quét nào. |
| L226-L228 | Kiểm tra nếu toàn bộ giá trị của ô bị rỗng (`notna().sum() == 0`): gọi `unavailable(ax)` và bỏ qua vòng lặp. | Hiển thị thông báo thiếu dữ liệu trong ô đó. | Tránh lỗi đồ họa khi một snapshot thiếu hoàn toàn số liệu. |
| L229 | Tính độ rộng của mỗi thanh ngang: `width = 0.8 / len(room_types)`. | `width` là độ dày của thanh ngang. | Với 2 loại phòng, mỗi thanh rộng 0.4 để tổng độ rộng là 0.8 (chừa khoảng trống 0.2 giữa các vùng). |
| L230-L232 | Duyệt từng loại phòng: lọc `group`, đặt lại chỉ mục theo `areas`, tính độ lệch vị trí `positions` trên trục tung. | `positions` là tọa độ Y của các thanh bar của loại phòng đó. | Phép tính tọa độ lệch giúp hai thanh bar của hai loại phòng nằm kề sát nhau mà không đè chồng lên nhau. |
| L233 | Vẽ thanh bar cho từng loại phòng: `ax.barh(positions, group[metric], height=width, color=..., label=...)`. | Các thanh bar của loại phòng được vẽ lên `ax`. | Hiển thị trực quan số liệu của từng loại phòng tại từng vùng. |
| L234-L237 | Duyệt qua từng vị trí và giá trị: nếu là `NaN` thì in chữ `"N/A"` màu xam tại `x = 1`. | In chữ N/A đánh dấu vùng không có dữ liệu. | Minh bạch hóa tình trạng khuyết số liệu, không để trống gây nghi ngờ. |
| L238-L241 | Nếu là chỉ số giá tiền `median_price_eur`: in giá trị 1 chữ số thập phân kèm theo `(n=...)` cỡ mẫu hợp lệ. | In nhãn giá và cỡ mẫu bên phải thanh bar. | Cung cấp đầy đủ thông tin giá và độ tin cậy của mẫu thống kê. |
| L242-L248 | Nếu là chỉ số tỷ lệ phần trăm (`low_price_...` hoặc `unrated_...`): in nhãn tỷ lệ 2 chữ số kèm cỡ mẫu; nếu thanh vượt quá 78% thì đưa nhãn vào trong thân thanh bar với chữ trắng. | In nhãn tỷ lệ và tự động căn lề trong/ngoài. | Đảm bảo tính thẩm mỹ và không bao giờ bị tràn mép phải. |
| L249-L256 | Thiết lập nhãn trục Y bằng danh sách `areas`, đảo ngược trục Y, set giới hạn `(0, limit)`, thêm nhãn trục X, định dạng `%` nếu cần và thêm chú giải `legend`. | Hoàn thiện hệ trục tọa độ của ô con. | Tạo sự nhất quán, dễ hiểu và chuyên nghiệp cho mỗi biểu đồ thành phần. |
| L257-L258 | Duyệt qua các ô con dư thừa trên lưới (nếu số ô lưới lớn hơn số snapshot): gọi `ax.set_axis_off()`. | Ẩn các ô trống dư thừa trên lưới. | Tránh để lại các khung ô vuông trắng xóa làm xấu bố cục tổng thể. |
| L259 | Gọi hàm `save_figure` để xuất file ảnh ra đĩa kèm ghi chú chân trang và trả về đường dẫn file. | Xuất file ảnh và giải phóng bộ nhớ. | Hoàn tất chu trình vẽ và lưu ảnh an toàn. |

### Mẫu chạy thử trên dữ liệu thật (Input CSV -> Xử lý -> Output vẽ hình)

Lấy 2 dòng thật của vùng `A02` tại `2026-06-23` từ `kpi_by_room_type_and_snapshot.csv`:

| `analysis_area` | `room_type` | `median_price_eur` | `valid_price_count` | `low_price_listing_share_pct` |
|---|---|---|---|---|
| `A02` | `Entire home/apt` | `136.50` | `109` | `44.95` |
| `A02` | `Private room` | `93.50` | `8` | `12.50` |

- **Xử lý vị trí thanh (`L229-L232`):** Với 2 loại phòng (`width = 0.4`), tại chỉ mục vùng `i` của `A02`, thanh `Entire home/apt` vẽ tại `y = i - 0.2` (xanh `#0072B2`), thanh `Private room` vẽ tại `y = i + 0.2` (cam `#D55E00`).
- **Nhãn giá (`fig01_2`, `L238-L241`):** Định dạng `:.1f` kèm cỡ mẫu -> `"136.5 (n=109)"` và `"93.5 (n=8)"`.
- **Nhãn tỷ lệ (`fig02_2`, `L242-L248`):** Định dạng `:.2f%` -> `"44.95% (n=109)"` và `"12.50% (n=8)"`. Cả hai đều `<= 78` nên `inside = False` (đặt bên phải thanh với chữ `#222222`).

### Ví dụ Dry-run mini Trước -> Sau (giả định) cho `room_panels`

Giả sử bảng DataFrame đầu vào tại snapshot duy nhất `2026-06-23` cho 1 khu vực `A01` gồm 2 loại phòng:

```text
Bảng đầu vào frame (giả định):
| snapshot_date | analysis_area | room_type       | median_price_eur | valid_price_count |
|---------------|---------------|-----------------|------------------|-------------------|
| 2026-06-23    | A01           | Entire home/apt | 120.0            | 50                |
| 2026-06-23    | A01           | Private room    | 65.0             | 30                |
Tham số: metric = "median_price_eur", price_only = True
```

Quá trình xử lý tọa độ và vẽ hai thanh ngang sát nhau:
1. **Chia loại phòng:** `room_types = ["Entire home/apt", "Private room"]`, `len(room_types) = 2`.
2. **Độ rộng thanh ngang:** `width = 0.8 / 2 = 0.4`.
3. **Chỉ mục khu vực A01:** `i = 0`.
4. **Tính tọa độ y cho từng loại phòng:**
   - Với `Entire home/apt` (`index = 0`): `position = 0 - 0.4 + 0.4 / 2 + 0 * 0.4 = -0.2`.
     Vẽ thanh bar tại tọa độ `y = -0.2`, độ rộng `0.4`, độ dài `x = 120.0`, màu xanh `HIGHLIGHT`.
     In nhãn tại `x = 120 + limit * 0.01`: `"120.0 (n=50)"`.
   - Với `Private room` (`index = 1`): `position = 0 - 0.4 + 0.4 / 2 + 1 * 0.4 = +0.2`.
     Vẽ thanh bar tại tọa độ `y = +0.2`, độ rộng `0.4`, độ dài `x = 65.0`, màu cam `CONTRAST`.
     In nhãn tại `x = 65 + limit * 0.01`: `"65.0 (n=30)"`.
5. **Thiết lập trục tung:** Vạch `yticks` đặt tại `y = 0` với nhãn `"A01"`. Hai thanh nằm đối xứng qua mốc 0 (-0.2 và +0.2).

```text
Kết quả trực quan hóa trên ô đồ thị (giả định):
Trục Y:
       +--------------------------------------------------------+
       | [Nguyên căn]  |========================= 120.0 (n=50)  | (màu xanh, y = -0.2)
 [A01] |                                                        | (vạch ngăn y = 0)
       | [Phòng riêng] |============== 65.0 (n=30)              | (màu cam,  y = +0.2)
       +--------------------------------------------------------+
       0                                                        limit (EUR/đêm)
```

### Bẫy vấn đáp cho người mới
- **Câu hỏi:** Trong hàm `room_panels`, công thức tính `positions = [i - 0.4 + width / 2 + index * width for i in range(len(areas))]` ở dòng 232 hoạt động như thế nào để hai thanh không bị chồng lên nhau?
- **Đáp án:** Mỗi khu vực `i` chiếm một khoảng không gian có tâm là `i`. Công thức này lùi về mép trái một khoảng `0.4`, sau đó cộng thêm nửa độ rộng `width/2` và độ lệch theo loại phòng `index * width`. Nhờ đó, nếu có 2 loại phòng với `width = 0.4`, thanh đầu tiên sẽ có tâm tại `i - 0.2` và thanh thứ hai có tâm tại `i + 0.2`, nằm kề khít nhau rất đẹp mắt và không bị đè lên nhau.
- **Câu hỏi:** Tại sao biến `limit` lại được tính chung một lần ở dòng 222 cho tất cả các ô snapshot thay vì tính riêng `limit` cho từng ô con?
- **Đáp án:** Nếu mỗi ô snapshot tự tính `limit` riêng, trục hoành của các ô sẽ có thước đo khác nhau (ví dụ một ô max là 100 EUR, ô khác max là 300 EUR). Khi đó, hai thanh có độ dài bằng nhau trên hình lại mang giá trị thực tế khác nhau, gây ảo giác thị giác cho người xem và không thể so sánh xu hướng giữa các đợt khảo sát. Tính `limit` chung đảm bảo tính nhất quán của thước đo trên toàn bộ biểu đồ.
