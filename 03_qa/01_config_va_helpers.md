<!-- covers: qa.py L1-L180 -->
# GIẢI PHẪU QA PHẦN 01: HẰNG SỐ, CẤU HÌNH VÀ BỘ HÀM TIỆN ÍCH CỐT LÕI (L1-L180)

## MỤC ĐÍCH VÀ PHẠM VI TÀI LIỆU
Tài liệu này mổ xẻ chi tiết từ dòng 1 đến dòng 180 của tệp `src/qa.py`, bao gồm hệ thống từ điển 29 quy tắc kiểm toán (`RULES`), hàm kiểm tra tính hợp lệ của cấu hình YAML (`load_config`), và bộ 10 hàm tiện ích cơ bản phục vụ xử lý chuỗi, làm sạch giá tiền, định dạng ngày giờ, phát hiện giá trị ngoại lai và chuẩn hóa dữ liệu.

---

## 1. Khai báo Thư viện, Hằng số Hệ thống và Bộ 29 Quy tắc RULES (L1-L51)
- **Chữ ký và Vai trò (L1-L51)**: Khai báo các thư viện quan trọng (`pandas`, `re`, `html`, `yaml`, `argparse`, `pathlib`) và khởi tạo bộ quy tắc kiểm toán `RULES` cho 4 đối tượng (`listings`, `calendar`, `reviews`, `cross_snapshot`).
- **Mã nguồn thực tế (`src/qa.py` L1-L51)**:

```python
  1 | from pathlib import Path
  2 | from typing import Any , Mapping
  3 | import argparse
  4 | import yaml
  5 | import pandas as pd
  6 | import re
  7 | import html
  8 | 
  9 | PROJECT_ROOT = Path(__file__).resolve().parents[1]
 10 | DATASETS = {"listings" , "reviews" , "calendar"}
 11 | ROOM_TYPES = {"Entire home/apt" , "Private room" , "Shared room", "Hotel room"}
 12 | 
 13 | RULES = {
 14 |     "listings": {
 15 |         "missing_listing_id": ("Missing or invalid listing ID", "Cannot identify or join listing", "Flag"),
 16 |         "missing_price": ("Price is null or blank", "Price unavailable", "Set price to NaN"),
 17 |         "invalid_price": ("Price cannot be parsed", "Invalid price text", "Set price to NaN"),
 18 |         "invalid_price_domain": ("Price <= 0", "Price must be positive", "Set price to NaN"),
 19 |         "price_outlier": ("Price > Q3 + 1.5 IQR", "Unusually high price", "Flag"),
 20 |         "invalid_min_nights": ("Minimum nights negative or not numeric", "Invalid minimum stay", "Set to NaN"),
 21 |         "inconsistent_nights": ("Minimum nights > maximum nights", "Inconsistent stay limits", "Set both to NaN"),
 22 |         "suspicious_min_nights": ("Minimum nights exceeds QA cap", "Unusually restrictive minimum stay", "Flag"),
 23 |         "invalid_rating": ("Rating outside configured range", "Invalid rating", "Set rating to NaN"),
 24 |         "missing_rating_with_reviews": ("Reviews exist but rating missing", "Rating inconsistency", "Flag"),
 25 |         "invalid_availability": ("Availability outside 0..365 or not numeric", "Invalid availability", "Set to NaN"),
 26 |         "missing_availability": ("Availability missing", "Availability unavailable", "Set to NaN"),
 27 |         "duplicate_listing_key": ("Normalized listing ID appears more than once", "Duplicate primary key", "Flag; remove exact duplicate only"),
 28 |         "invalid_room_types": ("Room type not recognized", "Unrecognized room type", "Flag"),
 29 |     },
 30 |     "calendar": {
 31 |         "missing_listing_id": ("Missing or invalid listing ID", "Calendar row cannot reference listing", "Flag"),
 32 |         "missing_calendar_price": ("Price missing", "Calendar price unavailable", "Set price to NaN"),
 33 |         "invalid_calendar_price": ("Price invalid or <= 0", "Invalid calendar price", "Set price to NaN"),
 34 |         "invalid_calendar_availability": ("Available not t/f", "Invalid availability flag", "Set available to NA"),
 35 |         "missing_calendar_date": ("Date missing", "Cannot identify calendar day", "Drop row"),
 36 |         "invalid_calendar_date": ("Date cannot be parsed", "Invalid calendar day", "Drop row"),
 37 |         "duplicate_calendar_keys": ("Repeated normalized listing ID and date", "Duplicate calendar key", "Flag; remove exact duplicate only"),
 38 |     },
 39 |     "reviews": {
 40 |         "missing_review_date": ("Date missing", "Review date unavailable", "Flag"),
 41 |         "invalid_review_date": ("Date invalid", "Invalid review date", "Flag"),
 42 |         "missing_review_text": ("Comments blank or missing", "Review text unavailable", "Flag"),
 43 |         "invalid_review_id": ("Review ID missing or invalid", "Cannot identify review", "Flag"),
 44 |         "missing_listing_id": ("Listing ID missing or invalid", "Cannot link review to listing", "Flag"),
 45 |         "duplicate_review_keys": ("Normalized review ID repeated", "Duplicate review primary key", "Flag; remove exact duplicate only"),
 46 |     },
 47 |     "cross_snapshot": {
 48 |         "repeated_review_id_cross_snapshot": ("Review ID occurs in multiple snapshots", "Review recurs across snapshots", "Flag, expected for repeated snapshots"),
 49 |         "conflicting_identity_cross_snapshot": ("Same review ID has differing listing or date", "Inconsistent review identity across snapshots", "Flag"),
 50 |     },
 51 | }
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L1-L7 | Import các thư viện `Path`, `Any`, `Mapping`, `argparse`, `yaml`, `pandas as pd`, `re`, `html`. | Nạp các thư viện vào bộ nhớ tiến trình. | Thiếu các thư viện này sẽ gây `NameError` khi gọi regex, đọc yaml hoặc xử lý bảng pandas. |
| L9 | `PROJECT_ROOT = Path(__file__).resolve().parents[1]` | Xác định thư mục gốc dự án: `PROJECT_ROOT`. | Giúp mọi đường dẫn đọc tệp đều được cố định từ thư mục gốc, tránh chạy sai khi đứng ở thư mục khác. |
| L10 | `DATASETS = {"listings", "reviews", "calendar"}` | Set chứa tên 3 tập dữ liệu cần kiểm toán. | Sử dụng kiểu set để thực hiện kiểm tra thành viên (`in`) với độ phức tạp O(1). |
| L11 | `ROOM_TYPES = {"Entire home/apt", "Private room", "Shared room", "Hotel room"}` | Set chứa 4 loại phòng hợp lệ trên Airbnb. | Quy chuẩn danh sách phòng để phát hiện các loại phòng bất thường hoặc gõ sai chính tả. |
| L13-L51 | Khởi tạo từ điển `RULES` chứa 29 quy tắc kiểm toán chia thành 4 nhóm. Mỗi quy tắc có bộ 3 giá trị: `(condition, reason, action)`. | Biến từ điển `RULES` cố định. | Đóng vai trò là "Sổ tay quy tắc" tập trung, giúp sinh báo cáo `reports/qa_report.csv` đồng nhất. |

- **Phân rã 29 Quy tắc trong `RULES`**:
  - **Nhóm `listings` (14 quy tắc)**:
    1. `missing_listing_id`: ID bị khuyết thiếu hoặc sai định dạng.
    2. `missing_price`: Giá bị null hoặc rỗng.
    3. `invalid_price`: Không thể phân giải chuỗi giá về dạng số.
    4. `invalid_price_domain`: Giá <= 0 (giá phòng phải là số dương).
    5. `price_outlier`: Giá phòng vượt ngưỡng Q3 + 1.5 * IQR.
    6. `invalid_min_nights`: Số đêm tối thiểu bị âm hoặc không phải số.
    7. `inconsistent_nights`: Số đêm tối thiểu lớn hơn số đêm tối đa.
    8. `suspicious_min_nights`: Số đêm tối thiểu vượt trần quy định (365 đêm).
    9. `invalid_rating`: Điểm đánh giá nằm ngoài thang 1.0 đến 5.0.
    10. `missing_rating_with_reviews`: Có lượt đánh giá nhưng cột điểm rating lại để trống.
    11. `invalid_availability`: Số ngày trong năm ngoài khoảng 0 đến 365.
    12. `missing_availability`: Số ngày trong năm bị thiếu.
    13. `duplicate_listing_key`: ID căn hộ bị lặp lại trong cùng một snapshot.
    14. `invalid_room_types`: Loại phòng không nằm trong 4 loại phòng tiêu chuẩn.
  - **Nhóm `calendar` (7 quy tắc)**:
    15. `missing_listing_id`: Dòng lịch không có ID căn hộ để liên kết.
    16. `missing_calendar_price`: Giá trên lịch bị thiếu.
    17. `invalid_calendar_price`: Giá trên lịch <= 0 hoặc không hợp lệ.
    18. `invalid_calendar_availability`: Tình trạng sẵn sàng không phải 't' hoặc 'f'.
    19. `missing_calendar_date`: Ngày trên lịch bị rỗng.
    20. `invalid_calendar_date`: Chuỗi ngày trên lịch sai định dạng YYYY-MM-DD.
    21. `duplicate_calendar_keys`: Trùng lặp cặp khóa (listing_id, date).
  - **Nhóm `reviews` (6 quy tắc)**:
    22. `missing_review_date`: Ngày đánh giá bị để trống.
    23. `invalid_review_date`: Ngày đánh giá sai định dạng.
    24. `missing_review_text`: Nội dung nhận xét bị để trống hoặc rỗng.
    25. `invalid_review_id`: ID đánh giá không hợp lệ.
    26. `missing_listing_id`: Không có ID căn hộ để gắn đánh giá vào phòng.
    27. `duplicate_review_keys`: Trùng lặp ID đánh giá trong cùng snapshot.
  - **Nhóm `cross_snapshot` (2 quy tắc xuyên snapshot)**:
    28. `repeated_review_id_cross_snapshot`: Review ID xuất hiện lặp lại ở nhiều snapshot khác nhau (hiện tượng bình thường vì dữ liệu tích lũy).
    29. `conflicting_identity_cross_snapshot`: Cùng một Review ID nhưng ở các snapshot khác nhau lại khác nhau về Listing ID hoặc Date (xung đột định danh nghiêm trọng).

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao cần khai báo rõ 3 thành phần `(condition, reason, action)` trong từng quy tắc `RULES`?
    *Đáp án*: Để khi ghi báo cáo kiểm toán ra `reports/qa_report.csv`, mọi vi phạm đều có giải thích đầy đủ về mặt nghiệp vụ: điều kiện vi phạm là gì, lý do kỹ thuật, và hệ thống đã thực hiện hành động xử lý gì (gắn cờ, set NaN, hay xóa dòng).

---

## 2. Hàm `load_config` (L53-L92)
- **Chữ ký và Vai trò (L53-L92)**: `def load_config(config_path : Path) -> dict[str , Any]`: Đọc và kiểm tra tính hợp lệ chặt chẽ của các thiết lập trong khối `qa` của tệp `porto.yaml`.
- **Mã nguồn thực tế (`src/qa.py` L53-L92)**:

```python
 53 | def load_config(config_path : Path) -> dict[str , Any]:
 54 |     with config_path.open(encoding = "utf-8") as config_file:
 55 |         config = yaml.safe_load(config_file)
 56 |     
 57 |     if not isinstance(config  , dict) or not config :
 58 |         raise ValueError("Config must be a non-empty mapping.")
 59 |         
 60 |     if "qa" not in config.keys():
 61 |         raise ValueError("Config must contain QA statistics")
 62 |     
 63 |     if "snapshots" not in config or not config["snapshots"]:
 64 |         raise ValueError("Config must contain a non-empty snapshots list")
 65 |     
 66 |     if "datacode" not in config:
 67 |         raise ValueError("Config files must have datacode for filtering Listing IDs")
 68 |     
 69 |     qa = config["qa"]
 70 |     if not qa or not isinstance(qa , dict):
 71 |         raise ValueError("QA config cannot be empty.")
 72 |     
 73 |     missing = {"min_nights_cap" , "dedupe_keys"} - qa.keys()
 74 |     if missing:
 75 |         raise ValueError(f"Config is missing required keys in QA: {chr(44).join(sorted(missing))}")
 76 |     
 77 |     if "max_score_rating" in config and "min_score_rating" in config :
 78 |         if qa["max_score_rating"] < qa["min_score_rating"]:
 79 |             raise ValueError("Minimum rating cannot exceed maximum rating")
 80 |         if not all( isinstance(x, (int, float))
 81 |         for x in (qa["max_score_rating"], qa["min_score_rating"])):
 82 |             raise TypeError("Rating thresholds must be numeric")
 83 | 
 84 |     cap = qa.get("min_nights_cap")
 85 |     if not isinstance(cap , int) or not cap or cap <=0:
 86 |         raise ValueError("Minimum nights must be positive")
 87 |     
 88 |     keys = qa["dedupe_keys"]
 89 |     if not isinstance(keys , list) or not keys or not all(isinstance(x , str) for x in keys):
 90 |         raise ValueError("Dedupe_keys must be a nonempty list of column names")
 91 |     
 92 |     return config
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L53 | Định nghĩa hàm `load_config` nhận `config_path: Path`. | Khởi tạo khung thực thi của hàm. | Ràng buộc kiểu giúp trình biên dịch kiểm tra đường dẫn. |
| L54-L55 | Mở tệp bằng UTF-8 và đọc bằng `yaml.safe_load(config_file)`. | Biến `config` chứa dữ liệu cấu hình. | `safe_load` tránh lỗ hổng thực thi mã độc khi đọc tệp yaml. |
| L57-L58 | Kiểm tra `not isinstance(config, dict) or not config`. | Báo lỗi `ValueError` nếu tệp rỗng. | Ngăn chương trình chạy trên tệp cấu hình trống rỗng. |
| L60-L61 | Kiểm tra khóa `"qa"` trong `config`. | Báo lỗi `ValueError` nếu thiếu khối cấu hình QA. | Module QA bắt buộc phải có các thiết lập kiểm toán riêng. |
| L63-L64 | Kiểm tra khóa `"snapshots"` và danh sách phải không rỗng. | Báo lỗi nếu không có snapshot nào. | Pipeline cần ít nhất một mốc thời gian để thực hiện QA. |
| L66-L67 | Kiểm tra khóa `"datacode"` trong `config`. | Báo lỗi nếu thiếu mã định danh nhóm. | Bắt buộc có `datacode` để lọc đúng 1.000 listing từ tệp tổng khóa nếu dùng cơ chế Phân giải kép. |
| L69-L71 | Trích xuất `qa = config["qa"]` và kiểm tra là từ điển không rỗng. | Biến `qa` lưu từ điển con. | Ngăn ngừa lỗi truy cập thuộc tính nếu khối `qa` bị để trống. |
| L73-L75 | Tìm các khóa bắt buộc bị thiếu: `{"min_nights_cap", "dedupe_keys"} - qa.keys()`. | Biến `missing` chứa set các khóa thiếu. | Phép trừ tập hợp xác định chính xác tham số thiếu để báo lỗi. |
| L77-L83 | Ý định kiểm tra ngưỡng điểm đánh giá: `max_score_rating` không được nhỏ hơn `min_score_rating` và cả hai phải là số. **Lưu ý bug ở L77**: code kiểm tra `in config` (cấp gốc) thay vì `in qa`, trong khi `configs/porto.yaml` đặt hai khóa này trong khối `qa:`. | Khi chạy với `porto.yaml`, điều kiện L77 luôn `False` nên nhánh L78-L82 bị bỏ qua (nếu đặt đúng `in qa` sẽ ném `ValueError`/`TypeError` khi sai ngưỡng). | Đảm bảo thang điểm đánh giá hợp lý về mặt logic toán học (1.0 đến 5.0); cần lưu ý bug L77 này khi vấn đáp về `load_config`. |
| L84-L86 | Kiểm tra `cap = qa.get("min_nights_cap")` phải là số nguyên dương. | Ném lỗi nếu `cap` không hợp lệ. | Giới hạn số đêm tối thiểu phải là số nguyên dương (> 0). |
| L88-L90 | Kiểm tra `keys = qa["dedupe_keys"]` phải là danh sách chuỗi tên cột không rỗng. | Ném lỗi nếu khóa dedupe không hợp lệ. | Đảm bảo có danh sách cột để Pandas gọi `duplicated(subset=keys)`. |
| L92 | Trả về từ điển `config` hợp lệ. | Trả về `config` hoàn chỉnh. | Cung cấp dữ liệu cấu hình đã được xác thực cho toàn bộ script QA. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao `load_config` trong `qa.py` lại kiểm tra thêm `datacode` và `dedupe_keys`, trong khi `load_config` của `download.py` thì không?
    *Đáp án*: Vì `download.py` chỉ cần thông tin mạng (`data_root`, `snapshots`) để tải tệp, còn `qa.py` cần `datacode` để lọc tập con phân công của nhóm và `dedupe_keys` để chạy thuật toán khử trùng lặp trên tập dữ liệu listings.
  - *Câu hỏi 2*: Trong `qa.py:L77`, nếu người dùng cấu hình `min_score_rating: 6.0` và `max_score_rating: 5.0` bên trong khối `qa:` của `porto.yaml` thì `load_config` có bắt được lỗi ngay không?
    *Đáp án*: Không! Đây là một bug nhỏ tại `qa.py:L77`: code viết `if "max_score_rating" in config and "min_score_rating" in config:` (kiểm tra trên top-level `config` thay vì `qa`), trong khi bên dưới L78-L81 lại truy cập `qa["max_score_rating"]` và `qa["min_score_rating"]`. Do `porto.yaml` đặt hai khóa này trong `qa:`, nhánh `if` ở L77 luôn là `False` và bị bỏ qua.

---

## 3. Các Hàm Kiểm tra Rỗng và Chuyển đổi Số: `blank` và `number` (L94-L98)
- **Chữ ký và Vai trò (L94-L98)**:
  - `def blank(s : pd.Series) -> pd.Series`: Phát hiện toàn diện các ô bị rỗng (cả NaN vật lý và chuỗi khoảng trắng).
  - `def number(s : pd.Series) -> pd.Series`: Ép kiểu an toàn sang số thực, chuyển giá trị lỗi thành NaN.
- **Mã nguồn thực tế (`src/qa.py` L94-L98)**:

```python
 94 | def blank(s : pd.Series) -> pd.Series:
 95 |     return s.isna() | s.astype("string").str.strip().eq("").fillna(False)
 96 | 
 97 | def number(s : pd.Series) ->pd.Series:
 98 |     return pd.to_numeric(s , errors= "coerce")
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L94-L95 | `return s.isna() &#124; s.astype("string").str.strip().eq("").fillna(False)` | Trả về Series kiểu bool: `True` nếu ô bị rỗng/trắng, `False` nếu có chữ. | Nếu chỉ dùng `s.isna()`, các ô chứa chuỗi khoảng trắng `"   "` hoặc `""` sẽ bị bỏ sót, gây sai lệch tỷ lệ dữ liệu thiếu. |
| L97-L98 | `return pd.to_numeric(s, errors="coerce")` | Trả về Series kiểu số (float64). | `errors="coerce"` giúp các ô chứa chuỗi chữ (như `"abc"`, `"unknown"`) tự động biến thành `NaN` mà không ném lỗi Crash chương trình. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao phải có `.fillna(False)` ở cuối biểu thức hàm `blank`?
    *Đáp án*: Vì khi cột `s` có giá trị NaN, sau khi chuyển sang kiểu chuỗi và so sánh `.eq("")`, phép toán logic `&#124;` có thể sinh ra giá trị `pd.NA`; `.fillna(False)` đảm bảo kết quả luôn là mảng boolean thuần túy không chứa giá trị NA để dùng làm boolean mask an toàn.

---

## 4. Hàm Bóc Tách và Làm Sạch Tiền Tệ: `parse_price_value` (L100-L141)
- **Chữ ký và Vai trò (L100-L141)**: `def parse_price_value(val) -> float`: Hàm phân giải giá trị tiền tệ vô hướng siêu mạnh mẽ, hỗ trợ đa loại tiền tệ (\$, EUR, VND), nhận dạng số âm (dấu `-` hoặc ngoặc đơn `()`), và tự động phân biệt dấu chấm/phẩy thập phân giữa định dạng châu Âu (`1.200,50`) và định dạng Mỹ (`1,200.50`).
- **Mã nguồn thực tế (`src/qa.py` L100-L141)**:

```python
100 | def parse_price_value(val) -> float:
101 |     """
102 |     Bộ phân tích giá trị vô hướng dạng số cho đa tiền tệ và dấu phẩy thập phân kiểu châu Âu:
103 |     - Loại bỏ ký hiệu tiền tệ ($, EUR, GBP, JPY, VND) và khoảng trắng.
104 |     - Giữ nguyên dấu âm tùy chọn (-).
105 |     - Chuyển đổi chính xác dấu phẩy thập phân (120,50 EUR -> 120.50, 1.200,50 EUR -> 1200.50).
106 |     - Giữ nguyên dấu chấm thập phân ($120.50 -> 120.50, $1,200.50 -> 1200.50).
107 |     """
108 |     if val is None or pd.isna(val):
109 |         return float("nan")
110 |     if isinstance(val, (int, float)):
111 |         return float(val)
112 |     s = str(val).strip()
113 |     if not s or s.lower() in ("nan", "none", "null", "n/a"):
114 |         return float("nan")
115 |     is_neg = '-' in s or ('(' in s and ')' in s)
116 |     cleaned = re.sub(r"[^\d.,]", "", s)
117 |     if not cleaned:
118 |         return float("nan")
119 |     if "." in cleaned and "," in cleaned:
120 |         if cleaned.rfind(",") > cleaned.rfind("."):
121 |             # Định dạng châu Âu: 1.200,50 -> 1200.50
122 |             cleaned = cleaned.replace(".", "").replace(",", ".")
123 |         else:
124 |             # Định dạng Anh-Mỹ: 1,200.50 -> 1200.50
125 |             cleaned = cleaned.replace(",", "")
126 |     elif "," in cleaned:
127 |         parts = cleaned.split(",")
128 |         if len(parts) == 2 and len(parts[1]) in (1, 2):
129 |             cleaned = f"{parts[0]}.{parts[1]}"
130 |         else:
131 |             cleaned = cleaned.replace(",", "")
132 |     elif "." in cleaned:
133 |         parts = cleaned.split(".")
134 |         if len(parts) > 2:
135 |             cleaned = cleaned.replace(".", "")
136 |     try:
137 |         res = float(cleaned)
138 |         return -res if is_neg else res
139 |     except ValueError:
140 |         return float("nan")
141 | 
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L100-L107 | Khai báo hàm và docstring quy định các trường hợp tiền tệ hỗ trợ. | Khai báo hàm `parse_price_value`. | Giúp lập trình viên hiểu rõ các trường hợp nghiệp vụ tiền tệ. |
| L108-L109 | Kiểm tra `val is None or pd.isna(val)`. | Trả về `float("nan")`. | Xử lý ngay các ô khuyết thiếu đầu vào. |
| L110-L111 | Kiểm tra `isinstance(val, (int, float))`. | Trả về `float(val)`. | Nếu đầu vào đã là số thì trả về luôn, không cần chạy regex chuỗi. |
| L112 | `s = str(val).strip()` | Biến `s` lưu chuỗi đã được loại bỏ khoảng trắng hai đầu. | Chuẩn bị cho các phép kiểm tra văn bản tiếp theo. |
| L113-L114 | Kiểm tra chuỗi rỗng hoặc chứa chữ: `"nan"`, `"none"`, `"null"`, `"n/a"`. | Trả về `float("nan")`. | Phát hiện các chuỗi đại diện cho giá trị null mà tệp CSV thường lưu. |
| L115 | `is_neg = '-' in s or ('(' in s and ')' in s)` | Biến `is_neg` mang giá trị `True` nếu có dấu âm hoặc mở ngoặc kế toán. | Ghi nhận giá trị âm trước khi xóa bỏ ký tự đặc biệt bằng regex. |
| L116 | `cleaned = re.sub(r"[^\d.,]", "", s)` | Biến chuỗi `cleaned` chỉ còn lại các chữ số, dấu chấm và dấu phẩy. | Loại bỏ triệt để mọi ký hiệu tiền tệ như `\$`, `EUR`, `€`, `GBP`, `đ` và khoảng trắng. |
| L117-L118 | Kiểm tra nếu `cleaned` rỗng (ví dụ chuỗi gốc chỉ toàn chữ). | Trả về `float("nan")`. | Tránh lỗi khi chuỗi không chứa chữ số nào. |
| L119-L125 | Trường hợp có cả dấu `.` và dấu `,`: kiểm tra vị trí xuất hiện cuối cùng bằng `rfind`. Nếu `,` đứng sau `.` là định dạng châu Âu (`1.200,50` -> xóa `.`, thay `,` thành `.`). Ngược lại là kiểu Mỹ (`1,200.50` -> xóa `,`). | Chuỗi `cleaned` được chuẩn hóa về kiểu số có dấu chấm thập phân tiêu chuẩn. | Xử lý hoàn hảo sự xung đột định dạng giữa dữ liệu châu Âu (Bồ Đào Nha) và hệ thống Airbnb quốc tế. |
| L126-L131 | Trường hợp chỉ có dấu phẩy `,`: tách thành các phần. Nếu phần sau có 1 hoặc 2 chữ số (như `120,5` hoặc `120,50`) -> đây là phần thập phân châu Âu, đổi thành chấm. Nếu có 3 chữ số (như `1,000`) -> đây là phần ngàn, xóa bỏ dấu phẩy. | Chuỗi `cleaned` chuyển thành số thập phân hoặc số nguyên. | Tránh việc nhầm lẫn giữa 1.000 Euro và 1 Euro. |
| L132-L135 | Trường hợp chỉ có dấu chấm `.`: tách bằng `.` và kiểm tra `len(parts) > 2`, tức là chuỗi có **từ 2 dấu chấm trở lên** (`>= 2` dấu chấm, ví dụ `1.200.000` tách thành 3 phần). | Xóa bỏ các dấu chấm phân ngàn. | Đảm bảo số lớn có nhiều nhóm ngàn không bị coi là số có nhiều dấu thập phân (cũng lưu ý chuỗi có đúng 1 dấu chấm như `"1.200"` sẽ có `len(parts) == 2` nên được hiểu là `1.2`). |
| L136-L140 | Gọi `float(cleaned)` trong khối `try/except ValueError`. Gán dấu âm nếu `is_neg` là True. | Trả về số thực float hoặc `float("nan")`. | Chuyển đổi cuối cùng an toàn tuyệt đối, bắt mọi lỗi ngoại lệ còn lại. |

- **Dry-run Minh họa Chuyển đổi Tiền tệ trong `parse_price_value` (bao gồm ca giả định)**:

| Dữ liệu gốc đầu vào (`val`) | Quá trình xử lý trong hàm | Giá trị số thực đầu ra (`float`) | Giải thích nghiệp vụ |
|---|---|---|---|
| `"1.200,50 EUR"` *(giả định)* | Regex bỏ `EUR` -> `"1.200,50"`. Vị trí `,` > vị trí `.` -> Định dạng châu Âu -> Bỏ `.`, đổi `,` thành `.` -> `"1200.50"` | `1200.5` | Giá tiền kiểu Bồ Đào Nha với dấu phẩy thập phân được xử lý chính xác về số thực. |
| `"\$75.00"` *(giả định)* | Regex bỏ `\$` -> `"75.00"`. Chỉ có một dấu chấm thập phân -> giữ nguyên -> `float("75.00")` | `75.0` | Giá tiền kiểu Mỹ với ký hiệu đô-la được làm sạch hoàn toàn. |
| `"-50,00 €"` *(giả định)* | Phát hiện `-` -> `is_neg = True`. Regex bỏ `€` và khoảng trắng -> `"50,00"`. Đổi `,` thành `.` -> `-float("50.00")` | `-50.0` | Nhận diện đúng số âm để phục vụ kiểm tra quy tắc `invalid_price_domain` (giá <= 0). |
| `"N/A"` *(giả định)* | Thuộc danh sách chuỗi trống -> trả về ngay | `NaN` | Phát hiện đúng dữ liệu thiếu để gắn cờ `missing_price`. |

- **Mẫu chạy thử trên dữ liệu thật (Input từ `data/raw/2026-06-23/listings.csv.gz` -> Xử lý -> Output `numeric_price`)**:

| ID thật (`listing_id`) | Giá thô gốc (`price`) | Các bước biến đổi trong `parse_price_value` | Đầu ra `numeric_price` trong `data/processed/2026-06-23/listings.csv` |
|---|---|---|---|
| `1368894140019715095` | `"$42.73"` | `re.sub` bỏ `$` -> `"42.73"` -> chỉ có 1 dấu `.` (`len(parts) == 2`) -> `float("42.73")` | `42.73` |
| `801312275125723038` | `"$1,184.50"` | `re.sub` bỏ `$` -> `"1,184.50"` -> có cả `.` và `,`, `rfind(".") > rfind(",")` -> xóa `,` -> `"1184.50"` | `1184.5` |
| `35304928` | `NaN` | Kiểm tra `pd.isna(val)` tại L108 là `True` -> trả về ngay `float("nan")` | `NaN` (`flag_missing_price=True`) |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Nếu một căn hộ có giá `"1,500"` (không có phần thập phân) thì hàm sẽ xử lý thế nào?
    *Đáp án*: Ở dòng 127-131, chuỗi `"1,500"` có phần sau dấu phẩy là `"500"` (3 chữ số, không phải 1 hay 2 chữ số) -> hàm hiểu đây là phần tách hàng ngàn, xóa dấu phẩy thành `"1500"` và trả về số thực `1500.0`.
  - *Câu hỏi 2*: Tại sao hàm không dùng trực tiếp `float(val)`?
    *Đáp án*: Vì dữ liệu Inside Airbnb chứa ký hiệu tiền tệ như `\$120.00` hoặc `120,00 EUR`, gọi trực tiếp `float()` sẽ bị ném lỗi `ValueError: could not convert string to float` ngay lập tức.

---

## 5. Các Hàm Tiện ích Xử lý Series: `price`, `_date`, `require`, `outlier`, `id_key`, `standardize`, `clean_comment` (L142-L179)

### 5.1. Hàm `price` và `_date` (L142-L146)
- **Chữ ký và Vai trò**:
  - `def price(s : pd.Series) -> pd.Series`: Ánh xạ `parse_price_value` lên toàn bộ Series bằng phương thức `.map()`.
  - `def _date(s: pd.Series) -> pd.Series`: Chuyển đổi cột chuỗi sang datetime theo chuẩn `YYYY-MM-DD`.
- **Mã nguồn thực tế (`src/qa.py` L142-L146)**:

```python
142 | def price(s : pd.Series) -> pd.Series:
143 |     return pd.to_numeric(s.map(parse_price_value), errors="coerce")
144 | 
145 | def _date(s: pd.Series) -> pd.Series:
146 |     return pd.to_datetime(s , errors= "coerce" , format= "%Y-%m-%d")
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L142-L143 | `return pd.to_numeric(s.map(parse_price_value), errors="coerce")` | Trả về Series số thực chứa giá tiền đã làm sạch. | Kết hợp `.map` với `pd.to_numeric` đảm bảo 100% giá trị trả về là kiểu float chuẩn của Pandas. |
| L145-L146 | `return pd.to_datetime(s, errors="coerce", format="%Y-%m-%d")` | Trả về Series kiểu `datetime64[ns]`. | Định rõ `format="%Y-%m-%d"` giúp tăng tốc độ ép kiểu gấp nhiều lần và ép các chuỗi sai định dạng thành `NaT`. |

---

### 5.2. Hàm `require` (L148-L151)
- **Chữ ký và Vai trò**: `def require(frame : pd.DataFrame , columns : set[str] , dataset: str ) -> None`: Kiểm tra bảng dữ liệu có đầy đủ các cột bắt buộc theo schema hay không.
- **Mã nguồn thực tế (`src/qa.py` L148-L151)**:

```python
148 | def require(frame : pd.DataFrame , columns : set[str] , dataset: str ) -> None:
149 |     missing = columns - set(frame.columns)
150 |     if missing:
151 |         raise ValueError(f"{dataset} is missing columns: {chr(44).join(sorted(missing))}") 
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L148-L149 | Tìm các cột còn thiếu: `missing = columns - set(frame.columns)`. | Biến set `missing` chứa các cột thiếu. | Phép trừ tập hợp giúp tìm nhanh cột thiếu trước khi truy cập vào DataFrame. |
| L150-L151 | Kiểm tra nếu `missing` không rỗng thì ném ra ngoại lệ `ValueError`. | Dừng chương trình kèm danh sách tên cột thiếu. | Ngăn chặn lỗi `KeyError` xảy ra ở sau đó khi mã nguồn cố truy cập cột không tồn tại. |

---

### 5.3. Hàm `outlier` (L153-L158)
- **Chữ ký và Vai trò**: `def outlier(s : pd.Series) -> pd.Series`: Phát hiện giá trị ngoại lai bằng phương pháp hàng rào Tukey (Khoảng tứ phân vị IQR: Q3 + 1.5 * IQR).
- **Mã nguồn thực tế (`src/qa.py` L153-L158)**:

```python
153 | def outlier(s : pd.Series) ->pd.Series:
154 |     valid = s[s.notna() & (s > 0)]
155 |     if len(valid) < 4: return pd.Series(False, index=s.index)
156 |     q1 , q3 = valid.quantile([0.25 , 0.75])
157 |     iqr = q3 - q1
158 |     return (s > q3 + 1.5 * iqr).fillna(False)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L154 | Lọc các giá trị hợp lệ và dương: `valid = s[s.notna() & (s > 0)]`. | Biến Series `valid` chỉ giữ các số dương hợp lệ. | Không đưa giá âm hoặc giá trị NaN vào tính phân vị vì sẽ làm lệch phân vị. |
| L155 | Kiểm tra nếu `len(valid) < 4`: trả về `False` cho toàn bộ chỉ mục. | Trả về Series boolean toàn `False`. | Cung cấp ít nhất 4 điểm dữ liệu thì phép chia 4 phân vị IQR mới có ý nghĩa thống kê. |
| L156 | Tính phân vị 25% và 75%: `q1, q3 = valid.quantile([0.25, 0.75])`. | Hai số thực `q1` và `q3`. | Xác định mốc tứ phân vị thứ nhất và thứ ba. |
| L157 | Tính độ trải giữa: `iqr = q3 - q1`. | Số thực `iqr`. | Đo độ phân tán của 50% dữ liệu ở trung tâm. |
| L158 | `return (s > q3 + 1.5 * iqr).fillna(False)` | Trả về Series boolean: `True` nếu là outlier trên, ngược lại `False`. | Tiêu chuẩn thống kê quốc tế của Tukey; `.fillna(False)` tránh để sót NA. |

- **Mẫu chạy thử trên dữ liệu thật (`data/raw/2026-06-23/listings.csv.gz` -> Output `flag_price_outlier`)**:
  - **Bước 1 (Lọc giá hợp lệ, L154):** Trong 1.000 căn hộ của mốc `2026-06-23`, có 20 căn `NaN` -> `valid` giữ đúng `980` giá trị dương (`len(valid) = 980 >= 4`).
  - **Bước 2 (Tính hàng rào Tukey thực tế, L156-L157):** `Q1 = 91.0 EUR`, `Q3 = 160.0 EUR`, `IQR = 69.0 EUR`, suy ra ngưỡng trên `Q3 + 1.5 * IQR = 160.0 + 1.5 * 69.0 = 263.5 EUR`.
  - **Bước 3 (Áp lên 3 dòng mẫu thật, L158):**
    - `id=1368894140019715095` (`42.73 <= 263.5`) -> `False`.
    - `id=35304928` (`NaN`) -> `.fillna(False)` -> `False`.
    - `id=45270999` (`530.0 > 263.5`) -> `True` (cùng 76 căn khác tạo thành `77` dòng `flag_price_outlier=True` trong `qa_report.csv`).

---

### 5.4. Hàm `id_key` (L160-L163)
- **Chữ ký và Vai trò**: `def id_key(s: pd.Series) -> pd.Series`: Chuẩn hóa ID căn hộ và ID đánh giá về dạng chuỗi số nguyên thuần túy (loại bỏ đuôi `.0` do thư viện đọc số thực tạo ra, xóa khoảng trắng và số 0 ở đầu).
- **Mã nguồn thực tế (`src/qa.py` L160-L163)**:

```python
160 | def id_key(s: pd.Series) -> pd.Series:
161 |     s = s.astype("string").str.strip()
162 |     valid = s.str.fullmatch(r"\d+(?:\.0+)?")
163 |     return s.where(valid.fillna(False)).str.replace(r"\.0+$", "", regex=True).str.lstrip("0").replace("", "0")
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L161 | Chuyển sang chuỗi và cắt khoảng trắng: `s = s.astype("string").str.strip()`. | Series kiểu chuỗi string đã cắt khoảng trắng. | Loại bỏ các khoảng trắng vô tình có ở đầu cuối ID. |
| L162 | Kiểm tra ID hợp lệ bằng regex: `valid = s.str.fullmatch(r"\d+(?:\.0+)?")`. | Series boolean `valid` xác định chuỗi chỉ chứa chữ số (hoặc đuôi `.0`). | Phát hiện các ID bị lỗi định dạng như chứa chữ cái hoặc ký tự lạ. |
| L163 | Dùng `.where` giữ lại giá trị hợp lệ, xóa đuôi `.0+`, xóa số 0 ở đầu bằng `.lstrip("0")`, nếu rỗng thì thay bằng `"0"`. | Trả về Series chuỗi ID số nguyên chuẩn hóa tuyệt đối. | Khắc phục triệt để lỗi kinh điển của Pandas khi đọc ID số nguyên lớn bị ép thành float (`123456.0`), giúp phép join/merge không bao giờ bị trượt. |

- **Mẫu chạy thử trên dữ liệu thật (`configs/assignments/porto_listings.csv` & `reviews.csv.gz`)**:

| Giá trị đầu vào (`s`) | Nguồn / Tình huống | Kiểm tra `fullmatch(r"\d+(?:\.0+)?")` | Kết quả sau `id_key()` |
|---|---|---|---|
| `"1368894140019715095"` | ID 19 chữ số thật trong `2026-06-23/listings.csv.gz` | `True` | `"1368894140019715095"` (bảo toàn 100%, không bị làm tròn float64) |
| `"977456428494521626"` | `review_id` 18 chữ số thật trong `2026-06-23/reviews.csv.gz` | `True` | `"977456428494521626"` |
| `"516547191735886534.0"` | ID thật `516547191735886534` *(giả định khi bị đọc kèm `.0`)* | `True` | `"516547191735886534"` (bỏ đuôi `.0`) |
| `" 00105347 "` | ID thật `105347` *(giả định có khoảng trắng + số 0 đầu)* | `True` | `"105347"` (`.strip()` + `.lstrip("0")`) |

---

### 5.5. Hàm `standardize` và `clean_comment` (L165-L179)
- **Chữ ký và Vai trò**:
  - `def standardize(df : pd.DataFrame ) -> pd.DataFrame`: Tạo bản sao và thêm cột giá đã làm sạch `numeric_price`.
  - `def clean_comment(value)`: Làm sạch văn bản nhận xét của khách: giải mã thực thể HTML (như `&amp;` thành `&`), chuyển thẻ `<br>` thành dấu cách và gom khoảng trắng thừa.
- **Mã nguồn thực tế (`src/qa.py` L165-L179)**:

```python
165 | def standardize(df : pd.DataFrame )-> pd.DataFrame:
166 |     res = df.copy()
167 |     res["numeric_price"] = price(res["price"])
168 |     return res
169 | 
170 | def clean_comment(value):
171 |     if pd.isna(value):
172 |         return value
173 |     
174 |     text = html.unescape(str(value))
175 |     text = re.sub(r"<br\s*/?>" , " " , text , flags= re.IGNORECASE)
176 |     text = re.sub(r"\s+", " " , text)
177 |     
178 |     return text.strip()
179 |     
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L166-L168 | Sao chép DataFrame bằng `.copy()`, tạo cột `res["numeric_price"] = price(res["price"])` và trả về. | DataFrame mới có thêm cột `numeric_price`. | Tránh gây lỗi cảnh báo `SettingWithCopyWarning` và giữ nguyên cột giá thô gốc để so sánh. |
| L170-L172 | Kiểm tra nếu `value` là `pd.isna(value)` thì trả về nguyên bản. | Trả về giá trị thiếu. | Không thao tác trên giá trị null để tránh ném lỗi. |
| L174 | `text = html.unescape(str(value))` | Giải mã các mã HTML như `&quot;`, `&#39;`, `&lt;`. | Chuyển các thực thể HTML về ký tự đọc được để mô hình LLM và Baseline xử lý đúng. |
| L175 | `text = re.sub(r"<br\s*/?>", " ", text, flags=re.IGNORECASE)` | Thay thế thẻ xuống dòng HTML `<br>` thành khoảng trắng. | Ngăn ngừa việc hai từ bị dính vào nhau khi bỏ thẻ xuống dòng (ví dụ `dep<br>lam` thành `dep lam`). |
| L176 | `text = re.sub(r"\s+", " ", text)` | Gom nhiều khoảng trắng liên tiếp thành một dấu cách duy nhất. | Làm sạch và chuẩn hóa văn bản nhận xét trước khi đưa vào mô hình phân tích cảm xúc. |
| L178 | Trả về `text.strip()`. | Trả về chuỗi văn bản sạch đã cắt khoảng trắng hai đầu. | Hoàn tất quá trình làm sạch văn bản. |

- **Mẫu chạy thử trên dữ liệu thật (`data/raw/2026-06-23/reviews.csv.gz` -> `data/processed/2026-06-23/reviews.csv`)**:
  - **Dòng mẫu 1 (`review_id = 8103561`, `listing_id = 1657483`, `date = 2013-10-15`):**
    - *Input thô:* `"My friend and I stayed at this cute apartment in Porto after arriving in Portugal.  The apartment was easy to find and just a few minutes driving off the highway, and very near 2 metro stops.\r<br/>\r<br/>The apartment was clean, bright, well-equipped in the kitchen..."`
    - *Xử lý:* `html.unescape()` -> regex `<br\s*/?>` thay `\r<br/>\r<br/>` thành `" "` -> regex `\s+` gom đôi dấu cách sau dấu chấm và các `\r` thành một dấu cách `" "` -> `.strip()`.
    - *Output sạch:* `"My friend and I stayed at this cute apartment in Porto after arriving in Portugal. The apartment was easy to find and just a few minutes driving off the highway, and very near 2 metro stops. The apartment was clean, bright, well-equipped in the kitchen..."`
  - **Dòng mẫu 2 (`review_id = 977456428494521626`, `listing_id = 105347`, `date = 2023-09-10`):**
    - *Input thô:* `"Amazing place!<br/>Manuel and family were so lovey and welcoming. <br/>The air b&b house is separate..."`
    - *Output sạch:* `"Amazing place! Manuel and family were so lovey and welcoming. The air b&b house is separate..."` (khớp nguyên văn cột `comments` trong `data/processed/2026-06-23/reviews.csv`).

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao phải xử lý `id_key` mà không để nguyên cột ID từ tệp CSV?
    *Đáp án*: Khi một tệp CSV có cột ID chứa giá trị rỗng hoặc ID quá lớn, hàm `pd.read_csv` thường tự động suy diễn kiểu dữ liệu thành `float64` và hiển thị thêm đuôi `.0` (ví dụ `12345.0`). Nếu để nguyên mà merge với tệp khác có ID là kiểu chuỗi `"12345"` thì hai bản ghi sẽ không khớp nhau (ghép bảng thất bại).
  - *Câu hỏi 2*: Phát biểu "Giá trị ngoại lai (Outlier) trong `outlier()` luôn bị hệ thống QA xóa bỏ khỏi tập dữ liệu" là đúng hay sai?
    *Đáp án*: Sai. Trong triết lý QA của dự án này, giá trị ngoại lai chỉ bị gắn cờ `flag_price_outlier` chứ không bị xóa dòng hay xóa giá trị (set NaN), nhằm giữ nguyên hiện trạng thị trường phòng cao cấp cho các nhà nghiên cứu kinh doanh đánh giá.
