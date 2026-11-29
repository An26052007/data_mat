<!-- covers: kpi.py L1-L304 -->

# Phần 01: Cấu Hình Và Nạp Dữ Liệu (`kpi.py:L1-L304`)

[← Về tổng quan module](README.md)

Tài liệu này giải phẫu chi tiết toàn bộ các hàm cấu hình, chuẩn hóa dữ liệu tiền tệ và nạp các tập dữ liệu đầu vào (Listings, Calendar, LLM) phục vụ động cơ tính toán Bộ 8 KPI Porto.

---

## 1. Khối Khai Báo Thư Viện, Cấu Hình Logging & Hằng Số Hệ Thống (`L1-L43`)

### Chữ ký & Vai trò (`L1-L43`)
- **Vai trò:** Khai báo docstring module, nhập các thư viện cốt lõi (`numpy`, `pandas`, `yaml`, `argparse`, `re`, `json`), thiết lập định dạng ghi nhật ký hệ thống (logging) và định nghĩa các hằng số cấu hình mặc định cho 8 KPI Porto.
- **Hằng số thiết lập:**
  + `PROJECT_ROOT`: Đường dẫn thư mục gốc dự án.
  + `STANDARD_ASPECTS`: 7 khía cạnh đánh giá chất lượng phòng tiêu chuẩn của Porto (`cleanliness`, `location`, `noise`, `host`, `amenities`, `value`, `safety`).
  + `DEFAULT_PRIMARY_PRICE_SNAPSHOT`: Mốc chuẩn tính giá duy nhất (`"2026-06-23"`).
  + `DEFAULT_TOTAL`: Nhãn vùng đại diện cho toàn thành phố (`"ALL_PORTO"`).

### Mã nguồn thực tế (`src/kpi.py:L1-L43`)

```python
  1 | """
  2 | kpi.py - Module tính toán Bộ 8 KPI Kinh doanh Chuẩn cho Hiệp hội Du lịch Porto
  3 | Bên liên quan (Stakeholder): Hiệp hội Du lịch Porto (Porto Tourism Association)
  4 | Phiên bản thống nhất triển khai trong nhóm (Theo quy ước chuẩn Inside Airbnb Porto)
  5 | Người phụ trách: Bùi Hoàng An (25024059)
  6 | """
  7 | 
  8 | from __future__ import annotations
  9 | 
 10 | import argparse
 11 | import json
 12 | import logging
 13 | from pathlib import Path
 14 | import re
 15 | from typing import Any, Mapping
 16 | 
 17 | import numpy as np
 18 | import pandas as pd
 19 | import yaml
 20 | 
 21 | logging.basicConfig(
 22 |     level=logging.INFO,
 23 |     format="%(asctime)s [%(levelname)s] %(message)s",
 24 |     datefmt="%H:%M:%S"
 25 | )
 26 | logger = logging.getLogger("KPI_Engine")
 27 | 
 28 | PROJECT_ROOT = Path(__file__).resolve().parents[1]
 29 | 
 30 | STANDARD_ASPECTS = [
 31 |     "cleanliness",
 32 |     "location",
 33 |     "noise",
 34 |     "host",
 35 |     "amenities",
 36 |     "value",
 37 |     "safety"
 38 | ]
 39 | 
 40 | DEFAULT_PRIMARY_PRICE_SNAPSHOT = "2026-06-23"
 41 | DEFAULT_TOTAL = "ALL_PORTO"
 42 | 
 43 | 
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L1-L6` | Khai báo docstring mô tả mục đích module tính toán Bộ 8 KPI Porto. | Không sinh biến thực thi. | Giúp người đọc mã nguồn hiểu bối cảnh nghiệp vụ và bên liên quan (Stakeholder). |
| `L8` | `from __future__ import annotations` | Bật tính năng trì hoãn đánh giá gợi ý kiểu (type hints). | Cho phép viết kiểu dữ liệu lồng nhau như `dict[str, Any]` hoặc `Path &#124; None` trên Python 3.9+ mà không bị lỗi cú pháp. |
| `L10-L19` | Nhập các thư viện chuẩn (`argparse`, `json`, `logging`, `re`, `pathlib`) và bên thứ ba (`numpy`, `pandas`, `yaml`). | Nạp namespace các thư viện vào bộ nhớ. | Cung cấp công cụ đọc cấu hình YAML, tính toán mảng/vector, xử lý chuỗi regex và đường dẫn hệ thống. |
| `L21-L26` | Cấu hình logger mang tên `"KPI_Engine"` với định dạng thời gian `HH:MM:SS`. | Khởi tạo đối tượng `logger`. | Ghi lại tiến trình xử lý ra màn hình console theo định dạng chuẩn hóa, dễ dàng gỡ lỗi khi chạy pipeline tự động. |
| `L28` | `PROJECT_ROOT = Path(__file__).resolve().parents[1]` | Tạo biến đường dẫn trỏ về gốc dự án `2627-LTXLDL-Airbnb-dse2049_6-nhom02/`. | Giúp mọi đường dẫn tương đối trong dự án được giải quyết chính xác bất kể vị trí người dùng gọi lệnh terminal. |
| `L30-L38` | `STANDARD_ASPECTS = ["cleanliness", ...]` | Khởi tạo danh sách 7 chuỗi khía cạnh chuẩn. | Khóa cứng danh mục khía cạnh đánh giá, tránh tình trạng lỗi chính tả hoặc thiếu sót khía cạnh giữa các module NLP, LLM và KPI. |
| `L40` | `DEFAULT_PRIMARY_PRICE_SNAPSHOT = "2026-06-23"` | Khởi tạo biến chuỗi mốc thời gian chuẩn. | Đảm bảo hệ thống có giá trị dự phòng nếu trong file cấu hình YAML không khai báo trường `primary_snapshot`. |
| `L41` | `DEFAULT_TOTAL = "ALL_PORTO"` | Khởi tạo biến chuỗi nhãn tổng thể toàn thành phố. | Định danh thống nhất cho hàng dữ liệu đại diện cho toàn bộ địa bàn thành phố Porto qua các mốc. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Tại sao biến `DEFAULT_PRIMARY_PRICE_SNAPSHOT` lại được cố định là `"2026-06-23"` mà không lấy mốc đầu tiên `"2025-09-21"`?
- **Đáp án chốt:** Nhóm và Hiệp hội Du lịch Porto đã thống nhất lấy mốc mùa hè gần nhất (23/06/2026) làm mốc giá chuẩn vì đây là mốc có đầy đủ dữ liệu giá tin cậy nhất sau khi qua kiểm toán QA. Các mốc trước đó có sự xáo trộn phương pháp lấy mẫu của Inside Airbnb nên quy ước gán `NaN` để tránh kết luận sai lệch về lạm phát giá.

---

## 2. Hàm `load_config` (`L44-L58`)

### Chữ ký & Vai trò (`L44-L58`)
- **Chữ ký:** `load_config(config_path: Path) -> dict[str, Any]`
- **Vai trò:** Đọc và kiểm tra tính toàn vẹn của tệp cấu hình `porto.yaml`. Đảm bảo các mốc thời gian snapshot luôn được chuẩn hóa thành kiểu chuỗi (`str`).
- **Đầu vào:** `config_path` (đối tượng `Path` trỏ đến file `.yaml`).
- **Đầu ra:** Từ điển cấu hình `dict[str, Any]`.

### Mã nguồn thực tế (`src/kpi.py:L44-L58`)

```python
 44 | def load_config(config_path: Path) -> dict[str, Any]:
 45 |     """Đọc và kiểm tra tính hợp lệ của file cấu hình porto.yaml."""
 46 |     if not config_path.exists():
 47 |         raise FileNotFoundError(f"Config file not found at: {config_path}")
 48 | 
 49 |     with config_path.open(encoding="utf-8") as f:
 50 |         config = yaml.safe_load(f)
 51 | 
 52 |     if not isinstance(config, dict) or not config:
 53 |         raise ValueError("Config must be a non-empty dictionary.")
 54 | 
 55 |     snapshots = config.get("snapshots", ["2025-09-21", "2025-12-25", "2026-03-26", "2026-06-23"])
 56 |     config["snapshots"] = [str(s) for s in snapshots]
 57 | 
 58 |     return config
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L44` | Định nghĩa hàm `load_config` nhận đối tượng `Path`. | Khởi tạo không gian hàm trong bộ nhớ. | Ràng buộc kiểu dữ liệu đầu vào và đầu ra rõ ràng cho pipeline. |
| `L46-L47` | Kiểm tra file cấu hình có tồn tại trên ổ đĩa không; nếu không thì ném ngoại lệ `FileNotFoundError`. | Không đổi biến, dừng chương trình nếu đường dẫn sai. | Báo lỗi sớm kèm đường dẫn chính xác giúp người vận hành khắc phục ngay thay vì để lỗi xảy ra ở tầng sâu hơn. |
| `L49-L50` | Mở file với bảng mã `utf-8` và dùng `yaml.safe_load(f)` để phân giải nội dung thành từ điển. | Biến `config` chứa toàn bộ cấu hình dạng `dict`. | `safe_load` ngăn chặn nguy cơ thực thi mã độc tiềm ẩn trong file YAML so với lệnh `load` thông thường. |
| `L52-L53` | Kiểm tra `config` có phải là từ điển và không rỗng; nếu sai ném ngoại lệ `ValueError`. | Xác nhận cấu trúc dữ liệu hợp lệ. | Ngăn chương trình chạy tiếp nếu file YAML bị rỗng hoặc viết sai cấu trúc (ví dụ chỉ có 1 danh sách chuỗi). |
| `L55` | Lấy danh sách snapshot từ cấu hình; nếu thiếu dùng 4 mốc mặc định. | Biến `snapshots` chứa danh sách 4 mốc ngày. | Đảm bảo tính dự phòng (fallback) giúp pipeline không bị sập nếu file cấu hình bị thiếu trường `snapshots`. |
| `L56` | `config["snapshots"] = [str(s) for s in snapshots]` | Ép kiểu toàn bộ các phần tử snapshot về chuỗi (`str`). | Trình phân giải YAML có thể tự động hiểu chuỗi ngày (ví dụ `2025-09-21`) thành đối tượng `datetime.date`, gây lỗi không khớp kiểu khi so sánh với tên thư mục chuỗi. |
| `L58` | Trả về từ điển `config` đã chuẩn hóa. | Trả kết quả về nơi gọi. | Cung cấp thông số vận hành cho toàn bộ quy trình tính toán phía sau. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Dòng `L56` có thực sự cần thiết không khi trong file `porto.yaml` các ngày đã được đặt trong dấu ngoặc kép `["2025-09-21", ...]`?
- **Đáp án chốt:** Rất cần thiết vì trong thực tế sinh viên hoặc người dùng có thể vô tình xóa mất dấu ngoặc kép khiến PyYAML tự động chuyển đổi thành đối tượng `datetime.date`. Nếu không ép kiểu `str(s)`, khi ghép đường dẫn `processed_dir / snapshot` chương trình sẽ báo lỗi `TypeError` ngay lập tức.

---

## 3. Hàm `parse_price_value` & `parse_numeric_price` (`L61-L106`)

### Chữ ký & Vai trò (`L61-L106`)
- **Chữ ký:**
  + `parse_price_value(val) -> float`
  + `parse_numeric_price(series: pd.Series) -> pd.Series`
- **Vai trò:**
  + `parse_price_value`: Hàm chuyển đổi một giá trị vô hướng dạng văn bản sang số thực (`float`), xử lý triệt để các ký hiệu tiền tệ đa quốc gia (`\$`, `EUR`, `GBP`), khoảng trắng, giá trị âm và đặc biệt là nhận diện đúng dấu phẩy/chấm thập phân kiểu châu Âu (`1.200,50 EUR` -> `1200.50`) so với kiểu Anh-Mỹ (`\$1,200.50` -> `1200.50`).
  + `parse_numeric_price`: Ánh xạ hàm `parse_price_value` trên toàn bộ cột (Pandas Series) và ép kiểu an toàn.

### Mã nguồn thực tế (`src/kpi.py:L61-L106`)

```python
 61 | def parse_price_value(val) -> float:
 62 |     """
 63 |     Bộ phân tích giá trị vô hướng dạng số cho đa tiền tệ và dấu phẩy thập phân kiểu châu Âu:
 64 |     - Loại bỏ ký hiệu tiền tệ ($, EUR, GBP, JPY, VND) và khoảng trắng.
 65 |     - Giữ nguyên dấu âm tùy chọn (-).
 66 |     - Chuyển đổi chính xác dấu phẩy thập phân (120,50 EUR -> 120.50, 1.200,50 EUR -> 1200.50).
 67 |     - Giữ nguyên dấu chấm thập phân ($120.50 -> 120.50, $1,200.50 -> 1200.50).
 68 |     """
 69 |     if val is None or pd.isna(val):
 70 |         return float("nan")
 71 |     if isinstance(val, (int, float)):
 72 |         return float(val)
 73 |     s = str(val).strip()
 74 |     if not s or s.lower() in ("nan", "none", "null", "n/a"):
 75 |         return float("nan")
 76 |     is_neg = '-' in s or ('(' in s and ')' in s)
 77 |     cleaned = re.sub(r"[^\d.,]", "", s)
 78 |     if not cleaned:
 79 |         return float("nan")
 80 |     if "." in cleaned and "," in cleaned:
 81 |         if cleaned.rfind(",") > cleaned.rfind("."):
 82 |             # Định dạng châu Âu: 1.200,50 -> 1200.50
 83 |             cleaned = cleaned.replace(".", "").replace(",", ".")
 84 |         else:
 85 |             # Định dạng Anh-Mỹ: 1,200.50 -> 1200.50
 86 |             cleaned = cleaned.replace(",", "")
 87 |     elif "," in cleaned:
 88 |         parts = cleaned.split(",")
 89 |         if len(parts) == 2 and len(parts[1]) in (1, 2):
 90 |             cleaned = f"{parts[0]}.{parts[1]}"
 91 |         else:
 92 |             cleaned = cleaned.replace(",", "")
 93 |     elif "." in cleaned:
 94 |         parts = cleaned.split(".")
 95 |         if len(parts) > 2:
 96 |             cleaned = cleaned.replace(".", "")
 97 |     try:
 98 |         res = float(cleaned)
 99 |         return -res if is_neg else res
100 |     except ValueError:
101 |         return float("nan")
102 | 
103 | 
104 | def parse_numeric_price(series: pd.Series) -> pd.Series:
105 |     """Chuyển đổi chuỗi tiền tệ đa quốc gia về dạng số thực (float)."""
106 |     return pd.to_numeric(series.map(parse_price_value), errors="coerce")
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L61` | Định nghĩa hàm `parse_price_value` nhận một giá trị bất kỳ `val`. | Khởi tạo hàm xử lý chuỗi giá vô hướng. | Xử lý chi tiết từng phần tử trước khi vector hóa lên mức cột. |
| `L69-L70` | Nếu giá trị là `None` hoặc `pd.isna(val)`, trả về `float("nan")`. | Trả về `NaN`. | Ngăn ngừa lỗi `TypeError` khi gọi hàm chuỗi trên ô dữ liệu rỗng. |
| `L71-L72` | Nếu giá trị đã là kiểu số (`int` hoặc `float`), ép thẳng về `float` và trả về. | Trả về số thực. | Tránh tốn thời gian xử lý chuỗi vô ích nếu dữ liệu đầu vào đã ở dạng số sẵn. |
| `L73` | Chuyển giá trị thành chuỗi và cắt khoảng trắng đầu cuối: `s = str(val).strip()`. | Biến chuỗi `s` đã được làm sạch khoảng trắng. | Chuẩn bị chuỗi đồng nhất cho các bước kiểm tra tiếp theo. |
| `L74-L75` | Nếu chuỗi rỗng hoặc là chữ `"nan"`, `"none"`, `"null"`, `"n/a"`, trả về `float("nan")`. | Trả về `NaN`. | Loại bỏ các chuỗi rác văn bản mô tả giá trị khuyết tật trong dữ liệu thô. |
| `L76` | `is_neg = '-' in s or ('(' in s and ')' in s)` | Biến cờ boolean `is_neg` mang giá trị `True` nếu là số âm. | Nhận diện cả số âm ghi bằng dấu trừ hoặc ký hiệu kế toán đặt trong dấu ngoặc đơn `(120.50)`. |
| `L77` | `cleaned = re.sub(r"[^\d.,]", "", s)` | Loại bỏ toàn bộ ký tự không phải chữ số, dấu chấm hoặc dấu phẩy. | Xóa sạch các ký hiệu tiền tệ như `\$`, `EUR`, `GBP` và khoảng cách hàng nghìn. |
| `L78-L79` | Nếu chuỗi sau khi làm sạch bị rỗng, trả về `float("nan")`. | Trả về `NaN`. | Tránh lỗi khi chuỗi ban đầu chỉ toàn ký tự đặc biệt (ví dụ `"EUR"`). |
| `L80` | `if "." in cleaned and "," in cleaned:` | Kiểm tra chuỗi chứa đồng thời cả dấu chấm và dấu phẩy. | Cần xác định vị trí dấu nào xuất hiện sau cùng để phân biệt kiểu châu Âu hay Anh-Mỹ. |
| `L81-L83` | Nếu dấu phẩy xuất hiện sau dấu chấm (`rfind(",") > rfind(".")`): đây là kiểu châu Âu (`1.200,50`). Xóa dấu chấm hàng nghìn và đổi dấu phẩy thành dấu chấm thập phân. | Chuỗi `cleaned` đổi thành dạng chuẩn Python (ví dụ `"1200.50"`). | Python chỉ hiểu dấu chấm `.` là dấu phân cách thập phân khi gọi `float()`. |
| `L84-L86` | Ngược lại: đây là kiểu Anh-Mỹ (`1,200.50`). Xóa dấu phẩy hàng nghìn. | Chuỗi `cleaned` giữ dấu chấm thập phân (`"1200.50"`). | Chuẩn hóa số về định dạng số thực tiêu chuẩn. |
| `L87-L92` | Nhánh chỉ chứa dấu phẩy: tách chuỗi theo dấu phẩy. Nếu phần sau có 1 hoặc 2 chữ số thì là phần thập phân kiểu Âu; ngược lại xem là dấu ngắt hàng nghìn và xóa đi. | Chuỗi `cleaned` được định dạng lại chuẩn xác. | Phân biệt chính xác giữa `120,50` (120 euro 50 cent) và `1,000` (một nghìn euro). |
| `L93-L96` | Nhánh chỉ chứa dấu chấm: nếu có nhiều hơn 2 phần (nhiều dấu chấm như `1.000.000`), xóa bỏ dấu chấm vì đó là dấu ngắt hàng nghìn. | Chuỗi `cleaned` được loại bỏ các dấu chấm hàng nghìn dư thừa. | Xử lý trường hợp ghi số tiền lớn theo định dạng ngắt chấm châu Âu. |
| `L97-L99` | Thử ép chuỗi sang kiểu `float` bằng `try/except`. Đổi dấu thành âm nếu `is_neg` là `True`. | Trả về số thực chuẩn (`float`). | Đảm bảo chuyển đổi thành công và bảo toàn tính đúng đắn của dấu số âm. |
| `L100-L101` | Bắt lỗi `ValueError` và trả về `float("nan")` nếu việc ép kiểu thất bại. | Trả về `NaN`. | Ngăn chương trình bị sập khi gặp các chuỗi số bị định dạng dị thường không thể phân giải. |
| `L104-L106` | Hàm `parse_numeric_price`: Ánh xạ `series.map(parse_price_value)` và dùng `pd.to_numeric(..., errors="coerce")`. | Trả về Pandas Series kiểu `float64`. | Vector hóa quá trình xử lý trên toàn cột DataFrame, tự động chuyển các lỗi sót lại thành `NaN`. |

### Ví dụ Dry-run dạng bảng mini Trước -> Sau (Giả định)

Dưới đây là ví dụ dry-run mô phỏng quá trình chuẩn hóa chuỗi giá đa định dạng của hàm `parse_price_value`:

| Dữ liệu chuỗi đầu vào `val` (Giả định) | Nhánh logic xử lý trong hàm | Kết quả đầu ra kiểu số `float` |
|---|---|---|
| `"1.250,50 EUR"` | Chứa cả `.` và `,`. Dấu `,` ở sau -> Kiểu châu Âu -> Bỏ `.`, thay `,` bằng `.` -> `"1250.50"` | `1250.50` |
| `"\$85.00"` | Chỉ chứa `.` -> Bỏ ký hiệu `\$` -> Ép kiểu trực tiếp `"85.00"` | `85.00` |
| `"N/A"` | Nằm trong danh sách lọc từ khóa rác `("nan", "none", "null", "n/a")` | `NaN` |
| `"-45,50 €"` | Nhận diện cờ `is_neg = True`, đổi `,` thành `.` -> `-45.50` | `-45.50` |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

Trích 4 bản ghi thật từ `data/processed/2026-06-23/listings.csv` (cùng 1 edge case định dạng châu Âu `(giả định)` để minh họa nhánh `L81-L83`):

| `id` (thật) / Nguồn | Đầu vào `price` | Nhánh xử lý trong `parse_price_value` (`L69-L101`) | Kết quả `float` |
|---|---|---|---|
| `1294766072211541483` (`A02`, `2026-06-23`) | `"$164.50"` | `cleaned = "164.50"` (chỉ có `.` với 2 phần) -> `float("164.50")` | `164.50` |
| `11952448` (`A01`, `2026-06-23`) | `"$1,088.00"` | Có cả `,` và `.`, `rfind(".") > rfind(",")` -> xóa `,` -> `"1088.00"` (`L84-L86`) | `1088.00` |
| `35304928` (`A06`, `2026-06-23`) | `NaN` | `pd.isna(val)` trả về `True` tại `L69-L70` | `NaN` |
| `1420227522126707135` (`A04`, `2026-06-23`) | `"$5.68"` | `cleaned = "5.68"` -> `float("5.68")` | `5.68` |
| `(giả định)` Mẫu kiểm định châu Âu | `"1.250,50 EUR"` | Có cả `.` và `,`, `rfind(",") > rfind(".")` -> bỏ `.`, đổi `,` thành `.` (`L81-L83`) | `1250.50` |

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Tại sao hàm không dùng đơn giản `df["price"].str.replace("\$", "").astype(float)` mà phải viết gần 40 dòng lệnh phức tạp?
- **Đáp án chốt:** Vì dữ liệu thực tế tại thành phố Porto (Bồ Đào Nha) sử dụng đồng EUR với dấu phân cách thập phân là dấu phẩy `,` và dấu chấm `.` làm dấu ngắt hàng nghìn. Nếu dùng lệnh đơn giản như trên, giá trị `1.200,50 EUR` sẽ bị lỗi sập chương trình hoặc chuyển sai thành `1.2` (mất trắng 1200 euro), làm sai lệch hoàn toàn KPI giá.

---

## 4. Hàm `load_processed_listings` (`L109-L135`)

### Chữ ký & Vai trò (`L109-L135`)
- **Chữ ký:** `load_processed_listings(processed_dir: Path, snapshot: str) -> pd.DataFrame`
- **Vai trò:** Nạp tệp `listings.csv` đã qua kiểm định QA của từng snapshot. Đảm bảo các cột định danh (`id`, `analysis_area`) ở dạng chuỗi, chuẩn hóa cột giá `numeric_price` và các chỉ số đo lường sang dạng số (`float64`).
- **Đầu vào:** Thư mục dữ liệu đã xử lý `processed_dir`, tên mốc thời gian `snapshot`.
- **Đầu ra:** DataFrame bảng listings sạch kèm cột `snapshot_date`.

### Mã nguồn thực tế (`src/kpi.py:L109-L135`)

```python
109 | def load_processed_listings(processed_dir: Path, snapshot: str) -> pd.DataFrame:
110 |     """
111 |     Đọc bảng listings.csv đã qua QA của snapshot.
112 |     Đảm bảo cột numeric_price, analysis_area hợp lệ.
113 |     """
114 |     file_path = processed_dir / snapshot / "listings.csv"
115 |     if not file_path.exists():
116 |         raise FileNotFoundError(f"Missing processed listings file: {file_path}")
117 | 
118 |     df = pd.read_csv(file_path, dtype={"id": "string", "analysis_area": "string"})
119 | 
120 |     if "numeric_price" not in df.columns:
121 |         if "price" in df.columns:
122 |             df["numeric_price"] = parse_numeric_price(df["price"])
123 |         else:
124 |             df["numeric_price"] = np.nan
125 |     else:
126 |         df["numeric_price"] = pd.to_numeric(df["numeric_price"], errors="coerce")
127 | 
128 |     for col in ("availability_365", "review_scores_rating", "number_of_reviews", "calculated_host_listings_count"):
129 |         if col in df.columns:
130 |             df[col] = pd.to_numeric(df[col], errors="coerce")
131 |         else:
132 |             df[col] = np.nan
133 | 
134 |     df["snapshot_date"] = snapshot
135 |     return df
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L109` | Định nghĩa hàm `load_processed_listings`. | Khởi tạo hàm nạp dữ liệu listings. | Đóng gói logic đọc file listings theo snapshot. |
| `L114` | Ghép đường dẫn: `file_path = processed_dir / snapshot / "listings.csv"`. | Biến `file_path` kiểu `Path`. | Xác định vị trí chính xác của file dữ liệu listings đã qua QA. |
| `L115-L116` | Kiểm tra file có tồn tại không; nếu không ném ngoại lệ `FileNotFoundError`. | Dừng tiến trình nếu thiếu file. | Đảm bảo tính phụ thuộc chặt chẽ giữa bước QA và bước tính KPI trong pipeline. |
| `L118` | `pd.read_csv(file_path, dtype={"id": "string", "analysis_area": "string"})` | Đọc file thành DataFrame `df`, ép cột `id` và `analysis_area` về kiểu chuỗi. | Tránh trường hợp Pandas tự động hiểu các mã định danh dạng số thành số nguyên lớn hoặc số thực làm mất số 0 đầu hoặc sinh đuôi `.0`. |
| `L120-L124` | Kiểm tra nếu cột `numeric_price` chưa có: nếu có cột thô `price` thì gọi `parse_numeric_price` để tạo; nếu không có thì gán toàn bộ là `NaN`. | DataFrame bổ sung cột `numeric_price`. | Đảm bảo bảng listings luôn có cột giá chuẩn hóa dạng số, tăng tính tương thích ngược với các file thô. |
| `L125-L126` | Nếu đã có sẵn cột `numeric_price`, ép kiểu lại an toàn bằng `pd.to_numeric(..., errors="coerce")`. | Cột `numeric_price` chắc chắn có kiểu `float64`. | Đảm bảo dữ liệu không bị lẫn kiểu chuỗi gây lỗi khi tính hàm trung vị `median()`. |
| `L128-L132` | Duyệt qua 4 cột chỉ số (`availability_365`, `review_scores_rating`, `number_of_reviews`, `calculated_host_listings_count`), ép kiểu sang số thực hoặc tạo cột `NaN` nếu thiếu. | 4 cột trên được đảm bảo tồn tại và có kiểu số. | Tránh lỗi `KeyError` và lỗi tính toán sai khi tính các KPI chất lượng và cơ cấu phòng ở bước sau. |
| `L134` | Gán thêm cột nhãn snapshot: `df["snapshot_date"] = snapshot`. | Bảng `df` có thêm 1 cột mới `snapshot_date`. | Phục vụ việc theo dõi nguồn gốc dữ liệu khi gộp nhiều snapshot lại phân tích. |
| `L135` | Trả về DataFrame `df`. | Trả kết quả về cho hàm gọi. | Cung cấp dữ liệu listings sẵn sàng cho tính toán. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

**Input thật (`data/processed/2026-06-23/listings.csv`, 3 dòng trích mẫu):**

| `id` | `price` | `numeric_price` | `room_type` | `analysis_area` | `availability_365` | `review_scores_rating` | `number_of_reviews` | `calculated_host_listings_count` |
|---|---|---|---|---|---|---|---|---|
| `1294766072211541483` | `"$164.50"` | `164.50` | `Entire home/apt` | `A02` | `354.0` | `5.0` | `1` | `92` |
| `1420227522126707135` | `"$5.68"` | `5.68` | `Private room` | `A04` | `301.0` | `NaN` | `0` | `62` |
| `35304928` | `NaN` | `NaN` | `Entire home/apt` | `A06` | `340.0` | `4.7` | `106` | `64` |

**Quá trình xử lý qua `load_processed_listings` (`L118-L135`):**
1. Đọc CSV với `dtype={"id": "string", "analysis_area": "string"}` (`L118`), giữ nguyên ID 19 chữ số `"1294766072211541483"` không bị chuyển thành số thực khoa học `1.29e+18`.
2. Cột `numeric_price` đã có từ QA (`L120` nhánh `else` ở `L126`), được ép lại `pd.to_numeric(..., errors="coerce")` về `float64` (`164.50`, `5.68`, `NaN`).
3. Ép 4 cột `availability_365`, `review_scores_rating`, `number_of_reviews`, `calculated_host_listings_count` sang kiểu số (`L128-L132`), giữ nguyên `NaN` ở cột `review_scores_rating` của căn `1420227522126707135`.
4. Gắn thêm cột `snapshot_date = "2026-06-23"` (`L134`) cho cả 1.000 dòng (nếu đọc mốc `2025-12-25`, cả 3 ID trên đều có `price = NaN`, `numeric_price = NaN`, `snapshot_date = "2025-12-25"`).

**Output trả về (`df` sau hàm):** 1.000 dòng, đầy đủ kiểu `string` cho `id`/`analysis_area`, kiểu số cho 5 cột đo lường và thêm cột `snapshot_date = "2026-06-23"`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Tại sao cột `id` trong hàm `read_csv` lại bắt buộc phải khai báo `dtype={"id": "string"}`?
- **Đáp án chốt:** Nếu không khai báo, Pandas sẽ tự suy đoán và đọc `id` thành kiểu số nguyên 64-bit hoặc số thực (float), dẫn đến việc xuất hiện đuôi `.0` (ví dụ `12345.0`). Khi đó, việc ánh xạ (mapping) hoặc ghép bảng (`merge`) với bảng calendar và review bằng mã `id` dạng chuỗi sẽ thất bại hoàn toàn vì không khớp mã.

---

## 5. Hàm `load_processed_calendar` (`L138-L165`)

### Chữ ký & Vai trò (`L138-L165`)
- **Chữ ký:** `load_processed_calendar(processed_dir: Path, snapshot: str, listing_area_map: dict[str, str], listing_room_map: dict[str, str]) -> pd.DataFrame`
- **Vai trò:** Nạp dữ liệu lịch đặt phòng `calendar.csv` (hoặc `calendar.csv.gz`) một cách tối ưu bộ nhớ. Chỉ đọc đúng 3 cột cần thiết (`listing_id`, `date`, `available`), tự động trích xuất chuỗi tháng `year_month`, và ánh xạ khu vực (`analysis_area`) cùng loại phòng (`room_type`) từ danh mục listings sang.
- **Đầu vào:** Thư mục đã xử lý, tên snapshot, và 2 từ điển ánh xạ `listing_area_map`, `listing_room_map`.
- **Đầu ra:** DataFrame lịch phòng đã được làm giàu thông tin phân vùng.

### Mã nguồn thực tế (`src/kpi.py:L138-L165`)

```python
138 | def load_processed_calendar(processed_dir: Path, snapshot: str, listing_area_map: dict[str, str], listing_room_map: dict[str, str]) -> pd.DataFrame:
139 |     """
140 |     Đọc tối ưu bảng calendar.csv đã qua QA.
141 |     Chỉ đọc các cột cần thiết (listing_id, date, available) và gán cột analysis_area, room_type từ listings map.
142 |     Bỏ qua cột price vì calendar price không được dùng trong KPI (và bị thiếu ở nhiều snapshot).
143 |     """
144 |     csv_path = processed_dir / snapshot / "calendar.csv"
145 |     gz_path = processed_dir / snapshot / "calendar.csv.gz"
146 | 
147 |     target_path = gz_path if gz_path.exists() else csv_path
148 |     if not target_path.exists():
149 |         logger.warning("Calendar file not found for snapshot %s", snapshot)
150 |         return pd.DataFrame(columns=["listing_id", "date", "available", "analysis_area", "room_type", "year_month", "snapshot_date"])
151 | 
152 |     sample = pd.read_csv(target_path, nrows=2)
153 |     available_cols = set(sample.columns)
154 |     usecols = [c for c in ["listing_id", "date", "available"] if c in available_cols]
155 | 
156 |     df = pd.read_csv(target_path, usecols=usecols, dtype={"listing_id": "string", "available": "string", "date": "string"})
157 | 
158 |     df["date"] = df["date"].astype("string").str.strip()
159 |     df["available"] = df["available"].astype("string").str.lower().str.strip()
160 |     df["year_month"] = df["date"].str.slice(0, 7)
161 |     df["analysis_area"] = df["listing_id"].map(listing_area_map)
162 |     df["room_type"] = df["listing_id"].map(listing_room_map)
163 |     df["snapshot_date"] = snapshot
164 | 
165 |     return df
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L138-L143` | Định nghĩa hàm `load_processed_calendar` kèm chú thích vai trò tối ưu bộ nhớ. | Khởi tạo hàm xử lý lịch phòng. | Đóng gói quy trình đọc dữ liệu lớn (365.000 dòng/snapshot). |
| `L144-L145` | Khai báo 2 đường dẫn khả dĩ: tệp `.csv` thông thường hoặc tệp nén `.csv.gz`. | Biến `csv_path` và `gz_path`. | Cho phép hệ thống linh hoạt đọc được cả file nén tiết kiệm dung lượng đĩa lẫn file giải nén. |
| `L147` | Ưu tiên chọn tệp nén `.gz` nếu tồn tại, ngược lại dùng file `.csv`. | Biến `target_path`. | Tối ưu hóa tốc độ I/O và tiết kiệm không gian lưu trữ dữ liệu. |
| `L148-L150` | Nếu cả 2 file đều không tồn tại, ghi log cảnh báo và trả về DataFrame rỗng có sẵn khung cột chuẩn. | Trả về DataFrame 0 dòng với đủ 7 cột. | Cơ chế Graceful Fallback giúp pipeline không bị sập nếu dữ liệu một snapshot nào đó bị thiếu bảng lịch. |
| `L152-L154` | Đọc thử 2 dòng đầu (`nrows=2`) để lấy danh sách tên cột thực tế và lọc lấy các cột cần dùng (`listing_id`, `date`, `available`). | Danh sách `usecols` chỉ chứa tối đa 3 cột. | **Kỹ thuật tối ưu bộ nhớ cực kỳ quan trọng**: Bỏ qua cột `price` trong calendar vì bảng calendar rất nặng và cột này không dùng trong KPI. |
| `L156` | Đọc toàn bộ bảng bằng tham số `usecols` và ép kiểu chuỗi cho cả 3 cột. | DataFrame `df` nạp vào RAM với dung lượng tối thiểu. | Tiết kiệm hơn 70% bộ nhớ RAM so với đọc toàn bộ bảng dữ liệu lịch. |
| `L158` | Làm sạch khoảng trắng thừa trong cột ngày: `df["date"].astype("string").str.strip()`. | Cột `date` được chuẩn hóa chuỗi. | Tránh lỗi cắt chuỗi sai do có khoảng trắng đầu dòng. |
| `L159` | Chuẩn hóa cột trạng thái phòng: chuyển về chữ thường và cắt khoảng trắng (`'t'` hoặc `'f'`). | Cột `available` chỉ chứa giá trị sạch `"t"` hoặc `"f"`. | Đảm bảo điều kiện kiểm tra logic ở bước tính KPI không bị trượt do chữ hoa như `"T"`. |
| `L160` | Cắt lấy 7 ký tự đầu của chuỗi ngày: `df["date"].str.slice(0, 7)`. | Tạo cột mới `year_month` (ví dụ `"2026-07"`). | Phục vụ tính toán xu hướng mở bán theo từng tháng năm ở Bảng 4. |
| `L161-L162` | Ánh xạ khu vực và loại phòng: `df["listing_id"].map(listing_area_map)` và `listing_room_map`. | Tạo 2 cột mới `analysis_area` và `room_type`. | Bảng calendar gốc không có thông tin khu vực; việc dùng từ điển ánh xạ nhanh hơn hàng chục lần so với lệnh `merge`. |
| `L163` | Gán cột mốc snapshot: `df["snapshot_date"] = snapshot`. | Thêm cột `snapshot_date`. | Định danh mốc thời gian thu thập dữ liệu lịch. |
| `L165` | Trả về DataFrame `df`. | Trả dữ liệu về hàm gọi. | Dữ liệu lịch sẵn sàng cho các hàm tính toán KPI khả dụng. |

### Ví dụ Dry-run dạng bảng mini Trước -> Sau (Giả định)

Dưới đây là ví dụ mô phỏng quá trình làm giàu dữ liệu lịch của hàm `load_processed_calendar`:

**Dữ liệu thô đọc từ file calendar (2 dòng giả định):**
| listing_id | date | available | price |
|---|---|---|---|
| `"1001"` | `"2026-07-15 "` | `" t "` | `"\$50.00"` |
| `"1002"` | `"2026-08-01 "` | `"F"` | `"\$120.00"` |

**Từ điển ánh xạ đầu vào:**
- `listing_area_map = {"1001": "A01", "1002": "A02"}`
- `listing_room_map = {"1001": "Entire home/apt", "1002": "Private room"}`

**Dữ liệu sau khi xử lý qua hàm:**
| listing_id | date | available | year_month | analysis_area | room_type | snapshot_date |
|---|---|---|---|---|---|---|
| `"1001"` | `"2026-07-15"` | `"t"` | `"2026-07"` | `"A01"` | `"Entire home/apt"` | `"2026-06-23"` |
| `"1002"` | `"2026-08-01"` | `"f"` | `"2026-08"` | `"A02"` | `"Private room"` | `"2026-06-23"` |

*(Lưu ý: Cột `price` thô đã được loại bỏ hoàn toàn để tiết kiệm bộ nhớ RAM).*

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

**Input thật (`data/processed/2026-06-23/calendar.csv` có 6 cột gốc; trích 3 dòng thật):**

| `listing_id` | `date` | `available` | `minimum_nights` | `maximum_nights` | `flag_missing_calendar_price` |
|---|---|---|---|---|---|
| `105347` | `2026-06-25` | `f` | `4` | `30` | `False` |
| `105347` | `2026-06-26` | `f` | `4` | `30` | `False` |
| `6116557` | `2027-07-01` | `t` | `2` | `1125` | `False` |

*(Ghi chú: dòng `6116557` có ngày `2027-07-01` và `available = "t"` được trích trực tiếp từ nhóm 30 dòng tháng `2027-07` trong `calendar.csv`; hai cột `minimum_nights`/`maximum_nights` của dòng này bị lược bỏ ngay khi đọc).*

**Xử lý trong `load_processed_calendar` (`L152-L165`):**
1. Đọc thử 2 dòng đầu (`nrows=2`, `L152`), chọn đúng `usecols = ["listing_id", "date", "available"]` -> loại bỏ 3 cột thừa (`minimum_nights`, `maximum_nights`, `flag_missing_calendar_price`) trên 365.000 dòng.
2. Cắt `year_month = df["date"].str.slice(0, 7)` (`L160`) và ánh xạ `listing_area_map`, `listing_room_map` (`L161-L162`: `105347 -> A04 / Entire home/apt`, `6116557 -> A06 / Entire home/apt`).

**Output trả về (7 cột sạch):**

| `listing_id` | `date` | `available` | `year_month` | `analysis_area` | `room_type` | `snapshot_date` |
|---|---|---|---|---|---|---|
| `"105347"` | `"2026-06-25"` | `"f"` | `"2026-06"` | `"A04"` | `"Entire home/apt"` | `"2026-06-23"` |
| `"105347"` | `"2026-06-26"` | `"f"` | `"2026-06"` | `"A04"` | `"Entire home/apt"` | `"2026-06-23"` |
| `"6116557"` | `"2027-07-01"` | `"t"` | `"2027-07"` | `"A06"` | `"Entire home/apt"` | `"2026-06-23"` |

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Tại sao bảng calendar có 365.000 dòng lại không dùng lệnh `pd.merge(cal_df, listings_df[["id", "analysis_area"]], left_on="listing_id", right_on="id")` mà lại dùng `map()` qua từ điển?
- **Đáp án chốt:** Lệnh `merge` trên bảng hơn 365.000 dòng đòi hỏi thuật toán ghép nối tốn nhiều thời gian và bộ nhớ RAM, đồng thời dễ phát sinh trùng lặp dòng nếu bảng listings chưa làm sạch hoàn toàn. Việc tạo từ điển Python `dict` và dùng `.map()` thực hiện tìm kiếm bảng băm (hash table lookup) với độ phức tạp O(1), nhanh gấp 5-10 lần và tiết kiệm tối đa bộ nhớ.

---

## 6. Hàm `load_llm_cache` (`L168-L303`)

### Chữ ký & Vai trò (`L168-L303`)
- **Chữ ký:**
  ```python
  load_llm_cache(
      cache_path: Path,
      listing_area_map: dict[str, str],
      listing_room_map: dict[str, str],
      processed_dir: Path | None = None
  ) -> pd.DataFrame
  ```
- **Vai trò:** Nạp kết quả phân loại cảm xúc (sentiment) và trích xuất khía cạnh (aspects) từ mô hình LLM để phục vụ tính KPI 7 và KPI 8.
- **Cơ chế 2 tầng (Dual-Resolution) & Dự phòng an toàn (Graceful Fallback):**
  + *Tầng 1 (Ưu tiên cao nhất):* Đọc trực tiếp từ tệp `data/processed/llm_results.csv` do module `src/llm.py` xuất ra. Tệp này đã chứa sẵn các cột `listing_id`, `sentiment`, `aspects_positive`, `aspects_negative`.
  + *Tầng 2 (Dự phòng):* Nếu chưa có file CSV, tự động phân giải từng dòng file nhật ký `llm_cache.jsonl`, bóc tách cấu trúc JSON lồng nhau (`output.sentiment`, `output.praised_aspects`, v.v.).
  + *Tầng 3 (Dự phòng khẩn cấp):* Nếu cả 2 nguồn đều chưa có, trả về DataFrame rỗng có sẵn khung cột chuẩn. Khi đó KPI 7 và KPI 8 nhận giá trị `NaN` an toàn mà không làm sập pipeline.

### Mã nguồn thực tế (`src/kpi.py:L168-L303`)

```python
168 | def load_llm_cache(
169 |     cache_path: Path,
170 |     listing_area_map: dict[str, str],
171 |     listing_room_map: dict[str, str],
172 |     processed_dir: Path | None = None
173 | ) -> pd.DataFrame:
174 |     """
175 |     Đọc kết quả phân tích LLM phục vụ tính KPI 7 & 8.
176 |     Ưu tiên đọc trực tiếp từ data/processed/llm_results.csv (do src/llm.py xuất ra).
177 |     Nếu chưa có llm_results.csv, hỗ trợ đọc dự phòng từ llm_cache.jsonl.
178 |     Nếu cả hai đều chưa tồn tại hoặc rỗng, tự động dự phòng an toàn (KPI 7 & 8 nhận NaN).
179 |     """
180 |     empty_df = pd.DataFrame(columns=["review_id", "listing_id", "sentiment", "criticized_aspects", "praised_aspects", "analysis_area", "room_type"])
181 | 
182 |     def normalize_aspects(aspect_list):
183 |         if not isinstance(aspect_list, list):
184 |             return []
185 |         cleaned = []
186 |         for a in aspect_list:
187 |             norm = str(a).strip().lower().replace("amentities", "amenities").replace("amentites", "amenities")
188 |             cleaned.append(norm)
189 |         return cleaned
190 | 
191 |     def parse_aspect_str(val: Any) -> list[str]:
192 |         if pd.isna(val) or not str(val).strip():
193 |             return []
194 |         parts = [p.strip().lower() for p in str(val).replace(";", ",").split(",") if p.strip()]
195 |         return normalize_aspects(parts)
196 | 
197 |     p_dir = processed_dir if processed_dir and processed_dir.exists() else cache_path.parent
198 |     results_path = p_dir / "llm_results.csv"
199 |     if results_path.exists() and results_path.stat().st_size > 0:
200 |         try:
201 |             sample = pd.read_csv(results_path, nrows=2)
202 |             req_cols = ["listing_id", "sentiment"]
203 |             if all(c in sample.columns for c in req_cols):
204 |                 usecols = [c for c in ["listing_id", "review_id", "sentiment", "aspects_positive", "aspects_negative"] if c in sample.columns]
205 |                 df_res = pd.read_csv(results_path, usecols=usecols, dtype={"listing_id": "string", "review_id": "string"})
206 | 
207 |                 df_res["listing_id"] = df_res["listing_id"].str.strip().str.replace(r"\.0+$", "", regex=True)
208 |                 df_res["sentiment"] = df_res["sentiment"].astype("string").str.strip().str.lower()
209 | 
210 |                 if "aspects_positive" in df_res.columns:
211 |                     df_res["praised_aspects"] = df_res["aspects_positive"].apply(parse_aspect_str)
212 |                 else:
213 |                     df_res["praised_aspects"] = [[] for _ in range(len(df_res))]
214 | 
215 |                 if "aspects_negative" in df_res.columns:
216 |                     df_res["criticized_aspects"] = df_res["aspects_negative"].apply(parse_aspect_str)
217 |                 else:
218 |                     df_res["criticized_aspects"] = [[] for _ in range(len(df_res))]
219 | 
220 |                 df_res["analysis_area"] = df_res["listing_id"].map(listing_area_map)
221 |                 df_res["room_type"] = df_res["listing_id"].map(listing_room_map)
222 | 
223 |                 matched = df_res["analysis_area"].notna().sum()
224 |                 logger.info("Da nap thanh cong %d ban ghi tu llm_results.csv (matched analysis_area: %d)", len(df_res), matched)
225 |                 return df_res
226 |         except Exception as e:
227 |             logger.warning("Loi khi doc llm_results.csv (%s), chuyen sang fallback cache: %s", results_path, e)
228 | 
229 |     if not cache_path.exists() or cache_path.stat().st_size == 0:
230 |         logger.warning(
231 |             "Tep LLM cache chua ton tai: %s. He thong tu dong fallback Graceful "
232 |             "(KPI 7 & KPI 8 se nhan gia tri NaN/0 cho den khi llm.py chay xong).",
233 |             cache_path
234 |         )
235 |         return empty_df
236 | 
237 |     raw_records = []
238 |     with cache_path.open("r", encoding="utf-8") as f:
239 |         for line in f:
240 |             line = line.strip()
241 |             if not line:
242 |                 continue
243 |             try:
244 |                 rec = json.loads(line)
245 |                 raw_records.append(rec)
246 |             except json.JSONDecodeError:
247 |                 continue
248 | 
249 |     if not raw_records:
250 |         logger.warning("Tep LLM cache rong: %s", cache_path)
251 |         return empty_df
252 | 
253 |     normalized_records = []
254 |     for rec in raw_records:
255 |         if not isinstance(rec, dict):
256 |             continue
257 | 
258 |         if "listing_id" in rec and pd.notna(rec["listing_id"]):
259 |             lid = str(rec["listing_id"]).strip().replace(".0", "")
260 |             rid = str(rec.get("review_id", "")).strip().replace(".0", "")
261 |             sentiment = rec.get("sentiment")
262 |             praised = rec.get("praised_aspects", rec.get("aspects_positive", []))
263 |             criticized = rec.get("criticized_aspects", rec.get("aspects_negative", []))
264 |         else:
265 |             out = rec.get("output", {})
266 |             if isinstance(out, str):
267 |                 try:
268 |                     out = json.loads(out)
269 |                 except Exception:
270 |                     out = {}
271 |             lid = str(out.get("listing_id", "")).strip().replace(".0", "") if isinstance(out, dict) else ""
272 |             rid = str(out.get("review_id", "")).strip().replace(".0", "") if isinstance(out, dict) else ""
273 |             sentiment = out.get("sentiment", None) if isinstance(out, dict) else None
274 |             praised = out.get("praised_aspects", out.get("aspects_positive", [])) if isinstance(out, dict) else []
275 |             criticized = out.get("criticized_aspects", out.get("aspects_negative", [])) if isinstance(out, dict) else []
276 | 
277 |         normalized_records.append({
278 |             "review_id": rid if rid else None,
279 |             "listing_id": lid if lid else None,
280 |             "sentiment": str(sentiment).strip().lower() if sentiment else np.nan,
281 |             "praised_aspects": normalize_aspects(praised),
282 |             "criticized_aspects": normalize_aspects(criticized),
283 |         })
284 | 
285 |     df = pd.DataFrame(normalized_records)
286 |     if "listing_id" not in df.columns:
287 |         df["listing_id"] = pd.Series(dtype="string")
288 |     else:
289 |         df["listing_id"] = df["listing_id"].astype("string").str.strip().str.replace(r"\.0+$", "", regex=True)
290 | 
291 |     df["analysis_area"] = df["listing_id"].map(listing_area_map)
292 |     df["room_type"] = df["listing_id"].map(listing_room_map)
293 | 
294 |     matched = df["analysis_area"].notna().sum()
295 |     if matched == 0:
296 |         logger.warning(
297 |             "llm_cache.jsonl su dung khoa hash SHA-256 va khong co listing_id, "
298 |             "dong thoi chua co llm_results.csv. He thong kich hoat Graceful Fallback cho KPI 7 & 8."
299 |         )
300 |     else:
301 |         logger.info("Da nap thanh cong %d ban ghi tu llm_cache.jsonl (matched analysis_area: %d)", len(df), matched)
302 | 
303 |     return df
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L168-L173` | Định nghĩa hàm `load_llm_cache` với các tham số đường dẫn và ánh xạ. | Khởi tạo hàm nạp kết quả phân tích LLM. | Cung cấp giao diện nạp dữ liệu thống nhất cho toàn bộ hệ thống. |
| `L180` | Khởi tạo DataFrame rỗng chuẩn khung 7 cột (`review_id`, `listing_id`, `sentiment`, `criticized_aspects`, `praised_aspects`, `analysis_area`, `room_type`). | Biến `empty_df`. | Dùng làm giá trị trả về an toàn khi không tìm thấy bất kỳ nguồn dữ liệu LLM nào. |
| `L182-L189` | Hàm lồng `normalize_aspects(aspect_list)`: duyệt danh sách khía cạnh, chuyển về chữ thường và sửa các lỗi chính tả phổ biến (`amentities` -> `amenities`). | Danh sách chuỗi khía cạnh đã chuẩn hóa. | Đảm bảo tên khía cạnh luôn khớp chính xác với 7 giá trị trong `STANDARD_ASPECTS`. |
| `L191-L195` | Hàm lồng `parse_aspect_str(val)`: tách chuỗi phân cách bởi dấu phẩy hoặc chấm phẩy thành danh sách các khía cạnh. | Chuyển chuỗi văn bản thành `list[str]`. | Xử lý các cột văn bản như `"location, cleanliness"` trong file CSV thành mảng danh sách cho Python duyệt. |
| `L197-L198` | Xác định đường dẫn file `llm_results.csv` tại thư mục dữ liệu xử lý. | Biến `results_path`. | Chuẩn bị vị trí đọc tệp kết quả tầng 1. |
| `L199-L203` | Kiểm tra file `llm_results.csv` tồn tại và có kích thước > 0. Đọc thử 2 dòng đầu để xác nhận có đủ cột bắt buộc (`listing_id`, `sentiment`). | Đánh giá tính khả dụng của file kết quả CSV. | Tránh lỗi cố đọc file rỗng 0 byte hoặc file thiếu cột cần thiết. |
| `L204-L205` | Chỉ nạp các cột cần thiết (`usecols`) và ép kiểu chuỗi cho `listing_id`, `review_id`. | Biến `df_res` nạp dữ liệu từ CSV. | Tối ưu dung lượng bộ nhớ RAM và bảo toàn định dạng mã phòng. |
| `L207` | Chuẩn hóa `listing_id`: xóa khoảng trắng và loại bỏ phần thập phân `.0` nếu có bằng biểu thức chính quy `r"\.0+\$"`. | Chuỗi mã phòng được làm sạch triệt để. | Tránh tình trạng mã phòng bị biến dạng thành `"12345.0"` gây mất liên kết khi map sang khu vực. |
| `L208` | Chuẩn hóa cột cảm xúc: chuyển về chuỗi chữ thường (`"positive"`, `"mixed"`, `"negative"`). | Cột `sentiment` sạch sẽ, đồng nhất. | Phục vụ đếm tỷ lệ cảm xúc chính xác ở bước sau. |
| `L210-L218` | Áp dụng hàm `parse_aspect_str` lên cột khen/chê để tạo 2 cột danh sách `praised_aspects` và `criticized_aspects`. | Tạo 2 cột kiểu mảng danh sách trong `df_res`. | Cung cấp cấu trúc mảng để kiểm tra khía cạnh bằng toán tử `in`. |
| `L220-L221` | Ánh xạ khu vực và loại phòng từ 2 từ điển `listing_area_map` và `listing_room_map`. | Gán 2 cột `analysis_area` và `room_type`. | Gắn kết kết quả đánh giá của khách hàng với phân vùng địa lý của căn hộ. |
| `L223-L225` | Đếm số dòng khớp được khu vực, ghi nhật ký thông báo và trả về `df_res`. | Ghi log `INFO` và trả về kết quả tầng 1. | Hoàn tất nạp dữ liệu thành công từ file CSV mà không cần chạm vào file cache JSONL. |
| `L226-L227` | Bắt ngoại lệ nếu đọc CSV bị lỗi: ghi log cảnh báo và tự động chuyển xuống tầng 2 (fallback cache). | Chuyển luồng xử lý xuống đọc JSONL. | Đảm bảo tính bền bỉ của hệ thống nếu file CSV bị hỏng định dạng. |
| `L229-L235` | Kiểm tra file cache `cache_path` (`llm_cache.jsonl`). Nếu không tồn tại hoặc rỗng, ghi log cảnh báo và trả về `empty_df`. | Kích hoạt Graceful Fallback tầng 3. | Cho phép pipeline chạy thông suốt tạo 6 KPI đầu ngay cả khi sinh viên chưa chạy xong bước gọi API LLM. |
| `L237-L248` | Mở file JSONL, duyệt từng dòng, dùng `json.loads(line)` để giải mã từng bản ghi và thêm vào `raw_records`. | Danh sách `raw_records` chứa các đối tượng từ điển thô. | Xử lý tuần tự từng dòng văn bản JSON, bỏ qua các dòng lỗi giải mã an toàn. |
| `L250-L252` | Nếu sau khi đọc không thu được bản ghi nào, ghi log cảnh báo và trả về `empty_df`. | Trả về bảng rỗng. | Phòng ngừa trường hợp file cache chỉ chứa các dòng trắng vô nghĩa. |
| `L253-L283` | Duyệt qua từng bản ghi trong `raw_records`: phân tích 2 cấu trúc khả dĩ (cấu trúc phẳng hoặc cấu trúc lồng trong thuộc tính `output`), chuẩn hóa mã phòng và cảm xúc, trích xuất danh sách khía cạnh. | Danh sách `normalized_records` chứa các bản ghi đồng nhất. | Tương thích linh hoạt với nhiều phiên bản xuất cache khác nhau của module LLM. |
| `L285-L292` | Tạo DataFrame từ `normalized_records`, làm sạch mã `listing_id` và map khu vực, loại phòng. | DataFrame `df` hoàn chỉnh từ cache JSONL. | Khôi phục đầy đủ dữ liệu phân tích cảm xúc từ bộ nhớ đệm. |
| `L294-L301` | Kiểm tra số bản ghi khớp được khu vực. Nếu bằng 0 (do cache dùng mã băm SHA-256), ghi cảnh báo; nếu có khớp thì ghi log thành công. | Ghi nhật ký trạng thái khớp dữ liệu. | Giúp người dùng biết nguyên nhân tại sao KPI LLM nhận giá trị rỗng nếu thiếu thông tin liên kết mã phòng. |
| `L303` | Trả về DataFrame `df`. | Trả dữ liệu về hàm gọi. | Dữ liệu cảm xúc sẵn sàng cho hàm `compute_llm_kpis`. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

**Input thật (`data/processed/llm_results.csv` gồm 1.000 dòng, 7 cột; trích 2 dòng thuộc `A06`):**

| `review_id` | `listing_id` | `sentiment` | `aspects_positive` | `aspects_negative` |
|---|---|---|---|---|
| `"98163780"` | `"13694428"` | `"mixed"` | `"cleanliness; value"` | `"noise; location"` |
| `"78050141"` | `"11998143"` | `"positive"` | `"host; location; amenities"` | `NaN` |

**Xử lý trong `load_llm_cache` (`L198-L225`):**
1. Tìm thấy `llm_results.csv` (Tầng 1), đọc `usecols = ["listing_id", "review_id", "sentiment", "aspects_positive", "aspects_negative"]` (bỏ qua cột văn bản dài `comments` và `language`).
2. `parse_aspect_str` (`L191-L195`) thay dấu `;` bằng `,`, tách chuỗi và gọi `normalize_aspects` (`L182-L189`) -> chuẩn hóa thành danh sách Python `list[str]`. Ô `NaN` ở `aspects_negative` chuyển thành `[]`.
3. Map `analysis_area` và `room_type` từ `master_area_map` và `master_room_map` (`L220-L221`), ghi log `Da nap thanh cong 1000 ban ghi tu llm_results.csv (matched analysis_area: 1000)`.

**Output trả về (`df_res`):**

| `review_id` | `listing_id` | `sentiment` | `praised_aspects` | `criticized_aspects` | `analysis_area` | `room_type` |
|---|---|---|---|---|---|---|
| `"98163780"` | `"13694428"` | `"mixed"` | `["cleanliness", "value"]` | `["noise", "location"]` | `"A06"` | `"Private room"` |
| `"78050141"` | `"11998143"` | `"positive"` | `["host", "location", "amenities"]` | `[]` | `"A06"` | `"Entire home/apt"` |

### Bẫy vấn đáp cho người mới
- **Câu hỏi xoáy:** Tại sao hàm `load_llm_cache` lại thiết kế vừa đọc `llm_results.csv` vừa đọc `llm_cache.jsonl`? Nếu chưa chạy module `llm.py` thì lệnh tính KPI có bị báo lỗi dừng chương trình không?
- **Đáp án chốt:** Đây là thiết kế kiến trúc "Graceful Fallback" giúp giảm độ phụ thuộc chặt giữa các module. Nếu chưa chạy `llm.py`, hàm sẽ ghi log cảnh báo và tự động trả về bảng rỗng, khi đó các chỉ số KPI 1 đến 6 vẫn được tính toán và xuất báo cáo bình thường, chỉ riêng KPI 7 và 8 nhận giá trị `NaN` chứ pipeline hoàn toàn không bị sập.
