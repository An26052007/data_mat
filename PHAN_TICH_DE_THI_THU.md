# PHÂN TÍCH ĐỀ THI THỬ VẤN ĐÁP & BẢN ĐỒ ÔN TẬP THỰC CHIẾN (NHÓM 02 - PORTO)

> **Tài liệu đối chiếu:** [DE_THI_THU_VAN_DAP.md](DE_THI_THU_VAN_DAP.md) (xuất nguyên văn từ [DE_THI_THU_VAN_DAP.pdf](DE_THI_THU_VAN_DAP.pdf))  
> **Phạm vi dự án thật:** Inside Airbnb **Porto** (`DSE2049-C06-G02-porto`, đơn vị tiền tệ `EUR`, 4 mốc `2025-09-21`, `2025-12-25`, `2026-03-26`, `2026-06-23`, `primary_snapshot = "2026-06-23"`, mẫu cố định `1.000` chỗ ở `A01`-`A08`, `365.000` dòng lịch/mốc, `5.000` đánh giá gồm `1.000` `Mẫu LLM` và `100` `Nhãn tay`).

---

## 1. TỔNG QUAN CẤU TRÚC ĐỀ THI & CÁCH CHẤM ĐIỂM

### 1.1. Luật chơi & Hình thức vấn đáp
- **Thời gian & hình thức:** **90 giây mỗi câu**, trả lời thành tiếng, **không xem tài liệu**.
- **Nhóm giả định trong đề mẫu vs Nhóm 02 thực tế:**
  - Đề mẫu giả định thành phố X (giá `USD`, mốc cuối `15/06/2026`, `1.000` chỗ ở `A01`-`A08`, `5.000` đánh giá) với 4 vai A (tải & chạy quy trình), B (QA & chỉ số giá), C (LLM & nhãn tay), D (hình, bảng, báo cáo).
  - Thi thật hỏi trực tiếp trên **sản phẩm Porto của Nhóm 02** (5 thành viên thực tế phân theo 4 cụm chuyên môn trong [00_PHAN_VAI_VAN_DAP.md](00_PHAN_VAI_VAN_DAP.md): **Lê Khoa Vũ** - Pipeline & QA; **Lê Anh Đức** - Baseline/LLM/Evaluate & **Lê Thảo Nguyên** - Extract 100 reviews/Docs/Reproducibility; **Bùi Hoàng An** - KPI Engine; **Cao Thành Vinh** - Visualization 12 biểu đồ).

### 1.2. Thang chấm 4 mức lũy tiến (nguyên tắc sống còn)
> **"Mức cao chỉ được tính khi các mức dưới cũng đúng. Chưa nhớ chi tiết thì cứ nói bạn sẽ kiểm tra bằng cách nào."**

| Mức | Tiêu chí chấm | Phân bổ thời gian gợi ý (90s) | Lưu ý thực chiến |
| :---: | :--- | :---: | :--- |
| **1** | Trả lời đúng điều được hỏi | 15-20s | Chốt thẳng đáp án ngay câu đầu tiên, không mở bài dài dòng. |
| **2** | Giải thích được vì sao | 20-25s | Nêu bản chất nghiệp vụ / thống kê / kiến trúc (vì sao phải làm vậy). |
| **3** | Dẫn số liệu, hình, quyết định hoặc code của nhóm | 25s | Đọc tên file, tên hàm, dòng code hoặc con số thật của Porto (`118.41 EUR`, `29` rule, `0.9400`, `0.011`). |
| **4** | Nêu giới hạn, hệ quả nếu làm khác, cách kiểm tra hay cách sửa | 20-25s | Nếu quên chi tiết dòng/số, nói rõ **cách kiểm tra** (`qa_report.csv`, `print_summary_report`, `load_data`, `git` / `--dry-run`) để vẫn giữ được điểm Mức 4. |

### 1.3. Năm dạng câu hỏi chuẩn & Trọng số kiến thức theo các chặng `00`-`09`

| Câu | Dạng câu hỏi | Trọng tâm kiểm tra | Chặng liên quan nhiều nhất (`docs_van_dap/`) |
| :--- | :--- | :--- | :--- |
| **Câu 1** | *Kể một việc của mình* | Việc trực tiếp làm + vấn đề giải quyết + cách kiểm tra | Chặng phụ trách riêng (`01`, `02`, `03`, `04`-`06`, `07`, `08`, `09`) |
| **Câu 2** | *Hỏi sâu vào việc của mình* | Lý do đặt ngưỡng/thiết kế tách phân khúc + hệ quả nếu gộp/làm khác | `03_qa` (`outlier`, Soft-Cleaning), `07_kpi` (KPI 2 tách `room_type`), `04`-`06` (ngưỡng VADER/Pydantic/Macro F1), `08_viz` (thang đo chung), `01` (`--skip-llm`) |
| **Câu 3** | *Đọc một kết quả ở phần của bạn khác* | Đọc tử/mẫu số, ý nghĩa kinh doanh theo vùng (`A02`, `A06`, `A08`), không suy diễn quá dữ liệu | `00_MASTER_OVERVIEW`, `00_PHAN_VAI_VAN_DAP`, `07_kpi`, `08_viz` (12 biểu đồ), `06_evaluate` (`ket_qua_evaluate.md`) |
| **Câu 4** | *Khái niệm của môn trên dữ liệu nhóm* | Xử lý dữ liệu khuyết (`NaN` / `"N/A"` / chuỗi rỗng / encoding) & sai lệch nếu điền giá trị giả (imputation bias) | `03_qa` (`Soft-Cleaning`), `07_kpi` (`dropna()` trên cột tính vs giữ mẫu `1.000`), `08_viz` (`#D9D9D9`, `"N/A"`, `reindex`), `05_llm` & `06_evaluate` (`""`/`"."`, `windows-1252`) |
| **Câu 5** | *Tình huống trong quy trình của nhóm* | Debug tái lập giữa 2 máy (`4.986` vs `5.000` reviews sau làm sạch) theo luồng phụ thuộc 7 bước | `01_pipeline_va_config`, `02_download`, `03_qa` (điểm chốt trực tiếp), kết nối sang `04`-`08` |

---

## 2. PHÂN TÍCH CHI TIẾT TỪNG CÂU HỎI & QUY CHIẾU SANG SẢN PHẨM PORTO

### 2.1. Câu 1 (*Kể một việc của mình*)
> *"Nêu một việc bạn đã trực tiếp làm trong bài tập lớn. Việc đó giải quyết vấn đề gì và được kiểm tra bằng cách nào?"*

- **Ý đồ giảng viên:** Xác minh đóng góp thực chất của từng thành viên trong 90 giây qua đủ 3 vế: **(1) Việc cụ thể -> (2) Vấn đề giải quyết -> (3) Cách kiểm tra / giới hạn**.
- **Bẫy hay mắc:**
  - Kể dàn trải cả dự án hoặc nói chung chung ("em làm QA" / "em vẽ 12 biểu đồ") mà thiếu vấn đề kỹ thuật giải quyết và thiếu cách verify.
  - Quên nêu giới hạn hoặc cách kiểm chứng định lượng nên bị kẹt ở Mức 1-2.
- **Hướng trả lời chuẩn 4 mức theo từng vai Nhóm 02:**
  - **Vai 1 - Pipeline & QA (Lê Khoa Vũ):**
    - *Mức 1-2:* Xây dựng `src/qa.py` với **29 quy tắc QA** theo chính sách **Soft-Cleaning** và kiến trúc **Two-pass `run_qa`** (hoặc `run_pipeline.py` điều phối 7 bước + `src/download.py` tải atomic `.part` & check magic bytes `b"\x1f\x8b"`). Giải quyết tình trạng dữ liệu thô lỗi giá châu Âu, ID 18-19 chữ số bị biến thành float `.0`, mốc `2025-12-25` thiếu 100% giá và 2 mốc 2026 mất cột `price` trong `calendar`, giúp giữ nguyên mẫu `1.000 / 365.000 / 5.000` và đồng nhất cột `flag_*` giữa 4 snapshot.
    - *Mức 3-4:* Dẫn `qa_report.csv` (138 dòng, 13 cột; `missing_price` 4 mốc là `5.6% / 100.0% / 5.3% / 2.0%`, `price_outlier` là `77 / 0 / 64 / 77`, `kpi_delta = 0.0`). Cách kiểm tra: đối chiếu `kpis()` before/after, xác minh đủ `1.000` `analysis_area` (`A01`-`A08`), chạy `python run_pipeline.py --dry-run` hoặc `--skip-download`. Giới hạn: `parse_price_value` (`qa.py:L134`) check `len(parts) > 2` nên chuỗi `"1.200"` bị hiểu thành `1.2`; `run_pipeline.py` chỉ check `st_size > 0` chứ không check số dòng.
  - **Vai 2 - NLP/LLM/Evaluate (Lê Anh Đức) & Extract Reviews/Docs (Lê Thảo Nguyên):**
    - *Mức 1-2:* (Đức) Xây dựng `src/llm.py` trích xuất sentiment 3 lớp & 7 khía cạnh bằng `gemini-3.5-flash-lite` với **Pydantic `DynamicReviewInfo`** + **JSONL cache** (`NGHI = 4` giữ `< 15` RPM), và đối chứng với `src/baseline.py` (VADER + Regex) trên `100` nhãn tay tại `src/evaluate.py`. (Nguyên) Xây dựng `notebooks/extract_reviews.ipynb` trích xuất comment cho `review_id` phân công và ép ID dạng chuỗi `f"{int(x)}"` chống Excel biến thành `1.23E+17`.
    - *Mức 3-4:* Dẫn `ket_qua_evaluate.md`: LLM đạt Sentiment Acc `0.9400` / Macro F1 `0.5958` vs Baseline `0.8600` / `0.4931`; Aspect Pos Micro F1 `0.8275` vs `0.7231`; Aspect Neg Micro F1 `0.7442` vs `0.3750`. Kiểm tra offline bằng `python src/llm.py --skip-llm` tái tạo đủ `1.000 / 1.000` dòng từ `llm_cache.jsonl`. Giới hạn: `100` nhãn tay không có lớp `negative` (`support = 0`) nên trần Macro F1 Sentiment chỉ là `2/3 = 0.6667`.
  - **Vai 3 - KPI Engine (Bùi Hoàng An):**
    - *Mức 1-2:* Xây dựng `src/kpi.py` (811 dòng) tính Bộ 8 KPI xuất 4 CSV (`36x23`, `72x15`, `252x7`, `477x7`), chuẩn hóa giá châu Âu, khóa KPI giá tại `2026-06-23`, tách KPI 2 theo `room_type`, và tối ưu `1,46` triệu dòng calendar bằng `low_avail_set` tra cứu `O(1)`.
    - *Mức 3-4:* Dẫn `ALL_PORTO` `2026-06-23` (`118.41 EUR`, `50.51%`, `68.37%`, `7.70%`, `88.51%`, `2.50%`, `16.30%`, `amenities 8.50%`). Kiểm tra qua `print_summary_report()` và `load_data()` bên `src/viz.py` (dung sai `0.011` điểm %).
  - **Vai 4 - Visualization (Cao Thành Vinh):**
    - *Mức 1-2:* Xây dựng `src/viz.py` (695 dòng) đọc duy nhất 4 CSV KPI đã tổng hợp (không tính lại từ raw) để vẽ 12 biểu đồ PNG `220 DPI` bảng màu mù màu Okabe-Ito (`#0072B2`, `#D55E00`, `#B8C0C8`).
    - *Mức 3-4:* Dẫn `load_data()` (`L122-L175`) kiểm định schema, khóa chính, số nguyên, `NaN`, dung sai `0.011`; `save_figure()` (`L178-L195`) đóng hình chống rò RAM & ghi giới hạn ở footer. Kiểm tra bằng `pytest tests/test_viz.py -q` và soi 12 PNG.

---

### 2.2. Câu 2 (*Hỏi sâu vào việc của mình*)
> *"Trong tệp cấu hình, bạn đặt trần giá riêng cho chỗ ở nguyên căn và cho phòng riêng, dòng vượt trần chỉ bị gắn cờ. Vì sao bạn chọn như vậy, và nếu dùng chung trần 1.500 USD cho mọi loại phòng thì kết quả đổi thế nào?"*

- **Ý đồ giảng viên:** Kiểm tra 2 tư duy cốt lõi: **(1) Vì sao chỉ gắn cờ ngoại lai thay vì xóa/set `NaN`**, và **(2) Vì sao phải phân tách ngưỡng theo `room_type` thay vì gộp chung** (Simpson's Paradox / phân phối lệch).
- **Bẫy hay mắc (CỰC KỲ NGUY HIỂM KHI THI THẬT):**
  - **Nhầm đề mẫu với code thật Porto:** Đề mẫu viết `tran_gia_theo_loai_phong: Entire home/apt: 1500 / Private room: 400` (USD) trong `qa:`. **KHÔNG được bịa rằng `configs/porto.yaml` có tham số này!**
  - Trong **code thật Porto**:
    - Tầng **QA** (`src/qa.py:L153-L158`, `L189`, `L336`): phát hiện ngoại lai bằng **Tukey (`Q3 + 1.5 * IQR`)** trên `numeric_price > 0` -> gắn cờ `flag_price_outlier` (chỉ `Flag`, **không xóa, không set `NaN`**). Còn `configs/porto.yaml:L14-L19` chứa `min_score_rating: 1.0`, `max_score_rating: 5.0`, `min_nights_cap: 365`, `dedupe_keys: [id, last_scraped]`, `high_rating_threshold: 4.5`.
    - Tầng **KPI 2** (`src/kpi.py:L610-L615`, `L349-L354`) & **Viz** (`fig01_1`, `fig01_2`, `fig02_2`, `fig04`, `fig05`, `fig06`): tách ngưỡng theo `room_type` (`Entire home/apt`: **875** phòng, median **`125.00 EUR`** vs `Private room`: **125** phòng, median **`67.50 EUR`**).
- **Hướng trả lời chuẩn 4 mức trên sản phẩm Porto:**
  - **Mức 1 (Quyết định thật của nhóm):** Nhóm áp dụng Soft-Cleaning chỉ gắn cờ `flag_price_outlier` (không xóa/set `NaN`) ở QA, và tách riêng ngưỡng/phân tích theo `room_type` ở KPI 2 và Visualization (thay vì dùng một ngưỡng chung cho mọi loại phòng).
  - **Mức 2 (Vì sao):**
    - Giá cao bất thường (biệt thự, penthouse) là hiện tượng thật của thị trường, không phải lỗi dữ liệu; nếu xóa dòng sẽ làm lệch mẫu cố định `1.000` phòng của các KPI khác (availability, rating).
    - Giá `Entire home/apt` (`125.00 EUR`) gần gấp đôi `Private room` (`67.50 EUR`), và cơ cấu phòng giữa 8 vùng rất lệch (`A01` tới `96.72%` nguyên căn vs `A06` có `23.62%` phòng riêng).
  - **Mức 3 (Dẫn chứng code & số liệu):** `qa.py:L153-L158, L336`; `qa_report.csv` ghi `price_outlier` là `77 / 0 / 64 / 77` qua 4 mốc. Ở KPI 2 (`kpi.py:L349-L354, L610-L615`), toàn mẫu `low_price_listing_share_pct = 50.51%`; tại `A02`, nguyên căn là `44.95%` nhưng phòng riêng chỉ `12.50%` (chênh `32.45 điểm phần trăm` trên `fig02_2`).
  - **Mức 4 (Hệ quả nếu làm khác & giới hạn hiện tại):**
    - Nếu dùng 1 ngưỡng chung (như `118.41 EUR` ở KPI 2, hay ngưỡng Tukey gộp ở QA): hầu hết `Private room` sẽ bị gắn sai là "giá thấp" ở KPI 2 (đẩy tỷ lệ giá thấp của `A06`/`A08` lên giả tạo), còn ở QA thì ngoại lai của `Private room` dễ lọt lưới dưới hàng rào của `Entire home/apt`.
    - **Giới hạn thật trong `src/qa.py`:** Hiện hàm `outlier()` (`L153-L158`) đang tính `Q3 + 1.5 * IQR` gộp toàn bảng chưa tách theo `room_type`; có thể cải tiến bằng `groupby("room_type")` khi mỗi nhóm có `>= 4` giá trị hợp lệ.
  - *(Áp dụng tương tự khi hỏi sâu vào NLP/LLM/Evaluate: tách mệnh đề + `thr = 0.05` trong `baseline.py` vs `> 0`/`< 0` ở `predict()`, `Literal[tuple(aspect_list)]` & key `f"{MODEL}|{van_ban}"` trong `llm.py`, Macro F1 vs Micro F1 trong `evaluate.py`; hoặc chọn snapshot đầu-cuối tháng `07/2026` trong `fig03_1` của `viz.py`.)*

---

### 2.3. Câu 3 (*Đọc một kết quả ở phần của bạn khác*)
> *"Bảng 2 ghi vùng A06 chỉ có 31% chỗ ở có đánh giá trong 12 tháng trước mốc cuối, vùng A02 là 78%. Con số này tính thế nào, và cho biết gì về các chỗ ở ở A06?"*

- **Ý đồ giảng viên:** Kiểm tra khả năng đọc ngược công thức (tử số / mẫu số / đơn vị quan sát) từ bảng hoặc biểu đồ do thành viên khác phụ trách, đọc đúng insight theo vùng (`A02`, `A06`, `A08`, `A03`) và **nêu được giới hạn diễn giải (không suy diễn sai)**.
- **Bẫy hay mắc:**
  - Nhầm đơn vị so sánh hai tỷ lệ `%`: phải đọc là **"điểm phần trăm"** (`percentage points`), không đọc là `"cao hơn X%"` (`viz.py:L83`).
  - Nhầm `calendar_available_rate_pct` (`fig03_1`, `fig03_2`, `fig09`) là **tỷ lệ lấp đầy (occupancy rate)** - thực chất `available = 'f'` có thể do chủ nhà khóa lịch.
  - Nhầm mẫu số của KPI 5 (`high_rating_share_pct` chia cho `rated_count = 975`) với KPI 6 (`unrated_listing_share_pct` chia cho `active_listings = 1000`), hoặc đối chiếu ngang tỷ lệ trên **listing** (KPI 5-6) với tỷ lệ trên **review** (KPI 7-8 từ `1.000` mẫu LLM).
  - Cộng dồn tỷ lệ % các khía cạnh trên `fig08` (sai vì multi-label) hoặc suy diễn `fig09` là tính mùa vụ (sai vì ảnh hưởng *booking lead time* và tháng biên thiếu ngày như `2027-07` chỉ có `30` ngày).
- **Hướng trả lời chuẩn 4 mức khi đọc kết quả Porto (ví dụ so sánh `A06` vs `A02`):**
  - **Mức 1 (Đọc đúng con số & chỉ số):** Trên dữ liệu thật Porto mốc `2026-06-23`, vùng `A06` (`127` phòng) có tỷ lệ ngày mở bán `calendar_available_rate_pct = 59.05%` (thấp nhất 8 vùng) và tỷ lệ khả dụng thấp (`<20%` ngày) là `11.02%`; trái lại `A02` (`120` phòng) mở bán cao nhất (`75.61%`, chỉ `2.50%` khả dụng thấp) và giá cao nhất (`131.50 EUR` vs `A08 = 103.00 EUR`).
  - **Mức 2 (Công thức tử/mẫu số):**
    - `calendar_available_rate_pct` (`kpi.py:L426-L430`): `count(available == 't') / count(available in {'t','f'}) * 100`.
    - `low_price_listing_share_pct` (`L349-L354`): `count(price <= median_cùng_room_type) / valid_price_count * 100`.
    - `llm_dissatisfaction_rate_pct` (`L481`): `(mixed + negative) / total_classified * 100` (`16.30%` toàn mẫu).
  - **Mức 3 (Ý nghĩa kinh doanh tại `A06` vs `A02` & liên kết báo cáo):** Trong `data_dictionary.md` & `kpi_llm_aspects_by_area.csv`, `A06` là vùng ngoại vi duy nhất có `top_criticized_aspect = "location"` (`7.32%`), tỷ lệ mở bán thấp (`59.05%`) và phần lớn tập trung ở nguồn cung ngắn hạn/thời vụ, trong khi `A02` (Cedofeita) là lõi trung tâm sôi động nên mở bán cao (`75.61%`) nhưng bị chê nhiều về `amenities` (`10.24%`) và `noise` (`9.27%`). Nếu đọc bảng `ket_qua_evaluate.md`, cần giải thích `Macro F1 = 0.5958` do `Negative support = 0` (`pos=84, mix=16`).
  - **Mức 4 (Giới hạn diễn giải):** Không kết luận `A06` đông khách đặt hơn `A02` từ `59.05%` vs `75.61%` vì lịch đóng `'f'` không phân biệt khách đặt với chủ nhà tự khóa phòng; tương tự, không kết luận `A04` phòng riêng (`31.25%` unrated trên `n=16`) có chất lượng kém vì đó chỉ là thiếu dữ liệu rating và cỡ mẫu `n` nhỏ.

---

### 2.4. Câu 4 (*Khái niệm của môn trên dữ liệu nhóm*)
> *"Cột ngày có đánh giá đầu tiên để trống ở 12% số chỗ ở, vì các chỗ ở này chưa có đánh giá nào. Khi tính thời gian hoạt động trung bình theo vùng, bạn xử lý các ô trống này thế nào, và nếu điền ngày chụp vào đó thì kết quả đổi ra sao?"*

- **Ý đồ giảng viên:** Kiểm tra khả năng phân biệt **giá trị khuyết hợp lệ (`NaN` = chưa có quan sát)** với **giá trị `0` / giá trị giả**, biết cách xử lý chuẩn trong code và phân tích được **hướng sai lệch (imputation bias)** nếu điền bừa.
- **Bẫy hay mắc:**
  - Nói "em dùng `dropna()` xóa cả dòng chỗ ở bị trống" (vi phạm Soft-Cleaning, làm mất mẫu cố định `1.000` chỗ ở cho các KPI khác).
  - Nói "điền `0` hoặc điền giá trị trung bình / ngày chụp vào cho hết `NaN`".
- **Hướng trả lời chuẩn 4 mức trên dữ liệu Porto:**
  - **Mức 1 (Cách xử lý đúng của nhóm):** Giữ nguyên `NaN` (không xóa dòng khỏi bảng, không điền `0`/mean/ngày giả). Khi tính từng chỉ số cụ thể mới lọc `.dropna()` trên **chính cột đó** (`rating`, `price`), đồng thời tách thành chỉ số đo độ khuyết riêng (như KPI 6 `unrated_listing_share_pct`), và ở tầng đồ họa tô nền xám + `"N/A"` hoặc ngắt nét đường vẽ.
  - **Mức 2 (Vì sao):** `NaN` thể hiện "chưa có đánh giá" (`number_of_reviews == 0`) hoặc "không có dữ liệu giá thu thập" (mốc `2025-12-25` thiếu 100% giá), mang bản chất hoàn toàn khác số `0` (`0` sao hay `0 EUR`). `check_rating` (`qa.py:L210`) cũng tách rõ thiếu rating hợp lệ khỏi lỗi `missing_rating_with_reviews`.
  - **Mức 3 (Dẫn code & số liệu thật Porto):**
    - `qa.py:L336-L342`: chỉ set `NaN` trường lỗi, giữ đủ `1.000` listings.
    - `kpi.py:L378-L389`: `rated_listings = sub_df["review_scores_rating"].dropna()` tính KPI 5 (`88.51%`, `median = 4.80`), còn KPI 6 đếm `isna().sum() / active_listings` (`2.50%` ở `2026-06-23`, `A04` phòng riêng `31.25%`); `kpi.py:L360-L365`: cố tình gán `np.nan` cho KPI giá 3 mốc cũ.
    - `viz.py:L166-L167` (`load_data` cảnh báo "không điền 0"), `L444/L485` (nền xám `#D9D9D9` + `"N/A"`), `L399-L401/L625` (`reindex(..., freq="MS")` chèn `NaN` để ngắt nét line chart).
    - `llm.py:L182-L185`: comment rỗng `""` hoặc `"."` không gọi API mà gán mặc định `("mixed", "", "", "und")`; `evaluate.py:L48-L54`: dùng `read_csv_safe()` xử lý file nhãn tay `windows-1252`.
  - **Mức 4 (Hệ quả nếu điền giá trị giả):**
    - Nếu điền `0` vào `review_scores_rating` trống: kéo tụt `high_rating_share_pct` (ví dụ `A04` phòng riêng có `31.25%` unrated sẽ tụt mạnh từ `72.73%` xuống `50.00%`), kéo tụt `median_rating_score` và làm KPI 6 biến mất về `0%`.
    - Nếu điền `0` hoặc `median` vào `price` thiếu (đặc biệt `2025-12-25` thiếu 100%): kéo `median_price_eur`/`mean_price_eur` về `0` và bóp méo `IQR`, còn trên heatmap `"Blues"` ô thiếu sẽ lẫn với màu trắng của `0%`.
    - Với đúng tình huống `first_review` của đề mẫu: điền ngày chụp làm tuổi hoạt động bằng `0`, kéo tụt thời gian hoạt động trung bình (nặng nhất ở vùng nhiều nhà mới).

---

### 2.5. Câu 5 (*Tình huống trong quy trình của nhóm*)
> *"Giả sử bạn A chạy lại toàn bộ quy trình trên máy khác và được 4.986 đánh giá sau làm sạch, trong khi máy bạn ra 5.000. Bạn sẽ kiểm tra bước nào trước, và kiểm tra bằng cách nào?"*

- **Ý đồ giảng viên:** Kiểm tra năng lực truy vết lỗi tái lập (reproducibility & data lineage) theo đúng thứ tự pipeline `download -> qa -> baseline/llm -> evaluate -> kpi -> viz`, phân biệt bước nào có quyền làm thay đổi số dòng `reviews`.
- **Bẫy hay mắc:**
  - Đổ lỗi trước cho `baseline.py`, `llm.py` hoặc `kpi.py` (sai vì "sau làm sạch" là output `data/processed/{snapshot}/reviews.csv` của bước `qa`).
  - Nghĩ rằng QA tự xóa review thiếu `comments` hoặc lỗi `date` (sai: trong `qa.py:L39-L46`, 5/6 rule `reviews` chỉ `Flag`, **chỉ có `duplicate_review_keys` xóa exact duplicate**).
  - Tin rằng `run_pipeline.py` sẽ báo lỗi nếu hụt 14 dòng (sai: `run_step` tại `run_pipeline.py:L45-L48` chỉ kiểm `is_file()` và `st_size == 0`, nên `4.986` dòng vẫn pass).
- **Hướng trả lời chuẩn 4 mức:**
  - **Mức 1 (Bước kiểm tra trước tiên):** Kiểm tra **bước `qa` (`src/qa.py`) và đầu vào ngay trước `qa`** (`configs/porto.yaml`, `configs/assignments/`, `data/raw/{snapshot}/reviews.csv.gz`), trước khi xem tới `baseline`/`llm`/`evaluate`.
  - **Mức 2 (Vì sao):** Trong toàn bộ `src/qa.py`, chỉ có **hai điểm** có thể làm số dòng `reviews` thay đổi từ `5.000` thành `4.986`: (1) bước lọc đầu vào `reviews.loc[id_key(reviews["id"]).isin(review_ids)]` ở `main()` (`L653-L672`), và (2) bước xóa trùng lặp tuyệt đối ở `apply_qa_policy("reviews", ...)` (`L356`: `~(frame.duplicated() & id_key(frame["id"]).notna())`). Ngoài ra nếu dùng Dual-Resolution fallback sang `group_reviews.csv` hoặc file `reviews.csv.gz` trên máy A khác phiên bản (do `download.py` bỏ qua file đã có khi không truyền `--force`), tập ID khớp sẽ bị thiếu 14 dòng.
  - **Mức 3 (Cách kiểm tra cụ thể bằng file, log, dòng code):**
    1. Mở `reports/qa_report.csv` xem dòng `__overall_kpi_impact__` của `reviews` (`kpi_name == "review_rows"`): kiểm tra `kpi_before` và `kpi_after` (`kpi_delta`). Nếu `kpi_before = 4986` -> lỗi ở bước nạp/lọc đầu vào (`data/raw/` hoặc `porto_reviews.csv` / `group_reviews.csv`); nếu `kpi_before = 5000` và `kpi_after = 4986` (`kpi_delta = -14`) -> bị xóa tại `qa.py:L356` (kiểm tra thêm `duplicate_review_keys`).
    2. Xem log console của `qa.py:L680-L685` (`{snapshot}: listings=..., calendar=..., reviews=...`) và kiểm tra `resolve_assignment_file(config, PROJECT_ROOT, "reviews")` (`L497-L529`) xem đang nạp `porto_reviews.csv` hay `group_reviews.csv`.
    3. Kiểm tra bằng hiệu tập hợp `set(review_ids) - set(id_key(processed_reviews["id"]))` để tìm đích danh 14 `review_id` bị thiếu, và đối chiếu git commit / `configs/porto.yaml` giữa 2 máy.
  - **Mức 4 (Hệ quả dây chuyền sang Chặng 3-4 & cách khắc phục):**
    - Nếu 14 review mất thuộc tập `1.000` `Mẫu LLM` hoặc `100` `Nhãn tay`, `baseline.py` (`L144`), `llm.py` (`L166`) dùng `INNER JOIN` sẽ hụt dòng theo; tệ hơn ở `evaluate.py:L226-L236`, nếu `m_llm` và `m_base` không khớp cùng 100 dòng sẽ lệch đối chiếu `sent_true`, và `kpi.py` (nếu thiếu `llm_results.csv` hoặc `calendar`) sẽ rơi vào Graceful Fallback (`NaN`).
    - **Cách sửa:** Tải lại bản raw chuẩn bằng `python src/download.py --force`, khóa đúng `reviews_file: configs/assignments/porto_reviews.csv` trong `configs/porto.yaml`, chạy lại `qa -> baseline -> llm --skip-llm -> evaluate -> kpi -> viz` (và `viz.py:load_data()` sẽ tự kiểm tra lại 4 CSV KPI với dung sai `0.011`).

---

## 3. BỘ CÂU HỎI "TẬP THÊM" THỰC CHIẾN TRÊN SẢN PHẨM NHÓM 02 (90 GIÂY/CÂU)

Mỗi thành viên nên bấm đồng hồ **90 giây/câu**, tự trả lời đủ 4 mức theo cụm câu sau trước khi vào phòng thi:

### 3.1. Cụm Pipeline, Download, QA & Extract Reviews (Vai 1 & Vai 5)
1. **Dạng 1 (`download.py` / `extract_reviews.ipynb`):** Trình bày cơ chế tải an toàn trong `src/download.py` (tải `.part`, kiểm tra magic bytes `b"\x1f\x8b"` & `st_size > 2` ở `is_valid_gz`, `temporary.replace`, idempotent skip) HOẶC cơ chế chống hỏng ID 18-19 chữ số trong `extract_reviews.ipynb` (`how="left"`, `f"{int(x)}"`). Vấn đề giải quyết và cách kiểm tra?
2. **Dạng 2 (`run_qa` / `run_pipeline.py`):** Tại sao `run_qa` (`qa.py:L392-L490`) phải thiết kế **2 lượt (Two-pass)** thay vì ghi CSV luôn ở lượt 1? Và tại sao `run_pipeline.py` (`L125`) mặc định truyền `--skip-llm` khi không có `--allow-api`? Nếu làm khác thì lỗi gì xảy ra trên dữ liệu Porto?
3. **Dạng 3 (`qa_report.csv`):** Tại sao `repeated_review_id_cross_snapshot` là `5.000 (100%)` ở cả 4 mốc, `conflicting_identity_cross_snapshot = 0`, và mọi `kpi_delta` đều bằng `0.0` trong `reports/qa_report.csv`?
4. **Dạng 4 (Schema drift trên `calendar`):** Khi 2 mốc `2026-03-26` và `2026-06-23` mất cột `price` trong `calendar.csv.gz`, `check_calendar()` (`qa.py:L255-L263`) và `run_qa()` (`L433-L444`) xử lý thế nào? Nếu ép check `"price"` trong `require()` thì hậu quả gì xảy ra?
5. **Dạng 5 (Bug/Fallback):** Nếu xóa `configs/assignments/porto_listings.csv` trước khi chạy `python run_pipeline.py --skip-download`, pipeline có chạy được không? Và nếu chỉnh `min_score_rating: 6.0` > `max_score_rating: 5.0` trong `configs/porto.yaml` để test `load_config` (`qa.py:L77`), chuyện gì xảy ra? *(Gợi ý: bug `L77` check `in config` thay vì `in qa` nên không báo lỗi sớm, khiến `check_rating` gắn cờ toàn bộ rating!)*

### 3.2. Cụm NLP Baseline, LLM & Evaluate (Vai 2)
6. **Dạng 1 (`llm.py`):** Trình bày cơ chế **Pydantic `DynamicReviewInfo` + JSONL Cache (`llm_cache.jsonl`)** trong `src/llm.py`. Nó giải quyết vấn đề gì (chống bịa khía cạnh thứ 8, tiết kiệm 15 RPM Free Tier, resume khi đứt mạng/429 `HetHanMuc`) và kiểm tra offline bằng `--skip-llm` thế nào?
7. **Dạng 2 (`baseline.py`):** Trong `src/baseline.py`, vì sao `extract_aspects()` (`L79`) dùng `thr = 0.05` còn `predict()` (`L60-L70`) lại dùng `> 0`/`< 0` và `else -> "mixed"`? Nếu bỏ `thr = 0.05` hoặc không tách mệnh đề thì Precision/Recall trong `ket_qua_evaluate.md` đổi thế nào?
8. **Dạng 3 (`ket_qua_evaluate.md`):** Tại sao LLM đạt `Overall Accuracy = 0.9400` nhưng `Macro F1` Sentiment chỉ đạt `0.5958`? Và tại sao Baseline lại có Precision của `Aspect Positive` (`0.8103`) cao hơn LLM (`0.7508`) nhưng Aspect Negative Micro F1 lại tụt còn `0.3750` vs `0.7442`?
9. **Dạng 4 (`evaluate.py`):** Phân biệt **Micro F1** (`tot_tp/fp/fn`) và **Macro F1** (chia đều cho 7 khía cạnh) trong `compute_aspect_metrics()` (`L117-L165`). Trên `Aspect Negative`, tại sao Micro F1 = `0.7442` nhưng Macro F1 = `0.3638`? (`cleanliness, host, value` có 0 nhãn thực tế).
10. **Dạng 5 (Tái lập Evaluate):** Khi chạy `--from-step baseline --to-step evaluate` trên máy mới không có `GEMINI_API_KEY`, nếu `evaluate.py` báo lỗi encoding hoặc ra kết quả không khớp `0.9400`, bạn kiểm tra bước nào trước? (`llm_cache.jsonl` 1.000 key `gemini-3.5-flash-lite|...`, `read_csv_safe` `windows-1252`, thứ tự auto-detect `nhan_tay*.csv` bỏ qua `hand_labeled_reviews.csv`).

### 3.3. Cụm KPI Engine & Visualization (Vai 3 & Vai 4)
11. **Dạng 1 (`kpi.py` / `viz.py`):** Trình bày tối ưu hóa `low_avail_set` `O(1)` (`kpi.py:L632-L640`, `L409-L445`) trên 1,46 triệu dòng calendar HOẶC hệ thống kiểm toán 7 lớp `load_data()` (`viz.py:L122-L175`, dung sai `0.011` điểm %).
12. **Dạng 2 (`kpi.py` / `viz.py`):** Tại sao `kpi.py` chỉ tính KPI giá tại `2026-06-23` (3 mốc cũ để `NaN`), và tại sao Bảng 1 vẫn đếm `valid_price_count` (`944/0/947/980`) trong khi Bảng 2 gán `0`? Tương tự bên `viz.py`, vì sao `fig03_1` chọn snapshot sớm nhất và muộn nhất của tháng `07/2026` (`66.66%` -> `43.17%`) thay vì chọn cặp chênh lệch lớn nhất?
13. **Dạng 3 (`fig08` & `fig07`):** Nhìn `fig08_aspect_complaints.png` và `fig07_negative_reviews.png`, 2 khía cạnh nào bị chê nhiều nhất toàn Porto (`amenities 8.50%`, `noise 6.00%`), vùng nào nóng nhất (`A03 20.89%` không hài lòng; `A02 9.27%` tiếng ồn; `A06 7.32%` vị trí), và vì sao không được cộng `8.50% + 6.00%` hay diễn giải lặp qua 4 snapshot?
14. **Dạng 4 (`fig09` & tháng biên):** Trong `fig09_calendar_monthly.png`, vì sao hai điểm đầu cuối gắn nhãn `"Tháng biên*"` (`2026-06` `30.23%` với `6.572` ngày; `2027-07` `20.00%` chỉ có `30` ngày quan sát) và có kết luận được đó là mùa thấp điểm du lịch không?
15. **Dạng 5 (`kpi.py` -> `viz.py`):** Nếu `kpi_by_area_and_snapshot.csv` xuất đủ 36 dòng nhưng toàn bộ KPI 7-8 bị `NaN`, hoặc `viz.py` ném `ValueError` ngay khi mở CSV, kiểm tra theo thứ tự nào? (Log `load_llm_cache` 3 tầng trong `kpi.py:L168-L303`, kiểm tra `load_data` dung sai `0.011` và `KEYS` trong `viz.py:L122-L175`).

---

## 4. LỘ TRÌNH & BẢN ĐỒ ĐỌC TÀI LIỆU `docs_van_dap/` (ƯU TIÊN TỪ CAO ĐẾN THẤP)

> **Cách ôn hiệu quả:** Học theo thứ tự **Mức 1 (Nền tảng bắt buộc mọi thành viên) -> Mức 2 (Chặng chuyên trách của bản thân) -> Mức 3 (Đọc sâu dòng code & bẫy phản biện)**.

### 4.1. Mức ưu tiên 1 (Rất cao - Bắt buộc cho mọi thành viên để ăn điểm Câu 3, 4, 5)

| Tài liệu | Mục / Phần trọng tâm cần đọc | Số dòng trong `.md` | Phục vụ câu nào |
|---|---|---|---|
| [00_PHAN_VAI_VAN_DAP.md](00_PHAN_VAI_VAN_DAP.md) | Mục 1 (Bảng phân vai 4 cụm & 5 thành viên) & Mục 2 (5 câu hỏi chéo bắt buộc) | `L7-L36` | Câu 1, 3, 4 |
| [00_MASTER_OVERVIEW.md](00_MASTER_OVERVIEW.md) | Mục 1 (Sơ đồ 7 giai đoạn), Mục 2 (Bản đồ `porto.yaml`), Mục 3 (15 câu liên module) | `L7-L156` | Câu 3, 4, 5 |
| [01_pipeline_va_config/README.md](01_pipeline_va_config/README.md) | Phần I (`porto.yaml` L1-L41); Phần II Mục 3 (`run_step` `st_size==0`) & Mục 4 (`main`, `--skip-llm`, `find_assignment_file`) | `L28-L103`, `L184-L387` | Câu 1, 2, 5 |
| [03_qa/README.md](03_qa/README.md) | Khung A, Sơ đồ luồng QA, Nguyên tắc Soft-Cleaning | `L4-L9`, `L78-L128` | Câu 1, 4, 5 |
| [07_kpi/README.md](07_kpi/README.md) | Mục 4 (Danh mục Bộ 8 KPI) & Mục 7 (Các điểm neo & số liệu `ALL_PORTO` `2026-06-23`) | `L76-L90`, `L144-L164` | Câu 1, 2, 3, 4 |
| [08_viz/README.md](08_viz/README.md) | Khung A-B, Kiến trúc luồng điều phối, Bảng danh mục 12 biểu đồ (`fig01_1..fig09`) | `L9-L108` | Câu 1, 3, 4 |

### 4.2. Mức ưu tiên 2 (Cao - Theo từng chặng chuyên sâu)

| Chặng | Tài liệu | Mục / Phần trọng tâm cần đọc | Số dòng trong `.md` | Phục vụ câu nào |
|---|---|---|---|---|
| **Download** | [02_download/README.md](02_download/README.md) | Mục 4 (`is_valid_gz` magic bytes), Mục 5 (`download_files` `.part` atomic), Mục 6 (`download_snapshots` skip/`--force`) | `L135-L266` | Câu 1, 5 |
| **QA** | [03_qa/01_config_va_helpers.md](03_qa/01_config_va_helpers.md) | Mục 1 (29 `RULES`), Mục 2 (`load_config` & bug L77), Mục 4 (`parse_price_value`), Mục 5.3 (`outlier` Tukey) & 5.4 (`id_key`) | `L9-L299`, `L345-L390` | Câu 1, 2, 4 |
| **QA** | [03_qa/02_cac_ham_kiem_tra.md](03_qa/02_cac_ham_kiem_tra.md) | Mục 1 (`check_price`), Mục 3 (`check_rating`), Mục 7 (`check_calendar` schema drift), Mục 8-9 (`check_review`, `check_cross_snapshots`) | `L9-L48`, `L87-L122`, `L229-L389` | Câu 2, 4, 5 |
| **QA** | [03_qa/03_chinh_sach_va_dieu_phoi.md](03_qa/03_chinh_sach_va_dieu_phoi.md) | Mục 1 (`apply_qa_policy`), Mục 2 (`kpis`), Mục 4 (`run_qa` Two-pass), Mục 5 (Số liệu `qa_report.csv` 138x13) | `L13-L138`, `L176-L330` | Câu 1, 2, 4, 5 |
| **QA** | [03_qa/04_nap_du_lieu_phan_cong.md](03_qa/04_nap_du_lieu_phan_cong.md) | Mục 2 (`resolve_assignment_file`), Mục 3-4 (`load_assignment_listings/reviews`), Mục 6 (`main` lọc 1.000/365.000/5.000) | `L38-L227`, `L295-L394` | Câu 3, 5 |
| **NLP** | [04_baseline/README.md](04_baseline/README.md) | Khung A-B, Phần 1 (`DEFAULT_ASPECTS` & `\b`), Phần 3 (`predict`), Phần 4 (`extract_aspects` `thr=0.05`), Phần 5 (`main` 5.000 dòng) | `L12-L90`, `L156-L394` | Câu 1, 2, 5 |
| **LLM** | [05_llm/README.md](05_llm/README.md) | Khung A-B, Phần 2 (`DynamicReviewInfo` & `PROMPT_TEMPLATE`), Phần 3-4 (`goi_llm`, `doc_cache`, `trich_xuat` backoff), Phần 5 (lọc 1.000 `Mẫu LLM`) | `L12-L37`, `L113-L476` | Câu 1, 2, 4, 5 |
| **Evaluate** | [06_evaluate/01_load_va_metric_sentiment.md](06_evaluate/01_load_va_metric_sentiment.md) | Phần 2 (`parse_aspects`), Phần 3 (`read_csv_safe` `windows-1252` & `INNER JOIN`), Phần 4 (`compute_sentiment_metrics`) | `L87-L316` | Câu 3, 4, 5 |
| **Evaluate** | [06_evaluate/02_metric_aspect_va_bao_cao.md](06_evaluate/02_metric_aspect_va_bao_cao.md) | Phần 1 (`compute_aspect_metrics` Micro vs Macro F1, bẫy `support = 0`) | `L14-L149`, `L220-L224` | Câu 2, 3 |
| **Evaluate** | [06_evaluate/03_dieu_phoi_va_chay_chinh.md](06_evaluate/03_dieu_phoi_va_chay_chinh.md) | Phần 1 (`run_evaluation`), Phần 2 (`main` dò `nhan_tay*.csv`), Phần 3 (Bảng đối chiếu `ket_qua_evaluate.md`) | `L13-L218` | Câu 1, 3, 5 |
| **KPI** | [07_kpi/01_config_va_nap_du_lieu.md](07_kpi/01_config_va_nap_du_lieu.md) | Mục 3 (`parse_price_value`), Mục 5 (`load_processed_calendar` 3 cột), Mục 6 (`load_llm_cache` 3 tầng Fallback) | `L134-L232`, `L293-L565` | Câu 1, 4, 5 |
| **KPI** | [07_kpi/02_tinh_kpi_listing_calendar_llm.md](07_kpi/02_tinh_kpi_listing_calendar_llm.md) | Mục 1 (`compute_listing_kpis` KPI 1, 2, 5, 6 & `NaN`), Mục 2 (`compute_calendar_kpis_fast` `O(1)`), Mục 3 (`compute_llm_kpis`) | `L11-L426` | Câu 1, 2, 3, 4 |
| **KPI** | [07_kpi/04_dieu_phoi_va_tong_hop.md](07_kpi/04_dieu_phoi_va_tong_hop.md) | Mục 1 (`citywide_medians`, `low_avail_set`, Bảng 2 inline `L667-L723`), Mục 2 (`print_summary_report`), Mục 4 (Bẫy vấn đáp) | `L11-L389` | Câu 1, 2, 5 |
| **Viz** | [08_viz/01_helpers_va_load_data.md](08_viz/01_helpers_va_load_data.md) | Mục 1 (Okabe-Ito), Mục 2 (`comparison_title`), Mục 4 (`load_data` dung sai `0.011` & giữ `NaN`), Mục 5 (`save_figure` `220 DPI`), Mục 7 (`room_panels`) | `L11-L167`, `L280-L439`, `L473-L624` | Câu 1, 2, 4, 5 |
| **Viz** | [08_viz/02_bieu_do_gia_va_phan_khuc.md](08_viz/02_bieu_do_gia_va_phan_khuc.md) | Mục 1 (`plot_price_overview`), Mục 2 (`plot_median_price`), Mục 3 (`fig02_1`), Mục 4 (`fig02_2` `area_order`) | `L15-L315` | Câu 2, 3 |
| **Viz** | [08_viz/03_bieu_do_kha_dung_va_rating.md](08_viz/03_bieu_do_kha_dung_va_rating.md) | Mục 1 (`fig03_1` `MonthBegin(1)` & `reindex`), Mục 2 (`fig03_2` `#D9D9D9`), Mục 3 (`room_snapshot_heatmaps` thang chung), Mục 4-6 (`fig04`..`fig06`) | `L17-L442` | Câu 2, 3, 4 |
| **Viz** | [08_viz/04_bieu_do_review_va_xu_huong_thang.md](08_viz/04_bieu_do_review_va_xu_huong_thang.md) | Mục 1-3 (`latest_snapshot`, `fig07` & `llm_review_count`, `fig08` multi-label), Mục 4 (`fig09` `"Tháng biên*"`), Mục 5 (`main` fallback) | `L17-L430` | Câu 3, 4, 5 |

### 4.3. Mức ưu tiên 3 (Trung bình - Bổ trợ hoàn thiện & đối chứng số liệu gốc)

| Tài liệu | Mục trọng tâm | Phục vụ câu nào |
|---|---|---|
| [07_kpi/03_xuat_bang_csv_kpi.md](07_kpi/03_xuat_bang_csv_kpi.md) | `generate_aspect_rows` (multi-label) & `generate_monthly_trend_rows` (477 dòng, `2026-06` & `2027-07` chỉ 30 ngày) | Câu 3, Tập thêm |
| [09_extract_reviews/README.md](09_extract_reviews/README.md) | Khung A, Bảng Line-by-Line Cell 1 (`L26`, `L59`, `L67`, `L71-L73`), Kết nối QA/LLM/Evaluate | Câu 1 (Vai 5), Câu 4 |
| [full_code/.../reports/data_dictionary.md](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/data_dictionary.md) | Mục 1.1 (8 quy ước), Bảng 1-4, Mục 3 (khuyến nghị kinh doanh cho PTA) | Câu 3, Tập thêm |
| [full_code/.../reports/viz_storytelling.md](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/viz_storytelling.md) | 3 mạch trình bày báo cáo & quy tắc kiểm thử `pytest tests/test_viz.py -q` (lưu ý ánh xạ tên cũ `fig 10`/`fig11`/`fig12` sang `fig01_1`/`fig02_2`/`fig03_2`) | Câu 1, 3 |
| [full_code/.../reports/ket_qua_evaluate.md](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md) | Toàn bộ số liệu F1 / Precision / Recall / Confusion Matrix LLM vs Baseline | Câu 1, 3 |
| [full_code/.../reports/qa_report.csv](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/qa_report.csv) | 138 dòng kiểm toán 4 snapshot (`missing_price`, `price_outlier`, `missing_calendar_price_column`, `__overall_kpi_impact__`) | Câu 1, 5 |

---

## 5. CHECKLIST 7 ĐIỂM CHỐT PHẢI NHỚ TRƯỚC KHI VÀO PHÒNG THI

1. **Snapshot & Tiền tệ thật của Porto:** `EUR`, 4 mốc `2025-09-21`, `2025-12-25`, `2026-03-26`, `2026-06-23`, mốc chuẩn **`2026-06-23`** (không phải `15/06/2026` hay `USD` của đề giả định).
2. **Quy mô mẫu cố định:** `1.000` listings (`A01`-`A08`; `875` `Entire home/apt` median `125.00 EUR` vs `125` `Private room` median `67.50 EUR`), `365.000` calendar/mốc, `5.000` reviews (`1.000` `Mẫu LLM`, `100` `Nhãn tay` nằm trọn trong `1.000` mẫu LLM).
3. **7 khía cạnh NLP thật:** `location, cleanliness, host, value, amenities, noise, safety` (không phải 7 điểm rating Airbnb).
4. **Cấu hình `qa:` thật trong `porto.yaml`:** `min_score_rating: 1.0`, `max_score_rating: 5.0`, `min_nights_cap: 365`, `dedupe_keys: [id, last_scraped]`, `high_rating_threshold: 4.5`; outlier giá dùng Tukey `Q3 + 1.5*IQR` trong `qa.py` và chỉ gắn cờ (không có `tran_gia_theo_loai_phong` trong `porto.yaml`).
5. **Không tự ý xóa dòng hay điền `0` vào `NaN`:** QA giữ đủ `1.000` listings (chỉ xóa exact duplicate hoặc calendar lỗi ngày); KPI chỉ `.dropna()` trên cột đang tính; Viz giữ `NaN` thành `"N/A"` / nền xám `#D9D9D9` / ngắt nét đường vẽ.
6. **Không suy diễn sai trên biểu đồ/KPI:** `calendar_available_rate_pct` không phải occupancy rate; `unrated_listing_share_pct` không phải chất lượng kém; `fig08` là multi-label không cộng dồn %; chênh lệch hai tỷ lệ `%` đọc là **"điểm phần trăm"**.
7. **Mẹo cứu điểm Mức 4:** Nếu bí một con số chi tiết trong 90 giây, nói thẳng **tệp nào và hàm/cột nào bạn sẽ mở ra kiểm tra** (`qa_report.csv`, `ket_qua_evaluate.md`, `kpi_by_area_and_snapshot.csv`, `print_summary_report()`, `viz.py:load_data()`).
