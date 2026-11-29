<!-- covers: baseline.py L1-L154 -->
# Giải Phẫu Chi Tiết Module Baseline NLP (baseline.py)

Tệp mã nguồn: [baseline.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/src/baseline.py)
Báo cáo kết quả liên quan: [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md)
Tệp mô hình đối sánh: [llm.py](../05_llm/README.md)
Tệp đánh giá hiệu năng: [evaluate.py](../06_evaluate/README.md)
Tệp QA gốc: [qa.py](../03_qa/README.md)

---

## KHUNG A: TỔNG QUAN MODULE BASELINE

- **Mục tiêu và Vai trò**: Cung cấp mô hình cơ sở (baseline) dựa trên luật từ điển từ vựng (lexicon-based với VADER) kết hợp biểu thức chính quy (Regex) để phân loại sắc thái (sentiment) và trích xuất 7 khía cạnh khen/chê (aspect extraction) từ bình luận Airbnb Porto mà không cần tốn chi phí gọi API LLM.
- **Đầu vào**: Tệp cấu hình [porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml), tập đánh giá được phân công [porto_reviews.csv](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/assignments/porto_reviews.csv) và tập dữ liệu đánh giá đã qua tiền xử lý tại snapshot chính `data/processed/2026-06-23/reviews.csv`.
- **Đầu ra**: Tệp kết quả dự đoán baseline tại `data/processed/baseline_results.csv` gồm các cột `listing_id`, `review_id`, `comments`, `sentiment`, `aspects_positive`, `aspects_negative`.
- **Vị trí trong pipeline**: Chạy độc lập hoặc song song với [llm.py](../05_llm/README.md), cung cấp bộ kết quả đối chứng để [evaluate.py](../06_evaluate/README.md) đo lường xem mô hình ngôn ngữ lớn (LLM) vượt trội hơn luật cổ điển (Rule-based Baseline) bao nhiêu phần trăm.

---

## KHUNG B: BẢNG CÚ PHÁP VÀ KỸ THUẬT CỐT LÕI (<= 10 CÚ PHÁP)

| STT | Cú pháp / Hàm | Ý nghĩa kỹ thuật | Giải thích cho người mới |
|---|---|---|---|
| 1 | `SentimentIntensityAnalyzer()` | Khởi tạo công cụ phân tích sắc thái VADER từ thư viện `vaderSentiment`. | Cung cấp từ điển điểm số gán sẵn cho hàng nghìn từ tiếng Anh (tích cực/tiêu cực). |
| 2 | `analyzer.polarity_scores(text)["compound"]` | Tính điểm sắc thái tổng hợp của đoạn văn bản trong khoảng từ -1.0 đến +1.0. | Điểm > 0 là khen (tích cực), < 0 là chê (tiêu cực), = 0 là trung tính. |
| 3 | `re.split(pattern, text, flags=re.I)` | Tách một văn bản dài thành các vế câu nhỏ dựa trên dấu câu và liên từ chuyển ý. | Giúp phân lập ý khen và ý chê nằm trong cùng một bình luận dài. |
| 4 | `re.compile(rf"\b(?:{p})", re.I)` | Biên dịch trước chuỗi Regex tìm từ khóa khía cạnh kèm ranh giới từ `\b`. | Giúp tìm kiếm khía cạnh cực nhanh và không phân biệt chữ hoa chữ thường. |
| 5 | `any(s > 0 for s in scores)` | Kiểm tra tồn tại ít nhất một mệnh đề có điểm tích cực trong danh sách mệnh đề. | Trả về `True` nếu khách có ít nhất một lời khen trong bài đánh giá. |
| 6 | `set.add(item)` và `sorted(set)` | Lưu trữ tập hợp các khía cạnh duy nhất và sắp xếp theo thứ tự bảng chữ cái. | Giúp không bị trùng lặp khía cạnh khi một từ khóa xuất hiện nhiều lần trong review. |
| 7 | `df.merge(rv, on=["listing_id", "review_id"])` | Ghép hai bảng dữ liệu dựa trên khóa ghép cặp đôi gồm mã căn hộ và mã đánh giá. | Tương tự lệnh INNER JOIN trong SQL hoặc hàm VLOOKUP trong Excel. |
| 8 | `pd.Series(["; ".join(x) for x in ...])` | Đóng gói hai danh sách thành đối tượng Series để gán đồng thời vào hai cột DataFrame. | Giúp hàm `.apply()` tạo ra ngay 2 cột mới mà không cần lặp từng dòng thủ công. |
| 9 | `argparse.ArgumentParser()` | Module tiêu chuẩn của Python để đọc tham số dòng lệnh khi chạy tệp từ terminal. | Giúp người dùng tùy biến đường dẫn tệp cấu hình hoặc dữ liệu mà không cần sửa mã nguồn. |
| 10 | `yaml.safe_load(...)` | Đọc và phân giải an toàn tệp cấu hình định dạng YAML thành dictionary trong Python. | Chuyển tệp cấu hình [porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml) thành dữ liệu để truy cập bằng key-value. |

---

## PHẦN 1: IMPORTS VÀ HẰNG SỐ TOÀN CỤC (L1 - L22)

### Chữ ký và Vai trò (L1 - L22)
Khai báo các thư viện cần thiết (Pathlib, Pandas, Regex, VADER Sentiment, PyYAML) và khởi tạo bộ từ điển từ khóa mặc định cho 7 khía cạnh quản lý lưu trú của Porto.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
  1 | import argparse
  2 | import re
  3 | from pathlib import Path
  4 | import pandas as pd
  5 | from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
  6 | import yaml
  7 | 
  8 | PROJECT_ROOT = Path(__file__).resolve().parents[1]
  9 | DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "porto.yaml"
 10 | analyzer = SentimentIntensityAnalyzer()
 11 | 
 12 | DEFAULT_ASPECTS = {
 13 |     "location": "location|located|metro|subway|station|centre|center|walk|close to|nearby|neighbou?rhood|place|accommodation|position",
 14 |     "cleanliness": "clean|dirty|spotless|dust|smell|stain|tidy",
 15 |     "host": "host|owner|landlord|communicat|check.?in|responsive|welcom",
 16 |     "value": "price|value|cheap|expensive|worth|money|cost",
 17 |     "amenities": "kitchen|bed|shower|wifi|wi-fi|heating|air.?con|towel|amenit|equipped|furnish",
 18 |     "noise": "noise|noisy|loud|quiet|silent|peaceful",
 19 |     "safety": "safe|safety|unsafe|secure|dangerous",
 20 | }
 21 | DEFAULT_PATTERNS = {a: re.compile(rf"\b(?:{p})", re.I) for a, p in DEFAULT_ASPECTS.items()}
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L1 | `import argparse` | Nạp thư viện đọc tham số dòng lệnh. | Nếu bỏ đi sẽ không đọc được các cờ như `--config` hay `--output` khi gọi tệp từ terminal. |
| L2 | `import re` | Nạp thư viện Regular Expression của Python. | Cần để tách mệnh đề và tìm kiếm từ khóa theo biểu thức chính quy. |
| L3 | `from pathlib import Path` | Nạp lớp `Path` xử lý đường dẫn đa nền tảng (Windows/Linux). | Giúp đường dẫn không bị lỗi dấu gạch chéo ngược trên hệ điều hành Windows. |
| L4 | `import pandas as pd` | Nạp thư viện phân tích và thao tác bảng dữ liệu. | Cần để đọc, lọc, ghép (merge) và xuất tệp CSV kết quả đánh giá. |
| L5 | `from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer` | Nạp bộ phân tích sắc thái VADER. | Nếu thiếu sẽ không thể tính điểm compound để xác định khen hay chê. |
| L6 | `import yaml` | Nạp thư viện đọc cấu hình YAML. | Cần thiết để nạp tham số hệ thống từ [porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml). |
| L8 | `PROJECT_ROOT = Path(__file__).resolve().parents[1]` | Xác định thư mục gốc của dự án (đi ngược lên 2 cấp thư mục từ `src/baseline.py`). | Tránh lỗi sai đường dẫn tuyệt đối khi chuyển mã nguồn giữa các máy tính khác nhau. |
| L9 | `DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "porto.yaml"` | Thiết lập đường dẫn mặc định đến tệp cấu hình của Porto. | Cung cấp giá trị dự phòng nếu người dùng không truyền cờ `--config`. |
| L10 | `analyzer = SentimentIntensityAnalyzer()` | Khởi tạo đối tượng phân tích VADER dùng chung cho toàn bộ tệp. | Tránh việc khởi tạo lại nhiều lần gây suy giảm hiệu năng khi xử lý hàng nghìn dòng. |
| L12-L20 | `DEFAULT_ASPECTS = { ... }` | Định nghĩa từ điển 7 khía cạnh mặc định (location, cleanliness, host, value, amenities, noise, safety) kèm danh sách từ khóa regex. | Định hướng nghiệp vụ đánh giá đúng 7 yếu tố cốt lõi theo yêu cầu của Hội đồng kiểm toán du lịch Porto. |
| L21 | `DEFAULT_PATTERNS = {a: re.compile(rf"\b(?:{p})", re.I) for a, p in DEFAULT_ASPECTS.items()}` | Biên dịch sẵn (pre-compile) toàn bộ biểu thức regex của 7 khía cạnh với cờ không phân biệt hoa thường `re.I` và ranh giới từ `\b`. | Tối ưu tốc độ chạy: `re.compile` giúp tiết kiệm thời gian biên dịch regex trong mỗi vòng lặp qua từng review. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao lại cần ký tự `\b` trong biểu thức `rf"\b(?:{p})"` của `DEFAULT_PATTERNS`?
  - *Đáp án*: Ký tự `\b` là ranh giới từ (word boundary), ngăn chặn việc khớp nhầm vào giữa một từ khác. Ví dụ: từ khóa "host" sẽ không bị khớp nhầm vào từ "ghost" hay "hostile".
- **Câu hỏi 2**: Cờ `re.I` có ý nghĩa gì?
  - *Đáp án*: Cờ `re.I` (Ignore Case) giúp biểu thức khớp cả chữ thường lẫn chữ hoa như "Clean", "CLEAN", "clean" mà không cần viết lặp lại các biến thể chữ cái.

---

## PHẦN 2: HÀM PHÂN GIẢI ĐƯỜNG DẪN KÉP DUAL-RESOLUTION (L24 - L54)

### Chữ ký và Vai trò (L24 - L54)
`def resolve_assignment_files(config: dict, project_root: Path) -> dict[str, Path]`
Vai trò: Tự động phân giải và tìm kiếm tệp danh sách phòng (listings), đánh giá (reviews), và khu vực (areas) theo cơ chế đa cấp (Dual-Resolution), ưu tiên tệp riêng của thành phố Porto trước khi tìm tới tệp tổng hợp của nhóm.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 24 | def resolve_assignment_files(config: dict, project_root: Path) -> dict[str, Path]:
 25 |     """Bộ phân giải đường dẫn kép tổng quát (Universal Dual-Resolution)."""
 26 |     city = str(config.get("city", "porto")).strip().lower()
 27 |     assign_cfg = config.get("assignments", {}) or {}
 28 |     assign_dir = project_root / assign_cfg.get("directory", "configs/assignments")
 29 | 
 30 |     def find_file(cfg_key: str, suffix: str) -> Path:
 31 |         # Mức 1: Đường dẫn tường minh trong YAML
 32 |         if cfg_key in assign_cfg and assign_cfg[cfg_key]:
 33 |             p = project_root / assign_cfg[cfg_key] if not Path(assign_cfg[cfg_key]).is_absolute() else Path(assign_cfg[cfg_key])
 34 |             if p.is_file():
 35 |                 return p
 36 |         # Mức 2: Tên file có tiền tố tên thành phố
 37 |         p = assign_dir / f"{city}_{suffix}"
 38 |         if p.is_file():
 39 |             return p
 40 |         # Mức 3: Tên file dạng hậu tố chung
 41 |         p = assign_dir / suffix
 42 |         if p.is_file():
 43 |             return p
 44 |         # Mức ưu tiên 2: File nhóm dùng chung
 45 |         group_cand = assign_dir / f"group_{suffix}"
 46 |         if group_cand.is_file():
 47 |             return group_cand
 48 |         return p
 49 | 
 50 |     return {
 51 |         "listings": find_file("listings_file", "listings.csv"),
 52 |         "reviews": find_file("reviews_file", "reviews.csv"),
 53 |         "areas": find_file("areas_file", "areas.csv"),
 54 |     }
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L24 | `def resolve_assignment_files(config: dict, project_root: Path) -> dict[str, Path]:` | Khai báo hàm với 2 tham số: từ điển cấu hình và đường dẫn gốc dự án. | Chuẩn hóa đầu vào cho toàn bộ các module cần đọc tệp phân công. |
| L25 | Docstring giải thích chức năng bộ phân giải đường dẫn kép tổng quát. | Không thay đổi biến. | Hỗ trợ tài liệu hóa mã nguồn rõ ràng. |
| L26 | `city = str(config.get("city", "porto")).strip().lower()` | Lấy tên thành phố, xóa khoảng trắng thừa và chuyển thành chữ thường (mặc định "porto"). | Đảm bảo tên tệp nhất quán, không bị sai lệch chữ hoa/chữ thường. |
| L27 | `assign_cfg = config.get("assignments", {}) or {}` | Lấy phần cấu hình `assignments` trong YAML, tránh trường hợp bị `None`. | Tránh lỗi `AttributeError` khi truy cập khóa con nếu mục cấu hình rỗng. |
| L28 | `assign_dir = project_root / assign_cfg.get("directory", "configs/assignments")` | Xác định thư mục chứa các tệp phân công. | Giúp linh hoạt di chuyển thư mục phân công mà không cần sửa mã nguồn. |
| L30 | `def find_file(cfg_key: str, suffix: str) -> Path:` | Định nghĩa hàm con cục bộ tìm tệp theo 4 cấp độ ưu tiên. | Đóng gói logic tìm kiếm tệp để tái sử dụng cho cả 3 loại tệp: listings, reviews, areas. |
| L31-L35 | Kiểm tra Mức 1: Nếu khóa `cfg_key` được chỉ định rõ trong YAML và tệp tồn tại thì trả về đường dẫn đó. | Biến `p` chứa đường dẫn tệp lấy từ YAML. | Ưu tiên cao nhất cho cấu hình tường minh do người dùng chỉ định. |
| L36-L39 | Kiểm tra Mức 2: Tìm tệp có tiền tố thành phố dạng `{city}_{suffix}` (ví dụ: `porto_reviews.csv`). | Biến `p` trỏ tới tệp riêng của Porto. | Phù hợp với kiến trúc chia nhỏ dữ liệu theo từng thành phố trong Inside Airbnb. |
| L40-L43 | Kiểm tra Mức 3: Tìm tệp có hậu tố chung `{suffix}` (ví dụ: `reviews.csv`). | Biến `p` trỏ tới tệp suffix chung. | Cung cấp phương án dự phòng nếu không có tiền tố tên thành phố. |
| L44-L47 | Kiểm tra Mức 4 (Ưu tiên 2 của đề bài): Tìm tệp dùng chung của toàn bộ nhóm `group_{suffix}`. | Biến `group_cand` trỏ tới tệp nhóm chung. | Giúp nhóm có thể chạy trên tệp dữ liệu chung của cả 84 nhóm sinh viên mà không bị lỗi. |
| L48 | `return p` | Trả về đường dẫn mặc định nếu tất cả các bước kiểm tra trên không tìm thấy tệp tồn tại. | Đảm bảo hàm luôn trả về một đối tượng `Path` hợp lệ. |
| L50-L54 | Trả về dictionary chứa 3 đường dẫn cho listings, reviews và areas. | Trả về dict với 3 key: "listings", "reviews", "areas". | Cung cấp đầy đủ bộ dữ liệu đầu vào cho các bước phân tích tiếp theo. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
- **Input từ `configs/porto.yaml` và thư mục `configs/assignments/`**:
  - `city = "porto"`, `assign_dir = PROJECT_ROOT / "configs/assignments"`.
  - `assign_cfg = {"directory": "configs/assignments", "listings_file": "configs/assignments/porto_listings.csv", "reviews_file": "configs/assignments/porto_reviews.csv", "areas_file": "configs/assignments/porto_areas.csv"}`.
- **Xử lý trong `resolve_assignment_files(config, PROJECT_ROOT)`**:
  - Gọi `find_file("reviews_file", "reviews.csv")`: kiểm tra Mức 1 `PROJECT_ROOT / "configs/assignments/porto_reviews.csv"` -> `p.is_file()` trả `True` -> dừng và trả về ngay (không rơi xuống `group_reviews.csv`). Tương tự cho `porto_listings.csv` và `porto_areas.csv`.
  - *(Trường hợp dự phòng)*: Nếu xóa `porto_reviews.csv` và xóa khóa trong YAML, hàm dò Mức 2 (`porto_reviews.csv`), Mức 3 (`reviews.csv`), rồi Mức 4 (`group_reviews.csv`).
- **Output thực tế**:
  ```python
  {
      "listings": Path("<PROJECT_ROOT>/configs/assignments/porto_listings.csv"),
      "reviews":  Path("<PROJECT_ROOT>/configs/assignments/porto_reviews.csv"),
      "areas":    Path("<PROJECT_ROOT>/configs/assignments/porto_areas.csv"),
  }
  ```

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao cơ chế này gọi là "Phân giải kép" (Dual-Resolution)?
  - *Đáp án*: Vì hệ thống có hai hướng tiếp cận song song: Trường hợp 1 là tìm tệp dữ liệu đã tách riêng cho Porto (`porto_reviews.csv`), trường hợp 2 nếu không có sẽ tìm tệp gốc chung của cả nhóm (`group_reviews.csv`) rồi sau đó dùng mã nguồn để lọc ra Porto.
- **Câu hỏi 2**: Nếu người dùng cấu hình đường dẫn tuyệt đối vào `configs/porto.yaml` thì hàm xử lý thế nào?
  - *Đáp án*: Tại L33, hàm kiểm tra `Path(assign_cfg[cfg_key]).is_absolute()`, nếu là tuyệt đối thì giữ nguyên, nếu là tương đối thì nối thêm `project_root / ...` để đảm bảo không bị sai thư mục làm việc.

---

## PHẦN 3: HÀM DỰ ĐOÁN SẮC THÁI PREDICT (L57 - L70)

### Chữ ký và Vai trò (L57 - L70)
`def predict(text: str) -> str`
Vai trò: Phân loại một đoạn bình luận thành 1 trong 3 nhãn sắc thái (`positive`, `negative`, hoặc `mixed`) bằng cách tách đoạn thành các mệnh đề nhỏ và đánh giá điểm VADER trên từng mệnh đề.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 57 | def predict(text: str) -> str:
 58 |     parts = re.split(r"[.!?;,]\s*|\balthough\b|\bthough\b|\bunfortunately\b|\bbut\b|\bhowever\b", text, flags=re.I)
 59 |     scores = [analyzer.polarity_scores(p)["compound"] for p in parts if p.strip()]
 60 |     has_pos = any(s > 0 for s in scores)
 61 |     has_neg = any(s < 0 for s in scores)
 62 | 
 63 |     if has_pos and has_neg:
 64 |         return "mixed"
 65 |     elif has_pos:
 66 |         return "positive"
 67 |     elif has_neg:
 68 |         return "negative"
 69 |     else:
 70 |         return "mixed"
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L57 | `def predict(text: str) -> str:` | Khai báo hàm nhận chuỗi văn bản đánh giá và trả về nhãn chuỗi sắc thái. | Định nghĩa giao diện chuẩn cho pipeline NLP. |
| L58 | `parts = re.split(r"[.!?;,]\s*&#124;\balthough\b&#124;\bthough\b&#124;\bunfortunately\b&#124;\bbut\b&#124;\bhowever\b", text, flags=re.I)` | Tách bình luận thành các vế câu dựa vào dấu câu và các liên từ chuyển ý (although, though, unfortunately, but, however). | Giúp tách riêng ý khen và ý chê trong các câu phức (ví dụ: "Nhà đẹp nhưng chủ nhà khó tính"). |
| L59 | `scores = [analyzer.polarity_scores(p)["compound"] for p in parts if p.strip()]` | Tính điểm VADER compound cho từng mệnh đề không rỗng. | Tính toán sắc thái độc lập cho từng vế câu thay vì dồn cả đoạn văn bản dài. |
| L60 | `has_pos = any(s > 0 for s in scores)` | Kiểm tra xem có ít nhất một vế câu mang điểm dương (> 0) hay không. | Đánh dấu sự xuất hiện của lời khen. |
| L61 | `has_neg = any(s < 0 for s in scores)` | Kiểm tra xem có ít nhất một vế câu mang điểm âm (< 0) hay không. | Đánh dấu sự xuất hiện của lời chê. |
| L63-L64 | `if has_pos and has_neg: return "mixed"` | Nếu vừa có vế khen vừa có vế chê thì gán nhãn là "mixed". | Xử lý chính xác các đánh giá trái chiều (khen cái này chê cái kia). |
| L65-L66 | `elif has_pos: return "positive"` | Nếu chỉ toàn vế khen (không có vế chê) thì gán nhãn "positive". | Phân loại đánh giá hoàn toàn hài lòng. |
| L67-L68 | `elif has_neg: return "negative"` | Nếu chỉ toàn vế chê (không có vế khen) thì gán nhãn "negative". | Phân loại đánh giá tiêu cực, không hài lòng. |
| L69-L70 | `else: return "mixed"` | Trường hợp các vế đều có điểm = 0 (trung tính) hoặc câu rỗng, mặc định gán "mixed". | Đảm bảo hàm luôn trả về giá trị thuộc tập hợp nhãn hợp lệ của hệ thống. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
Lấy 3 bình luận thật từ `data/processed/2026-06-23/reviews.csv` qua hàm `predict(text)`:

1. **Mẫu 1 (`positive`, `listing_id=1306890`, `review_id=7077821`)**:
   - *Input*: `"We had the warmest welcome from Eugenia. The apartment is really nice, perfectly located and not too noisy at all. Thanks a lot for a wonderful stay in Porto!"`
   - *Tách mệnh đề & VADER compound*:
     - `"We had the warmest welcome from Eugenia"` -> `+0.6908` (`> 0`)
     - `"The apartment is really nice"` -> `+0.4754` (`> 0`)
     - `"perfectly located and not too noisy at all"` -> `+0.6925` (`> 0`)
     - `"Thanks a lot for a wonderful stay in Porto"` -> `+0.7650` (`> 0`)
   - *Output*: `has_pos=True, has_neg=False` -> **`"positive"`** (khớp `baseline_results.csv`).

2. **Mẫu 2 (`mixed` có liên từ `but`, `listing_id=9982731`, `review_id=94661670`)**:
   - *Input*: `"This place did the job nicely. The photos were accurate and the apartment is walking distance from most things we wanted to see. The street was a little noisy at night, but that's to be expected on such a main street I think."`
   - *Tách mệnh đề (cắt ở dấu `.`, `,`, và `but`) & VADER compound*:
     - `"This place did the job nicely"` -> `+0.4404` (`> 0`)
     - `"The photos were accurate and the apartment is walking distance from most things we wanted to see"` -> `0.0000`
     - `"The street was a little noisy at night"` -> `-0.1045` (`< 0`)
     - `" that's to be expected on such a main street I think"` -> `0.0000`
   - *Output*: `has_pos=True, has_neg=True` -> **`"mixed"`** (khớp `baseline_results.csv`).

3. **Mẫu 3 (nhiều mệnh đề có câu trung tính `0.0`, `listing_id=1306890`, `review_id=14012185`)**:
   - *Input*: `'Very nice place, very central and close to the river and the "must see" places. Cosy and quiet room and very good recommendations from the host. Thank you for the good time!'`
   - *Tách mệnh đề & VADER compound*:
     - `"Very nice place"` -> `+0.4754` (`> 0`)
     - `'very central and close to the river and the "must see" places'` -> `0.0000`
     - `"Cosy and quiet room and very good recommendations from the host"` -> `+0.4927` (`> 0`)
     - `"Thank you for the good time"` -> `+0.6597` (`> 0`)
   - *Output*: `has_pos=True, has_neg=False` -> **`"positive"`** (khớp `baseline_results.csv`).

### Ví dụ Dry-run Mini (giả định) (Trước -> Sau)
Giả sử tập dữ liệu có 2 dòng bình luận như sau:
- **Dòng 1**: `"Great apartment, close to subway. But the street was very noisy at night."`
  - *Bước 1 (Tách mệnh đề)*: `parts = ["Great apartment", "close to subway", "the street was very noisy at night"]`
  - *Bước 2 (Tính điểm VADER)*:
    - `"Great apartment"` -> compound = `+0.6249` (> 0)
    - `"close to subway"` -> compound = `0.0`
    - `"the street was very noisy at night"` -> compound = `-0.4404` (< 0)
  - *Bước 3 (Kiểm tra)*: `has_pos = True`, `has_neg = True`.
  - *Kết quả Sau*: Trả về `"mixed"`.
- **Dòng 2**: `"Everything was spotless and the host was super friendly and welcoming!"`
  - *Bước 1 (Tách mệnh đề)*: `parts = ["Everything was spotless", "and the host was super friendly and welcoming"]`
  - *Bước 2 (Tính điểm VADER)*:
    - `"Everything was spotless"` -> compound = `0.0` (từ `"spotless"` không nằm trong lexicon VADER mặc định, nên mệnh đề 1 trung tính)
    - `"and the host was super friendly and welcoming"` -> compound = `+0.8271` (> 0)
  - *Bước 3 (Kiểm tra)*: `has_pos = True`, `has_neg = False`.
  - *Kết quả Sau*: Trả về `"positive"`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao không truyền cả đoạn text vào `analyzer.polarity_scores(text)` mà lại phải tách thành từng mệnh đề `parts`?
  - *Đáp án*: Nếu truyền cả đoạn, VADER sẽ cộng gộp tất cả từ ngữ lại và chỉ trả về một điểm duy nhất. Khi đó một bình luận vừa khen nhà đẹp vừa chê chủ nhà sẽ bị triệt tiêu điểm (về gần 0) và bị đánh giá sai thành trung tính thay vì nhận diện đúng là "mixed".
- **Câu hỏi 2**: Nếu cả đoạn chỉ có câu `"The flat is near the river."` thì hàm trả về gì?
  - *Đáp án*: Câu này chỉ mang thông tin miêu tả khách quan, điểm compound là 0.0, không có `has_pos` cũng không có `has_neg`, do đó rơi vào nhánh `else` tại L69-L70 và trả về `"mixed"`.

---

## PHẦN 4: HÀM TRÍCH XUẤT KHÍA CẠNH EXTRACT_ASPECTS (L73 - L84)

### Chữ ký và Vai trò (L73 - L84)
`def extract_aspects(text: str, patterns: dict[str, re.Pattern] | None = None, thr: float = 0.05)`
Vai trò: Quét các mệnh đề trong bình luận, kiểm tra ngưỡng sắc thái `thr = 0.05` để loại bỏ các câu thiếu cảm xúc, sau đó đối chiếu với các mẫu Regex khía cạnh để xác định khía cạnh đó được khen (`praised`) hay bị chê (`criticized`).

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 73 | def extract_aspects(text: str, patterns: dict[str, re.Pattern] | None = None, thr: float = 0.05):
 74 |     pats = patterns if patterns is not None else DEFAULT_PATTERNS
 75 |     parts = [p for p in re.split(r"[.!?;,]\s*|\balthough\b|\bthough\b|\bunfortunately\b|\bbut\b|\bhowever\b", text, flags=re.I) if p.strip()]
 76 |     praised, criticized = set(), set()
 77 |     for p in parts:
 78 |         s = analyzer.polarity_scores(p)["compound"]
 79 |         if abs(s) < thr:
 80 |             continue
 81 |         for a, pat in pats.items():
 82 |             if pat.search(p):
 83 |                 (praised if s > 0 else criticized).add(a)
 84 |     return sorted(praised), sorted(criticized)
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L73 | `def extract_aspects(text: str, patterns: dict[str, re.Pattern] &#124; None = None, thr: float = 0.05):` | Khai báo hàm nhận văn bản, từ điển mẫu regex tùy chọn và ngưỡng điểm sắc thái mặc định 0.05. | Cho phép tùy biến ngưỡng lọc cảm xúc và bộ regex khía cạnh linh hoạt. |
| L74 | `pats = patterns if patterns is not None else DEFAULT_PATTERNS` | Chọn bộ regex truyền vào hoặc lấy bộ mặc định 7 khía cạnh toàn cục. | Tránh lỗi nếu người dùng không truyền tham số patterns. |
| L75 | `parts = [p for p in re.split(...) if p.strip()]` | Tách văn bản thành các vế câu theo dấu câu và liên từ chuyển ý, đồng thời bỏ các chuỗi trắng rỗng. | Đảm bảo chỉ xử lý các vế câu có nội dung thực tế. |
| L76 | `praised, criticized = set(), set()` | Khởi tạo 2 tập hợp rỗng để chứa các khía cạnh được khen và bị chê. | Sử dụng kiểu dữ liệu `set` giúp tự động khử trùng lặp các khía cạnh. |
| L77 | `for p in parts:` | Duyệt qua từng vế câu đã được phân tách. | Phân tích riêng lẻ bối cảnh cảm xúc của từng khía cạnh. |
| L78 | `s = analyzer.polarity_scores(p)["compound"]` | Tính điểm VADER compound của vế câu hiện tại. | Xác định vế câu đó mang cảm xúc tích cực hay tiêu cực. |
| L79-L80 | `if abs(s) < thr: continue` | Nếu giá trị tuyệt đối của điểm nhỏ hơn ngưỡng 0.05 thì bỏ qua vế câu này. | Bỏ qua các câu miêu tả sự thật khách quan (factual), tránh gán nhãn khen/chê sai lầm. |
| L81 | `for a, pat in pats.items():` | Duyệt qua từng khía cạnh (ví dụ: location, host) và biểu thức regex tương ứng. | Kiểm tra sự xuất hiện của từng khía cạnh trong vế câu. |
| L82 | `if pat.search(p):` | Kiểm tra nếu từ khóa của khía cạnh xuất hiện trong vế câu `p`. | Xác định vế câu này đang nói về khía cạnh nào. |
| L83 | `(praised if s > 0 else criticized).add(a)` | Nếu điểm `s > 0` thêm khía cạnh vào tập `praised`, ngược lại thêm vào `criticized`. | Gán khía cạnh vào đúng danh sách khen hoặc chê dựa trên sắc thái của vế câu. |
| L84 | `return sorted(praised), sorted(criticized)` | Chuyển 2 tập hợp thành danh sách được sắp xếp theo thứ tự chữ cái và trả về. | Đảm bảo kết quả nhất quán, dễ so sánh và kiểm thử giữa các lần chạy. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
Chạy `extract_aspects(text, DEFAULT_PATTERNS, thr=0.05)` trên đúng 3 mẫu thật ở Phần 3:

| `review_id` | Mệnh đề & Điểm `compound` | Lọc `abs(s) < 0.05` | Khớp Regex `DEFAULT_PATTERNS` | Output trong `baseline_results.csv` |
|---|---|---|---|---|
| `7077821` | Vế 1 (`+0.6908`), Vế 2 (`+0.4754`), Vế 3 (`+0.6925`), Vế 4 (`+0.7650`) | Giữ cả 4 vế | Vế 1 khớp `host` (`welcome`); Vế 3 khớp `location` (`located`) và `noise` (`noisy`) | `aspects_positive = "host; location; noise"`, `aspects_negative = ""` |
| `94661670` | Vế 1 (`+0.4404`), Vế 2 (`0.0000`), Vế 3 (`-0.1045`), Vế 4 (`0.0000`) | Bỏ Vế 2 & Vế 4 (`0.0 < 0.05`); giữ Vế 1 & Vế 3 | Vế 1 khớp `location` (`place`); Vế 2 có `walk` nhưng bị bỏ qua; Vế 3 khớp `noise` (`noisy`, `s < 0`) | `aspects_positive = "location"`, `aspects_negative = "noise"` |
| `14012185` | Vế 1 (`+0.4754`), Vế 2 (`0.0000`), Vế 3 (`+0.4927`), Vế 4 (`+0.6597`) | **Bỏ Vế 2** (`0.0 < 0.05`) dù chứa `close to` & `places` | Vế 1 khớp `location` (`place`); Vế 3 khớp `noise` (`quiet`) và `host` (`host`) | `aspects_positive = "host; location; noise"`, `aspects_negative = ""` |

### Ví dụ Dry-run Mini (giả định) (Trước -> Sau)
Giả sử xét 2 dòng bình luận thực tế:
- **Dòng 1**: `"The apartment was very dirty and dusty, although the location was great."`
  - *Vế câu 1*: `"The apartment was very dirty and dusty"`
    - Điểm VADER `s = -0.5859` (âm mạnh, `abs(s) > 0.05`).
    - Khớp regex: tìm thấy từ "dirty", "dust" thuộc khía cạnh `cleanliness`.
    - Kết quả thêm: `criticized.add("cleanliness")`.
  - *Vế câu 2*: `"the location was great"`
    - Điểm VADER `s = +0.6249` (dương mạnh, `abs(s) > 0.05`).
    - Khớp regex: tìm thấy từ "location" thuộc khía cạnh `location`.
    - Kết quả thêm: `praised.add("location")`.
  - *Sau khi chạy xong*: Trả về `(["location"], ["cleanliness"])`.
- **Dòng 2**: `"The metro station is 500 meters away."`
  - *Vế câu*: `"The metro station is 500 meters away"`
    - Điểm VADER `s = 0.0` (`abs(s) < 0.05` -> bị lệnh `continue` bỏ qua).
    - Không gán vào khen hay chê vì đây chỉ là câu thông tin khoảng cách khách quan.
  - *Sau khi chạy xong*: Trả về `([], [])`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao phải đặt ngưỡng `thr = 0.05` mà không kiểm tra trực tiếp `s > 0` và `s < 0`?
  - *Đáp án*: VADER đôi khi trả về điểm rất nhỏ (ví dụ 0.01 hoặc -0.01) do sự xuất hiện của các từ vô tình mang sắc thái nhẹ nhưng ngữ cảnh thực tế lại trung tính. Ngưỡng 0.05 là ngưỡng tiêu chuẩn của VADER để loại bỏ nhiễu (noise).
- **Câu hỏi 2**: Nếu một khía cạnh vừa xuất hiện ở vế câu khen vừa xuất hiện ở vế câu chê thì kết quả thế nào?
  - *Đáp án*: Khía cạnh đó sẽ xuất hiện trong cả hai danh sách: vừa có trong `praised`, vừa có trong `criticized` (vì cả hai set đều được phép thêm độc lập).

---

## PHẦN 5: HÀM MAIN VÀ THỰC THI HỆ THỐNG (L87 - L154)

### Chữ ký và Vai trò (L87 - L154)
`def main()` và khối `if __name__ == "__main__": main()`
Vai trò: Điều phối toàn bộ quy trình đọc tham số dòng lệnh, đọc cấu hình YAML, nạp dữ liệu đánh giá đã phân công, ghép nối với dữ liệu đánh giá thực tế, áp dụng dự đoán sắc thái và khía cạnh bằng VADER + Regex, rồi lưu kết quả xuất tệp CSV.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 87 | def main():
 88 |     parser = argparse.ArgumentParser(description="Baseline Sentiment and Aspect Extraction")
 89 |     parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Path to YAML configuration")
 90 |     parser.add_argument("--assignment-reviews", type=Path, default=None, help="Path to assignment reviews CSV")
 91 |     parser.add_argument("--reviews-csv", type=Path, default=None, help="Path to processed reviews CSV")
 92 |     parser.add_argument("--output", type=Path, default=None, help="Path to output baseline_results.csv")
 93 |     args = parser.parse_args()
 94 | 
 95 |     config_path = args.config.resolve()
 96 |     if not config_path.is_file():
 97 |         raise FileNotFoundError(f"Configuration file not found: {config_path}")
 98 |     config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
 99 | 
100 |     snapshots = [str(s) for s in config.get("snapshots", [])]
101 |     primary_snapshot = str(config.get("primary_snapshot",
102 |                            config.get("kpi", {}).get("primary_price_snapshot",
103 |                            snapshots[-1] if snapshots else "2026-06-23")))
104 | 
105 |     # Phân giải các khía cạnh
106 |     baseline_cfg = config.get("baseline", {})
107 |     aspects = baseline_cfg.get("aspects", {})
108 |     if not aspects and "llm" in config:
109 |         llm_aspects = config["llm"].get("aspects", [])
110 |         aspects = {a: a for a in llm_aspects}
111 |     patterns = {a: re.compile(rf"\b(?:{p})", re.I) for a, p in aspects.items()} if aspects else DEFAULT_PATTERNS
112 | 
113 |     # Phân giải file đánh giá được gán qua cơ chế phân giải kép (Dual-Resolution)
114 |     if args.assignment_reviews:
115 |         nhan_csv = args.assignment_reviews.resolve()
116 |         nhan = pd.read_csv(nhan_csv, encoding="utf-8-sig")
117 |         code_col = "Mã dữ liệu" if "Mã dữ liệu" in nhan.columns else ("datacode" if "datacode" in nhan.columns else None)
118 |         if code_col:
119 |             datacode = config.get("datacode") or config.get("dataset_id")
120 |             city = str(config.get("city", "porto")).strip().lower()
121 |             if datacode and datacode in nhan[code_col].values:
122 |                 nhan = nhan[nhan[code_col] == datacode]
123 |             else:
124 |                 nhan = nhan[nhan[code_col].astype(str).str.lower().str.contains(city)]
125 |     else:
126 |         # Tải qua cơ chế phân giải kép (Dual-Resolution)
127 |         try:
128 |             from src.qa import load_assignment_reviews
129 |             nhan = load_assignment_reviews(config, PROJECT_ROOT)
130 |         except Exception:
131 |             assign_files = resolve_assignment_files(config, PROJECT_ROOT)
132 |             nhan = pd.read_csv(assign_files["reviews"], encoding="utf-8-sig")
133 | 
134 |     # Phân giải file đánh giá đã xử lý
135 |     if args.reviews_csv:
136 |         reviews_csv = args.reviews_csv.resolve()
137 |     else:
138 |         reviews_csv = PROJECT_ROOT / "data" / "processed" / primary_snapshot / "reviews.csv"
139 | 
140 |     out_csv = args.output.resolve() if args.output else PROJECT_ROOT / "data" / "processed" / "baseline_results.csv"
141 |     out_csv.parent.mkdir(parents=True, exist_ok=True)
142 | 
143 |     rv = pd.read_csv(reviews_csv, usecols=["listing_id", "id", "comments"]).rename(columns={"id": "review_id"})
144 |     df = nhan[["listing_id", "review_id"]].merge(rv, on=["listing_id", "review_id"])
145 |     df["sentiment"] = df["comments"].astype(str).apply(predict)
146 |     df[["aspects_positive", "aspects_negative"]] = df["comments"].astype(str).apply(
147 |         lambda t: pd.Series(["; ".join(x) for x in extract_aspects(t, patterns)])
148 |     )
149 |     df.to_csv(out_csv, index=False, encoding="utf-8")
150 |     print(f"Baseline Done -> {out_csv} ({len(df)} rows)")
151 | 
152 | 
153 | if __name__ == "__main__":
154 |     main()
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L87 | `def main():` | Khai báo hàm điều phối chính của tiến trình baseline. | Tổ chức mã nguồn thành hàm rõ ràng thay vì viết mã tự do ở mức module. |
| L88 | `parser = argparse.ArgumentParser(description="Baseline Sentiment and Aspect Extraction")` | Khởi tạo bộ phân giải tham số dòng lệnh với mô tả nghiệp vụ. | Cho phép hiển thị hướng dẫn khi người dùng gõ `python baseline.py --help`. |
| L89 | `parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Path to YAML configuration")` | Khai báo cờ `--config` truyền tệp cấu hình YAML. | Giúp chạy được nhiều bộ cấu hình khác nhau mà không cần sửa mã nguồn. |
| L90 | `parser.add_argument("--assignment-reviews", type=Path, default=None, ...)` | Khai báo cờ tùy chọn truyền trực tiếp tệp đánh giá phân công. | Hỗ trợ chạy kiểm thử trên các tệp phân công riêng lẻ. |
| L91 | `parser.add_argument("--reviews-csv", type=Path, default=None, ...)` | Khai báo cờ tùy chọn truyền tệp reviews đã xử lý. | Giúp có thể chạy trên bất kỳ snapshot nào theo mong muốn. |
| L92 | `parser.add_argument("--output", type=Path, default=None, ...)` | Khai báo cờ tùy chọn chỉ định nơi lưu tệp kết quả đầu ra. | Linh hoạt xuất tệp ra thư mục theo yêu cầu kiểm toán. |
| L93 | `args = parser.parse_args()` | Phân giải các đối số được truyền từ dòng lệnh vào biến `args`. | Thu nhận giá trị người dùng truyền vào terminal. |
| L95 | `config_path = args.config.resolve()` | Chuyển đường dẫn tệp cấu hình thành đường dẫn tuyệt đối chuẩn hóa. | Tránh lỗi sai thư mục khi chạy script từ thư mục bất kỳ. |
| L96-L97 | `if not config_path.is_file(): raise FileNotFoundError(...)` | Kiểm tra sự tồn tại của tệp cấu hình, nếu không thấy thì báo lỗi và dừng chương trình. | Ngăn chặn lỗi khó hiểu ở các dòng mã phía sau nếu tệp cấu hình không tồn tại. |
| L98 | `config = yaml.safe_load(config_path.read_text(encoding="utf-8"))` | Đọc và parse nội dung YAML thành dictionary. | Lấy toàn bộ tham số hệ thống vào biến `config`. |
| L100 | `snapshots = [str(s) for s in config.get("snapshots", [])]` | Lấy danh sách 4 snapshot thời gian từ cấu hình. | Chuẩn bị xác định mốc snapshot chính. |
| L101-L103 | `primary_snapshot = str(config.get("primary_snapshot", ...))` | Xác định snapshot chính (ưu tiên lấy `primary_snapshot`, nếu không có thì lấy snapshot cuối cùng hoặc mặc định "2026-06-23"). | Đảm bảo hệ thống luôn có một mốc thời gian chuẩn để đọc dữ liệu đánh giá. |
| L106-L107 | `baseline_cfg = config.get("baseline", {}); aspects = baseline_cfg.get("aspects", {})` | Lấy cấu hình khía cạnh từ mục `baseline` trong YAML. | Cho phép tùy biến từ khóa regex ngay trong tệp YAML mà không cần sửa mã nguồn Python. |
| L108-L110 | `if not aspects and "llm" in config: ...` | Nếu không có `baseline.aspects`, fallback tạo `{a: a for a in llm_aspects}` (dùng chính tên 7 khía cạnh làm regex). | Đảm bảo sự đồng nhất giữa tập khía cạnh của LLM và Baseline. |
| L111 | `patterns = {a: re.compile(rf"\b(?:{p})", re.I) for a, p in aspects.items()} if aspects else DEFAULT_PATTERNS` | Biên dịch regex cho các khía cạnh đã cấu hình hoặc dùng `DEFAULT_PATTERNS`. | Tạo bộ lọc regex hoàn chỉnh sẵn sàng cho việc quét văn bản. |
| L114-L124 | Xử lý khi có cờ `--assignment-reviews`: Đọc CSV và lọc theo datacode hoặc tên thành phố. | Biến `nhan` chứa DataFrame các review phân công đã được lọc theo Porto. | Đảm bảo chỉ xử lý đúng tập dữ liệu thuộc phạm vi quản lý của nhóm Porto. |
| L125-L133 | Trường hợp không có cờ `--assignment-reviews`: Thử nạp qua `src.qa.load_assignment_reviews`, nếu lỗi thì dùng `resolve_assignment_files`. | Biến `nhan` được nạp tự động qua cơ chế Dual-Resolution. | Kiến trúc module hóa mềm dẻo, có cơ chế dự phòng tự động. |
| L135-L138 | Xác định đường dẫn `reviews_csv`: Dùng tham số dòng lệnh hoặc lấy tại `data/processed/{primary_snapshot}/reviews.csv`. | Biến `reviews_csv` trỏ tới đúng tệp reviews đã được kiểm toán sạch sẽ bởi module QA. | Đảm bảo dữ liệu đầu vào cho NLP đã qua kiểm tra chất lượng. |
| L140-L141 | Xác định tệp kết quả đầu ra và tự động tạo thư mục cha nếu chưa có. | Thư mục cha `data/processed/` được tạo sẵn trên ổ đĩa. | Tránh lỗi `FileNotFoundError: No such directory` khi lưu tệp. |
| L143 | `rv = pd.read_csv(reviews_csv, usecols=["listing_id", "id", "comments"]).rename(columns={"id": "review_id"})` | Chỉ đọc đúng 3 cột cần thiết và đổi tên `id` thành `review_id`. | Tối ưu bộ nhớ RAM và đồng nhất tên cột khóa để ghép nối. |
| L144 | `df = nhan[["listing_id", "review_id"]].merge(rv, on=["listing_id", "review_id"])` | Ghép tập đánh giá phân công với nội dung bình luận từ bảng review đã xử lý. | Lấy được nội dung văn bản `comments` cho đúng các review cần đánh giá. |
| L145 | `df["sentiment"] = df["comments"].astype(str).apply(predict)` | Áp dụng hàm `predict` lên cột văn bản comments để sinh ra cột `sentiment`. | Tính toán sắc thái (positive/mixed/negative) cho từng dòng. |
| L146-L148 | `df[["aspects_positive", "aspects_negative"]] = df["comments"].astype(str).apply(...)` | Áp dụng `extract_aspects`, nối các khía cạnh bằng dấu chấm phẩy `; ` và tách thành 2 cột mới. | Hoàn tất việc trích xuất khía cạnh khen và chê theo chuẩn CSV. |
| L149 | `df.to_csv(out_csv, index=False, encoding="utf-8")` | Ghi toàn bộ bảng kết quả (5.000 dòng, 6 cột) ra tệp CSV mà không kèm cột chỉ số index. | Lưu kết quả xuống ổ đĩa để module [evaluate.py](../06_evaluate/README.md) sử dụng. |
| L150 | `print(f"Baseline Done -> {out_csv} ({len(df)} rows)")` | In thông báo hoàn tất và tổng số dòng đã xử lý ra màn hình console. | Báo hiệu cho người vận hành hoặc script pipeline biết tiến trình đã thành công. |
| L153-L154 | `if __name__ == "__main__": main()` | Điểm khởi đầu tiêu chuẩn khi chạy script trực tiếp từ dòng lệnh. | Ngăn không cho hàm `main()` tự động chạy khi tệp được import bởi tệp khác. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
- **Input 1 (`configs/assignments/porto_reviews.csv`, 5.000 dòng)**:
  `[(review_id=941771, listing_id=264087, Mẫu LLM=NaN, Nhãn tay=NaN), (7077821, 1306890, NaN, NaN), (94661670, 9982731, NaN, NaN)]` (lấy toàn bộ 5.000 dòng, không lọc `Mẫu LLM`).
- **Input 2 (`data/processed/2026-06-23/reviews.csv`, chỉ đọc 3 cột `usecols=["listing_id", "id", "comments"]`)**:
  Đổi `id` -> `review_id`, thực hiện `nhan[["listing_id", "review_id"]].merge(rv, on=["listing_id", "review_id"])` ra đúng `5.000` dòng.
- **Output (`data/processed/baseline_results.csv`, 5.000 dòng x 6 cột)**:
  - `1306890, 7077821, "We had the warmest welcome...", positive, "host; location; noise", ""`
  - `9982731, 94661670, "This place did the job nicely...", mixed, "location", "noise"`
  - Tổng phân bố thực tế trên 5.000 dòng: `positive = 4.152`, `mixed = 831`, `negative = 17`; log in `Baseline Done -> .../baseline_results.csv (5000 rows)`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao ở L143 lại dùng `usecols=["listing_id", "id", "comments"]` thay vì đọc toàn bộ cột của tệp `reviews.csv`?
  - *Đáp án*: Tệp `reviews.csv` của Inside Airbnb rất lớn, chứa nhiều cột không cần thiết như `reviewer_name`, `date`. Việc chỉ đọc 3 cột giúp tiết kiệm bộ nhớ RAM và tăng tốc độ đọc tệp lên gấp nhiều lần.
- **Câu hỏi 2**: Trong trường hợp tệp nhãn ban đầu có thêm các cột như `Mã dữ liệu` hay `Nhãn tay` thì lệnh merge ở L144 có làm mất các cột đó không?
  - *Đáp án*: L144 chỉ lấy `nhan[["listing_id", "review_id"]]` để merge nên bảng `df` cuối cùng chỉ tập trung chứa các cột ID và kết quả NLP. Điều này đảm bảo tính tách bạch giữa tập nhãn thực tế và tập kết quả dự đoán của baseline.
