<!-- covers: evaluate.py L1-L115 -->
# Giải Phẫu Chi Tiết: Nạp Dữ Liệu Và Tính Metric Sắc Thái (evaluate.py L1-L115)

Tệp mã nguồn: [evaluate.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/src/evaluate.py)
Tài liệu tổng quan: [README.md](README.md)
Phần tiếp theo: [02_metric_aspect_va_bao_cao.md](02_metric_aspect_va_bao_cao.md)
Tệp mô hình cơ sở: [baseline.py](../04_baseline/README.md)
Tệp mô hình LLM: [llm.py](../05_llm/README.md)
Báo cáo kết quả thực tế: [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md)

---

## PHẦN 1: IMPORTS, HẰNG SỐ VÀ KHỞI TẠO HỆ THỐNG (L1 - L37)

### Chữ ký và Vai trò (L1 - L37)
Khai báo các thư viện (Pathlib, Re, Argparse, Pandas, Numpy, PyYAML) và thiết lập các hằng số toàn cục gồm danh sách cột kiểm toán `COLS`, 7 khía cạnh mặc định `DEFAULT_ASPECTS`, các đường dẫn tệp tin và 3 lớp sắc thái `SENTIMENT_CLASSES`.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
  1 | """
  2 | evaluate.py
  3 | Đánh giá hiệu năng của mô hình LLM và Baseline so với Nhãn tay.
  4 | 
  5 | Tập trung trích xuất: review_id, listing_id, sentiment, aspects_positive, aspects_negative.
  6 | Ghép trực tiếp qua ['review_id', 'listing_id'].
  7 | 
  8 | Chỉ số đánh giá:
  9 | 1. Sentiment: Macro F1 (đa lớp - multi-class), Accuracy, Precision/Recall/F1 theo từng lớp, Confusion Matrix.
 10 | 2. Aspect Positive & Negative: Micro & Macro Precision, Recall, F1 (đa nhãn - multi-label 7 khía cạnh).
 11 | 
 12 | So sánh 2 cặp:
 13 | - Cặp 1: LLM vs NHÃN TAY
 14 | - Cặp 2: BASELINE vs NHÃN TAY
 15 | Xuất kết quả ra terminal và lưu vào file md.
 16 | """
 17 | 
 18 | from pathlib import Path
 19 | import re
 20 | import argparse
 21 | import pandas as pd
 22 | import numpy as np
 23 | import yaml
 24 | 
 25 | PROJECT_ROOT = Path(__file__).resolve().parents[1]
 26 | DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "porto.yaml"
 27 | COLS = ["review_id", "listing_id", "sentiment", "aspects_positive", "aspects_negative"]
 28 | DEFAULT_ASPECTS = ["location", "cleanliness", "host", "value", "amenities", "noise", "safety"]
 29 | ASPECTS = DEFAULT_ASPECTS
 30 | 
 31 | NHAN_CSV = PROJECT_ROOT / "data/samples/nhan_tay.csv"
 32 | LLM_CSV = PROJECT_ROOT / "data/processed/llm_results.csv"
 33 | BASELINE_CSV = PROJECT_ROOT / "data/processed/baseline_results.csv"
 34 | OUTPUT_MD = PROJECT_ROOT / "reports/ket_qua_evaluate.md"
 35 | 
 36 | SENTIMENT_CLASSES = ["positive", "mixed", "negative"]
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L1-L16 | Docstring mô tả mục tiêu kiểm toán và đánh giá mô hình LLM và Baseline so với Nhãn tay. | Không đổi biến. | Cung cấp tài liệu hướng dẫn nghiệp vụ cho hệ thống. |
| L18 | `from pathlib import Path` | Nạp lớp `Path` xử lý đường dẫn tệp tin. | Đảm bảo đường dẫn hoạt động đúng trên cả Windows và Linux. |
| L19 | `import re` | Nạp module Regular Expression. | Cần để tách và chuẩn hóa chuỗi khía cạnh đa nhãn. |
| L20 | `import argparse` | Nạp bộ phân giải tham số dòng lệnh. | Cho phép tùy biến tham số khi gọi qua terminal. |
| L21 | `import pandas as pd` | Nạp thư viện thao tác bảng dữ liệu. | Cần để đọc, lọc, ghép (merge) và xử lý DataFrame. |
| L22 | `import numpy as np` | Nạp thư viện tính toán khoa học NumPy. | Dùng hàm `np.mean` để tính Macro F1, Macro Precision, Macro Recall. |
| L23 | `import yaml` | Nạp thư viện đọc cấu hình PyYAML. | Cần để nạp thông tin từ tệp [porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml). |
| L25 | `PROJECT_ROOT = Path(__file__).resolve().parents[1]` | Xác định thư mục gốc dự án (lên 2 cấp thư mục từ `src/evaluate.py`). | Tránh lỗi sai đường dẫn tuyệt đối giữa các máy tính khác nhau. |
| L26 | `DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "porto.yaml"` | Đường dẫn mặc định tới tệp cấu hình của Porto. | Cung cấp đường dẫn dự phòng nếu không truyền cờ `--config`. |
| L27 | `COLS = ["review_id", "listing_id", "sentiment", "aspects_positive", "aspects_negative"]` | Danh sách 5 cột cốt lõi bắt buộc phải có để thực hiện kiểm toán so sánh. | Đảm bảo chỉ lấy đúng các cột nghiệp vụ, loại bỏ các cột dư thừa. |
| L28 | `DEFAULT_ASPECTS = ["location", "cleanliness", "host", "value", "amenities", "noise", "safety"]` | Danh sách 7 khía cạnh quản lý lưu trú của Porto. | Định hướng đánh giá theo đúng 7 tiêu chí bắt buộc. |
| L29 | `ASPECTS = DEFAULT_ASPECTS` | Gán danh sách khía cạnh mặc định vào biến toàn cục `ASPECTS`. | Cung cấp biến tham chiếu sẵn cho các hàm đánh giá. |
| L31 | `NHAN_CSV = PROJECT_ROOT / "data/samples/nhan_tay.csv"` | Đường dẫn mặc định tới tệp 100 nhãn tay chuẩn. | Tệp Ground Truth dùng để chấm điểm hai mô hình. |
| L32 | `LLM_CSV = PROJECT_ROOT / "data/processed/llm_results.csv"` | Đường dẫn tới tệp kết quả dự đoán của mô hình Gemini LLM. | Tệp kết quả của mô hình AI cần được đánh giá. |
| L33 | `BASELINE_CSV = PROJECT_ROOT / "data/processed/baseline_results.csv"` | Đường dẫn tới tệp kết quả dự đoán của Baseline (VADER). | Tệp kết quả của mô hình cơ sở cần được đối chứng. |
| L34 | `OUTPUT_MD = PROJECT_ROOT / "reports/ket_qua_evaluate.md"` | Đường dẫn tới tệp báo cáo Markdown kết quả kiểm toán. | Nơi lưu trữ báo cáo hoàn chỉnh để trình lên Hội đồng. |
| L36 | `SENTIMENT_CLASSES = ["positive", "mixed", "negative"]` | Danh sách 3 lớp sắc thái tiêu chuẩn của bài toán. | Định hình không gian nhãn để lập ma trận nhầm lẫn (Confusion Matrix). |

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao danh sách `COLS` lại phải có cả `listing_id` và `review_id`?
  - *Đáp án*: Đây là khóa kết hợp (composite key) đảm bảo tính duy nhất tuyệt đối của một đánh giá trong hệ thống Inside Airbnb, tránh nhầm lẫn dữ liệu khi ghép nối bảng.
- **Câu hỏi 2**: Nếu bỏ qua `numpy` và tự tính trung bình cộng bằng Python thuần có được không?
  - *Đáp án*: Hoàn toàn được, nhưng sử dụng `np.mean()` ngắn gọn hơn, tối ưu tốc độ hơn và xử lý an toàn các trường hợp danh sách rỗng hoặc chứa giá trị đặc biệt.

---

## PHẦN 2: HÀM XỬ LÝ CHUỖI KHÍA CẠNH PARSE_ASPECTS (L39 - L45)

### Chữ ký và Vai trò (L39 - L45)
`def parse_aspects(val, valid_aspects=None)`
Vai trò: Chuyển đổi chuỗi khía cạnh từ tệp CSV (các khía cạnh được phân tách bằng dấu phẩy, chấm phẩy, gạch chéo) thành một tập hợp (`set`) chứa các chuỗi khía cạnh chuẩn hợp lệ thuộc tập 7 tiêu chí của Porto.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 39 | def parse_aspects(val, valid_aspects=None):
 40 |     """Tách chuỗi aspect thành tập hợp set các aspect chuẩn thuộc danh sách khía cạnh."""
 41 |     if pd.isna(val):
 42 |         return set()
 43 |     target_aspects = set(valid_aspects) if valid_aspects is not None else set(ASPECTS)
 44 |     val = re.sub(r"[.]+", "", str(val).lower())
 45 |     return {p.strip() for p in re.split(r"[,;/]+", val) if p.strip() in target_aspects}
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L39 | `def parse_aspects(val, valid_aspects=None):` | Khai báo hàm nhận giá trị ô dữ liệu và tập khía cạnh hợp lệ tùy chọn. | Giao diện chuẩn hóa chuỗi khía cạnh cho toàn bộ pipeline evaluate. |
| L40 | Docstring giải thích chức năng tách chuỗi aspect thành set các aspect chuẩn. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |
| L41-L42 | `if pd.isna(val): return set()` | Kiểm tra nếu ô dữ liệu là NaN/None hoặc thiếu, trả về ngay tập hợp rỗng `set()`. | Tránh lỗi `AttributeError: 'float' object has no attribute 'lower'` khi chạy trên ô trống. |
| L43 | `target_aspects = set(valid_aspects) if valid_aspects is not None else set(ASPECTS)` | Chuyển danh sách khía cạnh mục tiêu thành kiểu `set` để tra cứu siêu tốc $O(1)$. | Cho phép lọc linh hoạt theo tập khía cạnh tùy biến hoặc 7 khía cạnh mặc định. |
| L44 | `val = re.sub(r"[.]+", "", str(val).lower())` | Chuyển thành chữ thường và xóa bỏ toàn bộ các dấu chấm trong chuỗi. | Chuẩn hóa dữ liệu: loại bỏ lỗi gõ dấu chấm như "cleanliness." hoặc "location...". |
| L45 | `return {p.strip() for p in re.split(r"[,;/]+", val) if p.strip() in target_aspects}` | Tách chuỗi bằng regex các ký tự phân tách `[,;/]+`, cắt khoảng trắng `strip()`, chỉ giữ lại các từ nằm trong `target_aspects`, trả về dạng `set`. | Loại bỏ các từ rác không thuộc 7 khía cạnh và tự động khử trùng lặp bằng tập hợp `set`. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
Lấy 2 chuỗi thật từ `data/samples/nhan_tay.csv` đi qua `parse_aspects(val, valid_aspects=aspect_list)`:

1. **Mẫu 1 (`review_id=941965500910688599`, `aspects_positive = "location, host."`)**:
   - `re.sub(r"[.]+", "", val.lower())` -> `"location, host"` (xóa dấu chấm cuối).
   - `re.split(r"[,;/]+", ...)` -> `["location", " host"]` -> `strip()` và lọc thuộc 7 khía cạnh -> **`{"host", "location"}`**.
2. **Mẫu 2 (`review_id=1216623918729492894`, có lỗi chính tả tay của người gán nhãn)**:
   - `aspects_positive = "host, location, noise, amentities."` -> bỏ dấu chấm, tách chuỗi -> `"amentities"` không nằm trong `target_aspects` (`amenities`) nên bị loại -> **`{"host", "location", "noise"}`**.
   - `aspects_negative = "amentites."` -> `"amentites"` không hợp lệ -> **`set()`** (tập rỗng).

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao ở L45 lại dùng cú pháp `set comprehension` `{p.strip() for ...}` mà không dùng danh sách `list`?
  - *Đáp án*: Dùng `set` giúp phép so sánh khía cạnh (tìm True Positive bằng phép giao `a in t and a in p`) đạt độ phức tạp O(1), đồng thời tự động loại bỏ trường hợp một khía cạnh bị ghi lặp lại nhiều lần trong cùng một ô.
- **Câu hỏi 2**: Nếu trong ô CSV có chuỗi `"Cleanliness; wifi/amenities, unknown_aspect"`, hàm sẽ trả về gì?
  - *Đáp án*: Chuỗi sẽ được tách thành `["cleanliness", "wifi", "amenities", "unknown_aspect"]`. Vì `"wifi"` và `"unknown_aspect"` không có trong `target_aspects` 7 khía cạnh, kết quả cuối cùng chỉ giữ lại `{"cleanliness", "amenities"}`.

---

## PHẦN 3: HÀM ĐỌC CSV AN TOÀN VÀ GHÉP NỐI DỮ LIỆU (L48 - L67)

### Chữ ký và Vai trò (L48 - L67)
- `def read_csv_safe(path: Path) -> pd.DataFrame`: Tự động thử các bảng mã ký tự phổ biến (`utf-8-sig`, `utf-8`, `windows-1252`, `latin1`) để đọc tệp CSV mà không bị lỗi font hay hỏng ký tự Unicode.
- `def load_and_merge_data(nhan_path: Path, llm_path: Path, base_path: Path)`: Đọc 3 tệp dữ liệu, chỉ trích xuất 5 cột cốt lõi và thực hiện ghép bảng INNER JOIN theo cặp khóa `['review_id', 'listing_id']`.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 48 | def read_csv_safe(path: Path) -> pd.DataFrame:
 49 |     for enc in ["utf-8-sig", "utf-8", "windows-1252", "latin1"]:
 50 |         try:
 51 |             return pd.read_csv(path, encoding=enc)
 52 |         except UnicodeDecodeError:
 53 |             continue
 54 |     return pd.read_csv(path)
 55 | 
 56 | 
 57 | def load_and_merge_data(nhan_path: Path, llm_path: Path, base_path: Path):
 58 |     """Đọc dữ liệu, trích xuất đúng các cột cần thiết và ghép trực tiếp theo review_id, listing_id."""
 59 |     df_nhan = read_csv_safe(nhan_path)[COLS]
 60 |     df_llm = read_csv_safe(llm_path)[COLS]
 61 |     df_base = read_csv_safe(base_path)[COLS]
 62 | 
 63 |     # Ghép trực tiếp bằng review_id và listing_id
 64 |     m_llm = df_nhan.merge(df_llm, on=["review_id", "listing_id"], suffixes=("_true", "_pred"))
 65 |     m_base = df_nhan.merge(df_base, on=["review_id", "listing_id"], suffixes=("_true", "_pred"))
 66 | 
 67 |     return m_llm, m_base
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L48 | `def read_csv_safe(path: Path) -> pd.DataFrame:` | Khai báo hàm nhận đường dẫn Path và trả về DataFrame. | Hàm tiện ích đọc tệp an toàn cho toàn bộ dự án. |
| L49 | `for enc in ["utf-8-sig", "utf-8", "windows-1252", "latin1"]:` | Duyệt qua danh sách 4 bảng mã mã hóa văn bản phổ biến nhất. | Xử lý đa dạng tệp CSV; thực tế `nhan_tay.csv` mã hóa `windows-1252` (chứa byte `0x92`), sẽ lỗi `UnicodeDecodeError` nếu chỉ đọc bằng `utf-8`. |
| L50-L53 | `try: return pd.read_csv(path, encoding=enc) except UnicodeDecodeError: continue` | Thử đọc tệp với từng bảng mã; nếu lỗi giải mã thì bỏ qua để thử bảng mã tiếp theo. | Ngăn chặn lỗi `UnicodeDecodeError` làm dừng chương trình đột ngột. |
| L54 | `return pd.read_csv(path)` | Phương án dự phòng cuối cùng đọc bảng mã mặc định của hệ thống. | Đảm bảo hàm luôn trả về DataFrame nếu tệp đọc được. |
| L57 | `def load_and_merge_data(nhan_path: Path, llm_path: Path, base_path: Path):` | Khai báo hàm nhận đường dẫn 3 tệp CSV: Nhãn tay, LLM và Baseline. | Giao diện nạp dữ liệu đồng bộ cho quy trình đánh giá. |
| L58 | Docstring giải thích chức năng đọc dữ liệu và ghép trực tiếp theo review_id, listing_id. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |
| L59 | `df_nhan = read_csv_safe(nhan_path)[COLS]` | Đọc tệp nhãn tay và lọc lấy đúng 5 cột chuẩn trong `COLS`. | Biến `df_nhan` chứa tập dữ liệu Ground Truth chuẩn. |
| L60 | `df_llm = read_csv_safe(llm_path)[COLS]` | Đọc tệp kết quả LLM và lọc đúng 5 cột chuẩn. | Biến `df_llm` chứa tập kết quả dự đoán của Gemini. |
| L61 | `df_base = read_csv_safe(base_path)[COLS]` | Đọc tệp kết quả Baseline và lọc đúng 5 cột chuẩn. | Biến `df_base` chứa tập kết quả dự đoán của VADER Baseline. |
| L64 | `m_llm = df_nhan.merge(df_llm, on=["review_id", "listing_id"], suffixes=("_true", "_pred"))` | Ghép bảng nhãn tay với LLM trên khóa đôi `[review_id, listing_id]`, thêm hậu tố `_true` cho nhãn tay và `_pred` cho LLM. | Tạo bảng đối chiếu Cặp 1 giữa Ground Truth và dự đoán LLM. |
| L65 | `m_base = df_nhan.merge(df_base, on=["review_id", "listing_id"], suffixes=("_true", "_pred"))` | Ghép bảng nhãn tay với Baseline trên cùng khóa đôi, thêm hậu tố tương tự. | Tạo bảng đối chiếu Cặp 2 giữa Ground Truth và dự đoán Baseline. |
| L67 | `return m_llm, m_base` | Trả về 2 DataFrame đã được ghép đôi hoàn chỉnh. | Cung cấp dữ liệu đầu vào sẵn sàng cho các hàm tính toán metric. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
- **Kiểm chứng `read_csv_safe` với `data/samples/nhan_tay.csv`**:
  - Trong `nhan_tay.csv` có `23` vị trí byte `0x92` (dấu nháy đơn cong `windows-1252`), ví dụ ngay ở dòng 19 (`review_id=969488089272660424`): chuỗi byte `b"as it\x92s easy to walk"`.
  - Khi thử `utf-8-sig` và `utf-8`, Python ném `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x92 in position 5574`; vòng lặp chuyển sang **`windows-1252`** và đọc thành công đủ `100` dòng x `6` cột.
- **Kiểm chứng `load_and_merge_data` trên 3 `review_id` giao nhau thật (`nhan_tay.csv` + `llm_results.csv` + `baseline_results.csv`)**:

| `review_id` | `listing_id` | Nhãn tay (`_true`) | LLM (`_pred` trong `m_llm`) | Baseline (`_pred` trong `m_base`) |
|---|---|---|---|---|
| `9135962` | `1284759` | `positive` / `location, amenities, host` / `""` | `positive` / `location; amenities; host` / `""` | `positive` / `location` / `""` |
| `1115174689691534873` | `21539685` | `positive` / `amenities, host` / `""` | `positive` / `host; amenities` / `""` | `mixed` / `host; location` / `location` |
| `1426800546913171768` | `26488761` | `mixed` / `location, amenities, host` / `amenities` | `mixed` / `location; amenities; host` / `cleanliness` | `mixed` / `amenities; host; location` / `amenities` |

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao lại cần tham số `suffixes=("_true", "_pred")` trong lệnh merge?
  - *Đáp án*: Vì cả hai bảng đều có các cột trùng tên như `sentiment`, `aspects_positive`. Tham số `suffixes` giúp Pandas tự động đổi tên thành `sentiment_true` và `sentiment_pred`, giúp việc so sánh sau này hoàn toàn rõ ràng, không bị ghi đè cột.
- **Câu hỏi 2**: Nếu tệp nhãn tay có 100 dòng nhưng tệp LLM chỉ có 95 dòng trùng review_id thì bảng `m_llm` có bao nhiêu dòng?
  - *Đáp án*: Mặc định lệnh `merge()` của Pandas là INNER JOIN, do đó bảng ghép `m_llm` sẽ chỉ chứa đúng 95 dòng xuất hiện ở cả 2 bảng, tự động loại bỏ 5 dòng bị thiếu để đảm bảo phép tính metric không bị sai lệch do thiếu dữ liệu.

---

## PHẦN 4: HÀM TÍNH TOÁN CHỈ SỐ SẮC THÁI COMPUTE_SENTIMENT_METRICS (L70 - L115)

### Chữ ký và Vai trò (L70 - L115)
`def compute_sentiment_metrics(true_series, pred_series)`
Vai trò: Tính toán toàn bộ hệ thống chỉ số đánh giá bài toán phân loại sắc thái đa lớp (3 lớp: positive, mixed, negative) gồm: Ma trận nhầm lẫn (Confusion Matrix), Accuracy tổng thể, Precision, Recall, F1-Score cho từng lớp riêng lẻ, và Macro-Average (Macro Precision, Macro Recall, Macro F1).

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 70 | def compute_sentiment_metrics(true_series, pred_series):
 71 |     """Tính toán Macro F1, Accuracy, Precision/Recall/F1 theo từng lớp và Confusion Matrix."""
 72 |     classes = SENTIMENT_CLASSES
 73 |     cm = {c_true: {c_pred: 0 for c_pred in classes} for c_true in classes}
 74 | 
 75 |     for t, p in zip(true_series, pred_series):
 76 |         if t in classes and p in classes:
 77 |             cm[t][p] += 1
 78 | 
 79 |     total = sum(sum(cm[t].values()) for t in classes)
 80 |     correct = sum(cm[c][c] for c in classes)
 81 |     accuracy = correct / total if total > 0 else 0.0
 82 | 
 83 |     per_class = {}
 84 |     f1_list, prec_list, rec_list = [], [], []
 85 | 
 86 |     for c in classes:
 87 |         tp = cm[c][c]
 88 |         fp = sum(cm[other][c] for other in classes if other != c)
 89 |         fn = sum(cm[c][other] for other in classes if other != c)
 90 |         support = tp + fn
 91 | 
 92 |         prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
 93 |         rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
 94 |         f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
 95 | 
 96 |         per_class[c] = {"precision": prec, "recall": rec, "f1": f1, "support": support}
 97 |         f1_list.append(f1)
 98 |         prec_list.append(prec)
 99 |         rec_list.append(rec)
100 | 
101 |     macro_f1 = np.mean(f1_list) if f1_list else 0.0
102 |     macro_prec = np.mean(prec_list) if prec_list else 0.0
103 |     macro_rec = np.mean(rec_list) if rec_list else 0.0
104 | 
105 |     return {
106 |         "accuracy": accuracy,
107 |         "macro": {
108 |             "precision": macro_prec,
109 |             "recall": macro_rec,
110 |             "f1": macro_f1,
111 |         },
112 |         "per_class": per_class,
113 |         "confusion_matrix": cm,
114 |     }
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L70 | `def compute_sentiment_metrics(true_series, pred_series):` | Khai báo hàm nhận 2 Series: nhãn thực tế và nhãn dự đoán. | Giao diện tiêu chuẩn để chấm điểm bài toán phân loại văn bản. |
| L71 | Docstring giải thích chức năng tính Macro F1, Accuracy, Per-class và Confusion Matrix. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |
| L72 | `classes = SENTIMENT_CLASSES` | Lấy danh sách 3 lớp: `["positive", "mixed", "negative"]`. | Định hình danh mục các nhãn cần đánh giá. |
| L73 | `cm = {c_true: {c_pred: 0 for c_pred in classes} for c_true in classes}` | Khởi tạo ma trận nhầm lẫn dạng dictionary lồng nhau kích thước 3x3 với tất cả giá trị bằng 0. | Chuẩn bị bảng đếm số lượng mẫu phân loại cho từng cặp (Thực tế, Dự đoán). |
| L75 | `for t, p in zip(true_series, pred_series):` | Duyệt qua từng cặp nhãn thực tế và nhãn dự đoán từ 2 chuỗi dữ liệu. | Quét từng mẫu review để đếm số liệu thống kê. |
| L76-L77 | `if t in classes and p in classes: cm[t][p] += 1` | Nếu cả nhãn thực tế và dự đoán đều hợp lệ thì tăng ô tương ứng trong ma trận thêm 1. | Cập nhật đúng tọa độ trong Confusion Matrix, bỏ qua các giá trị lỗi ngoài danh mục. |
| L79 | `total = sum(sum(cm[t].values()) for t in classes)` | Tính tổng toàn bộ số mẫu hợp lệ được đánh giá trong ma trận. | Làm mẫu số để tính độ chính xác tổng thể Accuracy. |
| L80 | `correct = sum(cm[c][c] for c in classes)` | Tính tổng các phần tử nằm trên đường chéo chính của ma trận (những mẫu đoán đúng: positive-positive, mixed-mixed, negative-negative). | Tính số lượng dự đoán chính xác của toàn bộ hệ thống. |
| L81 | `accuracy = correct / total if total > 0 else 0.0` | Tính tỷ lệ đoán đúng tổng thể (Accuracy). | Chỉ số cơ bản phản ánh phần trăm đoán trúng trên toàn tập dữ liệu. |
| L83 | `per_class = {}` | Khởi tạo dictionary chứa chi tiết chỉ số của từng lớp. | Lưu kết quả chi tiết từng nhãn để lập bảng báo cáo. |
| L84 | `f1_list, prec_list, rec_list = [], [], []` | Khởi tạo 3 danh sách chứa điểm F1, Precision, Recall của 3 lớp. | Chuẩn bị dữ liệu để tính trung bình cộng Macro-Average. |
| L86 | `for c in classes:` | Vòng lặp tính toán riêng cho từng lớp trong 3 lớp sắc thái. | Đánh giá hiệu năng độc lập của mô hình trên từng sắc thái. |
| L87 | `tp = cm[c][c]` | True Positive: Số mẫu thực tế là `c` và dự đoán đúng là `c`. | Số mẫu mô hình phát hiện và phân loại hoàn toàn chính xác cho lớp `c`. |
| L88 | `fp = sum(cm[other][c] for other in classes if other != c)` | False Positive: Số mẫu thực tế là lớp khác nhưng mô hình đoán nhầm thành `c` (Dương tính giả). | Đo lường mức độ dự đoán quá tay (nhận nhầm) của mô hình. |
| L89 | `fn = sum(cm[c][other] for other in classes if other != c)` | False Negative: Số mẫu thực tế là `c` nhưng mô hình đoán nhầm thành lớp khác (Âm tính giả). | Đo lường mức độ bỏ sót các mẫu thực tế của lớp `c`. |
| L90 | `support = tp + fn` | Tổng số mẫu thực tế của lớp `c` có trong tập dữ liệu kiểm toán. | Cho biết quy mô tập mẫu thực tế của từng lớp sắc thái. |
| L92 | `prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0` | Tính Precision cho lớp `c` (tránh chia cho 0). | Tỷ lệ dự đoán chuẩn xác của riêng lớp `c`. |
| L93 | `rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0` | Tính Recall cho lớp `c` (tránh chia cho 0). | Khả năng bao phủ, tránh bỏ sót mẫu của riêng lớp `c`. |
| L94 | `f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0` | Tính F1-Score bằng trung bình điều hòa giữa Precision và Recall. | Điểm tổng hợp thể hiện độ mạnh cân bằng của riêng lớp `c`. |
| L96 | `per_class[c] = {"precision": prec, "recall": rec, "f1": f1, "support": support}` | Lưu bộ 4 chỉ số của lớp `c` vào dictionary `per_class`. | Hoàn tất đánh giá riêng lẻ cho một lớp sắc thái. |
| L97-L99 | Thêm điểm f1, prec, rec vào các danh sách tương ứng. | Các danh sách được bổ sung thêm 1 phần tử. | Thu thập đủ 3 giá trị để tính Macro. |
| L101 | `macro_f1 = np.mean(f1_list) if f1_list else 0.0` | Tính Macro F1 bằng trung bình cộng F1 của cả 3 lớp. | Chỉ số quan trọng nhất đánh giá độ đồng đều giữa các lớp sắc thái. |
| L102 | `macro_prec = np.mean(prec_list) if prec_list else 0.0` | Tính Macro Precision bằng trung bình cộng Precision của cả 3 lớp. | Đánh giá độ chuẩn xác trung bình giữa các lớp. |
| L103 | `macro_rec = np.mean(rec_list) if rec_list else 0.0` | Tính Macro Recall bằng trung bình cộng Recall của cả 3 lớp. | Đánh giá khả năng bao phủ trung bình giữa các lớp. |
| L105-L114 | Trả về dictionary chứa toàn bộ các chỉ số: accuracy, macro, per_class và confusion_matrix. | Trả về dict kết quả đầy đủ. | Cung cấp dữ liệu số liệu cho hàm định dạng báo cáo Markdown. |

---

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
Chạy `compute_sentiment_metrics` trên đúng 3 dòng mẫu thật ở trên (`true = ["positive", "positive", "mixed"]`):
- **LLM (`pred = ["positive", "positive", "mixed"]`)**:
  - `cm`: `Positive->Positive = 2`, `Mixed->Mixed = 1`, `Negative = 0` (`support = 0`).
  - `Accuracy = 3 / 3 = 1.0000`.
  - Per-class F1: `Positive = 1.0000` (`support=2`), `Mixed = 1.0000` (`support=1`), `Negative = 0.0000` (`support=0`).
  - `Macro F1 = (1.0000 + 1.0000 + 0.0000) / 3 = 0.6667` (minh họa rõ trần `2/3` khi `negative` vắng mặt).
- **Baseline (`pred = ["positive", "mixed", "mixed"]`, nhầm `1115174689691534873` thành `mixed`)**:
  - `cm`: `Positive->Positive = 1`, `Positive->Mixed = 1`, `Mixed->Mixed = 1`.
  - `Accuracy = 2 / 3 = 0.6667`.
  - Per-class F1: `Positive = 0.6667` (`P=1.0, R=0.5`), `Mixed = 0.6667` (`P=0.5, R=1.0`), `Negative = 0.0000`.
  - `Macro F1 = (0.6667 + 0.6667 + 0.0000) / 3 = 0.4444`.
- **Đối chiếu tổng 100 dòng thật trong `reports/ket_qua_evaluate.md`**: LLM đạt `Accuracy = 0.9400`, `Macro F1 = 0.5958` (`80/84` pos, `14/16` mix, `0` neg); Baseline đạt `Accuracy = 0.8600`, `Macro F1 = 0.4931` (`77/84` pos, `9/16` mix, `0` neg).

## VÍ DỤ DRY-RUN MINI (GIẢ ĐỊNH) CHO COMPUTE_SENTIMENT_METRICS (TRƯỚC -> SAU)

Giả sử có một tập kiểm toán mini gồm 4 dòng dữ liệu đối chiếu giữa Nhãn tay và Mô hình:

| STT | Review | Nhãn tay (true) | Mô hình (pred) |
|---|---|---|---|
| 1 | "Nhà sạch đẹp, gần trung tâm" | `positive` | `positive` |
| 2 | "Nhà đẹp nhưng chủ nhà khó tính" | `mixed` | `mixed` |
| 3 | "Phòng quá bẩn và ồn ào" | `negative` | `mixed` |
| 4 | "Mọi thứ tuyệt vời" | `positive` | `positive` |

### Bước 1: Xây dựng Ma trận nhầm lẫn (Confusion Matrix)
- Mẫu 1: true=`positive`, pred=`positive` -> `cm["positive"]["positive"] += 1`
- Mẫu 2: true=`mixed`, pred=`mixed` -> `cm["mixed"]["mixed"] += 1`
- Mẫu 3: true=`negative`, pred=`mixed` -> `cm["negative"]["mixed"] += 1` (đoán nhầm!)
- Mẫu 4: true=`positive`, pred=`positive` -> `cm["positive"]["positive"] += 1`

Bảng ma trận nhầm lẫn kết quả:
| Thực tế \ Dự đoán | Positive | Mixed | Negative |
|---|---|---|---|
| **Positive** | 2 | 0 | 0 |
| **Mixed** | 0 | 1 | 0 |
| **Negative** | 0 | 1 | 0 |

### Bước 2: Tính toán chỉ số tổng thể và từng lớp
- **Tổng số mẫu**: `total = 4`. Số mẫu đúng: `correct = 2 + 1 + 0 = 3`.
  - **Accuracy** = $3 / 4 = 0.7500$ (75.0%).
- **Lớp Positive**:
  - $TP = 2, FP = 0, FN = 0, Support = 2$.
  - $Precision = 2 / (2 + 0) = 1.0000$ (100%).
  - $Recall = 2 / (2 + 0) = 1.0000$ (100%).
  - $F1 = 1.0000$.
- **Lớp Mixed**:
  - $TP = 1, FP = 1$ (do mẫu 3 bị gán nhầm vào đây), $FN = 0, Support = 1$.
  - $Precision = 1 / (1 + 1) = 0.5000$ (50%).
  - $Recall = 1 / (1 + 0) = 1.0000$ (100%).
  - $F1 = 2 \times 0.5 \times 1.0 / (0.5 + 1.0) = 0.6667$.
- **Lớp Negative**:
  - $TP = 0, FP = 0, FN = 1$ (mẫu 3 bị bỏ sót), $Support = 1$.
  - $Precision = 0.0000$, $Recall = 0.0000$, $F1 = 0.0000$.

### Bước 3: Tính chỉ số Macro-Average
- **Macro Precision** = $(1.0000 + 0.5000 + 0.0000) / 3 = 0.5000$.
- **Macro Recall** = $(1.0000 + 1.0000 + 0.0000) / 3 = 0.6667$.
- **Macro F1-Score** = $(1.0000 + 0.6667 + 0.0000) / 3 = 0.5556$.

Kết luận qua ví dụ: Mô hình có Accuracy cao (75%) nhưng Macro F1 chỉ đạt 0.5556 vì hoàn toàn thất bại trên lớp `negative`. Điều này cho thấy tầm quan trọng tuyệt đối của Macro F1 trong việc phát hiện sự lệch lạc của mô hình!

---

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao trong bài toán này hội đồng chấm thi lại yêu cầu xem xét Macro F1 chứ không chỉ nhìn vào Accuracy?
  - *Đáp án*: Vì trong đánh giá Airbnb thực tế, số lượng khách khen (`positive`) thường chiếm áp đảo trên 70-80%, trong khi số khách chê (`negative`) chiếm tỷ lệ rất nhỏ (dưới 10%). Nếu một mô hình chỉ biết đoán toàn bộ là `positive`, Accuracy vẫn có thể đạt 80% nhưng Macro F1 sẽ cực kỳ thấp vì không phát hiện được bất kỳ đánh giá chê nào.
- **Câu hỏi 2**: Trong ma trận nhầm lẫn, vị trí $cm[\text{"negative"}][\text{"mixed"}] = 1$ mang ý nghĩa gì về mặt rủi ro kinh doanh?
  - *Đáp án*: Nghĩa là một review thực tế khách rất bức xúc và chê bai nhà cửa, nhưng mô hình lại nhận định là "có khen có chê" (mixed). Điều này làm giảm nhẹ mức độ nghiêm trọng của khiếu nại, khiến chủ nhà hoặc hệ thống quản lý không kịp thời khắc phục sự cố.
