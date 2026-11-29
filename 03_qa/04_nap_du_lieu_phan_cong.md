<!-- covers: qa.py L491-L700 -->
# GIẢI PHẪU QA PHẦN 04: CƠ CHẾ PHÂN GIẢI KÉP VÀ NẠP DỮ LIỆU PHÂN CÔNG (L491-L700)

## MỤC ĐÍCH VÀ PHẠM VI TÀI LIỆU
Tài liệu này mổ xẻ chi tiết từ dòng 491 đến dòng 700 trong `src/qa.py`, bao gồm toàn bộ cơ chế Phân giải kép (Dual-Resolution Mechanism) để tìm kiếm và nạp dữ liệu phân công nghiệp vụ của Porto:
- Bộ phân giải tệp linh hoạt: `resolve_assignment_file`, `resolve_assignment_files`.
- Bộ 3 hàm nạp dữ liệu phân công: `load_assignment_listings` (1.000 phòng), `load_assignment_reviews` (5.000 đánh giá), và `load_assignment_areas` (8 vùng `A01`-`A08`).
- Hàm điều khiển chính `main` và khối thực thi `__main__`.

---

## 1. Hàm `parse_arg` (L491-L495)
- **Chữ ký và Vai trò (L491-L495)**: `def parse_arg()`: Thiết lập giao diện dòng lệnh (CLI) cho phép người vận hành tùy chọn đường dẫn tệp cấu hình YAML khi chạy độc lập `qa.py`.
- **Mã nguồn thực tế (`src/qa.py` L492-L495)**:

```python
492 | def parse_arg():
493 |     parser = argparse.ArgumentParser(description=__doc__)
494 |     parser.add_argument("--config" , type= Path , default= PROJECT_ROOT / "configs" / "porto.yaml" , help= "Config path to yaml config files")
495 |     return parser.parse_args()
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L492 | Khai báo hàm `parse_arg`. | Khởi tạo hàm phân tích CLI. | Cung cấp tham số dòng lệnh cho module QA. |
| L493 | `parser = argparse.ArgumentParser(description=__doc__)` | Khởi tạo đối tượng `ArgumentParser`. | Hiển thị hướng dẫn khi người dùng gõ `python src/qa.py --help`. |
| L494 | `parser.add_argument("--config", type=Path, default=PROJECT_ROOT / "configs" / "porto.yaml", help="Config path to yaml config files")` | Thêm tham số `--config` với kiểu `Path` và giá trị mặc định là tệp cấu hình của Porto. | Cho phép chạy với tệp cấu hình khác nếu cần thử nghiệm mà không cần sửa mã nguồn. |
| L495 | `return parser.parse_args()` | Trả về đối tượng namespace chứa các tham số CLI. | Kết thúc hàm. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Nếu không truyền `--config` khi chạy `python src/qa.py` thì chương trình sẽ đọc tệp cấu hình nào?
    *Đáp án*: Chương trình sẽ tự động sử dụng giá trị mặc định là `PROJECT_ROOT / "configs" / "porto.yaml"`.

---

## 2. Hàm `resolve_assignment_file` và `resolve_assignment_files` (L497-L538)
- **Chữ ký và Vai trò (L497-L538)**:
  - `def resolve_assignment_file(config: dict, project_root: Path, dataset: str) -> Path`: Thực hiện cơ chế Phân giải kép (Dual-Resolution) để tìm tệp phân công hợp lệ theo thứ tự ưu tiên 2 cấp:
    - **Mức ưu tiên 1 (Priority 1)**: Tìm tệp được chỉ định rõ trong YAML -> Tìm tệp mang tiền tố thành phố (`porto_{dataset}.csv`) -> Tìm tệp tên chung (`{dataset}.csv`).
    - **Mức ưu tiên 2 (Priority 2)**: Nếu không có tệp riêng, tự động chuyển sang tìm tệp tổng dùng chung của cả 84 nhóm trong lớp (`group_{dataset}.csv`).
  - `def resolve_assignment_files(config: dict, project_root: Path) -> dict[str, Path]`: Bộ phân giải kép tổng quát cho cả 3 tập dữ liệu: `listings`, `reviews`, `areas`.
- **Mã nguồn thực tế (`src/qa.py` L497-L538)**:

```python
497 | def resolve_assignment_file(config: dict, project_root: Path, dataset: str) -> Path:
498 |     """
499 |     Bộ phân giải file theo cơ chế phân giải kép (Dual-Resolution) cho tập dữ liệu ('listings', 'reviews', 'areas').
500 |     Ưu tiên 1: Đường dẫn tường minh trong YAML, hoặc configs/assignments/{city}_{dataset}.csv, hoặc configs/assignments/{dataset}.csv.
501 |     Ưu tiên 2: configs/assignments/group_{dataset}.csv.
502 |     """
503 |     city = str(config.get("city", "porto")).strip().lower()
504 |     assign_cfg = config.get("assignments", {}) or {}
505 |     assign_dir = project_root / assign_cfg.get("directory", "configs/assignments")
506 | 
507 |     # Mức ưu tiên 1: Đường dẫn tường minh
508 |     for k in [f"{dataset}_file", dataset]:
509 |         if k in assign_cfg and assign_cfg[k]:
510 |             p = project_root / assign_cfg[k] if not Path(assign_cfg[k]).is_absolute() else Path(assign_cfg[k])
511 |             if p.is_file():
512 |                 return p
513 | 
514 |     # Mức ưu tiên 1: File riêng của từng thành phố
515 |     cand = assign_dir / f"{city}_{dataset}.csv"
516 |     if cand.is_file():
517 |         return cand
518 | 
519 |     # Mức ưu tiên 1: File chung
520 |     generic_cand = assign_dir / f"{dataset}.csv"
521 |     if generic_cand.is_file():
522 |         return generic_cand
523 | 
524 |     # Mức ưu tiên 2: File nhóm dùng chung
525 |     group_cand = assign_dir / f"group_{dataset}.csv"
526 |     if group_cand.is_file():
527 |         return group_cand
528 | 
529 |     return cand
530 | 
531 | 
532 | def resolve_assignment_files(config: dict, project_root: Path) -> dict[str, Path]:
533 |     """Bộ phân giải đường dẫn kép tổng quát (Universal Dual-Resolution)."""
534 |     return {
535 |         "listings": resolve_assignment_file(config, project_root, "listings"),
536 |         "reviews": resolve_assignment_file(config, project_root, "reviews"),
537 |         "areas": resolve_assignment_file(config, project_root, "areas"),
538 |     }
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L497-L502 | Khai báo hàm `resolve_assignment_file` và docstring giải thích hai mức ưu tiên. | Khởi tạo hàm phân giải đường dẫn. | Cung cấp giải thuật tìm tệp linh hoạt cho hệ thống. |
| L503 | `city = str(config.get("city", "porto")).strip().lower()` | Chuỗi chữ thường `city = "porto"`. | Chuẩn hóa tên thành phố để ghép tiền tố tệp. |
| L504-L505 | Lấy khối `assign_cfg` từ YAML và xác định thư mục chứa tệp phân công: `assign_dir`. | Biến `assign_dir` lưu `Path` tới `configs/assignments`. | Cho phép người dùng đổi thư mục assignments trong YAML nếu muốn. |
| L507-L512 | **Mức ưu tiên 1 - Nhánh 1**: Kiểm tra đường dẫn chỉ định trực tiếp trong YAML (như `listings_file`). Nếu tệp tồn tại trên ổ đĩa thì trả về ngay. | Trả về đối tượng `Path` tới tệp chỉ định. | Người dùng có quyền chỉ định tùy ý tên tệp trong tệp cấu hình. |
| L514-L517 | **Mức ưu tiên 1 - Nhánh 2**: Tìm tệp có tiền tố thành phố: `cand = assign_dir / f"{city}_{dataset}.csv"`. Nếu tồn tại thì trả về. | Trả về `porto_listings.csv`, `porto_reviews.csv` hoặc `porto_areas.csv`. | Quy ước chuẩn của dự án Inside Airbnb Porto khi có tệp phân công riêng. |
| L519-L522 | **Mức ưu tiên 1 - Nhánh 3**: Tìm tệp tên chung: `generic_cand = assign_dir / f"{dataset}.csv"`. Nếu tồn tại thì trả về. | Trả về `listings.csv`, `reviews.csv` hoặc `areas.csv`. | Hỗ trợ trường hợp đặt tên không có tiền tố thành phố. |
| L524-L527 | **Mức ưu tiên 2 (Fallback)**: Tìm tệp dùng chung của toàn bộ lớp học: `group_cand = assign_dir / f"group_{dataset}.csv"`. Nếu tồn tại thì trả về. | Trả về `group_listings.csv`, `group_reviews.csv` hoặc `group_areas.csv`. | Tính sẵn sàng cao: dù nhóm chưa tách tệp riêng, hệ thống vẫn tự động đọc tệp tổng của lớp và lọc theo datacode. |
| L529 | Trả về `cand` mặc định nếu không tìm thấy tệp nào. | Trả về `Path` dự kiến. | Giúp hàm báo lỗi FileNotFoundError rõ ràng ở bước nạp tiếp theo. |
| L532-L538 | Hàm `resolve_assignment_files`: gọi `resolve_assignment_file` cho cả 3 tập `listings`, `reviews`, `areas` và trả về một từ điển. | Trả về từ điển 3 đường dẫn `{"listings": ..., "reviews": ..., "areas": ...}`. | Cung cấp hàm tiện ích một lần gọi đủ cả 3 tệp. |

- **Mẫu chạy thử trên dữ liệu thật (`configs/porto.yaml` & `configs/assignments/`)**:
  - **Input cấu hình (`configs/porto.yaml` L10-L12):** `assign_cfg` có sẵn `listings_file: configs/assignments/porto_listings.csv`, `reviews_file: configs/assignments/porto_reviews.csv`, `areas_file: configs/assignments/porto_areas.csv`.
  - **Xử lý ở `L508-L512` (Ưu tiên 1 - Nhánh 1):** Kiểm tra `Path(PROJECT_ROOT / "configs/assignments/porto_listings.csv").is_file()` -> `True` -> trả về ngay tệp riêng của Porto (không rơi xuống `group_listings.csv`).
  - **Fallback *(giả định xóa cả 3 file `porto_*.csv` và bỏ khóa trong YAML)*:** Bỏ qua `L508-L522`, đi tới `L525-L527` tìm thấy `configs/assignments/group_listings.csv` (`84.000` dòng), `group_reviews.csv`, `group_areas.csv` (`224` dòng) và trả về đường dẫn tệp `group_*`.

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Nếu trong thư mục `configs/assignments/` có cả hai tệp `porto_listings.csv` và `group_listings.csv` thì hàm sẽ chọn tệp nào?
    *Đáp án*: Hàm sẽ chọn `porto_listings.csv` vì tệp riêng của thành phố thuộc Mức ưu tiên 1, được kiểm tra trước Mức ưu tiên 2 (`group_listings.csv`).

---

## 3. Hàm `load_assignment_listings` (L541-L572)
- **Chữ ký và Vai trò (L541-L572)**: `def load_assignment_listings(config: dict, project_root: Path) -> pd.DataFrame`: Nạp tập mẫu đúng 1.000 căn hộ được phân công cho Porto. Nếu đọc từ tệp riêng của thành phố, lấy ngay hai cột `listing_id` và `analysis_area`. Nếu đọc từ tệp tổng `group_listings.csv`, tự động lọc theo `datacode` (hoặc tên thành phố).
- **Mã nguồn thực tế (`src/qa.py` L541-L572)**:

```python
541 | def load_assignment_listings(config: dict, project_root: Path) -> pd.DataFrame:
542 |     """
543 |     Tải danh sách listing được phân công qua cơ chế phân giải kép (Dual-Resolution):
544 |     Ưu tiên 1: File riêng của từng thành phố ({city}_listings.csv hoặc đường dẫn trong YAML).
545 |     Ưu tiên 2: Lọc từ group_listings.csv theo datacode hoặc tên thành phố.
546 |     Trả về DataFrame chứa các cột ['listing_id', 'analysis_area'].
547 |     """
548 |     city = str(config.get("city", "porto")).strip().lower()
549 |     datacode = config.get("datacode") or config.get("dataset_id")
550 |     p1_file = resolve_assignment_file(config, project_root, "listings")
551 | 
552 |     if p1_file.is_file() and not p1_file.name.startswith("group_"):
553 |         df = pd.read_csv(p1_file, dtype="string")
554 |         if "listing_id" in df.columns and "analysis_area" in df.columns:
555 |             return df[["listing_id", "analysis_area"]].copy()
556 | 
557 |     # Mức ưu tiên 2: Lọc từ group_listings.csv
558 |     group_file = project_root / "configs" / "assignments" / "group_listings.csv"
559 |     if not group_file.is_file():
560 |         raise FileNotFoundError(f"Neither specific listings file nor {group_file} found")
561 |     df = pd.read_csv(group_file, dtype="string")
562 |     code_col = "Mã dữ liệu" if "Mã dữ liệu" in df.columns else ("datacode" if "datacode" in df.columns else df.columns[2])
563 |     if datacode:
564 |         if datacode in df[code_col].values:
565 |             sub = df[df[code_col] == datacode]
566 |         else:
567 |             raise ValueError(f"Configured datacode '{datacode}' not found in assignment dataset")
568 |     else:
569 |         sub = df[df[code_col].astype(str).str.lower().str.contains(city)]
570 |     if sub.empty:
571 |         raise ValueError(f"No listings found for city '{city}' in {group_file}")
572 |     return sub[["listing_id", "analysis_area"]].copy()
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L541-L547 | Khai báo hàm `load_assignment_listings` và docstring. | Khởi tạo hàm nạp listing phân công. | Chuyên trách nạp tập mẫu căn hộ và khu vực. |
| L548-L549 | Lấy tên `city` và mã `datacode` từ `config`. | Hai biến chuỗi `city` và `datacode` (`"DSE2049-C06-G02-porto"`). | Cần `datacode` để lọc đúng 1.000 phòng của nhóm từ 84.000 phòng của cả lớp. |
| L550 | Gọi `resolve_assignment_file(config, project_root, "listings")`. | Biến `p1_file` lưu đường dẫn tệp tìm được. | Tìm tệp theo cơ chế Phân giải kép. |
| L552-L555 | Kiểm tra nếu `p1_file` tồn tại và không phải tệp group: đọc tệp bằng `pd.read_csv(p1_file, dtype="string")`. Kiểm tra có 2 cột `listing_id` và `analysis_area` thì trả về ngay bản sao 2 cột này. | Trả về DataFrame chứa 1.000 dòng listing và khu vực tương ứng. | `dtype="string"` giúp bảo tồn ID chuỗi, không bị thêm đuôi `.0`; lấy đúng 2 cột cần thiết. |
| L557-L560 | **Nhánh Mức ưu tiên 2**: Gán cứng (hardcode) đường dẫn `project_root / "configs" / "assignments" / "group_listings.csv"` thay vì đọc lại `assign_dir` từ YAML. Nếu không tồn tại thì ném `FileNotFoundError`. | Kiểm tra tệp tổng của khóa tại thư mục mặc định `configs/assignments/`. | Bắt lỗi rõ ràng nếu cả tệp riêng lẫn tệp group đều không có (cần lưu ý điểm hardcode này nếu đổi thư mục assignments trong YAML). |
| L561 | Đọc `group_file` với kiểu chuỗi `dtype="string"`. | DataFrame `df` chứa dữ liệu phân công của toàn bộ các nhóm trong lớp. | Ép kiểu chuỗi toàn bộ để tránh bị tràn số nguyên hoặc lỗi kiểu ID. |
| L562 | Xác định cột chứa mã dữ liệu: tìm cột `"Mã dữ liệu"`, nếu không có thì tìm `"datacode"`, nếu không có thì lấy cột thứ 3 (`df.columns[2]`). | Biến chuỗi `code_col` lưu tên cột mã nhóm. | Xử lý linh hoạt sự khác biệt về tên cột có dấu tiếng Việt hoặc không dấu của đề bài. |
| L563-L567 | Nếu có `datacode`: kiểm tra mã có trong bảng không. Nếu có thì lọc `sub = df[df[code_col] == datacode]`. Nếu không có thì ném lỗi `ValueError`. | Biến `sub` chứa tập con được lọc theo mã nhóm. | Tạo điều kiện lọc Đúng/Sai trên cả cột để trích xuất đúng 1.000 căn hộ của nhóm. |
| L568-L569 | Nếu không có `datacode`: lọc các dòng có mã dữ liệu chứa tên thành phố `city`. | Lọc dự phòng theo tên thành phố. | Cơ chế dự phòng khi người dùng quên khai báo datacode trong YAML. |
| L570-L571 | Kiểm tra nếu `sub.empty`: ném lỗi `ValueError`. | Báo lỗi không tìm thấy phòng nào. | Ngăn ngừa pipeline chạy trên tập dữ liệu rỗng. |
| L572 | `return sub[["listing_id", "analysis_area"]].copy()` | Trả về bản sao DataFrame chứa 2 cột cần thiết. | Cung cấp đúng 1.000 căn hộ và 8 khu vực `analysis_area` cho pipeline. |

- **Mẫu chạy thử trên dữ liệu thật (`porto_listings.csv` vs `group_listings.csv`)**:
  - **Nhánh Ưu tiên 1 (`configs/assignments/porto_listings.csv`, 1.000 dòng):**
    - 2 dòng mẫu thật (dòng đầu và dòng dữ liệu thứ 462 trong `porto_listings.csv`): `{'listing_id': '105347', 'analysis_area': 'A04'}` và `{'listing_id': '516547191735886534', 'analysis_area': 'A05'}` (trong tập ID 18 chữ số) -> `p1_file.name` không bắt đầu bằng `group_` -> trả về ngay 2 cột `['listing_id', 'analysis_area']`.
  - **Nhánh Ưu tiên 2 (`configs/assignments/group_listings.csv`, 84.000 dòng, 5 cột `['Lớp', 'Nhóm', 'Mã dữ liệu', 'listing_id', 'analysis_area']`):**
    - Dòng đầu thật của lớp khác bị loại: `{'Lớp': 'UET.DSE2049 1', 'Nhóm': '1', 'Mã dữ liệu': 'DSE2049-C01-G01-amsterdam', 'listing_id': '50263', 'analysis_area': 'A08'}`.
    - Lọc `df["Mã dữ liệu"] == "DSE2049-C06-G02-porto"` giữ lại đúng `1.000` dòng (dòng đầu khớp `105347 -> A04`), trả về `sub[["listing_id", "analysis_area"]]`.

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao khi đọc tệp phân công bắt buộc phải truyền `dtype="string"` ở dòng 553 và 561?
    *Đáp án*: Vì các cột `listing_id` là dãy số nguyên rất lớn (có thể lên tới 18 chữ số trên Airbnb). Nếu không để `dtype="string"`, Pandas sẽ tự động đọc thành kiểu số thực `float64`, làm biến đổi các chữ số cuối và thêm đuôi `.0`, khiến phép map khu vực và lọc dữ liệu bị thất bại 100%.

---

## 4. Hàm `load_assignment_reviews` (L575-L606)
- **Chữ ký và Vai trò (L575-L606)**: `def load_assignment_reviews(config: dict, project_root: Path) -> pd.DataFrame`: Nạp tập mẫu đúng 5.000 review của Porto (bao gồm 1.000 mẫu đánh giá dành cho LLM và 100 mẫu nhãn tay của con người để đánh giá mô hình).
- **Mã nguồn thực tế (`src/qa.py` L575-L606)**:

```python
575 | def load_assignment_reviews(config: dict, project_root: Path) -> pd.DataFrame:
576 |     """
577 |     Tải danh sách đánh giá được phân công qua cơ chế phân giải kép (Dual-Resolution):
578 |     Ưu tiên 1: File riêng của từng thành phố ({city}_reviews.csv hoặc đường dẫn trong YAML).
579 |     Ưu tiên 2: Lọc từ group_reviews.csv theo datacode hoặc tên thành phố.
580 |     Trả về DataFrame chứa các cột ['review_id', 'listing_id', 'Mẫu LLM', 'Nhãn tay'].
581 |     """
582 |     city = str(config.get("city", "porto")).strip().lower()
583 |     datacode = config.get("datacode") or config.get("dataset_id")
584 |     p1_file = resolve_assignment_file(config, project_root, "reviews")
585 | 
586 |     if p1_file.is_file() and not p1_file.name.startswith("group_"):
587 |         df = pd.read_csv(p1_file, dtype="string")
588 |         return df
589 | 
590 |     # Mức ưu tiên 2: Lọc từ group_reviews.csv
591 |     group_file = project_root / "configs" / "assignments" / "group_reviews.csv"
592 |     if not group_file.is_file():
593 |         raise FileNotFoundError(f"Neither specific reviews file nor {group_file} found")
594 |     df = pd.read_csv(group_file, dtype="string")
595 |     code_col = "Mã dữ liệu" if "Mã dữ liệu" in df.columns else ("datacode" if "datacode" in df.columns else df.columns[2])
596 |     if datacode:
597 |         if datacode in df[code_col].values:
598 |             sub = df[df[code_col] == datacode]
599 |         else:
600 |             raise ValueError(f"Configured datacode '{datacode}' not found in assignment dataset")
601 |     else:
602 |         sub = df[df[code_col].astype(str).str.lower().str.contains(city)]
603 |     if sub.empty:
604 |         raise ValueError(f"No reviews found for city '{city}' in {group_file}")
605 |     cols = [c for c in ["review_id", "listing_id", "Mẫu LLM", "Nhãn tay"] if c in sub.columns]
606 |     return sub[cols].copy()
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L575-L581 | Khai báo hàm `load_assignment_reviews` và docstring. | Khởi tạo hàm nạp review phân công. | Chuyên biệt hóa việc nạp tập đánh giá mẫu. |
| L582-L584 | Lấy `city`, `datacode` và phân giải tệp bằng `resolve_assignment_file`. | Lấy thông số và tìm đường dẫn tệp reviews. | Áp dụng cơ chế Phân giải kép. |
| L586-L588 | Nếu có tệp riêng của thành phố và không bắt đầu bằng `group_`: đọc tệp với `dtype="string"` và trả về ngay. | Trả về DataFrame chứa 5.000 dòng review. | Ưu tiên tệp `porto_reviews.csv`. |
| L590-L594 | Nếu phải dùng tệp tổng `group_reviews.csv`: gán cứng (hardcode) đường dẫn `project_root / "configs" / "assignments" / "group_reviews.csv"`, kiểm tra tồn tại và đọc với `dtype="string"`. | DataFrame `df` chứa toàn bộ review của cả lớp. | Cơ chế dự phòng từ tệp tổng tại đường dẫn mặc định `configs/assignments/`. |
| L595-L604 | Xác định cột mã dữ liệu, lọc theo `datacode` (hoặc theo `city`), kiểm tra không được để bảng rỗng. | Biến `sub` chứa tập con review của nhóm. | Lọc đúng 5.000 review của Porto. |
| L605-L606 | Lọc giữ lại các cột thiết yếu có trong bảng: `["review_id", "listing_id", "Mẫu LLM", "Nhãn tay"]` và trả về bản sao. | Trả về DataFrame chứa các cột đánh giá và nhãn đối chứng. | Cung cấp danh sách ID review phục vụ lọc snapshot và đánh giá mô hình. |

- **Mẫu chạy thử trên dữ liệu thật (`configs/assignments/porto_reviews.csv`, 5.000 dòng)**:
  - Dòng mẫu 1 (nằm trong cả 1.000 mẫu LLM và 100 nhãn tay): `{'review_id': '9135962', 'listing_id': '1284759', 'Mẫu LLM': 'x', 'Nhãn tay': 'x'}`.
  - Dòng mẫu 2 (chỉ thuộc tập 5.000 nền): `{'review_id': '941771', 'listing_id': '264087', 'Mẫu LLM': <NA>, 'Nhãn tay': <NA>}`.
  - Đầu ra: DataFrame `5.000 x 4` (gồm `1.000` dòng `'x'` ở `Mẫu LLM`, `100` dòng `'x'` ở `Nhãn tay`) giữ nguyên ID chuỗi từ `dtype="string"`. Nếu fallback sang `group_reviews.csv` (`['Lớp', 'Nhóm', 'Mã dữ liệu', 'review_id', 'listing_id', 'Mẫu LLM', 'Nhãn tay']`), code lọc theo `DSE2049-C06-G02-porto` rồi cắt đúng 4 cột này.

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Hai cột `Mẫu LLM` và `Nhãn tay` trong tệp phân công review dùng để làm gì?
    *Đáp án*: Cột `Mẫu LLM` đánh dấu 1.000 review được chọn để mô hình Gemini trích xuất khía cạnh cảm xúc. Cột `Nhãn tay` đánh dấu 100 review đã được các thành viên trong nhóm gắn nhãn thủ công để làm tập kiểm thử tiêu chuẩn (Ground Truth) chấm điểm độ chính xác F1-score của Baseline và LLM tại bước `evaluate`.

---

## 5. Hàm `load_assignment_areas` (L609-L638)
- **Chữ ký và Vai trò (L609-L638)**: `def load_assignment_areas(config: dict, project_root: Path) -> pd.DataFrame`: Nạp danh sách 8 khu vực địa lý nghiệp vụ của Porto (`A01` đến `A08`) và tọa độ hộp giới hạn bounding box (`lon_min`, `lat_min`, `lon_max`, `lat_max`), đồng thời tự động xử lý dấu phẩy thập phân thành dấu chấm để ép về kiểu số thực float.
- **Mã nguồn thực tế (`src/qa.py` L609-L638)**:

```python
609 | def load_assignment_areas(config: dict, project_root: Path) -> pd.DataFrame:
610 |     """
611 |     Tải ranh giới các khu vực được phân công qua cơ chế phân giải kép (Dual-Resolution):
612 |     Ưu tiên 1: File riêng của từng thành phố ({city}_areas.csv hoặc đường dẫn trong YAML).
613 |     Ưu tiên 2: Lọc từ group_areas.csv theo tên thành phố (xử lý dấu phẩy thập phân).
614 |     Trả về DataFrame chứa tọa độ kiểu float.
615 |     """
616 |     city = str(config.get("city", "porto")).strip().lower()
617 |     p1_file = resolve_assignment_file(config, project_root, "areas")
618 | 
619 |     if p1_file.is_file() and not p1_file.name.startswith("group_"):
620 |         df = pd.read_csv(p1_file)
621 |         for col in ["lon_min", "lat_min", "lon_max", "lat_max"]:
622 |             if col in df.columns:
623 |                 df[col] = df[col].astype(str).str.replace(",", ".").astype(float)
624 |         return df
625 | 
626 |     # Mức ưu tiên 2: Lọc từ group_areas.csv
627 |     group_file = project_root / "configs" / "assignments" / "group_areas.csv"
628 |     if not group_file.is_file():
629 |         raise FileNotFoundError(f"Neither specific areas file nor {group_file} found")
630 |     df = pd.read_csv(group_file)
631 |     city_col = "Thành phố" if "Thành phố" in df.columns else ("city" if "city" in df.columns else df.columns[0])
632 |     sub = df[df[city_col].astype(str).str.strip().str.lower() == city].copy()
633 |     if sub.empty:
634 |         raise ValueError(f"No areas found for city '{city}' in {group_file}")
635 |     for col in ["lon_min", "lat_min", "lon_max", "lat_max"]:
636 |         if col in sub.columns:
637 |             sub[col] = sub[col].astype(str).str.replace(",", ".").astype(float)
638 |     return sub
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L609-L615 | Khai báo hàm `load_assignment_areas` và docstring. | Khởi tạo hàm nạp ranh giới khu vực. | Nạp thông số không gian cho 8 khu vực. |
| L616-L617 | Lấy `city` và phân giải đường dẫn tệp areas bằng `resolve_assignment_file`. | Xác định tệp tọa độ khu vực. | Áp dụng cơ chế Phân giải kép. |
| L619-L624 | Nếu là tệp riêng của thành phố: đọc CSV; với mỗi cột tọa độ `["lon_min", "lat_min", "lon_max", "lat_max"]`, thay dấu phẩy `,` thành dấu chấm `.` rồi ép kiểu sang `float`. | Trả về DataFrame chứa tọa độ 8 khu vực kiểu float. | Tệp excel tiếng Việt hoặc châu Âu thường lưu tọa độ với dấu phẩy (ví dụ `-8,6123`), phải đổi sang dấu chấm để Python hiểu là số thực. |
| L626-L630 | Nếu phải đọc từ `group_areas.csv`: gán cứng (hardcode) đường dẫn `project_root / "configs" / "assignments" / "group_areas.csv"`, kiểm tra tồn tại và đọc bằng `pd.read_csv`. | DataFrame chứa tọa độ tất cả các thành phố của cả lớp. | Cơ chế dự phòng tại đường dẫn mặc định `configs/assignments/`. |
| L631-L634 | Xác định cột tên thành phố, lọc đúng dòng có thành phố là `"porto"`, kiểm tra nếu rỗng thì ném lỗi `ValueError`. | Biến `sub` chứa đúng 8 vùng của Porto. | Lọc đúng phân vùng của Porto từ tệp chung. |
| L635-L638 | Chuẩn hóa dấu phẩy thành dấu chấm cho 4 cột tọa độ của `sub` và ép sang `float`, trả về bản sao. | Trả về DataFrame tọa độ chuẩn. | Đảm bảo tọa độ luôn là số thực sẵn sàng cho các phép tính toán không gian. |

- **Dry-run Minh họa Chuẩn hóa Tọa độ Khu vực trong `load_assignment_areas` (bao gồm ca giả định)**:
  - *Dữ liệu thô đầu vào giả định từ tệp CSV*:
    - Dòng 1 *(giả định)*: `area = "A01"`, `lon_min = "-8,6500"`, `lat_min = "41,1400"`, `lon_max = "-8,6200"`, `lat_max = "41,1600"`.
    - Dòng 2 *(giả định)*: `area = "A02"`, `lon_min = "-8,6200"`, `lat_min = "41,1300"`, `lon_max = "-8,5900"`, `lat_max = "41,1550"`.
  - *Quá trình xử lý trong hàm (Dòng L621-L623 hoặc L635-L637)*:
    - Chuyển sang chuỗi: `df["lon_min"].astype(str)` -> `"-8,6500"`.
    - Thay thế dấu phẩy: `.str.replace(",", ".")` -> `"-8.6500"`.
    - Ép kiểu sang float: `.astype(float)` -> `-8.65`.
  - *Kết quả đầu ra*:
    - Dòng 1: `lon_min = -8.65`, `lat_min = 41.14`, `lon_max = -8.62`, `lat_max = 41.16` (toàn bộ là kiểu `float64`).
    - Dòng 2: `lon_min = -8.62`, `lat_min = 41.13`, `lon_max = -8.59`, `lat_max = 41.155` (kiểu `float64`).
  - *Kết quả nghiệp vụ*: Dữ liệu tọa độ sẵn sàng cho phép kiểm tra vị trí địa lý mà không bị lỗi kiểu chuỗi.

- **Mẫu chạy thử trên dữ liệu thật (`porto_areas.csv` 8 dòng vs `group_areas.csv` 224 dòng)**:
  - **`porto_areas.csv` (Ưu tiên 1, dấu chấm sẵn):** 2 dòng đầu là `A01: (-8.79409, 40.78018103780818, -8.61030595, 41.143183)` và `A02: (-8.79409, 41.143183, -8.61030595, 41.14906785)` -> `.astype(float)` giữ nguyên giá trị float64.
  - **`group_areas.csv` (Ưu tiên 2, chứa dấu phẩy thập phân thực tế!):** Lọc cột `Thành phố == "Porto"` lấy được 8 dòng `A01`-`A08`, trong đó 2 dòng đầu ở file gốc là `A01: ('-8,79409', '40,78018104', '-8,61030595', '41,143183')` và `A02: ('-8,79409', '41,143183', '-8,61030595', '41,14906785')` -> `.str.replace(",", ".").astype(float)` chuyển thành `-8.79409`, `40.78018104`, `-8.61030595`, `41.143183`.

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Nếu bỏ qua bước `.str.replace(",", ".")` mà gọi trực tiếp `.astype(float)` trên cột tọa độ thì điều gì sẽ xảy ra?
    *Đáp án*: Python sẽ ném ngay ngoại lệ `ValueError: could not convert string to float: '-8,6500'` vì Python mặc định chỉ nhận dấu chấm `.` làm dấu thập phân.

---

## 6. Hàm `main` và Luồng Nạp Dữ liệu Tổng thể (L641-L694)
- **Chữ ký và Vai trò (L641-L694)**: `def main()`: Hàm điều khiển trung tâm của script QA:
  - Nạp tập mẫu 1.000 listing và 5.000 review được phân công.
  - Xây dựng bản đồ ánh xạ vùng `area_map` và tập hợp khóa `listing_ids`, `review_ids`.
  - Duyệt qua cả 4 snapshot: nạp dữ liệu thô từ `data/raw/{snapshot}/`, lọc đúng 1.000 căn hộ, 365.000 dòng lịch, 5.000 review, và gán cột phân vùng `analysis_area` cho mỗi căn hộ.
  - Gọi hàm điều phối `run_qa` để thực thi toàn bộ tiến trình kiểm toán và xuất tệp.
- **Mã nguồn thực tế (`src/qa.py` L641-L694)**:

```python
641 | def main():
642 |     args = parse_arg()
643 |     config = load_config(args.config)
644 |     folder = PROJECT_ROOT / "configs" / "assignments"
645 | 
646 |     assigned = load_assignment_listings(config, PROJECT_ROOT)
647 |     assigned["listing_id"] = id_key(assigned["listing_id"])
648 |     if assigned["listing_id"].isna().any() or assigned["listing_id"].duplicated().any():
649 |         raise ValueError("Assigned listing IDs must be valid and unique")
650 |     area_map = assigned.set_index("listing_id")["analysis_area"]
651 |     listing_ids = set(area_map.index)
652 |     
653 |     assigned_2 = load_assignment_reviews(config, PROJECT_ROOT)
654 |     review_ids = set(
655 |         id_key(assigned_2["review_id"]).dropna()
656 |     )
657 |     data_by_snapshot = {}
658 | 
659 |     for snapshot in config["snapshots"]:
660 |         snapshot = str(snapshot)
661 |         path = PROJECT_ROOT / "data" / "raw" / snapshot
662 | 
663 |         listings = pd.read_csv(path / "listings.csv.gz", dtype={"id": "string"})
664 |         calendar = pd.read_csv(path / "calendar.csv.gz", dtype={"listing_id": "string"})
665 |         reviews = pd.read_csv(path / "reviews.csv.gz", dtype={"id": "string"})
666 | 
667 |         listings = listings.loc[id_key(listings["id"]).isin(listing_ids)].copy()
668 |         listings["analysis_area"] = id_key(listings["id"]).map(area_map)
669 |         if listings["analysis_area"].isna().any():
670 |             raise ValueError(f"Missing assigned analysis_area in {snapshot}")
671 |         calendar = calendar.loc[id_key(calendar["listing_id"]).isin(listing_ids)].copy()
672 |         reviews = reviews.loc[id_key(reviews["id"]).isin(review_ids)].copy()
673 | 
674 |         data_by_snapshot[snapshot] = {
675 |             "listings": listings,
676 |             "calendar": calendar,
677 |             "reviews": reviews
678 |         }
679 | 
680 |         print(
681 |             f"{snapshot}: "
682 |             f"listings={len(listings)}, "
683 |             f"calendar={len(calendar)}, "
684 |             f"reviews={len(reviews)}"
685 |         )
686 | 
687 |     report = run_qa(
688 |         data_by_snapshot,
689 |         config,
690 |         report_path=PROJECT_ROOT / "reports" / "qa_report.csv",
691 |         processed_path=PROJECT_ROOT / "data" / "processed"
692 |     )
693 | 
694 |     print("QA completed!")
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L641 | Khai báo hàm `main`. | Khởi tạo khung thực thi của hàm main. | Điểm khởi đầu của tiến trình QA. |
| L642-L643 | Gọi `parse_arg()` và `load_config(args.config)`. | Biến `config` lưu toàn bộ cấu hình đã xác thực. | Lấy tham số và cấu hình. |
| L644 | `folder = PROJECT_ROOT / "configs" / "assignments"` | Biến cục bộ `folder` lưu đường dẫn thư mục assignments nhưng **không còn được dùng ở bên dưới** (biến thừa tồn dư trước khi refactor sang cơ chế Dual-Resolution `resolve_assignment_file`). | Không gây lỗi khi chạy nhưng là chi tiết thừa cần biết khi đọc code thực tế. |
| L646 | `assigned = load_assignment_listings(config, PROJECT_ROOT)` | DataFrame `assigned` chứa 1.000 listing được giao cho Porto. | Nạp tập mẫu căn hộ chuẩn của đề bài. |
| L647 | `assigned["listing_id"] = id_key(assigned["listing_id"])` | Cột `listing_id` được chuẩn hóa loại bỏ `.0` và khoảng trắng. | Đảm bảo ID phân công luôn là chuỗi số nguyên sạch. |
| L648-L649 | Kiểm tra nếu ID bị `isna().any()` hoặc `duplicated().any()`: ném lỗi `ValueError`. | Xác thực 1.000 ID phân công phải tồn tại và là duy nhất. | Tập mẫu nghiệp vụ không được phép có ID trùng hoặc rỗng. |
| L650 | `area_map = assigned.set_index("listing_id")["analysis_area"]` | Series `area_map` có chỉ mục là `listing_id` và giá trị là vùng (`A01`-`A08`). | Tạo bảng tra cứu siêu tốc (Lookup Table) tương tự như VLOOKUP trong Excel. |
| L651 | `listing_ids = set(area_map.index)` | Set `listing_ids` chứa 1.000 ID căn hộ. | Dùng set để lọc thành viên với độ phức tạp O(1). |
| L653-L656 | Gọi `load_assignment_reviews` và lấy `review_ids = set(id_key(assigned_2["review_id"]).dropna())`. | Set `review_ids` chứa 5.000 ID đánh giá mẫu. | Dùng để lọc đúng tập đánh giá được giao. |
| L657 | `data_by_snapshot = {}` | Từ điển chứa toàn bộ dữ liệu đã lọc của cả 4 snapshot. | Khởi tạo cấu trúc dữ liệu tổng hợp truyền vào `run_qa`. |
| L659-L660 | Vòng lặp `for snapshot in config["snapshots"]:`. | Duyệt qua 4 mốc thời gian của Porto. | Xử lý đồng nhất qua cả 4 snapshot. |
| L661 | `path = PROJECT_ROOT / "data" / "raw" / snapshot` | Thư mục chứa dữ liệu gốc nén Gzip của snapshot này. | Xác định thư mục nguồn. |
| L663-L665 | Đọc trực tiếp 3 tệp nén: `listings.csv.gz`, `calendar.csv.gz`, `reviews.csv.gz` với kiểu ID là chuỗi. | 3 DataFrame dữ liệu thô được nạp vào RAM. | Pandas hỗ trợ tự động giải nén tệp `.gz` trong bộ nhớ mà không cần bung tệp ra đĩa. |
| L667 | `listings = listings.loc[id_key(listings["id"]).isin(listing_ids)].copy()` | Lọc bảng listings chỉ giữ lại đúng những căn hộ có trong `listing_ids`. | Tạo điều kiện lọc lọc đúng 1.000 căn hộ phân công của Porto. |
| L668 | `listings["analysis_area"] = id_key(listings["id"]).map(area_map)` | Ánh xạ khu vực từ `area_map` vào bảng listings. | Ghép vùng phân tích (`A01`-`A08`) vào căn hộ tương tự phép ghép bảng VLOOKUP. |
| L669-L670 | Kiểm tra: nếu có bất kỳ căn hộ nào bị thiếu vùng (`isna().any()`): ném lỗi `ValueError`. | Bảo vệ nghiệp vụ: 100% căn hộ bắt buộc phải có khu vực phân tích hợp lệ. | Ngăn phòng bị thất lạc không rõ khu vực nào. |
| L671 | `calendar = calendar.loc[id_key(calendar["listing_id"]).isin(listing_ids)].copy()` | Lọc bảng calendar chỉ giữ lại các dòng lịch thuộc về 1.000 căn hộ trên. | 1.000 căn hộ x 365 ngày = đúng 365.000 dòng lịch phòng. |
| L672 | `reviews = reviews.loc[id_key(reviews["id"]).isin(review_ids)].copy()` | Lọc bảng reviews chỉ giữ lại đúng 5.000 đánh giá được giao. | Thu gọn tập đánh giá về đúng phạm vi phân công. |
| L674-L678 | Lưu 3 DataFrame đã lọc vào `data_by_snapshot[snapshot]`. | Từ điển `data_by_snapshot` tích lũy dữ liệu của snapshot này. | Đóng gói dữ liệu theo snapshot. |
| L680-L685 | In ra màn hình số lượng dòng thực tế của từng tập dữ liệu để xác nhận. | Hiển thị: `2026-06-23: listings=1000, calendar=365000, reviews=5000`. | Cung cấp nhật ký trực quan để người dùng theo dõi số lượng dòng. |
| L687-L692 | Gọi hàm điều phối toàn cục `run_qa(...)` truyền vào toàn bộ dữ liệu và đường dẫn xuất. | Biến `report` lưu báo cáo kiểm toán toàn diện; các tệp CSV sạch được ghi xuống ổ đĩa. | Thực thi toàn bộ quy trình kiểm toán và làm sạch. |
| L694 | In thông báo `QA completed!`. | Màn hình terminal thông báo hoàn thành. | Kết thúc hàm main. |

- **Mẫu chạy thử trên dữ liệu thật (`main()` tại mốc `2026-06-23`)**:
  - **Bước 1 (`L646-L656`):** `area_map` nạp 1.000 ID (`listing_ids` cỡ 1.000; `review_ids` cỡ 5.000). Ví dụ 3 ánh xạ thật: `1368894140019715095 -> 'A05'`, `35304928 -> 'A06'`, `45270999 -> 'A06'`.
  - **Bước 2 (`L663-L678`):** Đọc `data/raw/2026-06-23/{listings,calendar,reviews}.csv.gz` -> lọc `.isin(listing_ids)` & `.isin(review_ids)` + `.map(area_map)` thu được đúng `listings=1000` (phân bố: `A01:122, A02:120, A03:130, A04:127, A05:120, A06:127, A07:124, A08:130`), `calendar=365000` (`1.000 x 365` ngày), `reviews=5000`.
  - **Bước 3 (`L680-L694`):** Terminal in `2026-06-23: listings=1000, calendar=365000, reviews=5000`, gọi `run_qa()` xuất các file trong `data/processed/2026-06-23/` và `reports/qa_report.csv`, rồi in `QA completed!`.

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao ở dòng 668 lại dùng `.map(area_map)` mà không dùng `pd.merge()` để gán `analysis_area`?
    *Đáp án*: Phương thức `.map(Series)` nhanh hơn rất nhiều so với `merge()` khi cần ánh xạ 1 cột từ bảng tra cứu có chỉ mục (index), đồng thời giữ nguyên 100% thứ tự các dòng ban đầu của DataFrame mà không làm xáo trộn chỉ mục.
  - *Câu hỏi 2*: Tại sao số dòng của bảng calendar sau khi lọc luôn là 365.000 dòng?
    *Đáp án*: Vì tập mẫu của Porto có đúng 1.000 căn hộ (`listings`), mỗi căn hộ trên Inside Airbnb được theo dõi lịch phòng trống đúng 365 ngày tiếp theo; do đó 1.000 x 365 = 365.000 dòng lịch.

---

## 7. Khởi chạy Ứng dụng `__main__` (L696-L700)
- **Chữ ký và Vai trò (L696-L700)**: Điểm khởi chạy khi thực thi tệp `qa.py` trực tiếp từ dòng lệnh, bao bọc hàm `main()` bằng khối bắt lỗi để thông báo rõ ràng nguyên nhân thất bại.
- **Mã nguồn thực tế (`src/qa.py` L696-L700)**:

```python
696 | if __name__ == "__main__":
697 |     try:
698 |         main()
699 |     except (yaml.YAMLError  , RuntimeError , ValueError) as error:
700 |         print(f"QA failed: {error}")
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L696 | `if __name__ == "__main__":` | Kiểm tra tệp có được gọi trực tiếp từ terminal hay không. | Ngăn script tự ý chạy khi bị tệp khác import. |
| L697-L698 | Khối `try:` gọi hàm `main()`. | Thực thi hàm main. | Bắt các ngoại lệ có thể xảy ra trong quá trình chạy. |
| L699-L700 | Khối `except (yaml.YAMLError, RuntimeError, ValueError) as error:`: in `QA failed: {error}`. | In thông báo lỗi rõ ràng, ngắn gọn ra màn hình. | Giúp lập trình viên biết ngay nguyên nhân lỗi (sai tệp yaml, thiếu tệp phân công hoặc lỗi schema) mà không bị hoang mang bởi traceback dài. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Nếu tệp `configs/assignments/porto_listings.csv` bị xóa mất thì khi chạy `python src/qa.py`, chương trình sẽ báo lỗi gì?
    *Đáp án*: Chương trình sẽ chuyển sang Mức ưu tiên 2 để tìm `group_listings.csv`. Nếu cả hai tệp đều không có, chương trình sẽ ném ngoại lệ `FileNotFoundError: Neither specific listings file nor ... found` và in ra màn hình `QA failed: ...`.
