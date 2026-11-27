# 00. Tổng Quan Kiến Trúc Pipeline & 15 Câu Hỏi Vấn Đáp Liên Module

Tài liệu này dành cho toàn bộ các thành viên nhóm, giúp nắm bắt bức tranh tổng thể về kiến trúc hệ thống Inside Airbnb Porto, mối liên hệ ràng buộc giữa các giai đoạn xử lý, bản đồ cấu hình tập trung `configs/porto.yaml` và bộ 15 câu hỏi phỏng vấn liên module thường gặp nhất khi báo cáo trước hội đồng giảng viên.

---

## 1. Sơ Đồ Kiến Trúc End-to-End 7 Giai Đoạn

Hệ thống xử lý dữ liệu Inside Airbnb thành phố Porto được điều phối tập trung bởi `run_pipeline.py` qua 7 giai đoạn nghiêm ngặt. Dưới đây là sơ đồ luồng dữ liệu và quan hệ phụ thuộc từ mã nguồn tới các tệp trung gian và 12 biểu đồ đầu ra:

```mermaid
flowchart TD
    subgraph G1["Giai đoạn 1: Điều phối & Cấu hình"]
        CFG["configs/porto.yaml"] --> PIPE["run_pipeline.py"]
    end

    subgraph G2["Giai đoạn 2: Thu thập dữ liệu"]
        PIPE --> DL["src/download.py"]
        DL --> RAW["data/raw/[snapshot]/<br/>listings, calendar, reviews (.csv.gz)"]
    end

    subgraph G3["Giai đoạn 3: Kiểm toán QA & Chuẩn hóa"]
        RAW --> QA["src/qa.py"]
        ASSIGN["configs/assignments/<br/>porto_*, group_* (Dual-Resolution)"] --> QA
        QA --> PROC_L["data/processed/[snapshot]/listings.csv<br/>(1.000 dòng + analysis_area)"]
        QA --> PROC_C["data/processed/[snapshot]/calendar.csv<br/>(365.000 dòng)"]
        QA --> PROC_R["data/processed/[snapshot]/reviews.csv<br/>(5.000 dòng + cờ QA)"]
        QA --> QA_REP["reports/qa_report.csv"]
    end

    subgraph G4["Giai đoạn 4: NLP Baseline & LLM (mốc 2026-06-23)"]
        PROC_R --> BASE["src/baseline.py<br/>(VADER + Regex, 5.000 mẫu)"]
        PROC_R --> LLM["src/llm.py<br/>(Gemini + Pydantic, 1.000 Mẫu LLM)"]
        BASE --> BASE_PRED["data/processed/baseline_results.csv"]
        LLM --> LLM_CACHE["data/processed/llm_cache.jsonl<br/>(1.000 dòng cache)"]
        LLM --> LLM_RES["data/processed/llm_results.csv<br/>(1.000 dòng kết quả)"]
    end

    subgraph G5["Giai đoạn 5: Đánh giá mô hình Evaluate"]
        HAND["data/samples/nhan_tay.csv<br/>(100 nhãn tay Ground Truth)"] --> EVAL["src/evaluate.py"]
        BASE_PRED --> EVAL
        LLM_RES --> EVAL
        EVAL --> EVAL_REP["reports/ket_qua_evaluate.md"]
    end

    subgraph G6["Giai đoạn 6: Tính toán 8 chỉ số KPI"]
        PROC_L --> KPI["src/kpi.py"]
        PROC_C --> KPI
        LLM_RES --> KPI
        KPI --> CSV1["data/processed/kpi_by_area_and_snapshot.csv<br/>(Bảng 1: 36 dòng x 23 cột)"]
        KPI --> CSV2["data/processed/kpi_by_room_type_and_snapshot.csv<br/>(Bảng 2: 72 dòng x 15 cột)"]
        KPI --> CSV3["data/processed/kpi_llm_aspects_by_area.csv<br/>(Bảng 3: 252 dòng x 7 cột)"]
        KPI --> CSV4["data/processed/kpi_calendar_monthly_trend.csv<br/>(Bảng 4: 477 dòng x 7 cột)"]
    end

    subgraph G7["Giai đoạn 7: Trực quan hóa Storytelling"]
        CSV1 --> VIZ["src/viz.py"]
        CSV2 --> VIZ
        CSV3 --> VIZ
        CSV4 --> VIZ
        VIZ --> FIG_PRICE["figures/fig01_1, fig01_2, fig02_1, fig02_2<br/>(Giá & Phân khúc giá thấp)"]
        VIZ --> FIG_AVAIL["figures/fig03_1, fig03_2, fig04<br/>(Độ khả dụng & Phòng khả dụng thấp)"]
        VIZ --> FIG_RATING["figures/fig05, fig06<br/>(Đánh giá cao & Phòng chưa đánh giá)"]
        VIZ --> FIG_STORY["figures/fig07, fig08, fig09<br/>(Không hài lòng, Khía cạnh & Xu hướng lịch)"]
    end
```

---

## 2. Bản Đồ Phụ Thuộc Tập Trung `configs/porto.yaml`

Toàn bộ các ngưỡng tính toán, đường dẫn và danh mục nghiệp vụ đều được tham số hóa trong `configs/porto.yaml`. Bảng dưới đây giúp sinh viên hiểu rõ việc điều chỉnh bất kỳ tham số nào sẽ tác động đến những module nào trong hệ thống:

| Khối tham số / Khóa YAML | Ý nghĩa nghiệp vụ | Các module chịu ảnh hưởng trực tiếp |
|---|---|---|
| `city: porto` | Định danh thành phố mục tiêu, dùng để lọc dữ liệu trong cơ chế phân giải kép và sinh nhãn `ALL_PORTO` | `run_pipeline.py`, `qa.py`, `baseline.py`, `llm.py`, `evaluate.py`, `kpi.py`, `viz.py` |
| `data_root: portugal/norte/porto` | Đường dẫn phân cấp trên máy chủ Inside Airbnb để ghép URL tải dữ liệu | `download.py` |
| `currency: EUR` | Đơn vị tiền tệ của Bồ Đào Nha, hiển thị trên biểu đồ và kiểm toán | `qa.py`, `viz.py` |
| `snapshots` (4 mốc) | 4 mốc thời gian quét dữ liệu (`2025-09-21`, `2025-12-25`, `2026-03-26`, `2026-06-23`) | `run_pipeline.py`, `download.py`, `qa.py`, `kpi.py`, `viz.py` |
| `primary_snapshot: "2026-06-23"` | Mốc thời gian chuẩn mới nhất, dùng cho NLP (`baseline.py`, `llm.py`) và đối chiếu KPI giá | `run_pipeline.py`, `baseline.py`, `llm.py`, `kpi.py`, `viz.py` |
| `datacode: DSE2049-C06-G02-porto` | Mã định danh duy nhất của nhóm, dùng lọc từ `group_listings.csv` / `group_reviews.csv` khi fallback | `qa.py`, `baseline.py`, `llm.py` |
| `assignments` (`directory`, `listings_file`, `reviews_file`, `areas_file`) | Đường dẫn tới các tệp phân công của nhóm; nếu thiếu sẽ tự kích hoạt cơ chế Dual-Resolution sang `group_*.csv` | `run_pipeline.py`, `qa.py`, `baseline.py`, `llm.py` |
| `qa` (`max_score_rating: 5.0`, `min_score_rating: 1.0`, `min_nights_cap: 365`, `dedupe_keys: [id , last_scraped]`, `high_rating_threshold: 4.5`) | Các tham số kiểm toán chất lượng dữ liệu trong `qa.py` (kết hợp 29 quy tắc `RULES` tại `qa.py:L13-L51`) | `qa.py` (và ngưỡng `4.5` dùng đồng bộ sang `kpi.py`) |
| `llm.aspects` (7 khía cạnh) | Danh sách 7 khía cạnh trải nghiệm chuẩn hóa: `[location, cleanliness, host, value, amenities, noise, safety]` | `llm.py`, `evaluate.py`, `kpi.py`, `viz.py` (cùng `baseline.aspects` regex cho đúng 7 khía cạnh) |
| `llm.cache: "data/processed/llm_cache.jsonl"` | Tệp lưu trữ kết quả gọi API Gemini, tránh tốn kém chi phí và token | `llm.py`, `kpi.py` (fallback khi thiếu `llm_results.csv`) |
| `kpi.area_col: "analysis_area"` | Tên cột chứa 8 vùng địa lý `A01` đến `A08` dùng trong gom nhóm groupby | `qa.py`, `kpi.py`, `viz.py` |
| `kpi.total_area_label: "ALL_PORTO"` | Nhãn dòng tổng hợp toàn bộ 1.000 căn hộ toàn mẫu Porto | `kpi.py`, `viz.py` |
| `seed: 42` | Hạt giống tái lập cấu hình trong YAML | Cấu hình chung (`configs/porto.yaml`) |

> **Lưu ý về cấu hình `viz`:** `configs/porto.yaml` **không** có khối `viz:` riêng. Module `src/viz.py` đọc `city`, `currency`, `snapshots`, `primary_snapshot`, `kpi.total_area_label` từ `configs/porto.yaml` (nếu truyền `--config`), còn bảng màu Okabe-Ito (`HIGHLIGHT = "#0072B2"`, `CONTRAST = "#D55E00"`, `CONTEXT = "#B8C0C8"`) và độ phân giải `dpi=220` được định nghĩa trực tiếp trong `src/viz.py`.

---

## 3. Bộ 15 Câu Hỏi Vấn Đáp Liên Module (Cross-Module Oral Questions)

Các câu hỏi dưới đây thường được giảng viên hỏi xoáy nhằm kiểm tra xem sinh viên có hiểu rõ sự kết nối xuyên suốt giữa các module hay chỉ học vẹt phần mình làm:

### Câu 1: Cơ chế Phân giải kép (Dual-Resolution) hoạt động như thế nào và vì sao hệ thống không bị lỗi khi thiếu file `porto_listings.csv`?
- **Trả lời:** Cơ chế Dual-Resolution được thiết kế tại `qa.py:L497-L639`, `run_pipeline.py:L92-L112` và `baseline.py:L24-L54`. Ưu tiên 1 là tìm tệp chỉ định trong YAML hoặc tệp riêng của từng thành phố (`porto_listings.csv`); nếu không thấy, hệ thống tự động chuyển sang Ưu tiên 2 là mở tệp tổng hợp dùng chung của cả khóa (`group_listings.csv`) rồi lọc các dòng khớp `datacode` (`DSE2049-C06-G02-porto`) hoặc `city == 'porto'`.
- **Điểm chốt:** Nhờ cơ chế này, dù người chấm bài có xóa các file riêng của Porto thì pipeline vẫn chạy thành công 100% nhờ tự trích xuất từ file tổng hợp.

### Câu 2: Chính sách làm sạch nhẹ (Soft-Cleaning Policy) trong QA khác gì so với cách làm sạch thông thường?
- **Trả lời:** Trong cách làm truyền thống, các dòng dữ liệu lỗi thường bị `dropna()` hoặc xóa bỏ thẳng tay, làm méo mó kích thước mẫu nghiên cứu. `qa.py:L332-L359` áp dụng chính sách làm sạch nhẹ: giữ nguyên kích thước mẫu, gắn cờ kiểm toán (`flag_missing_price`, `flag_price_outlier`, `flag_missing_calendar_price`, `flag_repeated_review_id_cross_snapshot`), chỉ chuyển giá trị bất hợp lệ sang `NaN` (ví dụ giá `<= 0`) và chỉ xóa bản ghi trùng khóa chính hoàn toàn hoặc ngày lịch thiếu/lỗi không thể định danh.
- **Điểm chốt:** Giữ nguyên vẹn mẫu đúng 1.000 listing, 365.000 dòng calendar và 5.000 review mỗi mốc để bảo toàn tính đại diện thống kê cho các phân tích về sau.

### Câu 3: Dữ liệu giá tiền được chuẩn hóa thế nào từ định dạng châu Âu xuyên suốt từ QA sang KPI?
- **Trả lời:** Dữ liệu gốc Inside Airbnb chứa ký tự tiền tệ `$`, `EUR` và dấu phẩy thập phân kiểu châu Âu (ví dụ `1.200,50`). Hàm `parse_price_value()` tại `qa.py:L100-L141` và `kpi.py:L61-L102` loại bỏ ký tự tiền tệ, xử lý dấu phân cách hàng nghìn và đổi dấu phẩy thập phân thành dấu chấm số thực `float`.
- **Điểm chốt:** Giúp pandas thực hiện được các phép tính toán học và tính trung vị/IQR, tránh hoàn toàn lỗi `TypeError` do lưu dưới dạng chuỗi ký tự.

### Câu 4: Vì sao KPI giá chỉ được tính toán trên mốc chuẩn `2026-06-23` còn các mốc khác nhận giá trị `NaN`?
- **Trả lời:** Theo quy ước thống nhất của nhóm tại `kpi.py:L313-L314, L793`, dữ liệu giá ở các mốc lịch sử không đồng nhất (trong `qa_report.csv`, tỷ lệ `missing_price` các mốc `2025-09-21`, `2025-12-25`, `2026-03-26`, `2026-06-23` lần lượt là 5.6%, 100%, 5.3%, 2.0%), nên nhóm quy ước chỉ tính KPI 1 và KPI 2 trên mốc mới nhất `primary_snapshot = "2026-06-23"` và đặt `NaN` ở 3 mốc cũ.
- **Điểm chốt:** Việc điền `NaN` cho 3 mốc cũ thể hiện tính trung thực khoa học của dữ liệu, tránh suy diễn hoặc so sánh biến động giá trên chuỗi thời gian không đầy đủ.

### Câu 5: Chỉ số KPI 2 (So sánh giá tương đối) được tính toán và phân rã như thế nào?
- **Trả lời:** Tại `kpi.py:L349-L354, L610-L615`, KPI 2 (`low_price_listing_share_pct`) không so sánh trực tiếp giá mọi căn hộ với một ngưỡng chung, mà so sánh giá của từng căn hộ với giá trung vị toàn mẫu Porto **theo từng loại phòng riêng biệt** (`Entire home/apt` so với trung vị Entire home toàn mẫu; `Private room` so với trung vị Private room toàn mẫu).
- **Điểm chốt:** Tránh lỗi nghịch lý Simpson (Simpson's Paradox) và so sánh khập khiễng giữa căn hộ nguyên căn với phòng riêng lẻ.

### Câu 6: Cơ chế lưu cache JSONL trong `llm.py` giúp tiết kiệm chi phí và chống gián đoạn ra sao?
- **Trả lời:** Hàm `doc_cache()` và `trich_xuat()` tại `llm.py:L76-L112` đọc tệp `llm_cache.jsonl` trước khi gọi API Gemini; khóa tra cứu cache là `khoa_cache = f"{MODEL}|{van_ban}"` (`llm.py:L88`). Nếu khóa đã tồn tại trong cache thì tái sử dụng ngay kết quả JSON mà không gọi API; nếu chạy mới, mỗi kết quả thành công được `append` ngay vào tệp `.jsonl`.
- **Điểm chốt:** Giúp nhóm không tốn phí gọi API khi chạy lại nhiều lần (hoặc dùng `--skip-llm` khi chấm bài offline), đồng thời nếu gặp lỗi mạng hoặc lỗi hạn mức 429 (`HetHanMuc`), lần chạy sau tiếp tục từ các mẫu chưa có trong cache.

### Câu 7: Tại sao cần xây dựng cả mô hình Baseline VADER khi đã có LLM Gemini mạnh mẽ hơn?
- **Trả lời:** Mô hình `baseline.py:L57-L84` sử dụng VADER kết hợp regex theo từ điển luật đóng vai trò hệ quy chiếu đối chứng khoa học (Benchmark).
- **Điểm chốt:** Module `evaluate.py` so sánh cả 2 mô hình với tập 100 nhãn tay để định lượng cụ thể mức cải thiện (ví dụ LLM đạt Sentiment Accuracy `0.9400` / Macro F1 `0.5958` so với Baseline `0.8600` / `0.4931`), chứng minh tính hiệu quả của việc dùng LLM.

### Câu 8: Sự khác biệt giữa Micro F1 và Macro F1 trong đánh giá 7 khía cạnh tại `evaluate.py` là gì?
- **Trả lời:** Tại `evaluate.py:L117-L204`, Micro F1 gom toàn bộ True Positive, False Positive, False Negative của cả 7 khía cạnh vào tính một lượt (bị chi phối bởi khía cạnh xuất hiện nhiều như `location`, `amenities`), còn Macro F1 tính F1 riêng cho từng khía cạnh rồi lấy trung bình cộng (coi 7 khía cạnh bình đẳng).
- **Điểm chốt:** Macro F1 phản ánh trung thực năng lực nhận diện của mô hình trên các khía cạnh ít xuất hiện (như `safety`, `value`), tránh điểm tổng thể bị che lấp bởi các khía cạnh phổ biến.

### Câu 9: Notebook `extract_reviews.ipynb` kết nối như thế nào với tập nhãn tay và module Evaluate?
- **Trả lời:** Notebook `extract_reviews.ipynb` quét 4 tệp raw `reviews.csv.gz`, dùng 100 mã `review_id` được giao để lọc nội dung `comments`, `date`, `reviewer_name` và xuất ra Excel cho thành viên gán nhãn thủ công.
- **Điểm chốt:** Kết quả gán nhãn tay được lưu thành `data/samples/nhan_tay.csv` (mã hóa `windows-1252`, kèm bản sao `hand_labeled_reviews.csv` giống hệt từng byte) để `evaluate.py:L57` (`load_and_merge_data`, tự động tìm `nhan_tay*.csv` tại `L294-L308`) nạp làm Ground Truth chấm điểm mô hình.

### Câu 10: Tối ưu hóa hiệu năng bằng Set Lookup O(1) trong `kpi.py` đã giải quyết bài toán trên 365.000 dòng calendar như thế nào?
- **Trả lời:** Ở `kpi.py:L632-L640` và `L409-L445`, thay vì lọc lặp đi lặp lại trên 365.000 dòng calendar để tìm căn hộ có độ khả dụng thấp (`mean < 0.20`, tức `< 20%` số ngày mở bán), code tính trước một lần `low_avail_set = set(...)` bằng vector hóa `groupby`.
- **Điểm chốt:** Phép kiểm tra tập hợp `sub_listing_ids & low_avail_set` đạt tốc độ tra cứu $O(1)$, giúp giảm đáng kể thời gian chạy pipeline trên cả 4 mốc snapshot.

### Câu 11: Bốn bảng CSV do KPI sinh ra phục vụ cho 12 biểu đồ trực quan hóa như thế nào?
- **Trả lời:** `viz.py:L122` (`load_data`) nạp 4 bảng CSV: `kpi_by_area_and_snapshot.csv` và `kpi_by_room_type_and_snapshot.csv` phục vụ nhóm biểu đồ giá (`fig01_1`, `fig01_2`, `fig02_1`, `fig02_2`), khả dụng (`fig03_1`, `fig03_2`, `fig04`), rating (`fig05`, `fig06`) và tỷ lệ không hài lòng (`fig07`); `kpi_llm_aspects_by_area.csv` phục vụ `fig08`; `kpi_calendar_monthly_trend.csv` phục vụ `fig09`.
- **Điểm chốt:** Tách biệt hoàn toàn lớp tính toán (`kpi.py`) và lớp đồ họa (`viz.py`), giúp `viz.py` không bao giờ đọc trực tiếp dữ liệu thô và đảm bảo thống nhất số liệu báo cáo.

### Câu 12: Nguyên tắc kiểm định toàn vẹn trong `viz.py` bắt lỗi lệch tỷ lệ lịch với dung sai `0.011` điểm % có ý nghĩa gì?
- **Trả lời:** Tại `viz.py:L169-L175`, hàm `load_data()` kiểm tra `available_days <= total_calendar_days` và đối chiếu `abs((available_days / total_calendar_days * 100) - calendar_available_rate_pct) <= 0.011` (dung sai làm tròn 2 chữ số thập phân là `0.011` điểm %).
- **Điểm chốt:** Phát hiện ngay nếu file CSV KPI bị sửa tay làm sai lệch giữa tử số/mẫu số và tỷ lệ phần trăm trước khi vẽ biểu đồ.

### Câu 13: Vì sao biểu đồ `fig01_1` và `fig01_2` dùng trung vị toàn mẫu có sẵn thay vì tính trung bình của các trung vị khu vực?
- **Trả lời:** Tại `viz.py`, đường tham chiếu `ALL_PORTO` đọc trực tiếp giá trị `median_price_eur` đã tính trên toàn bộ mẫu (`ALL_PORTO`) từ bảng KPI, chứ không lấy trung bình cộng các trung vị của 8 vùng `A01`-`A08`.
- **Điểm chốt:** Về mặt toán học thống kê, trung bình của các trung vị không bằng trung vị tổng thể do số lượng căn hộ ở từng khu vực phân bố không đều.

### Câu 14: Vì sao phân tích khía cạnh phàn nàn (`fig08`) chỉ lấy mốc mới nhất thay vì cộng dồn 4 mốc?
- **Trả lời:** Tại `viz.py:L570` (`latest_snapshot`), hàm chỉ lấy snapshot mới nhất `2026-06-23` vì tập 1.000 mẫu LLM được chọn độc lập cho bài toán phân tích đánh giá tại mốc chuẩn; cộng dồn qua 4 mốc sẽ gây lặp và sai bản chất tỷ lệ.
- **Điểm chốt:** Phản ánh trung thực tỷ lệ phàn nàn theo 7 khía cạnh trên tập mẫu LLM hợp lệ mà không tạo ra chuỗi thời gian giả.

### Câu 15: Toàn bộ hệ thống kiến trúc Inside Airbnb Porto phục vụ yêu cầu ra quyết định nào của Hiệp hội Du lịch Porto?
- **Trả lời:** Hệ thống trả lời 3 nhóm câu hỏi cốt lõi cho PTA: (1) Chênh lệch mặt bằng giá và tỷ trọng phòng giá thấp theo 8 vùng `A01`-`A08` và loại phòng tại mốc chuẩn `2026-06-23`; (2) Tình trạng mở bán/khả dụng trên lịch 365 ngày (tỷ lệ ngày khả dụng và tỷ lệ phòng khả dụng thấp `< 20%`); (3) Chất lượng dịch vụ thực tế qua rating `>= 4.5`, phòng chưa có rating và 7 khía cạnh khen/chê trích xuất bằng LLM.
- **Điểm chốt:** Tạo thành một pipeline phân tích khép kín, có kiểm toán dữ liệu (QA), kiểm định mô hình NLP (`evaluate.py`) và trực quan hóa chuẩn mực phục vụ báo cáo quản lý du lịch đô thị.
