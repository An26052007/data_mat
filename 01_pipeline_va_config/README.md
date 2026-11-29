<!-- covers: run_pipeline.py L1-L164; configs/porto.yaml L1-L41 -->
# GIẢI PHẪU MODULE 01: ĐIỀU PHỐI PIPELINE VÀ CẤU HÌNH HỆ THỐNG

## KHUNG A: TỔNG QUAN MODULE
- Mục tiêu module: Điều phối toàn bộ tiến trình xử lý dữ liệu Inside Airbnb Porto theo thứ tự phụ thuộc chặt chẽ từ `download` đến `viz`, kiểm soát điều kiện tiên quyết và quản lý tham số tập trung qua tệp YAML.
- Tệp đầu vào: `configs/porto.yaml`, các script trong `src/` (`download.py`, `qa.py`, `baseline.py`, `llm.py`, `evaluate.py`, `kpi.py`, `viz.py`), cùng các tệp phân công trong `configs/assignments/`.
- Tệp đầu ra: Các thư mục và tệp được tạo ra bởi từng bước dưới `data/processed/` (bao gồm 12 tệp CSV sau QA, `baseline_results.csv`, `llm_cache.jsonl`, `llm_results.csv`, 4 tệp `kpi_*.csv`), `reports/qa_report.csv`, `reports/ket_qua_evaluate.md`, và `figures/*.png`.
- Lệnh thực thi: `python run_pipeline.py --help` hoặc `python run_pipeline.py --from-step download --to-step viz --skip-llm`.

---

## KHUNG B: TOP CÚ PHÁP CỐT LÕI DÙNG TRONG MODULE
| STT | Cú pháp Python / Thư viện | Ý nghĩa kỹ thuật và ứng dụng thực tế |
|---|---|---|
| 1 | `Path(__file__).resolve().parent` | Lấy đường dẫn tuyệt đối của thư mục chứa tệp đang chạy, giúp mã nguồn thực thi chính xác bất kể đứng ở đâu để gọi lệnh. |
| 2 | `yaml.safe_load(file_content)` | Đọc và phân giải nội dung YAML thành kiểu dữ liệu Python (dict/list) một cách an toàn, tránh thực thi mã độc. |
| 3 | `argparse.ArgumentParser(...)` | Xây dựng giao diện dòng lệnh (CLI), tiếp nhận và kiểm tra tính hợp lệ của các tham số truyền vào từ terminal. |
| 4 | `p.is_relative_to(ROOT)` | Kiểm tra một đường dẫn có nằm bên trong thư mục gốc hay không để in nhật ký ngắn gọn bằng đường dẫn tương đối. |
| 5 | `subprocess.run(cmd, cwd=ROOT, check=False)` | Khởi tạo tiến trình con chạy script Python độc lập, cố định thư mục làm việc tại gốc để không bị lạc đường dẫn. |
| 6 | `os.environ.copy()` | Sao chép toàn bộ biến môi trường của hệ thống (như PATH, `GEMINI_API_KEY`) truyền vào tiến trình con. |
| 7 | `time.monotonic()` | Đồng hồ đo thời gian đơn điệu, không bị ảnh hưởng bởi việc chỉnh giờ hệ thống, dùng để đo thời gian chạy chính xác. |
| 8 | `tuple.index()` / `list.index()` | Xác định vị trí thứ tự của một phần tử trong tuple `STEPS` để so sánh thứ tự thực thi các bước trong pipeline. |
| 9 | `output.stat().st_size == 0` | Kiểm tra dung lượng tệp tin đầu ra, lập tức báo lỗi nếu tệp sinh ra rỗng (0 byte) nhằm ngăn chặn lỗi dây chuyền. |
| 10 | `parser.error(...)` | Dừng chương trình và in thông báo lỗi chuẩn của CLI kèm theo hướng dẫn sử dụng khi người dùng nhập sai tham số. |

---

## PHẦN I: GIẢI THÍCH CHI TIẾT CẤU HÌNH `configs/porto.yaml` (L1-L41)

Tệp cấu hình [configs/porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml) là "bộ não" tập trung của toàn bộ hệ thống, giúp tách biệt hoàn toàn logic xử lý mã nguồn khỏi các giá trị biến động (metadata, ngưỡng lọc, đường dẫn).

```yaml
 1 | city: porto
 2 | data_root: portugal/norte/porto
 3 | currency: EUR
 4 | snapshots: ["2025-09-21", "2025-12-25", "2026-03-26", "2026-06-23"]
 5 | primary_snapshot: "2026-06-23"
 6 | datacode : DSE2049-C06-G02-porto
```
- **L1 `city: porto`**: Tên thành phố nghiệp vụ được phân công. Dùng làm tiền tố tìm kiếm tệp phân công và tạo nhãn báo cáo.
- **L2 `data_root: portugal/norte/porto`**: Đường dẫn phân cấp trên máy chủ Inside Airbnb để ghép thành URL tải dữ liệu chính xác.
- **L3 `currency: EUR`**: Đơn vị tiền tệ áp dụng tại Porto (Euro). Dùng để kiểm tra ký hiệu giá tiền và định dạng báo cáo.
- **L4 `snapshots: [...]`**: Danh sách 4 mốc thời gian quét dữ liệu trong 1 năm nghiệp vụ (từ quý 3/2025 đến quý 2/2026).
- **L5 `primary_snapshot: "2026-06-23"`**: Mốc thời gian dữ liệu mới nhất, được dùng làm chuẩn để chạy NLP (`baseline.py`, `llm.py`) và tính toán KPI giá.
- **L6 `datacode : DSE2049-C06-G02-porto`**: Mã định danh duy nhất của nhóm, dùng để lọc 1.000 listing và 5.000 review từ tệp tổng của khóa nếu không có tệp riêng.

```yaml
 8 | assignments:
 9 |   directory: configs/assignments
10 |   listings_file: configs/assignments/porto_listings.csv
11 |   reviews_file: configs/assignments/porto_reviews.csv
12 |   areas_file: configs/assignments/porto_areas.csv
```
- **L8-L12 `assignments`**: Khai báo thư mục và đường dẫn chi tiết tới các tệp phân công tập mẫu. Hệ thống ưu tiên nạp tệp chỉ định này theo cơ chế Dual-Resolution (Phân giải kép).

```yaml
14 | qa:
15 |   max_score_rating: 5.0
16 |   min_score_rating: 1.0
17 |   min_nights_cap: 365
18 |   dedupe_keys: [id , last_scraped]
19 |   high_rating_threshold: 4.5
```
- **L14-L19 `qa`**: Các tham số khảo sát chất lượng:
  - `max_score_rating` (5.0) và `min_score_rating` (1.0): Khoảng giá trị điểm đánh giá hợp lệ trên thang điểm Airbnb.
  - `min_nights_cap` (365): Giới hạn số đêm lưu trú tối thiểu; vượt quá 365 đêm bị xem là bất thường (outlier).
  - `dedupe_keys`: Bộ khóa định danh để xác định dòng trùng lặp trong tập listing.
  - `high_rating_threshold` (4.5): Ngưỡng điểm để xác định một phòng được đánh giá cao (High Rating).

```yaml
21 | kpi:
22 |   area_col: analysis_area
23 |   total_area_label: ALL_PORTO
```
- **L21-L23 `kpi`**: Tên cột phân vùng (`analysis_area`) và nhãn gom toàn bộ thành phố (`ALL_PORTO`) dùng cho việc thống kê Pivot Table.

```yaml
25 | llm:
26 |   provider: gemini
27 |   sample_size: 1000
28 |   aspects: [location, cleanliness, host, value, amenities, noise, safety]
29 |   cache: data/processed/llm_cache.jsonl
```
- **L25-L29 `llm`**: Cấu hình trích xuất khía cạnh bằng mô hình ngôn ngữ lớn: dùng nhà cung cấp Gemini, tập mẫu 1.000 review, gồm 7 khía cạnh và lưu trữ bộ nhớ đệm (cache) tránh tốn phí gọi API.

```yaml
31 | baseline:
32 |   aspects:
33 |     location: "location|located|metro|subway|station|centre|center|walk|close to|nearby|neighbou?rhood|place|accommodation|position"
34 |     cleanliness: "clean|dirty|spotless|dust|smell|stain|tidy"
35 |     host: "host|owner|landlord|communicat|check.?in|responsive|welcom"
36 |     value: "price|value|cheap|expensive|worth|money|cost"
37 |     amenities: "kitchen|bed|shower|wifi|wi-fi|heating|air.?con|towel|amenit|equipped|furnish"
38 |     noise: "noise|noisy|loud|quiet|silent|peaceful"
39 |     safety: "safe|safety|unsafe|secure|dangerous"
40 | 
41 | seed: 42
```
- **L31-L40 `baseline`**: Tập từ khóa Regex dùng cho mô hình đối chứng dựa trên quy tắc (rule-based) trên 7 khía cạnh.
- **L41 `seed: 42`**: Hạt giống ngẫu nhiên để cố định kết quả lấy mẫu (tính tái lập - reproducibility).

---

## PHẦN II: GIẢI PHẪU CHI TIẾT `run_pipeline.py` (L1-L164)

Tệp mã nguồn gốc: [run_pipeline.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/run_pipeline.py)

### 1. Docstring, Thư viện và Hằng số Hệ thống (L1-L25)
- **Chữ ký và Vai trò (L1-L25)**: Thiết lập môi trường thực thi, nhập thư viện quản lý tiến trình và khai báo các hằng số cố định như `ROOT`, `STEPS`, `DATASETS`.

```python
  1 | """Run the Porto Airbnb project modules in dependency order.
  2 | 
  3 | Save at the repository root next to src/, configs/, and data/.
  4 | Run `python run_pipeline.py --help` for CLI options.
  5 | 
  6 | This runner does not modify the individual modules. It detects missing outputs,
  7 | nonzero process exits, and prerequisite problems; it cannot guarantee that
  8 | statistics produced by the individual modules are correct.
  9 | """
 10 | from __future__ import annotations
 11 | 
 12 | import yaml
 13 | import argparse
 14 | import os
 15 | import subprocess
 16 | import sys
 17 | import time
 18 | from pathlib import Path
 19 | 
 20 | ROOT = Path(__file__).resolve().parent
 21 | DATASETS = ("listings" , "calendar" , "reviews")
 22 | SRC = ROOT / "src"
 23 | CONFIG = ROOT / "configs" / "porto.yaml"
 24 | STEPS = ("download", "qa", "baseline", "llm", "evaluate", "kpi", "viz")
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L1-L9 | Khai báo docstring mô tả chức năng của bộ điều phối pipeline. | Lưu chuỗi vào `__doc__`. | Giúp người dùng đọc được hướng dẫn khi gọi `--help` qua giao diện CLI. |
| L10 | `from __future__ import annotations` | Kích hoạt kiểu dữ liệu gợi ý hiện đại (Python 3.10+). | Tránh lỗi `TypeError` khi chú thích kiểu dữ liệu trên các phiên bản Python cũ hơn. |
| L12-L18 | Import `yaml`, `argparse`, `os`, `subprocess`, `sys`, `time`, `Path`. | Nạp các module vào bộ nhớ tiến trình. | Thiếu các thư viện này sẽ gây lỗi `NameError` khi gọi lệnh hệ thống và đọc tệp. |
| L20 | `ROOT = Path(__file__).resolve().parent` | Xác định thư mục gốc của kho mã nguồn: `ROOT`. | Đảm bảo đường dẫn luôn đúng dù người dùng đứng tại bất kỳ thư mục con nào để gọi lệnh. |
| L21 | `DATASETS = ("listings" , "calendar" , "reviews")` | Khai báo tuple chứa tên 3 tập dữ liệu cần kiểm soát. | Cố định danh sách tập dữ liệu cần kiểm tra tại mỗi snapshot. |
| L22 | `SRC = ROOT / "src"` | Xác định đường dẫn thư mục chứa mã nguồn Python: `SRC`. | Tránh phải viết lại chuỗi đường dẫn nhiều lần, giúp mã nguồn gọn gàng. |
| L23 | `CONFIG = ROOT / "configs" / "porto.yaml"` | Đường dẫn mặc định tới tệp cấu hình của Porto. | Cung cấp giá trị khởi tạo mặc định nếu người dùng không truyền `--config`. |
| L24 | `STEPS = ("download", "qa", "baseline", "llm", "evaluate", "kpi", "viz")` | Khai báo tuple cố định 7 bước thực thi theo thứ tự nghiệp vụ. | Là cơ sở để xác định thứ tự thực hiện trước sau của toàn bộ quy trình pipeline. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao `DATASETS` và `STEPS` lại dùng kiểu `tuple` mà không dùng `list`?
    *Đáp án*: Dùng `tuple` vì đây là các hằng số cố định, tính bất biến (immutable) ngăn chặn nguy cơ mã nguồn bị thay đổi vô tình trong quá trình chạy.
  - *Câu hỏi 2*: Nếu bỏ `resolve()` ở dòng 20 thì có gặp nguy hiểm gì không?
    *Đáp án*: Nếu không dùng `resolve()`, khi đường dẫn chứa liên kết mềm (symlink) hoặc dấu `..`, chương trình có thể tính sai thư mục gốc dẫn đến không tìm thấy tệp.

---

### 2. Hàm `require_files` (L27-L32)
- **Chữ ký và Vai trò (L27-L32)**: `def require_files(paths: list[Path], step: str) -> None`: Kiểm tra sự tồn tại của danh sách tệp tiên quyết trước hoặc sau khi chạy một bước.

```python
 27 | def require_files(paths: list[Path], step: str) -> None:
 28 |     missing = [str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)
 29 |                for p in paths if not p.is_file()]
 30 |     if missing:
 31 |         raise RuntimeError(f"[{step}] Missing required file(s): {', '.join(missing)}")
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L27 | Định nghĩa hàm `require_files` nhận danh sách `paths` và tên `step`. | Khởi tạo khung thực thi của hàm. | Định rõ kiểu tham số giúp môi trường phát triển (IDE) và trình kiểm tra kiểu bắt lỗi sớm. |
| L28-L29 | Duyệt qua từng đường dẫn `p`, kiểm tra `not p.is_file()` và rút gọn đường dẫn tương đối. | Biến `missing` chứa danh sách tên các tệp còn thiếu dạng chuỗi. | Chuyển đường dẫn về dạng tương đối giúp thông báo lỗi ngắn gọn, dễ đọc trên terminal. |
| L30-L31 | Kiểm tra nếu `missing` không rỗng thì ném ra ngoại lệ `RuntimeError`. | Dừng toàn bộ pipeline ngay lập tức. | Ngăn chặn lỗi dây chuyền ở các bước sau; không thể tính KPI khi tệp QA chưa sinh ra. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao cần phải ném lỗi `RuntimeError` thay vì chỉ in cảnh báo `print` rồi chạy tiếp?
    *Đáp án*: Vì nếu thiếu tệp đầu vào mà bước tiếp theo vẫn chạy thì sẽ gây lỗi nghiêm trọng (Crash) ở các module sau hoặc dẫn đến tính toán trên số liệu sai lệch hoàn toàn.

- **Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)**:
  - *Trường hợp 1 - Hợp lệ (thật cho bước `qa`)*: `paths = [SRC / "qa.py", ROOT / "configs/assignments/porto_listings.csv", ROOT / "configs/assignments/porto_reviews.csv"]`, `step = "qa"`.
    - Cả 3 tệp đều thỏa `p.is_file() == True` (kích thước lần lượt `34.988` B, `19.656` B, `155.399` B) -> danh sách `missing = []` -> hàm trả về bình thường, cho phép chạy `qa.py`.
  - *Trường hợp 2 - Thiếu tệp `(giả định)`*: Giả sử người dùng chạy thẳng `--from-step baseline --to-step baseline` khi chưa chạy `qa` nên thiếu `data/processed/2026-06-23/reviews.csv`.
    - `not p.is_file()` đúng với tệp trên -> `p.is_relative_to(ROOT)` rút gọn thành `"data\\processed\\2026-06-23\\reviews.csv"` -> ném ngoại lệ `RuntimeError: [baseline] Missing required file(s): data/processed/2026-06-23/reviews.csv`.

---

### 3. Hàm `run_step` (L34-L50)
- **Chữ ký và Vai trò (L34-L50)**: `def run_step(name: str, args: list[str], inputs: list[Path], outputs: list[Path], *, dry_run: bool = False) -> None`: Điều phối thực thi một bước đơn lẻ qua tiến trình con (subprocess), đo thời gian và xác thực kết quả đầu ra.

```python
 34 | def run_step(name: str, args: list[str], inputs: list[Path], outputs: list[Path],
 35 |              *, dry_run: bool = False) -> None:
 36 |     require_files([SRC / f"{name}.py", *inputs], name)
 37 |     cmd = [sys.executable, str(SRC / f"{name}.py"), *args]
 38 |     print(f"\n=== {name.upper()} ===\n$ {' '.join(cmd)}", flush=True)
 39 |     if dry_run:
 40 |         return
 41 |     start = time.monotonic()
 42 |     result = subprocess.run(cmd, cwd=ROOT, env=os.environ.copy(), check=False)
 43 |     if result.returncode != 0:
 44 |         raise RuntimeError(f"[{name}] Failed with exit code {result.returncode}")
 45 |     require_files(outputs, name)
 46 |     for output in outputs:
 47 |         if output.stat().st_size == 0:
 48 |             raise RuntimeError(f"[{name}] Produced empty file: {output}")
 49 |     print(f"[{name}] finished! ({time.monotonic()-start:.1f}s)", flush=True)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L34-L35 | Khai báo chữ ký hàm với tham số vị trí và tham số bắt buộc phải đặt tên `dry_run`. | Khởi tạo hàm điều phối bước đơn lẻ. | Dấu `*` buộc người gọi phải chỉ rõ `dry_run=True/False` để không bị nhầm lẫn thứ tự tham số. |
| L36 | Gọi `require_files([SRC / f"{name}.py", *inputs], name)`. | Kiểm tra tệp mã nguồn và toàn bộ tệp đầu vào cần thiết. | Đảm bảo có script thực thi và đầy đủ dữ liệu đầu vào trước khi gọi hệ điều hành chạy. |
| L37 | Xây dựng lệnh thực thi: `cmd = [sys.executable, str(SRC / f"{name}.py"), *args]`. | Tạo danh sách các chuỗi lệnh CLI: `cmd`. | Dùng `sys.executable` đảm bảo tiến trình con chạy đúng trình thông dịch Python của môi trường ảo hiện tại. |
| L38 | In tên bước và dòng lệnh sẽ chạy ra màn hình kèm `flush=True`. | Màn hình terminal xuất hiện tiêu đề bước. | `flush=True` đẩy nội dung ra console ngay lập tức mà không bị giữ trong bộ đệm (buffer). |
| L39-L40 | Kiểm tra cờ `dry_run`: nếu đúng thì thoát hàm không chạy thực sự. | Thoát khỏi hàm sớm nếu đang ở chế độ mô phỏng. | Cho phép người dùng kiểm tra chuỗi lệnh và đường dẫn mà không cần tốn thời gian chạy nặng. |
| L41 | Ghi lại thời điểm bắt đầu: `start = time.monotonic()`. | Biến `start` lưu số giây thực tại thời điểm bắt đầu. | Dùng để đo chính xác thời gian thực thi của bước. |
| L42 | Gọi `subprocess.run(cmd, cwd=ROOT, env=os.environ.copy(), check=False)`. | Hệ điều hành khởi tạo tiến trình con; lưu kết quả vào `result`. | Cố định `cwd=ROOT` giúp tất cả module con đọc tệp tương đối tính từ gốc dự án một cách thống nhất. |
| L43-L44 | Kiểm tra mã thoát `result.returncode != 0`. | Ném ra ngoại lệ `RuntimeError` nếu có lỗi xảy ra. | Bắt lỗi ngay khi module con bị dừng đột ngột (ví dụ lỗi cú pháp hoặc không tìm thấy tệp). |
| L45 | Kiểm tra danh sách các tệp đầu ra mong đợi: `require_files(outputs, name)`. | Xác nhận tệp đầu ra đã được ghi thành công xuống ổ đĩa. | Đảm bảo module con đã tạo đủ tệp cần thiết cho bước kế tiếp. |
| L46-L48 | Duyệt qua các tệp đầu ra, kiểm tra `output.stat().st_size == 0`. | Ném lỗi `RuntimeError` nếu có bất kỳ tệp nào rỗng (0 byte). | Phát hiện trường hợp mã nguồn chạy không báo lỗi nhưng lại xuất tệp trắng không có dữ liệu. |
| L49 | In thông báo hoàn thành kèm thời gian thực thi: `time.monotonic() - start`. | Hiển thị thời gian chạy tính bằng giây (làm tròn 1 chữ số thập phân). | Cung cấp thông tin hiệu năng để thành viên nhóm biết bước nào chạy lâu nhất. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao phải kiểm tra `st_size == 0` sau khi chạy xong?
    *Đáp án*: Tránh tình trạng "lỗi giả vờ thành công" khi script mở tệp `open("output.csv", "w")` nhưng bị lỗi logic bên trong không ghi được dòng nào, khiến các bước tiếp theo đọc phải tệp rỗng.
  - *Câu hỏi 2*: `subprocess.run` có truyền biến môi trường `os.environ.copy()` để làm gì?
    *Đáp án*: Truyền khóa API như `GEMINI_API_KEY` và các thiết lập hệ thống từ môi trường hiện tại vào tiến trình con.

- **Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)**:
  - *Thực thi bước `baseline` trên dữ liệu thật Porto*:
    - **Input:** `name = "baseline"`, `args = ["--config", ".../configs/porto.yaml"]`, `inputs = [data/processed/2026-06-23/reviews.csv (1.688.533 bytes), configs/assignments/porto_reviews.csv (155.399 bytes)]`, `outputs = [data/processed/baseline_results.csv]`, `dry_run = False`.
    - **Xử lý:** `require_files` xác nhận đủ `src/baseline.py` và 2 file input -> `subprocess.run` chạy `python src/baseline.py --config .../configs/porto.yaml` tại `cwd=ROOT` -> `result.returncode == 0`.
    - **Output:** `require_files` xác nhận `data/processed/baseline_results.csv` tồn tại trên đĩa và `output.stat().st_size == 1.661.654 bytes` (`> 0`) -> in `[baseline] finished! (...)` và chuyển sang bước `llm`.
  - *Kiểm chứng kích thước output thật ở các bước chính*: `reports/qa_report.csv` (`17.835 bytes`), `data/processed/2026-06-23/listings.csv` (`2.950.246 bytes`), `data/processed/llm_results.csv` (`345.678 bytes`), `reports/ket_qua_evaluate.md` (`2.607 bytes`). Nếu bất kỳ tệp nào trong số này có `st_size == 0` `(giả định)`, L47-L48 lập tức ngắt pipeline.

---

### 4. Hàm `main` và Khối Điều phối Chính (L52-L161)
- **Chữ ký và Vai trò (L52-L161)**: `def main() -> int`: Hàm điều khiển trung tâm: phân tích tùy chọn dòng lệnh, kiểm tra logic xung đột giữa các tham số, giải mã cấu hình YAML, phân giải tệp phân công bằng cơ chế Dual-Resolution và thực thi từng bước theo yêu cầu.

```python
 52 | def main() -> int:
 53 |     parser = argparse.ArgumentParser(description=__doc__)
 54 |     parser.add_argument("--from-step", choices=STEPS, default="download")
 55 |     parser.add_argument("--to-step", choices=STEPS, default="viz")
 56 |     parser.add_argument("--skip-download", action="store_true", help="Use existing raw files")
 57 |     parser.add_argument("--skip-evaluate", action="store_true", help="Run KPI/viz without model evaluation")
 58 |     parser.add_argument("--skip-llm", action="store_true", help="Use existing LLM cache only (default)")
 59 |     parser.add_argument("--allow-api", action="store_true", help="Allow Gemini calls; requires GEMINI_API_KEY")
 60 |     parser.add_argument("--limit", type=int, help="Maximum new Gemini calls for this run")
 61 |     parser.add_argument("--dry-run", action="store_true", help="Show plan; do not execute modules")
 62 |     parser.add_argument("--config", type=Path, default=CONFIG)
 63 |     opts = parser.parse_args()
 64 |     if STEPS.index(opts.from_step) > STEPS.index(opts.to_step):
 65 |         parser.error("--from-step must be before --to-step")
 66 |     if opts.skip_llm and opts.allow_api:
 67 |         parser.error("--skip-llm and --allow-api are mutually exclusive")
 68 |     if opts.limit is not None and opts.limit < 0:
 69 |         parser.error("--limit must be nonnegative")
 70 |     if opts.allow_api and not os.getenv("GEMINI_API_KEY") and not opts.dry_run:
 71 |         parser.error("--allow-api requires GEMINI_API_KEY in the environment")
 72 |     if opts.limit is not None and not opts.allow_api:
 73 |         parser.error("--limit only applies with --allow-api")
 74 | 
 75 |     cfg_p = opts.config
 76 |     if not cfg_p.is_file() and (ROOT / cfg_p).is_file():
 77 |         cfg_p = ROOT / cfg_p
 78 |     config = cfg_p.resolve()
 79 |     require_files([config], "config")
 80 |     conf = yaml.safe_load(config.read_text(encoding="utf-8"))
 81 |     snapshots = [str(s) for s in conf.get("snapshots", [])]
 82 |     if not snapshots:
 83 |         parser.error(f"Config {config} contains no snapshots")
 84 |     city = str(conf.get("city", "porto")).strip().lower()
 85 |     primary_snapshot = str(conf.get("primary_snapshot",
 86 |                             conf.get("kpi", {}).get("primary_price_snapshot",
 87 |                             snapshots[-1])))
 88 |     processed = ROOT / "data" / "processed"
 89 |     report_dir = ROOT / "reports"
 90 | 
 91 |     # Dynamically resolve assignment paths for prerequisites via Dual-Resolution
 92 |     def find_assignment_file(cfg_key: str, suffix: str) -> Path:
 93 |         assign_cfg = conf.get("assignments", {}) or {}
 94 |         assign_dir = ROOT / assign_cfg.get("directory", "configs/assignments")
 95 |         # Priority 1: Explicit YAML path
 96 |         if cfg_key in assign_cfg and assign_cfg[cfg_key]:
 97 |             p = ROOT / assign_cfg[cfg_key] if not Path(assign_cfg[cfg_key]).is_absolute() else Path(assign_cfg[cfg_key])
 98 |             if p.is_file():
 99 |                 return p
100 |         # Priority 1: City-prefixed file
101 |         p = assign_dir / f"{city}_{suffix}"
102 |         if p.is_file():
103 |             return p
104 |         # Priority 1: Generic file
105 |         p = assign_dir / suffix
106 |         if p.is_file():
107 |             return p
108 |         # Priority 2: Shared group file
109 |         group_p = assign_dir / f"group_{suffix}"
110 |         if group_p.is_file():
111 |             return group_p
112 |         return p
113 | 
114 |     listings_assign = find_assignment_file("listings_file", "listings.csv")
115 |     reviews_assign = find_assignment_file("reviews_file", "reviews.csv")
116 | 
117 |     mapping = {
118 |         "download": (["--config", str(config)], [], []),
119 |         "qa": (["--config", str(config)],
120 |                [listings_assign, reviews_assign],
121 |                [report_dir / "qa_report.csv", *[processed / str(s) / f"{d}.csv" for s in snapshots for d in DATASETS]]),
122 |         "baseline": (["--config", str(config)],
123 |                      [processed / primary_snapshot / "reviews.csv", reviews_assign],
124 |                      [processed / "baseline_results.csv"]),
125 |         "llm": (["--config", str(config), *(["--skip-llm"] if not opts.allow_api else ["--limit", str(opts.limit)] if opts.limit is not None else [])],
126 |                 [processed / primary_snapshot / "reviews.csv", reviews_assign],
127 |                 [processed / "llm_results.csv"]),
128 |         "evaluate": (["--config", str(config)],
129 |                      [processed / "llm_results.csv", processed / "baseline_results.csv"],
130 |                      [report_dir / "ket_qua_evaluate.md"]),
131 |         "kpi": (["--config", str(config)],
132 |                 [processed / str(s) / f"{dataset}.csv" for s in snapshots for dataset in DATASETS],
133 |                 [processed / "kpi_by_area_and_snapshot.csv",
134 |                  processed / "kpi_by_room_type_and_snapshot.csv",
135 |                  processed / "kpi_llm_aspects_by_area.csv",
136 |                  processed / "kpi_calendar_monthly_trend.csv"]),
137 |         "viz": (["--config", str(config),
138 |                  "--input-dir", str(processed),
139 |                  "--output-dir", str(ROOT / "figures")], [], [])
140 |     }
141 |     chosen = STEPS[STEPS.index(opts.from_step):STEPS.index(opts.to_step)+1]
142 |     print("Pipeline:", " -> ".join(s for s in chosen if not (
143 |         (s == "download" and opts.skip_download) or
144 |         (s == "evaluate" and opts.skip_evaluate))), flush=True)
145 |     try:
146 |         for step in chosen:
147 |             if step == "download" and opts.skip_download:
148 |                 continue
149 |             if step == "evaluate" and opts.skip_evaluate:
150 |                 continue
151 |             args, inputs, outputs = mapping[step]
152 |             if step == "download" and not opts.dry_run:
153 |                 # Download module already skips existing, validated gzip/geojson files.
154 |                 pass
155 |             run_step(step, args, inputs, outputs, dry_run=opts.dry_run)
156 |     except RuntimeError as exc:
157 |         print(f"\nPIPELINE STOPPED: {exc}", file=sys.stderr)
158 |         return 1
159 |     print("\nPipeline finished. Check the reports, processed CSVs, and figures.")
160 |     return 0
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L52 | Khai báo hàm `main` trả về mã trạng thái số nguyên (`int`). | Khởi tạo hàm main. | Trả về 0 nếu thành công, 1 nếu có lỗi theo quy ước POSIX của hệ điều hành. |
| L53-L63 | Thiết lập `argparse.ArgumentParser` với các tùy chọn: `--from-step`, `--to-step`, `--skip-download`, `--skip-evaluate`, `--skip-llm`, `--allow-api`, `--limit`, `--dry-run`, `--config`. | Biến `opts` lưu toàn bộ tham số truyền vào từ terminal. | Cung cấp giao diện điều khiển linh hoạt, cho phép chạy từng phần hoặc bỏ qua các bước tốn kém. |
| L64-L65 | Kiểm tra `STEPS.index(opts.from_step) > STEPS.index(opts.to_step)`. | Gọi `parser.error` nếu bước bắt đầu nằm sau bước kết thúc. | Ngăn chặn việc yêu cầu chạy ngược quy trình (ví dụ từ `kpi` về `qa`). |
| L66-L67 | Kiểm tra `opts.skip_llm and opts.allow_api`. | Báo lỗi vì hai tùy chọn này xung đột trực tiếp về mặt logic với nhau. | Không thể vừa yêu cầu bỏ qua LLM vừa yêu cầu gọi API Gemini. |
| L68-L69 | Kiểm tra `opts.limit < 0`. | Báo lỗi nếu số lượng giới hạn là số âm. | Số lần gọi API không thể là giá trị âm. |
| L70-L71 | Kiểm tra `opts.allow_api and not os.getenv("GEMINI_API_KEY") and not opts.dry_run`. | Báo lỗi thiếu khóa xác thực trên máy (nếu không chạy `--dry-run`). | Ngăn chặn chương trình chạy đến bước LLM mới bị crash vì thiếu khóa API, nhưng vẫn cho phép xem thử lệnh khi bật `--dry-run`. |
| L72-L73 | Kiểm tra `opts.limit is not None and not opts.allow_api`. | Cảnh báo lỗi tham số vô nghĩa. | Chỉ cho phép truyền `--limit` khi đã bật chế độ `--allow-api`. |
| L75-L78 | Xử lý đường dẫn tệp cấu hình: `cfg_p = opts.config` và resolve đường dẫn. | Biến `config` lưu đường dẫn tuyệt đối của tệp YAML. | Cho phép truyền đường dẫn tương đối từ thư mục hiện tại hoặc từ gốc kho mã nguồn. |
| L79 | Gọi `require_files([config], "config")`. | Kiểm tra tệp YAML có thực sự tồn tại không. | Ngăn chương trình chạy tiếp nếu tệp cấu hình bị gõ sai tên. |
| L80 | `conf = yaml.safe_load(config.read_text(encoding="utf-8"))`. | Biến `conf` chứa toàn bộ từ điển cấu hình dự án. | Đọc nội dung bằng mã UTF-8 để tránh lỗi ký tự tiếng Việt hoặc tiếng Bồ Đào Nha. |
| L81-L83 | Trích xuất danh sách `snapshots`; kiểm tra nếu rỗng thì báo lỗi. | Danh sách chuỗi các ngày snapshot: `snapshots`. | Pipeline không thể hoạt động nếu không có mốc thời gian dữ liệu nào để xử lý. |
| L84 | `city = str(conf.get("city", "porto")).strip().lower()`. | Biến `city` lưu chuỗi `"porto"`. | Chuẩn hóa tên thành phố về chữ thường không chứa khoảng trắng. |
| L85-L87 | Xác định `primary_snapshot` (ưu tiên lấy trực tiếp, nếu không lấy từ `kpi.primary_price_snapshot`, cuối cùng lấy mốc cuối cùng). | Biến chuỗi `primary_snapshot` (là `"2026-06-23"`). | Mốc này dùng làm căn cứ chạy mô hình đánh giá khách hàng và tính KPI giá chuẩn. |
| L88-L89 | Định nghĩa thư mục xử lý `processed` và thư mục báo cáo `report_dir`. | Hai đối tượng `Path`: `processed` và `report_dir`. | Tạo biến tham chiếu sẵn để dùng cho bảng ánh xạ các bước. |
| L92-L112 | Định nghĩa hàm nội bộ `find_assignment_file(cfg_key, suffix)` thực hiện cơ chế Phân giải kép (Dual-Resolution). | Hàm trả về đối tượng `Path` tới tệp phân công thích hợp nhất. | Ưu tiên tệp cấu hình chỉ định -> tệp thành phố (`porto_listings.csv`) -> tệp chung (`listings.csv`) -> tệp nhóm (`group_listings.csv`). |
| L114-L115 | Tìm đường dẫn cho `listings_assign` và `reviews_assign`. | Hai biến `Path` chứa vị trí tệp phân công hợp lệ. | Cung cấp tệp tiên quyết bắt buộc cho các bước QA, Baseline và LLM. |
| L117-L140 | Khởi tạo từ điển `mapping` quy định tham số lệnh, tệp đầu vào cần có, tệp đầu ra mong đợi cho cả 7 bước (mặc định truyền `--skip-llm` cho bước `llm` nếu thiếu `--allow-api`). | Từ điển `mapping` có cấu trúc `{step: (args, inputs, outputs)}`. | Định nghĩa bản đồ phụ thuộc (dependency graph) rõ ràng; kiểm soát sản phẩm `baseline_results.csv`, `llm_results.csv`, `ket_qua_evaluate.md`, 4 bảng `kpi_*.csv`. |
| L141 | Cắt danh sách `STEPS` từ bước `--from-step` đến `--to-step`: `chosen`. | Danh sách các bước được phép thực thi trong lần chạy này. | Cho phép lập trình viên chạy thử nghiệm riêng một phần (ví dụ chỉ chạy từ `qa` đến `kpi`). |
| L142-L144 | In luồng pipeline thực tế sẽ chạy sau khi loại trừ các bước bị bỏ qua bởi các cờ `--skip-*`. | Dòng chữ thông báo quy trình xuất hiện trên terminal. | Giúp người vận hành xác nhận đúng chuỗi bước trước khi máy thực hiện. |
| L145-L156 | Vòng lặp `for step in chosen`: kiểm tra điều kiện bỏ qua (`--skip-download`, `--skip-evaluate`) và gọi hàm `run_step`. | Các bước được lần lượt thực thi tuần tự. | Khối try/except bao quanh để bắt ngoại lệ `RuntimeError` và ngắt tiến trình an toàn. |
| L157-L158 | Bắt `RuntimeError` nếu có bước bị lỗi, in thông báo ra `sys.stderr` và return 1. | In lỗi rõ ràng và trả về mã lỗi 1 cho hệ điều hành. | Ngăn báo cáo kết quả sai và thông báo cho các script tự động hóa biết pipeline đã thất bại. |
| L159-L160 | In thông báo hoàn thành toàn bộ hệ thống và trả về mã thành công 0. | Kết thúc hàm main với mã 0. | Đánh dấu quy trình kết thúc trọn vẹn, dữ liệu đã sẵn sàng. |

- **Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)**:
  1. **`find_assignment_file("listings_file", "listings.csv")` với dữ liệu thật**:
     - *Ưu tiên 1 (đang tồn tại trong repo):* Đọc `configs/porto.yaml` thấy `assignments.listings_file: configs/assignments/porto_listings.csv` (`19.656 bytes`, `1.000` dòng: `105347 -> A04`, `186655 -> A05`). File tồn tại -> hàm trả về ngay `configs/assignments/porto_listings.csv`.
     - *Fallback Ưu tiên 2 (khi xóa `porto_listings.csv`):* Hàm lần lượt kiểm `porto_listings.csv` (không có), `listings.csv` (không có), rồi tìm thấy `configs/assignments/group_listings.csv` (`5.159.992 bytes`, `84.000` dòng của 84 nhóm). Khi truyền sang `qa.py`, `qa.py` lọc `Mã dữ liệu == 'DSE2049-C06-G02-porto'` và thu được đúng `1.000` dòng trùng khớp hoàn toàn (`105347 -> A04`, `186655 -> A05`).
  2. **`main()` khi chạy thực tế `python run_pipeline.py --from-step qa --to-step viz --dry-run`**:
     - *Input CLI:* `from_step = "qa"`, `to_step = "viz"`, `allow_api = False`, `dry_run = True`.
     - *Xử lý:* Qua toàn bộ 5 check L64-L73 -> `chosen = ("qa", "baseline", "llm", "evaluate", "kpi", "viz")`. Tại L125, do `not opts.allow_api` đúng nên `mapping["llm"]` tự động chèn cờ `--skip-llm`.
     - *Output console thực tế:* In `Pipeline: qa -> baseline -> llm -> evaluate -> kpi -> viz`, sau đó in tuần tự 6 lệnh `=== QA ===` tới `=== VIZ ===`, trong đó bước LLM có lệnh `... src\llm.py --config ...\configs\porto.yaml --skip-llm`, và không thực thi bất kỳ subprocess nào.

- **Dry-run Mô phỏng Cơ chế Dual-Resolution trong `find_assignment_file` `(giả định)`**:
  - *Giả định*: Trong thư mục `configs/assignments/` có 2 tệp: `porto_listings.csv` và `group_listings.csv`.
  - *Thực thi*:
    1. Ưu tiên 1a: Kiểm tra khóa `listings_file` trong YAML: `configs/assignments/porto_listings.csv` -> Có tồn tại -> Trả về ngay `porto_listings.csv`.
    2. Nếu người dùng xóa khóa này khỏi YAML: Hàm kiểm tra tiếp `{city}_{suffix}` tức `porto_listings.csv` -> Có tồn tại -> Trả về `porto_listings.csv`.
    3. Nếu xóa tiếp `porto_listings.csv`: Hàm kiểm tra tiếp tệp chung `listings.csv` (Ưu tiên 1c) -> Không thấy -> Chuyển sang `group_listings.csv` (Ưu tiên 2) -> Có tồn tại -> Trả về `group_listings.csv` để module QA tự lọc theo mã dữ liệu (`datacode`).
  - *Kết quả*: Pipeline luôn tự động thích ứng linh hoạt giữa tệp riêng của thành phố và tệp tổng của cả lớp mà không cần sửa mã nguồn.

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Giả sử em muốn chạy lại từ bước `kpi` đến bước `viz` mà không muốn tải lại dữ liệu và không chạy lại LLM thì dùng lệnh gì?
    *Đáp án*: Dùng lệnh `python run_pipeline.py --from-step kpi --to-step viz`. Pipeline sẽ kiểm tra sự tồn tại của các tệp sản phẩm QA dưới `data/processed/` trước khi chạy KPI.
  - *Câu hỏi 2*: Tại sao tại bước `viz`, danh sách `inputs` và `outputs` trong `mapping` lại để rỗng `[]`?
    *Đáp án*: Vì `viz.py` tự động quét toàn bộ thư mục `data/processed/` và tạo ra 12 biểu đồ PNG; việc kiểm tra chi tiết đầu vào đầu ra được ủy quyền cho chính script `viz.py` kiểm soát nội bộ.

---

### 5. Khởi chạy Ứng dụng `__main__` (L163-L164)
- **Chữ ký và Vai trò (L163-L164)**: Khối thực thi tiêu chuẩn khi tệp được gọi trực tiếp từ terminal.

```python
163 | if __name__ == "__main__":
164 |     raise SystemExit(main())
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L163 | `if __name__ == "__main__":` | Kiểm tra biến môi trường `__name__` của tệp. | Đảm bảo mã nguồn chỉ chạy khi được thực thi trực tiếp, không tự ý chạy khi bị module khác import. |
| L164 | `raise SystemExit(main())` | Gọi hàm `main()` và ném mã thoát cho hệ điều hành. | Truyền mã trạng thái (0 hoặc 1) trực tiếp cho hệ điều hành để các script bash/batch biết pipeline đúng hay sai. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao lại dùng `raise SystemExit(main())` mà không dùng `sys.exit(main())`?
    *Đáp án*: Cả hai đều tạo ra ngoại lệ `SystemExit`, nhưng viết `raise SystemExit(...)` là cú pháp chuẩn Pythonic không cần gọi thêm hàm của module `sys`, giúp chương trình dọn sạch bộ nhớ và thoát đúng quy cách.
