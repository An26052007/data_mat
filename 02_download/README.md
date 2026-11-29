<!-- covers: download.py L1-L116 -->
# GIẢI PHẪU MODULE 02: THU THẬP DỮ LIỆU TỰ ĐỘNG (DOWNLOAD)

## KHUNG A: TỔNG QUAN MODULE
- Mục tiêu module: Tự động hóa quá trình tải xuống các tập dữ liệu thô từ máy chủ Inside Airbnb cho 4 mốc thời gian (snapshots) của thành phố Porto, áp dụng cơ chế ghi tệp tạm nguyên tử (atomic download) và kiểm tra tính toàn vẹn bằng Magic Bytes của tệp nén Gzip (`b"\x1f\x8b"`, không sử dụng checksum MD5/SHA256).
- Tệp đầu vào: `configs/porto.yaml` (chứa thông tin `data_root` và danh sách 4 `snapshots`).
- Tệp đầu ra: Các tệp dữ liệu gốc nén dưới thư mục `data/raw/{snapshot}/` gồm `listings.csv.gz`, `calendar.csv.gz`, `reviews.csv.gz` (tổng cộng 12 tệp cho 4 mốc).
- Lệnh thực thi: `python src/download.py --config configs/porto.yaml` (hoặc thêm `--force` để tải lại, `--dry-run` để mô phỏng).

---

## KHUNG B: TOP CÚ PHÁP CỐT LÕI DÙNG TRONG MODULE
| STT | Cú pháp Python / Thư viện | Ý nghĩa kỹ thuật và ứng dụng thực tế |
|---|---|---|
| 1 | `Path(__file__).resolve().parents[1]` | Truy xuất ngược về thư mục cha cấp 2 để xác định thư mục gốc dự án (`PROJECT_ROOT`) từ vị trí tệp nằm trong `src/`. |
| 2 | `urllib.parse.quote(string, safe="-/")` | Mã hóa các ký tự đặc biệt trên URL nhưng giữ lại dấu gạch chéo và gạch nối để đường dẫn web không bị lỗi. |
| 3 | `raw_file.read(2) == b"\x1f\x8b"` | Kiểm tra 2 byte đầu tiên của tệp (Magic Bytes) để xác thực đây đúng là tệp nén Gzip hợp chuẩn hay chỉ là tệp lỗi HTML 404. |
| 4 | `destination.with_name(f"{destination.name}.part")` | Tạo đường dẫn tệp tạm `.part` cùng thư mục để ghi dữ liệu trong khi tải, ngăn ngừa tệp hỏng khi mạng bị ngắt. |
| 5 | `urllib.request.Request(url, headers={...})` | Thiết lập yêu cầu HTTP có gắn User-Agent tùy biến giúp máy chủ không chặn hoặc coi là bot gây hại. |
| 6 | `shutil.copyfileobj(response, output, length=CHUNK_SIZE)` | Sao chép dòng dữ liệu từ luồng mạng vào ổ đĩa theo từng khối nhỏ (1 MiB), tối ưu hóa bộ nhớ RAM. |
| 7 | `temporary.unlink(missing_ok=True)` | Xóa tệp tạm nếu gặp sự cố tải lỗi, tham số `missing_ok=True` tránh ném ngoại lệ nếu tệp chưa kịp tạo. |
| 8 | `temporary.replace(destination)` | Thao tác đổi tên tệp mang tính nguyên tử (atomic move) trong hệ điều hành, biến tệp tạm thành tệp chính thức ngay tức khắc. |
| 9 | `path.stat().st_size <= 2` | Kiểm tra dung lượng tệp có lớn hơn 2 byte hay không trước khi đọc, tránh lỗi đọc tệp rỗng. |
| 10 | `snapshot_dir.mkdir(parents=True, exist_ok=True)` | Tạo cây thư mục đa cấp chứa snapshot, không báo lỗi nếu thư mục đã tồn tại từ trước. |

---

## PHẦN I: GIẢI PHẪU CHI TIẾT CÁC HÀM TRONG `src/download.py` (L1-L116)

Tệp mã nguồn gốc: [src/download.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/src/download.py)

### 1. Khai báo Thư viện và Hằng số Cấp Module (L1-L18)
- **Chữ ký và Vai trò (L1-L18)**: Nhập các thư viện chuẩn của Python để xử lý URL, đường dẫn, tệp hệ thống và thiết lập hằng số mặc định.

```python
  1 | from __future__ import annotations
  2 | from pathlib import Path
  3 | from urllib.parse import quote
  4 | import shutil
  5 | import argparse
  6 | import yaml
  7 | import json
  8 | from typing import Any
  9 | import sys
 10 | 
 11 | from urllib.request import Request , urlopen
 12 | from urllib.error import HTTPError , URLError
 13 | 
 14 | PROJECT_ROOT = Path(__file__).resolve().parents[1]
 15 | RAW_DIR = PROJECT_ROOT / "data" / "raw"
 16 | CHUNK_SIZE = 1024 * 1024 
 17 | DATASETS = ("listings.csv.gz", "calendar.csv.gz", "reviews.csv.gz")
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L1 | `from __future__ import annotations` | Kích hoạt kiểu dữ liệu gợi ý hiện đại. | Đảm bảo tương thích cú pháp kiểu trên các phiên bản Python. |
| L2-L9 | Import các thư viện: `Path`, `quote`, `shutil`, `argparse`, `yaml`, `json`, `Any`, `sys`. | Nạp các module xử lý đường dẫn, mã hóa URL, CLI và đọc tệp. | Thiếu module sẽ gây lỗi `NameError` khi gọi các hàm tiện ích. |
| L11-L12 | Import `Request`, `urlopen`, `HTTPError`, `URLError` từ `urllib`. | Cung cấp trình tải mạng HTTP/HTTPS tiêu chuẩn không cần cài gói thứ ba như `requests`. | Giữ cho dự án nhẹ nhàng, chạy được trên mọi môi trường mà không cần cài đặt thêm thư viện ngoài. |
| L14 | `PROJECT_ROOT = Path(__file__).resolve().parents[1]` | Xác định thư mục gốc dự án: `PROJECT_ROOT`. | Do tệp nằm trong `src/`, `parents[1]` sẽ nhảy lên hai cấp để về đúng gốc chứa `configs/` và `data/`. |
| L15 | `RAW_DIR = PROJECT_ROOT / "data" / "raw"` | Thư mục đích chứa toàn bộ tệp thô tải về: `RAW_DIR`. | Quy hoạch dữ liệu thô tập trung đúng theo quy ước cấu trúc thư mục của dự án. |
| L16 | `CHUNK_SIZE = 1024 * 1024` | Hằng số độ lớn khối ghi: 1 MiB (1.048.576 bytes). | Kích thước khối tối ưu để cân bằng giữa tốc độ ghi đĩa và mức chiếm dụng bộ nhớ RAM. |
| L17 | `DATASETS = ("listings.csv.gz", "calendar.csv.gz", "reviews.csv.gz")` | Tuple chứa tên 3 tệp nén cần tải về cho mỗi snapshot. | Cố định danh sách tệp cốt lõi cần thiết cho toàn bộ pipeline phân tích. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao `DATASETS` ở đây chỉ có 3 tệp `.csv.gz` mà không tải `neighbourhoods.geojson`?
    *Đáp án*: Vì trong kiến trúc dự án Porto, phân vùng không gian 8 khu vực (`A01`-`A08`) được xác định thông qua tệp phân công nghiệp vụ `porto_listings.csv` và `porto_areas.csv`, nên tệp GeoJSON không còn cần thiết cho pipeline QA và KPI, giúp tiết kiệm băng thông và thời gian tải.

---

### 2. Hàm `load_config` (L19-L33)
- **Chữ ký và Vai trò (L19-L33)**: `def load_config(config_path : Path) -> dict[str , Any]`: Đọc tệp cấu hình YAML và kiểm tra tính hợp lệ của các khóa bắt buộc cho quá trình tải dữ liệu.

```python
 19 | def load_config(config_path : Path) -> dict[str , Any]:
 20 |     with config_path.open(encoding= "utf-8") as config_file:
 21 |         config = yaml.safe_load(config_file)
 22 | 
 23 |     if not isinstance(config , dict) or not config :
 24 |         raise ValueError(f"Config must contain a non-empty mapping: {config_path}")
 25 | 
 26 |     missing = {"data_root" , "snapshots"} - config.keys()
 27 |     if missing:
 28 |         raise ValueError(f"Config is missing required keys: {','.join(sorted(missing))}")
 29 | 
 30 |     if not isinstance(config.get("snapshots") , list) or not config.get("snapshots"):
 31 |         raise ValueError("Snapshots must be a non-empty lists")
 32 | 
 33 |     return config
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L19 | Khai báo hàm `load_config` với tham số `config_path: Path`. | Khởi tạo hàm đọc cấu hình. | Giúp ràng buộc kiểu dữ liệu đầu vào là `Path`. |
| L20-L21 | Mở tệp với mã hóa UTF-8 và gọi `yaml.safe_load(config_file)`. | Biến `config` chứa từ điển dữ liệu đọc từ YAML. | `encoding="utf-8"` tránh lỗi font; `safe_load` đảm bảo an toàn tuyệt đối. |
| L23-L24 | Kiểm tra `not isinstance(config, dict) or not config`. | Ném ngoại lệ `ValueError` nếu tệp rỗng hoặc không đúng định dạng ánh xạ (mapping). | Ngăn chặn việc truyền tệp YAML sai cấu trúc hoặc rỗng không có nội dung. |
| L26 | Tìm các khóa bắt buộc còn thiếu: `missing = {"data_root", "snapshots"} - config.keys()`. | Biến `missing` là một set chứa các khóa bị thiếu. | Phép trừ tập hợp (set difference) giúp tìm nhanh các khóa thiếu mà không cần nhiều câu lệnh if. |
| L27-L28 | Kiểm tra nếu `missing` tồn tại thì báo lỗi rõ ràng danh sách khóa thiếu. | Ném lỗi `ValueError`. | Người vận hành biết ngay khóa nào cần bổ sung vào tệp cấu hình. |
| L30-L31 | Kiểm tra `config.get("snapshots")` phải là một danh sách không rỗng. | Ném lỗi `ValueError` nếu `snapshots` sai kiểu hoặc rỗng. | Ngăn chương trình chạy không tải được gì vì danh sách mốc thời gian bị trống. |
| L33 | Trả về từ điển `config` hợp lệ. | Kết thúc hàm, trả về dữ liệu cho hàm gọi. | Cung cấp thông số đầy đủ cho các bước tiếp theo. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Phép tính `{"data_root", "snapshots"} - config.keys()` hoạt động như thế nào?
    *Đáp án*: Đây là phép trừ tập hợp (set difference). Nó lấy tập hợp các khóa bắt buộc trừ đi tập hợp các khóa thực tế có trong `config`. Nếu kết quả còn lại phần tử nào thì đó chính là khóa bị thiếu.

- **Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)**:
  - **Input:** `config_path = Path("configs/porto.yaml")` (`1.348 bytes`).
  - **Xử lý:** `yaml.safe_load` nạp được dict gồm 12 khóa cấp 1 (`city`, `data_root`, `currency`, `snapshots`, `primary_snapshot`, `datacode`, `assignments`, `qa`, `kpi`, `llm`, `baseline`, `seed`). Phép trừ `{"data_root", "snapshots"} - config.keys()` cho ra tập rỗng `set()`. Kiểm tra `config["snapshots"]` là `list` độ dài 4.
  - **Output:** Trả về dict `config` với `config["data_root"] = "portugal/norte/porto"` và `config["snapshots"] = ["2025-09-21", "2025-12-25", "2026-03-26", "2026-06-23"]`. Nếu xóa dòng `data_root` `(giả định)`, hàm ném `ValueError: Config is missing required keys: data_root`.

---

### 3. Hàm `snapshot_url` (L35-L38)
- **Chữ ký và Vai trò (L35-L38)**: `def snapshot_url(database_url : str , data_root : str , snapshot : str , filename : str) -> str`: Xây dựng địa chỉ URL tải tệp từ máy chủ Inside Airbnb.

```python
 35 | def snapshot_url(database_url : str , data_root : str , snapshot : str , filename : str) -> str :
 36 |     encoded_root = quote(data_root.strip("/") , safe= "-/")
 37 |     return f"{database_url.rstrip("/")}/{encoded_root}/{snapshot}/data/{filename}"
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L35 | Khai báo hàm `snapshot_url` nhận vào 4 tham số kiểu chuỗi. | Khởi tạo hàm tạo đường dẫn URL. | Định nghĩa rõ các thành phần cần thiết để tạo URL. |
| L36 | Gọi `quote(data_root.strip("/"), safe="-/")`. | Biến chuỗi `encoded_root` lưu đường dẫn đã chuẩn hóa. | `strip("/")` bỏ dấu gạch thừa; `quote` mã hóa an toàn ký tự đặc biệt nhưng giữ dấu gạch chéo (`/`). |
| L37 | Ghép chuỗi tạo URL hoàn chỉnh: `f"{database_url.rstrip("/")}/{encoded_root}/{snapshot}/data/{filename}"`. | Trả về chuỗi URL tuyệt đối. | Đảm bảo cấu trúc thư mục trên web Inside Airbnb luôn có dạng chuẩn `.../{snapshot}/data/{filename}` (cú pháp f-string lồng ngoặc kép Python 3.12+). |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao cần tham số `safe="-/"` trong hàm `quote`?
    *Đáp án*: Nếu không đặt `safe="-/"`, mặc định hàm `quote` sẽ biến dấu gạch chéo `/` thành `%2F`, làm hỏng toàn bộ cấu trúc thư mục của URL trên máy chủ web.

- **Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)**:
  - **Input:** `database_url = "https://data.insideairbnb.com"`, `data_root = "portugal/norte/porto"`, `snapshot = "2026-06-23"`, `filename = "listings.csv.gz"`.
  - **Xử lý:** `data_root.strip("/")` giữ nguyên `"portugal/norte/porto"`; `quote(..., safe="-/")` giữ nguyên dấu `/` thay vì đổi thành `%2F`.
  - **Output:** `"https://data.insideairbnb.com/portugal/norte/porto/2026-06-23/data/listings.csv.gz"`. Tương tự với `calendar.csv.gz` và `reviews.csv.gz` qua cả 4 mốc, tạo đủ 12 URL hợp lệ.

---

### 4. Hàm `is_valid_gz` (L40-L48)
- **Chữ ký và Vai trò (L40-L48)**: `def is_valid_gz(path : Path) -> bool`: Kiểm tra tệp đã tải có phải là tệp nén Gzip hợp lệ hay không thông qua Magic Bytes.

```python
 40 | def is_valid_gz(path : Path) -> bool:
 41 |     try:
 42 |         if path.stat().st_size <= 2:
 43 |             return False
 44 |         with path.open("rb") as raw_file:
 45 |             return raw_file.read(2) == b"\x1f\x8b"
 46 |     except OSError:
 47 |         return False
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L40 | Khai báo hàm `is_valid_gz` nhận đường dẫn `path: Path` và trả về `bool`. | Khởi tạo hàm kiểm tra tính hợp lệ của tệp nén. | Cung cấp cờ kiểm tra nhanh cho việc bỏ qua tệp đã tải xong. |
| L41-L42 | Khối `try:` kiểm tra kích thước tệp: `path.stat().st_size <= 2`. | Trả về `False` nếu tệp nhỏ hơn hoặc bằng 2 byte. | Tệp Gzip bắt buộc phải có tiêu đề ít nhất 10 byte; nếu chỉ có 0-2 byte chắc chắn là tệp hỏng. |
| L44-L45 | Mở tệp chế độ đọc nhị phân `"rb"` và đọc 2 byte đầu tiên: `raw_file.read(2) == b"\x1f\x8b"`. | Trả về `True` nếu 2 byte đầu là `\x1f\x8b`, ngược lại `False`. | `1F 8B` là hai byte nhận dạng tiêu chuẩn (Magic Number) quy định trong RFC 1952 cho mọi tệp Gzip hợp lệ. |
| L46-L47 | Bắt ngoại lệ `except OSError:` và trả về `False`. | Trả về `False` khi gặp lỗi truy cập đĩa hoặc tệp không đọc được. | Tránh chương trình bị crash khi tệp đang bị khóa bởi tiến trình khác hoặc bị lỗi phần cứng. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Magic byte của tệp gzip là gì và tại sao phải kiểm tra nó?
    *Đáp án*: Magic byte là `\x1f\x8b` (hệ thập lục phân: `0x1F 0x8B`). Cần kiểm tra vì đôi khi máy chủ Inside Airbnb trả về trang lỗi HTML 404/500 nhưng tệp vẫn được lưu dưới đuôi `.gz`, khiến lệnh giải nén ở các bước sau bị lỗi `gzip.BadGzipFile`.

- **Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)**:
  - *Mẫu thật 1 (`data/raw/2026-06-23/listings.csv.gz`):* `st_size = 9.460.410 bytes` (`> 2`); đọc 4 byte đầu thực tế thu được `b'\x1f\x8b\x08\x08'`, nên `raw_file.read(2) == b"\x1f\x8b"` là `True` -> hàm trả về `True`.
  - *Mẫu thật 2 (`data/raw/2026-06-23/reviews.csv.gz`):* `st_size = 143.861.981 bytes`, 2 byte đầu là `b'\x1f\x8b'` -> trả về `True`.
  - *Mẫu lỗi `(giả định)` HTML 404:* Server trả về trang `<html>...</html>` kích thước `1.200 bytes`; `raw_file.read(2)` ra `b'<h'` khác `b'\x1f\x8b'` -> trả về `False`, ngăn `download_files` lưu tệp rác.

---

### 5. Hàm `download_files` (L50-L68)
- **Chữ ký và Vai trò (L50-L68)**: `def download_files(url : str, destination : Path , timeout : int  = 60)`: Thực hiện tải tệp qua mạng xuống tệp tạm `.part`, kiểm tra tính toàn vẹn rồi mới chuyển vào tệp đích (nguyên tắc ghi nguyên tử - atomic write).

```python
 50 | def download_files(url : str, destination : Path , timeout : int  = 60):
 51 |     temporary = destination.with_name(f"{destination.name}.part")
 52 |     request = Request(
 53 |         url,
 54 |         headers={"User-Agent": "inside-airbnb-downloader/1"}
 55 |     )
 56 |     try:
 57 |         with urlopen(request, timeout=timeout) as response, temporary.open("wb") as output:
 58 |             shutil.copyfileobj(response, output, length=CHUNK_SIZE)
 59 | 
 60 |     except (OSError, HTTPError, URLError) as error:
 61 |         temporary.unlink(missing_ok=True)
 62 |         raise RuntimeError(f"Could not download {url}: {error}") from error
 63 | 
 64 |     if not is_valid_gz(temporary):
 65 |         temporary.unlink(missing_ok=True)
 66 |         raise RuntimeError(f"Downloaded file is not a valid gzip file: {url}")
 67 |     temporary.replace(destination)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L50 | Khai báo hàm `download_files` với tham số URL, đường dẫn đích và thời gian chờ `timeout=60`. | Khởi tạo hàm tải tệp đơn lẻ. | Đặt `timeout=60` tránh tình trạng chương trình treo vô hạn nếu mạng bị nghẽn. |
| L51 | Xác định đường dẫn tệp tạm: `temporary = destination.with_name(f"{destination.name}.part")`. | Tạo đối tượng `Path` cho tệp tạm `.part`. | Ghi vào tệp tạm giúp nếu mạng bị đứt nửa chừng, tệp chính không bị ghi đè bởi dữ liệu rác. |
| L52-L55 | Khởi tạo yêu cầu HTTP `Request` với tiêu đề header `User-Agent: inside-airbnb-downloader/1`. | Đối tượng `request` sẵn sàng gửi lên web. | Tránh bị máy chủ từ chối phục vụ hoặc chặn bot khi gửi yêu cầu với User-Agent mặc định của Python. |
| L56-L58 | Mở kết nối mạng và mở tệp tạm chế độ nhị phân `"wb"`, sao chép dữ liệu bằng `shutil.copyfileobj`. | Dữ liệu mạng được ghi liên tục vào tệp `.part` theo từng khối `CHUNK_SIZE`. | Tối ưu bộ nhớ RAM: dù tệp có dung lượng vài trăm MB thì bộ nhớ RAM cũng chỉ tốn 1 MiB để đệm. |
| L60-L62 | Bắt lỗi `(OSError, HTTPError, URLError)`, xóa tệp tạm bằng `temporary.unlink(missing_ok=True)` và ném `RuntimeError`. | Dọn dẹp tệp tạm đang dở dang và báo lỗi kèm nguyên nhân. | Tránh để lại các tệp `.part` rác gây tràn ổ đĩa khi tải thất bại. |
| L64-L66 | Kiểm tra magic bytes của tệp tạm: `if not is_valid_gz(temporary):`. | Xóa tệp tạm và ném lỗi nếu tệp không phải Gzip hợp lệ. | Ngăn chặn việc lưu tệp lỗi HTML hoặc tệp bị cắt cụt vào dữ liệu chính thức. |
| L67 | `temporary.replace(destination)`. | Tệp tạm `.part` được đổi tên thành tệp đích `destination`. | Đây là thao tác nguyên tử (atomic) cấp hệ điều hành, đảm bảo tệp đích chỉ xuất hiện khi đã toàn vẹn 100%. |

- **Dry-run Mô phỏng Cơ chế Atomic Download `(giả định)`**:
  - *Giả định*: Tải tệp `listings.csv.gz` của mốc `2025-09-21`.
  - *Tiến trình*:
    1. Tạo tệp tạm: `data/raw/2025-09-21/listings.csv.gz.part`.
    2. Đọc luồng HTTP và ghi từng khối 1 MiB vào tệp tạm.
    3. Tải xong: Gọi `is_valid_gz("...part")` -> Đọc 2 byte đầu thấy đúng `\x1f\x8b`.
    4. Thực hiện `temporary.replace(destination)`: Tệp `.part` lập tức biến thành `listings.csv.gz`.
  - *Trường hợp đứt mạng*: Dòng 61 kích hoạt `unlink()`, tệp `.part` bị xóa sạch, thư mục `data/raw/` không tồn tại tệp lỗi dở dang.

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao không tải trực tiếp vào tệp `destination` mà phải qua tệp `.part`?
    *Đáp án*: Nếu tải trực tiếp, khi gặp sự cố rớt mạng giữa chừng, tệp sẽ bị lưu dở dang. Lần sau chạy lại chương trình sẽ tưởng tệp đã có và bỏ qua, dẫn đến module QA đọc tệp hỏng và bị crash.
  - *Câu hỏi 2*: `temporary.replace(destination)` có ưu điểm gì so với việc đọc xong rồi copy?
    *Đáp án*: `replace()` là lệnh đổi tên (rename/move) nguyên tử ở cấp hệ thống tập tin, diễn ra gần như tức thì (dưới 1 mili giây) và không tốn thêm bất kỳ dung lượng đĩa hay bộ nhớ RAM nào.

- **Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)**:
  - **Input:** `url = "https://data.insideairbnb.com/portugal/norte/porto/2026-06-23/data/calendar.csv.gz"`, `destination = Path("data/raw/2026-06-23/calendar.csv.gz")`.
  - **Xử lý:** Tạo tệp tạm `data/raw/2026-06-23/calendar.csv.gz.part`, ghi stream theo khối `CHUNK_SIZE = 1.048.576 bytes` (~14 lượt ghi cho `14.091.013 bytes`), kiểm tra `is_valid_gz(temporary)` thấy `b'\x1f\x8b'` hợp lệ, rồi gọi `temporary.replace(destination)`.
  - **Output:** Tệp `data/raw/2026-06-23/calendar.csv.gz` xuất hiện hoàn chỉnh với dung lượng `14.091.013 bytes`; không còn tệp `.part` tồn dư.

---

### 6. Hàm `download_snapshots` (L69-L93)
- **Chữ ký và Vai trò (L69-L93)**: `def download_snapshots(config : dict[str , Any] ,*, force : bool , dry_run : bool)`: Duyệt qua tất cả các snapshot và tập dữ liệu để điều phối việc tải về, hỗ trợ tính năng bỏ qua tệp đã có và chế độ mô phỏng `--dry-run`.

```python
 69 | def download_snapshots(config : dict[str , Any] ,*, force : bool , dry_run : bool):
 70 |     expected = 0
 71 |     data_root = config["data_root"]
 72 |     database_url = config.get("database_url" , "https://data.insideairbnb.com")
 73 | 
 74 |     for snapshot in config["snapshots"]:
 75 |         snapshot = str(snapshot)
 76 |         snapshot_dir = RAW_DIR / snapshot
 77 |         snapshot_dir.mkdir(parents= True , exist_ok= True)
 78 | 
 79 |         for filename in DATASETS:
 80 |             expected +=1
 81 |             destination = snapshot_dir/ filename
 82 |             url = snapshot_url(database_url= database_url ,data_root= data_root , snapshot= snapshot , filename= filename)
 83 | 
 84 |             if not force and destination.exists() and is_valid_gz(destination):
 85 |                 print(f"Skipping existing file: {destination} ")
 86 |                 continue
 87 |             if dry_run:
 88 |                 print(f"Would download: {destination}")
 89 |             else:
 90 |                 print(f"Downloading : {destination}")
 91 |                 download_files(url , destination= destination)
 92 | 
 93 |     return expected
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L69 | Khai báo hàm với tham số bắt buộc phải đặt tên `force` và `dry_run`. | Khởi tạo hàm điều phối toàn bộ tiến trình tải. | Tránh việc gọi hàm truyền nhầm vị trí giữa hai cờ bổ trợ. |
| L70-L72 | Khởi tạo biến đếm `expected = 0`, lấy chuỗi `data_root` và `database_url` (mặc định là Inside Airbnb). | Các biến điều khiển được thiết lập. | Cho phép tùy biến URL gốc qua tệp cấu hình nếu cần tải từ máy chủ gương (mirror server). |
| L74-L77 | Duyệt qua từng `snapshot`, tạo thư mục `RAW_DIR / snapshot` bằng `mkdir(parents=True, exist_ok=True)`. | Thư mục mốc thời gian được tạo trên ổ đĩa. | Đảm bảo thư mục đích đã sẵn sàng trước khi bắt đầu tải tệp con bên trong. |
| L79-L82 | Vòng lặp duyệt từng `filename` trong `DATASETS`: tăng biến `expected`, xác định đường dẫn `destination` và tạo `url`. | Các biến `destination` và `url` được tính toán. | Duyệt toàn diện tích Descartes giữa 4 snapshot và 3 tập dữ liệu (tổng cộng 12 tệp). |
| L84-L86 | Kiểm tra: `if not force and destination.exists() and is_valid_gz(destination):`. | Nếu thỏa mãn thì in thông báo `Skipping existing file` và gọi `continue`. | Tính năng tải gia tăng (idempotency): không tải lại các tệp đã tồn tại và toàn vẹn, tiết kiệm thời gian và băng thông. |
| L87-L88 | Kiểm tra nếu `dry_run` thì chỉ in `Would download:` chứ không tải. | Màn hình in kế hoạch tải dự kiến. | Giúp kiểm tra đường dẫn và URL xem có đúng không trước khi thực sự tải nặng. |
| L89-L91 | Ngược lại (`else:`), in thông báo `Downloading:` và gọi hàm `download_files(url, destination)`. | Tệp được tải và ghi xuống ổ đĩa. | Thực hiện quá trình tải thực tế. |
| L93 | Trả về tổng số tệp dự kiến: `return expected`. | Trả về số nguyên 12. | Phục vụ việc in báo cáo thống kê tổng kết ở hàm main. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tính chất "Idempotent" (Khả năng thực thi lặp lại) của hàm này thể hiện ở dòng code nào?
    *Đáp án*: Thể hiện ở dòng 84-86: `if not force and destination.exists() and is_valid_gz(destination): continue`. Khi chạy lệnh nhiều lần mà không truyền `--force`, hệ thống sẽ bỏ qua toàn bộ tệp đã tải hợp lệ mà không gây lỗi hay tốn băng thông tải lại.

- **Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)**:
  - *Chạy thực tế `python src/download.py --dry-run` (khi 12 tệp raw đã tồn tại trong `data/raw/`):*
    - **Input:** `config` đọc từ `configs/porto.yaml` (4 snapshot), `force = False`, `dry_run = True`.
    - **Xử lý:** Với cả 12 cặp `(snapshot, filename)`, điều kiện `not force and destination.exists() and is_valid_gz(destination)` ở L84 đều trả về `True` (nhờ magic bytes `b'\x1f\x8b'`).
    - **Output:** In 12 dòng `Skipping existing file: ...\data\raw\{snapshot}\{filename}` và kết thúc bằng `Accounted for 12 files across 4 snapshots`, không tạo bất kỳ request HTTP nào.
  - *Khi truyền `--force` `(giả định)`:* `not force` thành `False` nên nhánh skip bị bỏ qua; cả 12 tệp được tải đè lại qua `.part` -> `.replace()`.

---

### 7. Hàm `parse_arg`, `main` và Khối `__main__` (L95-L116)
- **Chữ ký và Vai trò (L95-L116)**: Cung cấp giao diện CLI cho module tải dữ liệu và thực thi quy trình hoàn chỉnh kèm khối bắt lỗi tập trung.

```python
 95 | def parse_arg():
 96 |     parser = argparse.ArgumentParser(description= __doc__)
 97 |     parser.add_argument("--config" , type= Path , default= PROJECT_ROOT / "configs" / "porto.yaml", help= "Path to yaml config snapshots")
 98 |     parser.add_argument("--force", action="store_true", help="Replace existing raw gzip files")
 99 |     parser.add_argument("--dry-run", action="store_true", help="List downloads without making HTTP requests")
100 |     return parser.parse_args()
101 | 
102 | def main():
103 |     args = parse_arg()
104 |     config = load_config(args.config)
105 |     expected = download_snapshots(config= config , force = args.force , dry_run= args.dry_run)
106 |     print(f"Accounted for {expected} files across {len(config["snapshots"])} snapshots")
107 | 
108 | if __name__ == "__main__":
109 |     try:
110 |         main()
111 |     except (OSError, RuntimeError, ValueError, yaml.YAMLError) as error:
112 |         print(f"Download failed: {error}", file=sys.stderr)
113 |         raise SystemExit(1)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L95-L100 | Hàm `parse_arg()`: thiết lập CLI tiếp nhận `--config`, `--force`, `--dry-run`. | Trả về đối tượng `args` chứa tham số người dùng truyền. | Giúp lập trình viên có thể chạy riêng lẻ module `download.py` từ terminal với đầy đủ tùy chọn linh hoạt. |
| L102-L106 | Hàm `main()`: gọi `parse_arg()`, `load_config()`, `download_snapshots()`, in thông số tổng kết tệp và snapshot. | Thực thi toàn bộ luồng tải dữ liệu. | Đóng gói tiến trình trong hàm rõ ràng để dễ dàng kiểm thử hoặc tái sử dụng. |
| L108-L114 | Khối `__main__`: gọi `main()` trong khối `try/except` bắt `(OSError, RuntimeError, ValueError, yaml.YAMLError)`. | Nếu có lỗi, in thông báo ra `sys.stderr` và thoát chương trình với mã 1: `raise SystemExit(1)`. | Ngăn chặn việc xuất ra màn hình các đoạn traceback dài ngoằng làm rối mắt người dùng, trả về mã lỗi chuẩn cho hệ thống. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Khi chạy `python src/download.py` bị báo lỗi `Download failed: Config is missing required keys: data_root`, em cần làm gì?
    *Đáp án*: Mở tệp `configs/porto.yaml` và bổ sung khóa `data_root: portugal/norte/porto` để module biết đường dẫn tải trên máy chủ Inside Airbnb.
