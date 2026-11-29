<!-- covers: llm.py L1-L209 -->
# Giải Phẫu Chi Tiết Module LLM Trích Xuất Thông Tin (llm.py)

Tệp mã nguồn: [llm.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/src/llm.py)
Báo cáo kết quả liên quan: [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md)
Tệp mô hình cơ sở: [baseline.py](../04_baseline/README.md)
Tệp đánh giá hiệu năng: [evaluate.py](../06_evaluate/README.md)
Tệp notebook trích xuất: [extract_reviews.ipynb](../09_extract_reviews/README.md)

---

## KHUNG A: TỔNG QUAN MODULE LLM

- **Mục tiêu và Vai trò**: Sử dụng mô hình ngôn ngữ lớn Google Gemini (`gemini-3.5-flash-lite`) thông qua cơ chế Structured Outputs (Pydantic Schema) để phân tích sắc thái (positive, mixed, negative), trích xuất các khía cạnh được khen và bị chê thuộc 7 tiêu chí quản lý lưu trú, đồng thời nhận diện mã ngôn ngữ gốc của bình luận.
- **Đầu vào**: Tệp cấu hình [porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml), tập đánh giá được giao [porto_reviews.csv](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/assignments/porto_reviews.csv) (lọc tập mẫu 1.000 đánh giá đánh dấu cột `Mẫu LLM`), và tập dữ liệu bình luận gốc tại snapshot chính `data/processed/2026-06-23/reviews.csv`.
- **Đầu ra**: Tệp bộ nhớ đệm `data/processed/llm_cache.jsonl` (lưu trữ kết quả từng lời gọi API) và tệp kết quả cuối cùng `data/processed/llm_results.csv` gồm 7 cột chuẩn hóa (`listing_id`, `review_id`, `comments`, `sentiment`, `aspects_positive`, `aspects_negative`, `language`).
- **Vị trí trong pipeline**: Là thành phần AI cốt lõi của hệ thống, cung cấp nhãn dự đoán chất lượng cao để so sánh với nhãn tay và mô hình cơ sở trong [evaluate.py](../06_evaluate/README.md), đồng thời cấp dữ liệu cho [kpi.py](../07_kpi/README.md) và [viz.py](../08_viz/README.md) tính toán tỷ lệ khiếu nại khía cạnh của du khách.

---

## KHUNG B: BẢNG CÚ PHÁP VÀ KỸ THUẬT CỐT LÕI (<= 10 CÚ PHÁP)

| STT | Cú pháp / Hàm | Ý nghĩa kỹ thuật | Giải thích cho người mới |
|---|---|---|---|
| 1 | `class ReviewInfo(BaseModel)` | Khai báo lớp dữ liệu ràng buộc cấu trúc đầu ra bằng thư viện Pydantic. | Giúp định nghĩa khuôn mẫu bắt buộc cho kết quả trả về từ AI (đúng tên trường và kiểu dữ liệu). |
| 2 | `Literal["positive", "mixed", "negative"]` | Ràng buộc giá trị của biến chỉ được phép là một trong các chuỗi quy định. | Ngăn chặn Gemini trả về các giá trị lạ ngoài 3 nhãn chuẩn như "good" hay "neutral". |
| 3 | `target_schema.model_json_schema()` | Chuyển đổi lớp Pydantic thành bản mô tả cấu trúc JSON Schema chuẩn quốc tế. | Truyền bản thiết kế này vào tham số API để Gemini tự động sinh JSON khớp 100%. |
| 4 | `client.interactions.create(...)` | Gọi API Google GenAI Interactions tạo phản hồi có cấu trúc từ Gemini. | Hàm giao tiếp trực tiếp với máy chủ của Google để gửi prompt và nhận kết quả JSON. |
| 5 | `jsonl (JSON Lines)` | Định dạng tệp lưu mỗi đối tượng JSON trên một dòng riêng biệt. | Cho phép ghi thêm kết quả (append) sau mỗi lần gọi mà không cần đọc ghi lại cả tệp lớn. |
| 6 | `f"{MODEL}&#124;{van_ban}"` | Tạo khóa định danh duy nhất kết hợp tên model và nội dung văn bản cần xử lý. | Giúp nhận diện chính xác câu nào đã từng được hỏi trước đó để lấy ngay từ cache. |
| 7 | `time.sleep(4 * 2 ** lan)` | Thuật toán lùi theo cấp số nhân (Exponential Backoff) khi gặp lỗi mạng. | Lần 1 đợi 4 giây, lần 2 đợi 8 giây; giúp máy chủ có thời gian hồi phục mà không bị treo. |
| 8 | `time.sleep(NGHI)` | Nghỉ cố định 4 giây giữa các lần gọi thành công liên tiếp. | Giới hạn tốc độ dưới 15 request/phút, tránh bị lỗi 429 Too Many Requests của gói miễn phí. |
| 9 | `target_schema.model_validate_json(text)` | Phân giải và kiểm tra tính hợp lệ của chuỗi JSON trả về so với lớp Pydantic. | Nếu Gemini trả thiếu trường hoặc sai kiểu, hàm sẽ phát hiện và báo lỗi `ValidationError`. |
| 10 | `pd.notna(van_ban)` | Kiểm tra giá trị trong ô dữ liệu có phải là giá trị thực hay là bị thiếu (NaN/None). | Tránh lỗi chương trình khi gặp các dòng review bị bỏ trống hoặc chỉ có dấu chấm. |

---

## PHẦN 1: IMPORTS, CẤU HÌNH TOÀN CỤC VÀ LỚP REVIEWINFO (L1 - L31)

### Chữ ký và Vai trò (L1 - L31)
Khai báo các thư viện (Pydantic, Google GenAI SDK, Pandas, PyYAML, JSON) và khởi tạo cấu trúc `ReviewInfo` làm schema cơ sở để ép kiểu dữ liệu đầu ra từ LLM.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
  1 | import argparse
  2 | import json
  3 | import os
  4 | import time
  5 | import logging
  6 | import yaml
  7 | 
  8 | from pathlib import Path
  9 | from typing import Literal
 10 | 
 11 | import pandas as pd
 12 | from pydantic import BaseModel, Field, ValidationError
 13 | 
 14 | PROJECT_ROOT = Path(__file__).resolve().parents[1]
 15 | DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "porto.yaml"
 16 | DEFAULT_CACHE = PROJECT_ROOT / "data" / "processed" / "llm_cache.jsonl"
 17 | DEFAULT_OUT = PROJECT_ROOT / "data" / "processed" / "llm_results.csv"
 18 | DEFAULT_ASPECTS = ["location", "cleanliness", "host", "value", "amenities", "noise", "safety"]
 19 | 
 20 | MODEL = "gemini-3.5-flash-lite"
 21 | NGHI = 4                           # 60 giây / 15 lời gọi = 4 giây
 22 | SEP = "; "
 23 | 
 24 | 
 25 | class ReviewInfo(BaseModel):
 26 |     """Schema cấp module cơ sở nhằm ngăn lỗi NameError khi import hoặc được gọi mà không có schema tường minh."""
 27 |     sentiment: Literal["positive", "mixed", "negative"]
 28 |     aspects_positive: list[str] = Field(default_factory=list, description="khia canh duoc khen")
 29 |     aspects_negative: list[str] = Field(default_factory=list, description="khia canh bi che")
 30 |     language: str = Field(description='Ma ISO 639-1, vd "en", "es"; "und" neu khong xac dinh duoc')
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L1 | `import argparse` | Nạp thư viện đọc tham số dòng lệnh của Python. | Cần để nhận các tham số như `--limit`, `--skip-llm` từ terminal. |
| L2 | `import json` | Nạp thư viện thao tác với định dạng JSON. | Cần để mã hóa và giải mã các dòng trong tệp cache JSONL. |
| L3 | `import os` | Nạp thư viện thao tác với hệ điều hành. | Cần để đọc biến môi trường `GEMINI_API_KEY`. |
| L4 | `import time` | Nạp thư viện thời gian của Python. | Cần để gọi lệnh dừng `time.sleep()` hạn chế tốc độ gọi API. |
| L5 | `import logging` | Nạp module ghi nhật ký hệ thống. | Phục vụ việc log lỗi nếu cần mở rộng sau này. |
| L6 | `import yaml` | Nạp thư viện đọc cấu hình PyYAML. | Cần để đọc thông số từ tệp [porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml). |
| L8 | `from pathlib import Path` | Nạp lớp `Path` thao tác đường dẫn tệp tin. | Xử lý đường dẫn an toàn đa nền tảng. |
| L9 | `from typing import Literal` | Nạp kiểu dữ liệu `Literal` để ràng buộc tập giá trị cố định. | Giúp ép kiểu nghiêm ngặt cho 3 nhãn sentiment trong schema. |
| L11 | `import pandas as pd` | Nạp thư viện Pandas để thao tác bảng dữ liệu. | Cần để đọc CSV đánh giá và xuất kết quả `llm_results.csv`. |
| L12 | `from pydantic import BaseModel, Field, ValidationError` | Nạp các thành phần định nghĩa lớp dữ liệu và bắt lỗi kiểm định từ Pydantic. | Nhân tố cốt lõi để thực hiện kỹ thuật Structured Outputs với LLM. |
| L14 | `PROJECT_ROOT = Path(__file__).resolve().parents[1]` | Xác định thư mục gốc của dự án (lên 2 cấp từ `src/llm.py`). | Đảm bảo đường dẫn đồng bộ bất kể chạy tệp từ thư mục nào. |
| L15 | `DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "porto.yaml"` | Đường dẫn mặc định tới tệp cấu hình của Porto. | Cung cấp đường dẫn dự phòng cho cờ `--config`. |
| L16 | `DEFAULT_CACHE = PROJECT_ROOT / "data" / "processed" / "llm_cache.jsonl"` | Đường dẫn mặc định tới tệp lưu cache kết quả API. | Giúp không phải gọi lại API cho các câu đã xử lý trước đó. |
| L17 | `DEFAULT_OUT = PROJECT_ROOT / "data" / "processed" / "llm_results.csv"` | Đường dẫn mặc định tới tệp CSV đầu ra. | Lưu trữ kết quả trích xuất cuối cùng. |
| L18 | `DEFAULT_ASPECTS = ["location", "cleanliness", "host", "value", "amenities", "noise", "safety"]` | Danh sách 7 khía cạnh mặc định theo tiêu chuẩn kiểm toán Porto. | Định hướng nghiệp vụ nếu tệp YAML không khai báo aspects. |
| L20 | `MODEL = "gemini-3.5-flash-lite"` | Tên định danh mô hình Gemini sử dụng. | Chọn mô hình Flash Lite tối ưu giữa tốc độ cao và tiết kiệm chi phí/quota. |
| L21 | `NGHI = 4` | Thời gian nghỉ cố định 4 giây giữa các lời gọi API. | Giải thích: 60 giây / 15 lời gọi = 4 giây, đảm bảo dưới hạn mức 15 RPM của gói Free Tier. |
| L22 | `SEP = "; "` | Ký tự phân cách dùng để ghép các khía cạnh thành chuỗi trong CSV. | Chuẩn hóa định dạng cột đa nhãn để đồng bộ với module evaluate. |
| L25 | `class ReviewInfo(BaseModel):` | Định nghĩa lớp dữ liệu kế thừa từ `BaseModel` của Pydantic. | Tạo khuôn mẫu bắt buộc mà Gemini phải điền thông tin vào. |
| L26 | Docstring giải thích vai trò của schema cơ sở tránh lỗi `NameError`. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |
| L27 | `sentiment: Literal["positive", "mixed", "negative"]` | Trường bắt buộc chỉ được nhận 1 trong 3 chuỗi quy định. | Ép Gemini không được sinh ra các chuỗi tùy tiện như "very good". |
| L28 | `aspects_positive: list[str] = Field(default_factory=list, description="khia canh duoc khen")` | Danh sách các khía cạnh được khen, mặc định là danh sách rỗng. | Mô tả rõ cho AI biết đây là nơi chứa các điểm du khách khen ngợi. |
| L29 | `aspects_negative: list[str] = Field(default_factory=list, description="khia canh bi che")` | Danh sách các khía cạnh bị chê, mặc định là danh sách rỗng. | Mô tả rõ cho AI biết đây là nơi chứa các điểm du khách phàn nàn. |
| L30 | `language: str = Field(description='Ma ISO 639-1, vd "en", "es"; "und" neu khong xac dinh duoc')` | Trường mã ngôn ngữ theo chuẩn 2 ký tự quốc tế ISO 639-1. | Giúp thống kê ngôn ngữ của du khách quốc tế đến Porto. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao lại cần `default_factory=list` trong `Field(...)` mà không dùng `default=[]`?
  - *Đáp án*: Trong Python, nếu dùng `default=[]`, tất cả các thể hiện của lớp sẽ dùng chung một danh sách trong bộ nhớ (lỗi Mutable Default Argument). Dùng `default_factory=list` đảm bảo mỗi đối tượng được tạo ra một danh sách mới hoàn toàn độc lập.
- **Câu hỏi 2**: Biến `NGHI = 4` có ý nghĩa gì về mặt hạ tầng mạng?
  - *Đáp án*: Tài khoản miễn phí (Free Tier) của Google Gemini API áp đặt giới hạn 15 requests/minute (RPM). Nghỉ 4 giây giữa các lần gọi giúp tốc độ tối đa chỉ đạt 15 requests/60s, tránh bị khóa API do vượt hạn mức.

---

## PHẦN 2: XÂY DỰNG SCHEMA ĐỘNG VÀ PROMPT TEMPLATE (L33 - L59)

### Chữ ký và Vai trò (L33 - L59)
`def get_review_info_schema(aspect_list: list[str] | None = None) -> type[BaseModel]`
Vai trò: Xây dựng lớp Pydantic động tại thời gian chạy (runtime), ép kiểu các phần tử trong `aspects_positive` và `aspects_negative` chỉ được phép nằm trong danh sách 7 khía cạnh của tệp cấu hình. Khai báo `PROMPT_TEMPLATE` và ngoại lệ tùy biến `HetHanMuc`.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 33 | def get_review_info_schema(aspect_list: list[str] | None = None) -> type[BaseModel]:
 34 |     """Xây dựng schema Pydantic động bị ràng buộc theo các khía cạnh đã cấu hình."""
 35 |     if not aspect_list:
 36 |         return ReviewInfo
 37 |     AspectType = Literal[tuple(aspect_list)]
 38 |     class DynamicReviewInfo(BaseModel):
 39 |         sentiment: Literal["positive", "mixed", "negative"]
 40 |         aspects_positive: list[AspectType] = Field(default_factory=list)
 41 |         aspects_negative: list[AspectType] = Field(default_factory=list)
 42 |         language: str = Field(description='Ma ISO 639-1, vd "en", "es"; "und" neu khong xac dinh duoc')
 43 |     return DynamicReviewInfo
 44 | 
 45 | 
 46 | PROMPT_TEMPLATE = (
 47 |     "Ban la cong cu trich xuat thong tin tu danh gia ve cho o.\n"
 48 |     "Phan tich danh gia sau va dien dung schema. "
 49 |     "Chi gan khia canh THUC SU duoc nhac den;\n"
 50 |     "moi khia canh chi thuoc mot danh sach, theo y chinh cua danh gia;\n"
 51 |     'sentiment la "mixed" khi danh gia co ca phan khen va phan che, '
 52 |     'la "positive" khi chi co khen, la "negative" khi chi co che.\n\n'
 53 |     "Review: {text}"
 54 | )
 55 | 
 56 | 
 57 | class HetHanMuc(Exception):
 58 |     """Lỗi API liên tục (thường là hết hạn mức ngày): dừng cả lượt chạy."""
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L33 | `def get_review_info_schema(aspect_list: list[str] &#124; None = None) -> type[BaseModel]:` | Khai báo hàm nhận danh sách khía cạnh và trả về một lớp kế thừa từ `BaseModel`. | Cho phép tùy biến kiểu khía cạnh theo tệp YAML mà không cần sửa mã nguồn. |
| L34 | Docstring giải thích chức năng xây dựng schema Pydantic động bị ràng buộc. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |
| L35-L36 | `if not aspect_list: return ReviewInfo` | Nếu không truyền danh sách khía cạnh, trả về ngay lớp `ReviewInfo` cơ sở. | Cung cấp cơ chế dự phòng an toàn. |
| L37 | `AspectType = Literal[tuple(aspect_list)]` | Tạo kiểu dữ liệu `Literal` động từ tuple các khía cạnh đã cấu hình. | Ép Gemini bắt buộc chỉ được chọn đúng các khía cạnh này, không được chế thêm khía cạnh mới. |
| L38 | `class DynamicReviewInfo(BaseModel):` | Định nghĩa lớp Pydantic cục bộ bên trong hàm. | Tạo lớp schema riêng biệt chứa kiểu ràng buộc động. |
| L39 | `sentiment: Literal["positive", "mixed", "negative"]` | Trường sắc thái ràng buộc 3 giá trị. | Đồng nhất với schema cơ sở. |
| L40 | `aspects_positive: list[AspectType] = Field(default_factory=list)` | Danh sách khía cạnh khen bị ép kiểu theo `AspectType`. | Ngăn chặn Gemini trả về các từ ngoài danh mục như "pool" hay "wifi_free". |
| L41 | `aspects_negative: list[AspectType] = Field(default_factory=list)` | Danh sách khía cạnh chê bị ép kiểu theo `AspectType`. | Đảm bảo tính thống nhất 7 khía cạnh cho cả chiều tích cực và tiêu cực. |
| L42 | `language: str = Field(description='Ma ISO 639-1...')` | Trường mã ngôn ngữ chuẩn ISO. | Thu thập thông tin ngôn ngữ bình luận. |
| L43 | `return DynamicReviewInfo` | Trả về lớp schema động vừa tạo. | Cung cấp schema hoàn chỉnh cho bước gọi API và kiểm định JSON. |
| L46-L54 | Khai báo hằng số chuỗi `PROMPT_TEMPLATE`. | Biến `PROMPT_TEMPLATE` chứa chỉ thị hệ thống và mẫu prompt cho Gemini. | Cung cấp ngữ cảnh nghiệp vụ và các quy tắc phân loại bắt buộc cho mô hình LLM. |
| L57 | `class HetHanMuc(Exception):` | Định nghĩa lớp ngoại lệ riêng kế thừa từ `Exception`. | Giúp bắt đúng lỗi cạn kiệt hạn mức API để dừng chương trình kịp thời. |
| L58 | Docstring giải thích ngoại lệ dừng cả lượt chạy khi hết hạn mức hoặc lỗi liên tục. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |

### Phân tích Kỹ thuật Prompt Engineering trong PROMPT_TEMPLATE
- **Vai trò hệ thống (System Role)**: `"Ban la cong cu trich xuat thong tin tu danh gia ve cho o"` -> Định vị chuyên môn của AI vào lĩnh vực đánh giá bất động sản/du lịch lưu trú.
- **Ranh giới nghiệp vụ (Boundary Rules)**:
  1. `"Chi gan khia canh THUC SU duoc nhac den"` -> Ngăn chặn AI suy diễn hoặc tự bịa ra các khía cạnh không có trong văn bản (chống ảo giác - Hallucination).
  2. `"moi khia canh chi thuoc mot danh sach, theo y chinh cua danh gia"` -> Ngăn chặn việc một khía cạnh vừa bị xếp vào khen vừa bị xếp vào chê một cách tùy tiện.
  3. `"sentiment la 'mixed' khi danh gia co ca phan khen va phan che, la 'positive' khi chi co khen, la 'negative' khi chi co che"` -> Hướng dẫn phân loại rõ ràng cho trường hợp review phức hợp.

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
- **Input (`configs/porto.yaml` mục `llm.aspects`)**:
  `aspects = ["location", "cleanliness", "host", "value", "amenities", "noise", "safety"]`
- **Xử lý**: `active_schema = get_review_info_schema(aspects)` tạo `AspectType = Literal[tuple(aspects)]` và sinh `DynamicReviewInfo.model_json_schema()`.
- **Output JSON Schema gửi vào `response_format["schema"]` của Gemini**:
  ```json
  {
    "title": "DynamicReviewInfo",
    "type": "object",
    "required": ["sentiment", "language"],
    "properties": {
      "sentiment": {"type": "string", "enum": ["positive", "mixed", "negative"]},
      "aspects_positive": {"type": "array", "items": {"type": "string", "enum": ["location", "cleanliness", "host", "value", "amenities", "noise", "safety"]}},
      "aspects_negative": {"type": "array", "items": {"type": "string", "enum": ["location", "cleanliness", "host", "value", "amenities", "noise", "safety"]}},
      "language": {"type": "string"}
    }
  }
  ```

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao phải dùng `tuple(aspect_list)` trong `Literal[tuple(aspect_list)]` mà không dùng danh sách `list`?
  - *Đáp án*: Kiểu `Literal[...]` trong thư viện typing chỉ chấp nhận kiểu dữ liệu bất biến (hashable / immutable). `list` là mutable nên truyền vào sẽ bị lỗi `TypeError`, bắt buộc phải ép sang `tuple`.
- **Câu hỏi 2**: Lớp `HetHanMuc` không có thân hàm (chỉ có docstring) thì hoạt động thế nào?
  - *Đáp án*: Trong Python, khi kế thừa từ `Exception`, lớp con thừa hưởng toàn bộ cơ chế ném và bắt lỗi của ngôn ngữ mà không cần viết thêm mã lệnh. Nó đóng vai trò như một nhãn định danh lỗi đặc thù.

---

## PHẦN 3: GỌI API GEMINI VÀ CƠ CHẾ CACHE JSONL (L61 - L84)

### Chữ ký và Vai trò (L61 - L84)
- `def goi_llm(client, van_ban: str, schema=None)`: Thực hiện lời gọi mạng đến Google Gemini kèm cấu trúc JSON Schema bắt buộc.
- `def doc_cache(cache_path: Path)`: Đọc toàn bộ bộ nhớ đệm từ tệp JSONL vào một dictionary trong RAM.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 61 | def goi_llm(client, van_ban: str, schema=None):
 62 |     target_schema = schema or ReviewInfo
 63 |     tra_loi = client.interactions.create(
 64 |         model=MODEL,
 65 |         input=PROMPT_TEMPLATE.format(text=van_ban),
 66 |         response_format={
 67 |             "type": "text",
 68 |             "mime_type": "application/json",
 69 |             "schema": target_schema.model_json_schema(),
 70 |         },
 71 |         store=False,             # Máy chủ không lưu lời gọi
 72 |     )
 73 |     return tra_loi.output_text
 74 | 
 75 | 
 76 | def doc_cache(cache_path: Path):
 77 |     cache = {}
 78 |     if cache_path.exists():
 79 |         for dong in cache_path.read_text(encoding="utf-8").splitlines():
 80 |             if dong.strip():
 81 |                 d = json.loads(dong)
 82 |                 cache[d["key"]] = d["output"]
 83 |     return cache
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L61 | `def goi_llm(client, van_ban: str, schema=None):` | Khai báo hàm nhận client Gemini, nội dung văn bản và schema tùy chọn. | Đóng gói thao tác gọi API vào một hàm duy nhất để dễ quản lý. |
| L62 | `target_schema = schema or ReviewInfo` | Chọn schema truyền vào hoặc lấy lớp `ReviewInfo` mặc định. | Đảm bảo luôn có một schema để truyền cho Gemini. |
| L63 | `tra_loi = client.interactions.create(` | Gọi phương thức tạo tương tác trên đối tượng genai client. | Gửi yêu cầu tới máy chủ Google GenAI. |
| L64 | `model=MODEL,` | Chỉ định mã mô hình là `gemini-3.5-flash-lite`. | Đảm bảo gọi đúng model nhẹ và tối ưu chi phí. |
| L65 | `input=PROMPT_TEMPLATE.format(text=van_ban),` | Điền nội dung bình luận thực tế vào vị trí `{text}` của prompt template. | Tạo nội dung đầu vào hoàn chỉnh cho AI đọc. |
| L66-L70 | `response_format={"type": "text", "mime_type": "application/json", "schema": target_schema.model_json_schema()}` | Cấu hình định dạng phản hồi bắt buộc trả về JSON theo đúng cấu trúc Pydantic Schema. | Đây là kỹ thuật cốt lõi để ép Gemini trả về JSON chuẩn xác 100%, không kèm chú thích dư thừa. |
| L71 | `store=False,` | Thiết lập tùy chọn không lưu trữ lời gọi trên hệ thống Google. | Đảm bảo quyền riêng tư và bảo mật dữ liệu khách hàng. |
| L72 | `)` | Đóng lời gọi hàm create. | Hoàn tất cú pháp gọi API. |
| L73 | `return tra_loi.output_text` | Trả về chuỗi văn bản JSON do Gemini sinh ra. | Cung cấp chuỗi JSON cho bước kiểm định và ghi cache. |
| L76 | `def doc_cache(cache_path: Path):` | Khai báo hàm nhận đường dẫn tệp cache và trả về dictionary. | Phục vụ việc tải lại các kết quả đã từng chạy trước đó. |
| L77 | `cache = {}` | Khởi tạo dictionary rỗng để chứa dữ liệu cache. | Biến lưu trữ kết quả cache trong RAM để tra cứu tức thì với độ phức tạp O(1). |
| L78 | `if cache_path.exists():` | Kiểm tra nếu tệp cache đã tồn tại trên ổ đĩa. | Tránh lỗi `FileNotFoundError` khi chạy hệ thống lần đầu tiên. |
| L79 | `for dong in cache_path.read_text(encoding="utf-8").splitlines():` | Đọc toàn bộ nội dung tệp cache và tách thành từng dòng. | Xử lý tệp theo định dạng chuỗi độc lập từng dòng. |
| L80 | `if dong.strip():` | Kiểm tra nếu dòng không bị rỗng (tránh dòng trắng ở cuối tệp). | Ngăn ngừa lỗi khi parse JSON dòng trống. |
| L81 | `d = json.loads(dong)` | Phân giải dòng văn bản thành đối tượng dictionary Python. | Chuyển dòng JSONL về dạng dict có 2 key: `key` và `output`. |
| L82 | `cache[d["key"]] = d["output"]` | Lưu chuỗi kết quả vào từ điển với khóa là key định danh. | Nhân bản toàn bộ cache trên đĩa vào bộ nhớ RAM. |
| L83 | `return cache` | Trả về dictionary cache hoàn chỉnh. | Cung cấp dữ liệu tra cứu cho hàm `trich_xuat`. |

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao lại lưu cache dưới định dạng `.jsonl` (JSON Lines) mà không phải `.json` thông thường?
  - *Đáp án*: Tệp `.json` thông thường yêu cầu phải bọc toàn bộ trong một mảng `[...]`. Mỗi khi có dòng mới phải đọc hết cả tệp, thêm vào mảng và ghi lại toàn bộ, rất chậm và dễ bị hỏng tệp nếu chương trình bị tắt đột ngột. Tệp `.jsonl` cho phép mở tệp ở chế độ `"a"` (append) và ghi thêm 1 dòng duy nhất cực kỳ an toàn và tiết kiệm tài nguyên.
- **Câu hỏi 2**: Nếu `target_schema.model_json_schema()` sinh ra schema thì Gemini làm thế nào để hiểu?
  - *Đáp án*: Google GenAI hỗ trợ tính năng Constrained Decoding (giải mã ràng buộc) ở mức engine. Khi nhận JSON Schema, mô hình chỉ cho phép sinh các token khớp với cấu trúc đó, loại bỏ hoàn toàn rủi ro sinh sai cú pháp JSON.

---

## PHẦN 4: HÀM ĐIỀU PHỐI TRÍCH XUẤT VÀ RETRY BACKOFF (L86 - L113)

### Chữ ký và Vai trò (L86 - L113)
`def trich_xuat(client, cache, van_ban: str, schema=None, cache_path: Path | None = None)`
Vai trò: Kiểm tra bộ nhớ đệm (cache hit/miss), thực hiện tối đa 2 lần thử (retries) với thuật toán Exponential Backoff nếu gặp sự cố mạng, xử lý lỗi 429 HetHanMuc, ghi tức thì vào tệp cache JSONL và kiểm định chuỗi kết quả qua Pydantic.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
 86 | def trich_xuat(client, cache, van_ban: str, schema=None, cache_path: Path | None = None):
 87 |     target_schema = schema or ReviewInfo
 88 |     khoa_cache = f"{MODEL}|{van_ban}"
 89 |     if khoa_cache not in cache:           # Chỉ gọi khi chưa có trong cache
 90 |         if client is None:                # Tham số --skip-llm hoặc thiếu khóa API
 91 |             return None
 92 |         for lan in range(2):              # Gọi tối đa 2 lần
 93 |             try:
 94 |                 chuoi_json = goi_llm(client, van_ban, schema=target_schema)
 95 |                 break
 96 |             except Exception as loi:      
 97 |                 print(f"Loi API (lan {lan + 1}): {loi}")
 98 |                 if getattr(loi, "status_code", None) == 429:   # Hết hạn mức: thử lại vô ích
 99 |                     raise HetHanMuc
100 |                 time.sleep(4 * 2 ** lan)  
101 |         else:
102 |             raise HetHanMuc               # Cả 2 lần đều lỗi: dừng
103 |         cache[khoa_cache] = chuoi_json
104 |         if cache_path:
105 |             with cache_path.open("a", encoding="utf-8") as f:
106 |                 f.write(json.dumps({"key": khoa_cache, "output": chuoi_json},
107 |                                    ensure_ascii=False) + "\n")
108 |         time.sleep(NGHI)                  # Giữ tần suất dưới 15 lời gọi/phút
109 |     try:
110 |         return target_schema.model_validate_json(cache[khoa_cache])
111 |     except ValidationError:
112 |         return None                       # Sai schema: bỏ qua
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L86 | `def trich_xuat(client, cache, van_ban: str, schema=None, cache_path: Path &#124; None = None):` | Khai báo hàm điều phối trích xuất cho một đoạn bình luận. | Giao diện xử lý trung tâm cho từng dòng dữ liệu. |
| L87 | `target_schema = schema or ReviewInfo` | Xác định schema mục tiêu. | Đảm bảo luôn có schema hợp lệ để kiểm định. |
| L88 | `khoa_cache = f"{MODEL}&#124;{van_ban}"` | Tạo khóa cache bằng cách ghép tên mô hình và nội dung văn bản bằng dấu gạch đứng `&#124;`. | Ngăn chặn việc dùng nhầm cache cũ nếu sau này đổi sang mô hình khác. |
| L89 | `if khoa_cache not in cache:` | Kiểm tra nếu khóa chưa có trong bộ nhớ đệm (Cache Miss). | Chỉ tốn chi phí và thời gian gọi API khi đó là văn bản mới hoàn toàn. |
| L90-L91 | `if client is None: return None` | Nếu không có client (do truyền `--skip-llm` hoặc không có API key), lập tức trả về `None`. | Cho phép chạy chế độ kiểm thử offline bằng cache mà không báo lỗi mạng. |
| L92 | `for lan in range(2):` | Vòng lặp thử lại tối đa 2 lần (lần 0 và lần 1). | Tránh việc thất bại ngay lập tức nếu chỉ bị gián đoạn mạng thoáng qua. |
| L93 | `try:` | Bắt đầu khối xử lý ngoại lệ cho lời gọi API. | Ngăn ngừa ứng dụng bị crash khi gọi API thất bại. |
| L94 | `chuoi_json = goi_llm(client, van_ban, schema=target_schema)` | Gọi hàm thực thi API Gemini. | Nhận về chuỗi JSON kết quả từ mô hình. |
| L95 | `break` | Thoát khỏi vòng lặp retry nếu gọi API thành công. | Không gọi thử lại khi đã có kết quả. |
| L96 | `except Exception as loi:` | Bắt mọi ngoại lệ phát sinh trong quá trình gọi API. | Xử lý phân loại các dạng lỗi khác nhau. |
| L97 | `print(f"Loi API (lan {lan + 1}): {loi}")` | In thông báo lỗi chi tiết ra màn hình console. | Giúp người vận hành biết được mã lỗi và số lần thử. |
| L98-L99 | `if getattr(loi, "status_code", None) == 429: raise HetHanMuc` | Nếu mã lỗi HTTP là 429 (Too Many Requests / Quota Exceeded), ném ngay ngoại lệ `HetHanMuc`. | Khi đã hết quota ngày thì thử lại chỉ thêm lãng phí thời gian; cần dừng ngay toàn bộ hệ thống. |
| L100 | `time.sleep(4 * 2 ** lan)` | Thuật toán lùi theo cấp số nhân: lần 0 nghỉ 4s ($4 \times 2^0$), lần 1 nghỉ 8s ($4 \times 2^1$). | Giúp hệ thống của Google giảm tải trước khi tiếp nhận lượt thử tiếp theo. |
| L101-L102 | `else: raise HetHanMuc` | Khối `else` của vòng lặp `for`: chạy khi đã thử cả 2 lần mà không `break`. | Báo hiệu hệ thống gặp lỗi nghiêm trọng kéo dài và cần dừng lại. |
| L103 | `cache[khoa_cache] = chuoi_json` | Cập nhật ngay kết quả vừa nhận vào bộ nhớ cache RAM. | Giúp các dòng dữ liệu phía sau có thể tái sử dụng nếu gặp câu giống hệt. |
| L104-L107 | `if cache_path: with cache_path.open("a", encoding="utf-8") as f: ...` | Mở tệp cache ở chế độ ghi nối tiếp (`"a"`) và ghi thêm một dòng JSONL chứa key và output. | Lưu tức thì kết quả xuống đĩa; nếu chương trình dừng đột ngột thì các dòng trước đó không bị mất. |
| L108 | `time.sleep(NGHI)` | Nghỉ 4 giây trước khi kết thúc hàm. | Duy trì tần suất dưới 15 request/phút cho lời gọi tiếp theo. |
| L109 | `try:` | Bắt đầu khối kiểm định dữ liệu JSON. | Ngăn chặn lỗi crash nếu JSON bị sai cấu trúc. |
| L110 | `return target_schema.model_validate_json(cache[khoa_cache])` | Parse và ép chuỗi JSON vào lớp Pydantic, trả về đối tượng hợp lệ. | Chuyển đổi JSON thành Object Python có các thuộc tính như `.sentiment`, `.aspects_positive`. |
| L111-L112 | `except ValidationError: return None` | Nếu dữ liệu trả về không khớp với schema Pydantic, bỏ qua và trả về `None`. | Bảo vệ hệ thống không bị nạp dữ liệu rác vào bảng kết quả cuối cùng. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
Lấy 2 dòng thật từ `data/processed/2026-06-23/reviews.csv` + `data/processed/llm_cache.jsonl` (1.000 entries) và 1 trường hợp biên `(giả định)`:

1. **Mẫu thật 1 (`positive`, `listing_id=1306890`, `review_id=10297635`)**:
   - *Input `comments`*: `"Absolutely beautiful apartment right in the center of Porto! Lovely and clean and recently renovated: the perfect place to stay! I'd highly recommend it."`
   - *Tra cứu `doc_cache` với `khoa_cache = "gemini-3.5-flash-lite|Absolutely beautiful apartment..."` -> Cache Hit, giá trị `output` nguyên văn trong `llm_cache.jsonl`*:
     `{"sentiment": "positive", "aspects_positive": ["location", "cleanliness", "amenities"], "aspects_negative": [], "language": "en"}`
   - *Validate (`DynamicReviewInfo.model_validate_json`)* -> hợp lệ -> dòng trong `llm_results.csv`:
     `1306890, 10297635, ..., positive, "location; cleanliness; amenities", "", en`

2. **Mẫu thật 2 (`mixed`, `listing_id=13694428`, `review_id=98163780`)**:
   - *Input `comments`*: `"Room was extremely clean. However, traffic noise was significant and it was pretty far from the metro station. If that doesn't bother you and the price is right, I would recommend it!"`
   - *Entry nguyên văn trong `llm_cache.jsonl`*:
     `{"key": "gemini-3.5-flash-lite|Room was extremely clean. However, traffic noise was significant and it was pretty far from the metro station. If that doesn't bother you and the price is right, I would recommend it!", "output": "{"sentiment": "mixed", "aspects_positive": ["cleanliness", "value"], "aspects_negative": ["noise", "location"], "language": "en"}"}`
   - *Output trong `llm_results.csv`*:
     `13694428, 98163780, ..., mixed, "cleanliness; value", "noise; location", en`
   *(Ghi chú đối chứng: cùng câu này `baseline.py` bị chấm nhầm mệnh đề `However...` thành `positive` và xếp `noise; location` vào `aspects_positive` vì từ `"significant"`/`"pretty"`, còn LLM nhận diện đúng `mixed` và tách đúng 2 khía cạnh khen / 2 khía cạnh chê).*

3. **Trường hợp biên `(giả định)`**:
   - *Input rỗng / dấu chấm (`text_str = "."`)*: nhánh `L183-185` bỏ qua `trich_xuat`, không gọi API và không ghi cache, gán thẳng `(lid, rid, ".", "mixed", "", "", "und")`.
   - *Lỗi HTTP `429` khi gọi API*: `getattr(loi, "status_code", None) == 429` ở `L98-99` ném ngay `HetHanMuc` không ngủ backoff, vòng `main()` bắt lỗi `break` và vẫn lưu toàn bộ các dòng đã hoàn tất trước đó ra `llm_results.csv`.

### Ví dụ Dry-run Mini (giả định) (Trước -> Sau)
Giả sử tập dữ liệu có 2 dòng cần trích xuất thông qua `trich_xuat`:
- **Dòng 1**: `"The apartment was extremely clean and peaceful, but a bit expensive."`
  - *Trước*: Chưa có trong cache. Client gọi Gemini API.
  - *Gemini trả về chuỗi JSON*:
    `{"sentiment": "mixed", "aspects_positive": ["cleanliness", "noise"], "aspects_negative": ["value"], "language": "en"}`
  - *Xử lý*: Ghi vào `llm_cache.jsonl` -> kiểm định qua `target_schema.model_validate_json(...)` -> thành công.
  - *Sau*: Trả về đối tượng `DynamicReviewInfo(sentiment='mixed', aspects_positive=['cleanliness', 'noise'], aspects_negative=['value'], language='en')`.
- **Dòng 2**: `"Everything was great and the host was very responsive."`
  - *Trước*: Chưa có trong cache. Client gọi Gemini API.
  - *Gemini trả về chuỗi JSON*:
    `{"sentiment": "positive", "aspects_positive": ["host"], "aspects_negative": [], "language": "en"}`
  - *Xử lý*: Ghi vào `llm_cache.jsonl` -> kiểm định Pydantic hợp lệ.
  - *Sau*: Trả về đối tượng `DynamicReviewInfo(sentiment='positive', aspects_positive=['host'], aspects_negative=[], language='en')`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao khối `else` ở L101-L102 lại nằm thẳng hàng với `for lan in range(2):` mà không phải `if`?
  - *Đáp án*: Đây là cú pháp `for...else` đặc thù của Python. Khối `else` chỉ được kích hoạt khi vòng lặp `for` đã duyệt hết toàn bộ các phần tử mà không gặp lệnh `break`. Điều này có nghĩa cả 2 lần thử đều thất bại nên chương trình phải ném ra ngoại lệ `HetHanMuc`.
- **Câu hỏi 2**: Nếu người dùng ngắt điện máy tính khi đang chạy tới review số 500 thì điều gì xảy ra?
  - *Đáp án*: Nhờ có cơ chế ghi tệp `"a"` (append) tức thì tại L105, 499 review trước đó đã được lưu trọn vẹn trong `llm_cache.jsonl`. Khi người dùng bật máy và chạy lại, hàm `doc_cache` sẽ nạp toàn bộ 499 kết quả đó và hệ thống chỉ cần gọi API từ review số 500 trở đi, không tốn tiền gọi lại từ đầu.

---

## PHẦN 5: HÀM MAIN VÀ QUY TRÌNH XỬ LÝ 1.000 ĐÁNH GIÁ (L115 - L209)

### Chữ ký và Vai trò (L115 - L209)
`def main()` và khối `if __name__ == "__main__": main()`
Vai trò: Điều phối toàn bộ quy trình đọc tham số dòng lệnh, nạp cấu hình, lọc tập mẫu 1.000 đánh giá đánh dấu cột `Mẫu LLM`, kết nối Google GenAI client, lặp qua từng bình luận để trích xuất qua cache/API, và xuất bảng tổng hợp ra `data/processed/llm_results.csv`.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
115 | def main():
116 |     ap = argparse.ArgumentParser(description="LLM Sentiment and Aspect Extraction")
117 |     ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Duong dan file cau hinh YAML")
118 |     ap.add_argument("--assignment-reviews", type=Path, default=None, help="Duong dan file assignment reviews CSV")
119 |     ap.add_argument("--reviews-csv", type=Path, default=None, help="Duong dan file processed reviews CSV")
120 |     ap.add_argument("--cache", type=Path, default=None, help="Duong dan file LLM cache jsonl")
121 |     ap.add_argument("--output", type=Path, default=None, help="Duong dan file ket qua xuat ra CSV")
122 |     ap.add_argument("--skip-llm", action="store_true", help="chi doc cache, khong goi API")
123 |     ap.add_argument("--limit", type=int, default=None, help="so request API toi da muon goi")
124 |     a = ap.parse_args()
125 | 
126 |     config = yaml.safe_load(a.config.read_text(encoding="utf-8"))
127 |     snapshots = [str(s) for s in config.get("snapshots", [])]
128 |     primary_snapshot = str(config.get("primary_snapshot",
129 |                            config.get("kpi", {}).get("primary_price_snapshot",
130 |                            snapshots[-1] if snapshots else "2026-06-23")))
131 |     aspects = config.get("llm", {}).get("aspects", DEFAULT_ASPECTS)
132 |     active_schema = get_review_info_schema(aspects)
133 | 
134 |     reviews_csv = a.reviews_csv or (PROJECT_ROOT / "data" / "processed" / primary_snapshot / "reviews.csv")
135 |     cache_path = a.cache or (PROJECT_ROOT / config.get("llm", {}).get("cache", "data/processed/llm_cache.jsonl"))
136 |     out_csv = a.output or (PROJECT_ROOT / "data" / "processed" / "llm_results.csv")
137 |     cache_path.parent.mkdir(parents=True, exist_ok=True)
138 |     out_csv.parent.mkdir(parents=True, exist_ok=True)
139 | 
140 |     # 1. Lọc các dòng đánh dấu x, đối chiếu sang bảng đánh giá gốc
141 |     if a.assignment_reviews:
142 |         nhan_csv = a.assignment_reviews.resolve()
143 |         nhan = pd.read_csv(nhan_csv, encoding="utf-8-sig")
144 |         code_col = "Mã dữ liệu" if "Mã dữ liệu" in nhan.columns else ("datacode" if "datacode" in nhan.columns else None)
145 |         if code_col:
146 |             datacode = config.get("datacode") or config.get("dataset_id")
147 |             city = str(config.get("city", "porto")).strip().lower()
148 |             if datacode and datacode in nhan[code_col].values:
149 |                 nhan = nhan[nhan[code_col] == datacode]
150 |             else:
151 |                 nhan = nhan[nhan[code_col].astype(str).str.lower().str.contains(city)]
152 |     else:
153 |         try:
154 |             from src.qa import load_assignment_reviews
155 |             nhan = load_assignment_reviews(config, PROJECT_ROOT)
156 |         except Exception:
157 |             nhan = pd.read_csv(PROJECT_ROOT / "configs/assignments/porto_reviews.csv", encoding="utf-8-sig")
158 | 
159 |     sample_col = next((c for c in nhan.columns if c.strip().lower() in ["mẫu llm", "mau llm", "llm_sample", "sample"]), None)
160 |     if sample_col:
161 |         chon = nhan[nhan[sample_col].astype(str).str.strip().str.lower().isin(["x", "1", "true"])]
162 |     else:
163 |         chon = nhan
164 | 
165 |     rv = pd.read_csv(reviews_csv, usecols=["listing_id", "id", "comments"]).rename(columns={"id": "review_id"})
166 |     df = chon[["listing_id", "review_id"]].merge(rv, on=["listing_id", "review_id"])
167 | 
168 |     # 2. Gọi LLM
169 |     API_KEY = os.environ.get("GEMINI_API_KEY")
170 |     CO_KHOA = bool(API_KEY) and not a.skip_llm
171 |     if CO_KHOA:
172 |         from google import genai
173 |         client = genai.Client(api_key=API_KEY, http_options={"timeout": 45000, "retry_options": {"attempts": 1, "http_status_codes": [503]},})
174 |     else:
175 |         client = None
176 |         print("Khong goi API: chi dung cache.")
177 | 
178 |     LLM_CACHE = doc_cache(cache_path)
179 |     so_lan_goi = 0
180 |     hang = []
181 |     for lid, rid, van_ban in zip(df["listing_id"], df["review_id"], df["comments"]):
182 |         text_str = str(van_ban).strip() if pd.notna(van_ban) else ""
183 |         if text_str in ("", "."):             # Không có nội dung: khỏi gọi API
184 |             hang.append((lid, rid, van_ban, "mixed", "", "", "und"))
185 |             continue
186 |         co_trong_cache = f"{MODEL}|{text_str}" in LLM_CACHE
187 |         if not co_trong_cache:
188 |             if a.limit is not None and so_lan_goi >= a.limit:
189 |                 print(f"Da goi du {a.limit}")
190 |                 break
191 |             so_lan_goi += 1
192 |         try:
193 |             r = trich_xuat(client, LLM_CACHE, text_str, schema=active_schema, cache_path=cache_path)
194 |         except HetHanMuc:
195 |             print("API loi lien tuc. Dung; chay lai sau de tiep tuc tu cache.")
196 |             break
197 |         if r is None:
198 |             continue
199 |         hang.append((lid, rid, van_ban, r.sentiment, SEP.join(r.aspects_positive),
200 |                      SEP.join(r.aspects_negative), r.language))
201 | 
202 |     kq = pd.DataFrame(hang, columns=["listing_id", "review_id", "comments", "sentiment",
203 |                                      "aspects_positive", "aspects_negative", "language"])
204 |     kq.to_csv(out_csv, index=False)
205 |     print(f"Hop le: {len(kq)} / {len(df)} -> {out_csv}")
206 | 
207 | 
208 | if __name__ == "__main__":
209 |     main()
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L115 | `def main():` | Định nghĩa hàm thực thi chính của module LLM. | Tổ chức mã nguồn khoa học, rõ ràng. |
| L116 | `ap = argparse.ArgumentParser(description="LLM Sentiment and Aspect Extraction")` | Khởi tạo bộ đọc tham số dòng lệnh. | Cho phép người dùng truyền các tùy chọn khi gọi script. |
| L117-L123 | Khai báo các cờ: `--config`, `--assignment-reviews`, `--reviews-csv`, `--cache`, `--output`, `--skip-llm`, `--limit`. | Biến `ap` chứa định nghĩa các tham số dòng lệnh. | Cung cấp khả năng tùy biến đường dẫn và chế độ chạy (kiểm thử không gọi API, giới hạn số request). |
| L124 | `a = ap.parse_args()` | Phân giải tham số dòng lệnh vào biến `a`. | Thu nhận các giá trị người dùng truyền vào. |
| L126 | `config = yaml.safe_load(a.config.read_text(encoding="utf-8"))` | Đọc và parse nội dung YAML thành dict. | Lấy toàn bộ tham số hệ thống vào biến `config`. |
| L127 | `snapshots = [str(s) for s in config.get("snapshots", [])]` | Lấy danh sách 4 snapshot. | Chuẩn bị xác định mốc snapshot chính. |
| L128-L130 | `primary_snapshot = str(config.get("primary_snapshot", ...))` | Xác định snapshot chính (ưu tiên lấy `primary_snapshot`, nếu không có thì lấy snapshot cuối cùng hoặc "2026-06-23"). | Đồng nhất mốc dữ liệu đánh giá với module baseline và qa. |
| L131 | `aspects = config.get("llm", {}).get("aspects", DEFAULT_ASPECTS)` | Lấy danh sách khía cạnh từ YAML mục `llm.aspects`. | Đọc 7 khía cạnh quản lý lưu trú của Porto. |
| L132 | `active_schema = get_review_info_schema(aspects)` | Xây dựng lớp Pydantic schema động dựa trên 7 khía cạnh vừa đọc. | Đảm bảo mô hình chỉ phân loại đúng 7 khía cạnh của Porto. |
| L134-L136 | Xác định các đường dẫn `reviews_csv`, `cache_path`, `out_csv`. | Các biến đường dẫn trỏ tới đúng các tệp trên ổ đĩa. | Đảm bảo đường dẫn đồng bộ và cho phép ghi đè bằng tham số dòng lệnh. |
| L137-L138 | `cache_path.parent.mkdir(parents=True, exist_ok=True); out_csv.parent.mkdir(...)` | Tự động tạo thư mục cha cho cache và tệp xuất nếu chưa có trên ổ đĩa. | Tránh lỗi `FileNotFoundError` khi hệ thống chưa có sẵn thư mục `data/processed`. |
| L141-L152 | Xử lý đọc tệp đánh giá được giao từ cờ `--assignment-reviews`, lọc theo `datacode` hoặc `city`. | Biến `nhan` chứa các dòng đánh giá thuộc phạm vi Porto. | Đảm bảo chỉ trích xuất đánh giá được phân công cho nhóm Porto. |
| L153-L158 | Trường hợp không có cờ: nạp qua `src.qa.load_assignment_reviews`, nếu thất bại đọc mặc định `configs/assignments/porto_reviews.csv`. | Biến `nhan` được nạp tự động an toàn. | Kiến trúc module hóa có cơ chế dự phòng mềm dẻo. |
| L159 | `sample_col = next((c for c in nhan.columns if c.strip().lower() in ["mẫu llm", "mau llm", "llm_sample", "sample"]), None)` | Tìm cột đánh dấu mẫu chạy LLM trong các biến thể tên cột khác nhau. | Nhận diện linh hoạt tên cột bất kể viết hoa, viết thường hay có dấu tiếng Việt. |
| L160-L163 | `if sample_col: chon = nhan[nhan[sample_col].astype(str).str.strip().str.lower().isin(["x", "1", "true"])] else: chon = nhan` | Lọc lấy đúng các dòng được đánh dấu "x", "1" hoặc "true" (1.000 dòng từ 5.000 dòng `porto_reviews.csv`; lưu ý `llm.py` lọc theo cột này chứ không đọc `llm.sample_size` trong YAML). | Tránh việc gọi API cho toàn bộ 5.000 review gây tốn chi phí và tràn hạn mức. |
| L165 | `rv = pd.read_csv(reviews_csv, usecols=["listing_id", "id", "comments"]).rename(columns={"id": "review_id"})` | Đọc tệp reviews gốc với đúng 3 cột cần thiết và đổi tên `id` thành `review_id`. | Tối ưu bộ nhớ RAM và chuẩn hóa khóa ghép. |
| L166 | `df = chon[["listing_id", "review_id"]].merge(rv, on=["listing_id", "review_id"])` | Ghép 1.000 mẫu được chọn với bảng nội dung reviews để lấy cột văn bản `comments`. | Thu được bảng gồm đầy đủ ID căn hộ, ID review và văn bản bình luận. |
| L169 | `API_KEY = os.environ.get("GEMINI_API_KEY")` | Lấy khóa API Gemini từ biến môi trường hệ thống. | Tránh để lộ khóa bí mật trong mã nguồn. |
| L170 | `CO_KHOA = bool(API_KEY) and not a.skip_llm` | Xác định có gọi API hay không: phải có khóa API và không bật cờ `--skip-llm`. | Kiểm soát chế độ chạy online/offline. |
| L171-L173 | Nếu `CO_KHOA`: Khởi tạo `genai.Client(api_key=API_KEY, http_options={"timeout": 45000, "retry_options": {"attempts": 1, "http_status_codes": [503]}})` | Biến `client` chứa đối tượng kết nối SDK chính thức của Google. | Cấu hình timeout 45 giây và đặt `attempts: 1` (không retry ngầm ở tầng HTTP cho 503 để nhường kiểm soát retry/backoff cho hàm `trich_xuat`). |
| L174-L176 | Nếu không có khóa: gán `client = None` và in thông báo chỉ dùng cache. | `client` mang giá trị `None`. | Chuyển sang chế độ đọc cache thuần túy. |
| L178 | `LLM_CACHE = doc_cache(cache_path)` | Nạp toàn bộ cache hiện có từ tệp jsonl vào từ điển `LLM_CACHE`. | Sẵn sàng cho việc tra cứu cache siêu tốc. |
| L179 | `so_lan_goi = 0` | Khởi tạo biến đếm số lượng request API đã gọi trong lượt chạy này. | Kiểm soát hạn mức gọi theo cờ `--limit`. |
| L180 | `hang = []` | Khởi tạo danh sách chứa các tuple kết quả cuối cùng. | Tích lũy các dòng kết quả trước khi tạo DataFrame. |
| L181 | `for lid, rid, van_ban in zip(df["listing_id"], df["review_id"], df["comments"]):` | Duyệt đồng thời qua 3 cột của DataFrame bằng hàm `zip`. | Tối ưu tốc độ lặp, nhanh hơn nhiều so với `iterrows()`. |
| L182 | `text_str = str(van_ban).strip() if pd.notna(van_ban) else ""` | Chuẩn hóa nội dung review thành chuỗi sạch, loại bỏ NaN. | Xử lý các dòng dữ liệu thiếu một cách an toàn. |
| L183-L185 | `if text_str in ("", "."): hang.append((lid, rid, van_ban, "mixed", "", "", "und")); continue` | Nếu review rỗng hoặc chỉ có dấu chấm, gán mặc định "mixed", không có khía cạnh và mã "und", rồi bỏ qua. | Tiết kiệm lời gọi API cho các bình luận không có thông tin thực tế. |
| L186 | `co_trong_cache = f"{MODEL}&#124;{text_str}" in LLM_CACHE` | Kiểm tra khóa cache `f"{MODEL}|{van_ban}"` (với `text_str` đã `.strip()`) đã có trong `llm_cache.jsonl` (1.000 entries) chưa. | Xác định xem có cần tính vào giới hạn gọi API hay không. |
| L187-L191 | Nếu chưa có trong cache: kiểm tra cờ `--limit`. Nếu đã đủ thì dừng vòng lặp, ngược lại tăng `so_lan_goi += 1`. | Biến `so_lan_goi` tăng thêm 1. | Đảm bảo không vượt quá giới hạn yêu cầu của người dùng. |
| L192-L196 | Gọi hàm `trich_xuat(...)` trong khối `try...except HetHanMuc`. Nếu hết hạn mức, in thông báo và dừng vòng lặp `break`. | Tránh chương trình bị crash đột ngột; lưu giữ những gì đã làm được để chạy tiếp sau. | Cơ chế dừng an toàn (Graceful Degradation). |
| L197-L198 | `if r is None: continue` | Nếu kết quả trả về là `None` (do sai schema hoặc thiếu key), bỏ qua dòng này. | Đảm bảo chỉ xuất các dòng dữ liệu hợp lệ. |
| L199-L200 | Ghép nối các khía cạnh bằng dấu phân cách `SEP` (`; `) và thêm tuple vào danh sách `hang`. | Thêm 1 dòng kết quả gồm 7 phần tử vào danh sách `hang`. | Đồng nhất cấu trúc dòng dữ liệu kết quả. |
| L202-L203 | `kq = pd.DataFrame(hang, columns=["listing_id", "review_id", "comments", "sentiment", "aspects_positive", "aspects_negative", "language"])` | Tạo bảng DataFrame từ danh sách các dòng hợp lệ. | Chuyển dữ liệu thành bảng có tên cột chuẩn xác. |
| L204 | `kq.to_csv(out_csv, index=False)` | Ghi toàn bộ bảng kết quả (1.000 dòng, 7 cột; thực tế `positive=837, mixed=161, negative=2, en=1000`) ra tệp CSV mà không có cột index. | Lưu tệp kết quả cuối cùng xuống ổ đĩa. |
| L205 | `print(f"Hop le: {len(kq)} / {len(df)} -> {out_csv}")` | In báo cáo số dòng hợp lệ trên tổng số dòng cần xử lý và đường dẫn tệp xuất. | Báo cáo tiến độ cho người dùng hoặc pipeline. |
| L208-L209 | `if __name__ == "__main__": main()` | Điểm vào tiêu chuẩn khi chạy trực tiếp tệp script. | Ngăn ngừa chạy mã tự động khi tệp bị import bởi module khác. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
- **Input 1 (`configs/assignments/porto_reviews.csv`, 5.000 dòng)**:
  - Dòng `(review_id=941771, listing_id=264087, Mẫu LLM=NaN, Nhãn tay=NaN)` -> bị loại.
  - Dòng `(review_id=9135962, listing_id=1284759, Mẫu LLM='x', Nhãn tay='x')` và `(4973114, 1179009, 'x', NaN)` -> được giữ lại.
  - Tổng cộng `chon` có đúng **`1.000` dòng** có `Mẫu LLM == 'x'` (4.000 dòng `NaN` bị bỏ).
- **Xử lý**: `chon[["listing_id", "review_id"]].merge(rv, ...)` lấy `comments` từ `2026-06-23/reviews.csv`, tra `LLM_CACHE` (1.000 key) hoặc gọi API, ghép `aspects_*` bằng `"; "`.
- **Output (`data/processed/llm_results.csv`, 1.000 dòng x 7 cột)**:
  `Hop le: 1000 / 1000 -> .../data/processed/llm_results.csv`; phân bố thực tế: `positive = 837`, `mixed = 161`, `negative = 2`; `language = {'en': 1000}`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao ở L181 lại sử dụng `zip(df[...], df[...], df[...])` thay vì dùng `df.iterrows()`?
  - *Đáp án*: `df.iterrows()` trong Pandas tạo ra một đối tượng `pd.Series` cho từng dòng dữ liệu, gây chậm hiệu năng và tốn bộ nhớ RAM rất lớn. Sử dụng `zip()` trên các cột dưới dạng mảng NumPy chạy nhanh hơn gấp 10 đến 50 lần.
- **Câu hỏi 2**: Cờ `--skip-llm` được dùng trong trường hợp nào khi bảo vệ vấn đáp?
  - *Đáp án*: Khi mang đi trình chiếu hoặc chấm vấn đáp ở nơi không có kết nối Internet hoặc không muốn tiêu tốn hạn mức API, sinh viên chỉ cần sao chép tệp `llm_cache.jsonl` đã chạy sẵn vào thư mục dữ liệu và bật cờ `--skip-llm`. Chương trình sẽ đọc toàn bộ kết quả từ cache và xuất ra CSV ngay lập tức mà không cần gửi bất kỳ request mạng nào.
