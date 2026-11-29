# PHÂN TÍCH BÁO CÁO CHÍNH THỨC (PDF) & CẨM NANG ÔN VẤN ĐÁP THỰC CHIẾN

> **Báo cáo đối chiếu:** [2627-LTXLDL-Airbnb-dse2049_6-nhom02-report.pdf](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/2627-LTXLDL-Airbnb-dse2049_6-nhom02-report.pdf) (`16` trang PDF; đánh số trang in `1-15` từ Mục lục, tức `Trang PDF = Trang in + 1`)  
> **Chuẩn hỏi & chấm điểm:** 5 dạng câu hỏi x 4 mức lũy tiến (`90 giây/câu`) theo [DE_THI_THU_VAN_DAP.md](DE_THI_THU_VAN_DAP.md) & [PHAN_TICH_DE_THI_THU.md](PHAN_TICH_DE_THI_THU.md)

---

## 1. CẤU TRÚC TỔNG THỂ BÁO CÁO PDF & BẢN ĐỒ TRANG TRỌNG TÂM

Báo cáo gồm **5 Chương**, **9 biểu đồ nhúng** (từ bộ 12 PNG trong `figures/`, bỏ lại 3 hình bổ trợ `fig01_2`, `fig02_2`, `fig09`) và **1 Phụ lục kỹ thuật**:

| Trang PDF | Trang in | Chương / Mục trong Report PDF | Hình / Bảng nhúng | Mức độ hay bị hỏi | Trọng tâm ôn tập |
| :---: | :---: | :--- | :--- | :---: | :--- |
| **1** | Bìa | Tên đề tài, lớp `2627I_UET.DSE2049_6`, 3 giảng viên | Logo UET | Tham khảo | Nhận diện đúng lớp & nhóm `nhom02`. |
| **2** | 1 | Mục lục 5 Chương | Danh mục 5 chương | Tham khảo | Nắm mạch kể chuyện 5 chương. |
| **3-4** | 2-3 | **Chương 1:** `1.1` Bối cảnh/PTA, `1.2` **6 kết luận neo + 3 giới hạn**, `1.3` Pipeline & Phân công | Bảng 5 thành viên | **Rất cao** | Câu chốt điều hành, 3 giới hạn nền tảng, phân vai & bẫy thứ tự pipeline. |
| **5-6** | 4-5 | **Chương 2:** `2.1` Kiểm toán QA, `2.2` Khuyết thiếu & Schema Drift, `2.3` Mẫu bình luận & Giới hạn | Bảng QA 4 kỳ | **Rất cao** | Lý do chọn `2026-06-23`, Soft-Cleaning giữ 1.000 phòng, `price_outlier` Tukey. |
| **7** | 6 | **Chương 3 (`3.1`):** Giá niêm yết & tiếp cận giá mềm (KPI 1 & KPI 2) | `fig01_1`, `fig02_1` | **Rất cao** | `118,41 €`, `125 €` vs `67,5 €`, chênh `27,67%` (`A02` vs `A08`), `điểm phần trăm`. |
| **8-9** | 7-8 | **Chương 3 (`3.2`):** Lịch mở bán & khả dụng thấp (KPI 3 & KPI 4) | Bảng 4 kỳ, `fig03_1`, `fig03_2`, `fig04` | **Rất cao** | `68,32%-74,03%`, `A06 59,05%`, `A02 75,61%`, bẫy `occupancy` & chữ "mùa vụ". |
| **9-11** | 8-10 | **Chương 3 (`3.3`):** Cơ cấu phòng, chủ đa căn & Rating (KPI 5 & KPI 6) | Bảng 9 vùng, `fig06`, `fig05` | **Cao** | `87,50%` nguyên căn, `77,70%` đa căn, `88,51% >= 4,5`, *positivity bias*. |
| **12-14** | 11-13 | **Chương 4 (`4.1`, `4.2`):** Khai phá AI/LLM (KPI 7 & KPI 8) | `fig07`, Bảng 7 khía cạnh, `fig08` | **Rất cao** | Lý do gộp `mixed+negative`, multi-label, **bẫy lệch số PDF vs CSV hiện tại**. |
| **15-16** | 14-15 | **Chương 5 (`5.1`, `5.2`):** 4 khuyến nghị PTA & Phụ lục 8 KPI | Bảng Phụ lục 8 KPI | **Cao** | Gắn số liệu với 4 hành động PTA & sửa tên/định nghĩa cột ở Phụ lục. |

---

## 2. PHÂN TÍCH CHI TIẾT TỪNG CHƯƠNG (THEO RUBRIC 4 MỨC)

### 2.1. Chương 1: Tổng quan, Mục tiêu PTA & Phân công (PDF Page 3-4)
- **Nội dung & số liệu cốt lõi cần thuộc:**
  - **Đối tượng phục vụ:** **Hiệp hội Du lịch Porto (PTA)** cho 2 nhóm quyết định: (1) điều tiết khách từ vùng lõi quá tải (`A01-A02`) sang vùng đệm (`A07-A08`), (2) nâng chuẩn vận hành giảm tiếng ồn đêm và cải thiện tiện nghi.
  - **Dữ liệu:** 8 phân vùng `A01-A08`, 4 mốc: `2025-09-21` (Thu), `2025-12-25` (Đông), `2026-03-26` (Xuân), `2026-06-23` (Hè).
  - **6 kết luận neo (Page 3):** Giá trung vị hè `118,41 €/đêm` (`A02 131,50 €` cao hơn `A08 103,00 €` `27,67%`); phòng giá mềm `A08 60,47%`, `A07 58,54%` vs `A02 42,74%`; `87,50%` nguyên căn (`875/1.000`) & `77,70%` chủ đa căn; `88,51%` đạt `>= 4,5/5,0` (trung vị `4,80/5,0`), unrated giảm `5,00% -> 2,50%`; mở bán `68,32%-74,03%` (`A06` thấp nhất `59,05%`); không hài lòng LLM (bản in PDF ghi `16,00%`, CSV cập nhật `16,30%`).
- **Mức 2 & Mức 4 (Lý do & 3 giới hạn nền tảng trên Page 3):**
  1. Tập mẫu **panel cố định `1.000` cơ sở** (chưa đo nguồn cung mới mở/rời thị trường; `ALL_PORTO` chỉ đại diện mẫu phân công).
  2. Giá là **giá niêm yết theo đêm** (chưa tính phí dọn dẹp, thuế du lịch, chiết khấu dài ngày).
  3. Lịch `calendar` **gộp chung ngày đã đặt và ngày chủ nhà tự khóa** (không phải tỷ lệ lấp đầy).
- **Điểm yếu / Bẫy ở Chương 1:** Mục `1.3` PDF viết thứ tự `kpi` trước `baseline, llm, evaluate`, và bảng phân công thiếu `run_pipeline.py`, `porto.yaml`, `extract_reviews.ipynb`, `AI_USAGE.md` cùng 3 MSSV (xem Mục 3).

### 2.2. Chương 2: Kiểm định chất lượng & Chuẩn hóa dữ liệu (PDF Page 5-6)
- **Bảng số liệu kiểm toán 4 kỳ (Page 5 - khớp 100% [qa_report.csv](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/qa_report.csv)):**

| Mốc Snapshot | Quy mô (`Listings / Calendar / Reviews`) | `missing_price` | `price_outlier` (`Q3 + 1.5*IQR`) | Cột `price` trên `calendar` |
|---|---:|---|---|---|
| `2025-09-21` (Thu) | `1.000 / 365.000 / 5.000` | `56` (`5,60%`) | `77` (`7,70%`) | Có cột nhưng `100% NaN` (`365.000`) |
| `2025-12-25` (Đông) | `1.000 / 365.000 / 5.000` | `1.000` (`100,0%`) | `0` (`0,00%`) | Có cột nhưng `100% NaN` (`365.000`) |
| `2026-03-26` (Xuân) | `1.000 / 365.000 / 5.000` | `53` (`5,30%`) | `64` (`6,40%`) | Khuyết cột `price` (`missing_calendar_price_column`) |
| `2026-06-23` (Hè, chuẩn) | `1.000 / 365.000 / 5.000` | `20` (`2,00%`) | `77` (`7,70%`) | Khuyết cột `price` (`missing_calendar_price_column`) |

- **Toàn vẹn & ổn định:** `duplicate_listing_key = 0`, `duplicate_calendar_keys = 0`, `duplicate_review_keys = 0`; `missing_review_text = 0`; `conflicting_identity_cross_snapshot = 0` trên `5.000` review lặp cả 4 kỳ; mọi `kpi_delta = 0,0`.
- **Mức 2 & Mức 4 (Lý do thiết kế & Hạn chế):**
  - **Soft-Cleaning (`apply_qa_policy`):** Giữ nguyên panel `1.000 / 365.000 / 5.000`. Nếu `dropna()` khi thiếu `price`, kỳ `2025-12-25` sẽ bị xóa sạch `1.000/1.000` phòng và làm sập luôn KPI 3, 4, 5, 6 mùa đông. Với `price_outlier`, chỉ gắn cờ `flag_price_outlier` vì đó là bất động sản hạng sang thật, rồi dùng **Median + IQR** chống nhiễu.
  - **Lý do chọn `2026-06-23` tính giá:** Độ phủ giá cao nhất (`980/1.000` = `98,00%`), còn `2025-12-25` khuyết 100% nên không so sánh biến động giá Đông - Hè.
  - **Schema Drift `calendar`:** `check_calendar()` chỉ `require` `{"date", "available", "listing_id"}`, rẽ nhánh `if "price" in calendar.columns:` để không crash ở 2 kỳ 2026, đồng thời Two-pass `run_qa()` đảm bảo 4 kỳ xuất bộ cột `flag_*` đồng nhất.
  - **Giới hạn kỹ thuật trong `src/qa.py`:** `outlier()` tính Tukey gộp toàn bảng chưa tách `room_type`; `parse_price_value()` (`L134`) kiểm `len(parts) > 2` nên `"1.200"` bị hiểu thành `1.2`; `load_config()` (`L77`) check `max_score_rating` trên `config` thay vì `qa`.

### 2.3. Chương 3: Phân tích thị trường Airbnb Porto (PDF Page 7-11)
- **Mục 3.1 - Mặt bằng giá & Tiếp cận giá mềm (KPI 1 & KPI 2 - Page 7, hình `fig01_1`, `fig02_1`):**
  - **Số liệu neo:** Toàn mẫu `118,41 €/đêm` (`n=980`, `mean = 145,60 €`, `IQR = 69,00 €`); **Nguyên căn `125,00 €`** (`n=856`) gấp `1,85` lần **Phòng riêng `67,50 €`** (`n=124`). Vùng `A02` đắt nhất (`131,50 €`), `A01` (`126,50 €`), `A03` (`123,00 €`), `A06` (`118,33 €`), `A05` (`116,00 €`), `A07` (`115,00 €`), `A04` (`107,50 €`), `A08` rẻ nhất (`103,00 €`) -> chênh **`27,67%`** (trên tiêu đề ảnh `fig01_1` làm tròn `:.0f%` thành `28%`).
  - **KPI 2 (dùng ngưỡng riêng từng `room_type`):** Toàn mẫu `50,51%`; `A08` **`60,47%`** và `A07` **`58,54%`** dẫn đầu, cao hơn lõi `A02` (`42,74%`) **`17,73 điểm phần trăm`** (`fig02_1`).
  - **Mức 2 & Mức 4:** Vì `Entire` đắt gần gấp đôi `Private` và cơ cấu phòng giữa các vùng rất lệch (`A01` `96,72%` nguyên căn vs `A06` `76,38%`), nên phải tách ngưỡng theo `room_type` (tránh Simpson's Paradox) và dùng `Median`/`IQR` thay `Mean`. Nếu đọc hình bổ trợ `fig01_2` / `fig02_2`, phải lưu ý cỡ mẫu Phòng riêng rất nhỏ (`A01 n=4`, `A07 n=7`, `A02 n=8`).
- **Mục 3.2 - Lịch mở bán & Khả dụng thấp (KPI 3 & KPI 4 - Page 8-9, Bảng 4 kỳ, `fig03_1`, `fig03_2`, `fig04`):**
  - **Số liệu neo:** Trên `1,46` triệu dòng calendar, KPI 3 qua 4 mốc là **`70,39%`** -> **`74,03%`** -> **`68,32%`** -> **`68,37%`**; KPI 4 (`< 20%` ngày) là **`7,80%` (78)** -> **`7,10%` (71)** -> **`6,10%` (61)** -> **`7,70%` (77)**. Tại `2026-06-23`, `A02` mở bán cao nhất (`75,61%`, chỉ `2,50%` khả dụng thấp), ngược lại `A08` (`11,54%` khả dụng thấp; Phòng riêng tới `30,77%`) và `A06` (`59,05%` mở bán, `11,02%` khả dụng thấp) vận hành ngắt quãng nhất.
  - **Mức 2 & Mức 4:** Trên `fig03_1`, chọn tháng kế tiếp mốc cuối (`07/2026`) và so **mốc đầu `21/09/2025` (`66,66%`) với mốc cuối `23/06/2026` (`43,17%`)** để chống *cherry-picking*; trên `fig03_2` và `fig04`, dùng chung thang màu và tô `#D9D9D9` + `"N/A"` cho ô thiếu. **Bẫy phản biện:** Text PDF dùng chữ *"theo mùa"*, nhưng chính footer `fig03_1` / `fig03_2` cảnh báo các snapshot là 365 ngày tương lai chồng lấn (chịu ảnh hưởng *booking lead time*) và **không đo được occupancy rate hay chứng minh mùa vụ**.
- **Mục 3.3 - Cơ cấu nguồn cung & Điểm đánh giá (KPI 5 & KPI 6 - Page 9-11, Bảng 9 vùng, `fig06`, `fig05`):**
  - **Số liệu neo:** `87,50%` nguyên căn (`A01 96,72%`, `A07 94,35%`, `A02 93,33%` vs `A06 76,38%`); **`77,70%` chủ nhà đa căn** (`>= 2` căn; `A02` tới **`91,67%`** vs `A06 66,14%`). Chất lượng: **`88,51%`** đạt `>= 4,5/5,0` (median `4,80/5,0`; `A02` dẫn đầu `94,74% = 108/114`, `A08` thấp nhất `84,13%`); tỷ lệ chưa có đánh giá (KPI 6) giảm từ `5,00%` xuống **`2,50%`** (`A07` chỉ `0,81%`, riêng Phòng riêng `A04` trên `fig06` tới `31,25%` với `n=16`).
  - **Mức 2 & Mức 4:** Phân biệt mẫu số KPI 5 (`rating.notna()`, `975`) vs KPI 6 (`active_listings`, `1.000`); không coi `unrated` là chất lượng kém; lưu ý thiên lệch tích cực (*positivity bias*) của điểm sao nên cần Chương 4 (LLM) để bóc tách điểm nghẽn thật.

### 2.4. Chương 4: Khai phá đánh giá bằng AI (PDF Page 12-14)
- **Mục 4.1 (KPI 7 - Page 12, `fig07`) & Mục 4.2 (KPI 8 - Page 12-14, Bảng 7 khía cạnh, `fig08`):**
  - **Ý tưởng cốt lõi:** Vì điểm sao trung vị cao (`4,80/5,0`) và du khách thường khen lịch sự trước khi phàn nàn (*"vừa khen vừa chê"* - `mixed`), nhóm dùng `gemini-3.5-flash-lite` (Pydantic `DynamicReviewInfo` + cache JSONL) trên `1.000` bình luận (`Mẫu LLM = x`) và hợp nhất **`mixed + negative`** thành `llm_dissatisfaction_rate_pct` (KPI 7) thay vì chỉ nhìn `negative` thuần (`0,20%` = 2 lượt).
  - **Kết luận nghiệp vụ không đổi dù có lệch phiên bản số:** Hai thế mạnh lớn nhất của Porto là **Vị trí (`location`)** và **Chủ nhà (`host`)**; hai điểm nghẽn bị chê nhiều nhất toàn thành là **Tiện nghi (`amenities`)** và **Tiếng ồn đêm (`noise`)**; riêng ngoại ô `A06` là vùng duy nhất có phàn nàn dẫn đầu là **Vị trí (`location`)**.
  - **Mức 4 (Giới hạn bắt buộc):** (1) Đơn vị quan sát là **1.000 review**, không so ngang với tỷ lệ trên **1.000 listing** ở Chương 3; (2) `fig08` là bài toán **multi-label** nên không cộng dồn % các khía cạnh; (3) mẫu LLM tĩnh dùng chung nên chỉ lấy 1 snapshot (`latest_snapshot`) không cộng lặp 4 kỳ; (4) mô hình LLM có sai số (cần dẫn `ket_qua_evaluate.md`), và tỷ lệ nhắc thấp ở `safety` (`0,4%-0,5%`) phản ánh ít được nhắc khi không có sự cố.
  - **Bổ sung phần PDF bị thiếu (`ket_qua_evaluate.md`):** Trên `100` nhãn tay (`nhan_tay.csv`, `windows-1252`, `pos=84, mix=16, neg=0`), **LLM** đạt Sentiment Accuracy `0.9400` / Macro F1 `0.5958` (vs Baseline `0.8600` / `0.4931`); Aspect Pos Micro F1 `0.8275` (vs `0.7231`); Aspect Neg Micro F1 `0.7442` (vs `0.3750`) - chứng minh lý do không dùng Baseline VADER thay LLM.

### 2.5. Chương 5: Kết luận, 4 Khuyến nghị PTA & Phụ lục (PDF Page 15-16)
- **4 khuyến nghị hành động gắn trực tiếp với số liệu (Page 15):**
  1. **Điều tiết khách sang `A07-A08` (*"Beyond the Douro Riverbank"*):** Giảm tải giá cao (`126,50-131,50 €`) & tiếng ồn ở `A01-A02` nhờ `A07-A08` có `58,54%-60,47%` phòng giá mềm và `84,13%-88,62%` đạt `>= 4,5` sao.
  2. **Ban hành *"Porto Acoustic Comfort Guidelines"* tại `A01-A02`:** Cửa kính cách âm 2 lớp, rèm dày, nút bịt tai cho nhà cổ sát phố đi bộ.
  3. **Kích hoạt nguồn cung thời vụ & kết nối giao thông `A06`:** Tập huấn định giá linh hoạt cho chủ nhà cá nhân và phát hành bản đồ số Metro do Porto / STCP (`15-20` phút) vì `A06` mở bán thấp nhất (`59,05%`) và bị chê `location` nhiều nhất.
  4. **Roundtable với chủ nhà đa căn (`77,70%`, `91,67%` tại `A02`):** Chuẩn hóa điều hòa/quạt mùa hè và hỗ trợ hành lý nhà cổ không thang máy để xử lý điểm nghẽn số 1 (`amenities`).

---

## 3. BẢNG ĐỐI CHIẾU SAI LỆCH GIỮA REPORT PDF VÀ `full_code` / TÀI LIỆU KHÁC

Đây là những điểm **cực kỳ quan trọng** giúp bạn không bị bất ngờ nếu giảng viên mở song song file PDF và thư mục `full_code/` khi chấm vấn đáp:

| Hạng mục | Trong Report PDF | Trong `full_code/` (`src/`, `reports/`, `kpi_*.csv`, `figures/`) | Cách giải thích chuẩn khi bị hỏi (Mức 4) |
|---|---|---|---|
| **1. Số liệu LLM Chương 4 & 2 ảnh `p12_img1`, `p14_img1`** (Page 3, 12-15) | Sentiment: `84,00% pos / 15,80% mix / 0,20% neg`, KPI 7 = **`16,00%`**. Ảnh `p12_img1`: `A05` cao nhất `20,20%`, `A07` thấp nhất `11,94%`. Bảng Page 13: `amenities 8,10% (81)`, `location 86,90%/1,70%`, `host 67,80%/0,90%`, `cleanliness 38,30%/2,20%`, `value 14,40%/0,70%`, `noise 10,80%/6,00%`, `safety 2,60%/0,50%`. Text Page 13/15: `A02 noise 7,55%`, `A01 noise 5,82%`, `A06 location 7,00%`, `A08 amenities 10,13%` (còn ảnh `p14_img1` Page 14 vẽ `A02` tiện nghi=tiếng ồn=`8,78%`, `A06` vị trí `4,88%`). | `llm_results.csv`, `kpi_*.csv`, `data_dictionary.md`, `figures/fig07` & `fig08`: Sentiment **`83,70% pos (837) / 16,10% mix (161) / 0,20% neg (2)`**, KPI 7 = **`16,30%`**, `A03` cao nhất `20,89%`, `A01` thấp nhất `12,70%`. Bảng 7 khía cạnh: `amenities` **`8,50% (85)`** (`72,20%` khen), `location` `87,00%/1,90%`, `host` `67,90%/1,10%`, `cleanliness` `38,20%/2,50%`, `value` `12,70%/0,70%`, `noise` `10,50%/6,00%`, `safety` `2,50%/0,40%`. Theo vùng CSV: `A03` `amenities 12,66%`, `A05` `11,11%`, `A02` **`amenities 10,24%` > `noise 9,27%`** (`top_criticized_aspect` của `A02` là `amenities`!), `A01` `noise 5,29%`, `A06` `location 7,32%`, `A08` `amenities 8,86%`. | Chính nhật ký [AI_USAGE.md](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/AI_USAGE.md) (`L29`) ghi nhận lúc soạn thảo AI bị lệch `16,00%` và `81` lượt, sau đó nhóm đã đối chiếu lại CSV chuẩn hóa về `16,30%` và `85` lượt trong `data_dictionary.md`, `kpi_*.csv`, `figures/`, nhưng file PDF tĩnh chưa biên tập lại Chương 4. Kết luận cốt lõi (`amenities` #1, `noise` #2, `A06 location`) vẫn giữ nguyên. |
| **2. Thứ tự Pipeline** (Page 3-4 mục 1.3) | Viết 4 cụm: `download, qa -> kpi -> baseline, llm, evaluate -> viz, report`. | `run_pipeline.py:L24` chạy 7 bước: `download -> qa -> baseline -> llm -> evaluate -> kpi -> viz` (**`kpi` chạy sau `llm`**). | Chương báo cáo gom theo chủ đề (Thị trường -> AI), còn khi thực thi `kpi.py:L617` phải đọc `llm_results.csv` nên chạy sau `llm`. |
| **3. Đếm số quy tắc QA** (Page 5 mục 2.1) | Viết *"29 quy tắc đơn kỳ và 2 quy tắc liên kỳ (`cross_snapshot`)"*. | `src/qa.py:L13-L51`: `RULES` có **29 quy tắc tổng** = **27 đơn kỳ** (`14+7+6`) + **2 liên kỳ** (cộng thêm 2 mã báo cáo `missing_calendar_price_column`, `__overall_kpi_impact__`). | Khẳng định đúng cấu trúc `14 + 7 + 6 + 2 = 29` trong `RULES`. |
| **4. Nguồn 1.000 LLM & 100 nhãn tay** (Page 6 mục 2.3) | Nói *"trích xuất ngẫu nhiên có kiểm soát từ tập sạch 5.000 reviews"*. | Tập mẫu `1.000` `Mẫu LLM = x` và `100` `Nhãn tay = x` được đánh dấu cố định sẵn trong `configs/assignments/porto_reviews.csv`; `extract_reviews.ipynb` đọc từ `data/raw/`. | Tập sạch `reviews.csv` chứa đủ `5.000` review đó; `llm.py` lọc theo `Mẫu LLM` và merge với `reviews.csv`. |
| **5. Phụ lục 5.2** (Page 15-16) | Viết tắt `high_rating_share`, `unrated_share`; định nghĩa KPI 6 là `number_of_reviews = 0`; KPI 3 ghi `available = True`; KPI 4 bị ngắt `_pct` sang trang 16; Page 10 ngắt `ALL_PORT` / `O`. | Tên cột chuẩn CSV là `high_rating_share_pct` & `unrated_listing_share_pct`; KPI 6 (`kpi.py:L388`) đếm `review_scores_rating.isna()`; KPI 3 (`L426`) kiểm `'t'` trên `{'t','f'}`. | Trên Porto, `missing_rating_with_reviews = 0` nên hai cách tính KPI 6 cho cùng con số (`2,50%`), nhưng về code là `.isna()`. |
| **6. Các phần code có nhưng PDF không nêu** | Không trình bày `ket_qua_evaluate.md`, `Dual-Resolution`, `--skip-llm`, 3 hình `fig01_2`, `fig02_2`, `fig09`, `llm_results.csv` thực tế `1000/1000` là `en`. | Đầy đủ trong `full_code/reports/ket_qua_evaluate.md`, `run_pipeline.py`, `qa.py`, `figures/`. | Chủ động bổ sung khi giảng viên hỏi sâu Mức 3-4. |
| **7. Từ "mùa vụ" vs Footer hình** (Page 3, 8, 9) | Text Mục 3.2 gọi KPI 3 là *"Biến động mùa vụ"*. | Footer `fig03_1`/`fig03_2` và `viz_storytelling.md` cảnh báo không chứng minh mùa vụ hay occupancy từ lịch tương lai 365 ngày. | Giữ lập trường thận trọng: chỉ mô tả trạng thái lịch mở bán tại 4 thời điểm chụp. |

---

## 4. BỘ CÂU HỎI VẤN ĐÁP GIẢ LẬP BÁM SÁT TỪNG CHƯƠNG BÁO CÁO (4 MỨC x 90 GIÂY)

### Câu 1 (*Dạng 1 - Chương 1 & Chương 2*): Đóng góp cá nhân & kiểm chứng trong pipeline tạo báo cáo
- **Hỏi:** *"Dựa vào Bảng phân công trang 3-4 và Chương 2, hãy nêu một việc cốt lõi bạn trực tiếp làm để tạo ra số liệu cho báo cáo này, việc đó giải quyết vấn đề gì và bạn kiểm tra bằng cách nào?"*
- **Trả lời 4 mức (ví dụ theo vai QA/KPI/NLP/Viz):**
  - *Mức 1:* Nêu đúng module mình làm (`qa.py` 29 rules Soft-Cleaning / `llm.py` Pydantic + cache / `kpi.py` 8 KPI / `viz.py` 12 PNG `220 DPI`).
  - *Mức 2:* Giải thích bài toán thực tế của báo cáo (giá châu Âu & thiếu 100% giá ở `2025-12-25` + Schema Drift `calendar` / tránh Baseline VADER bỏ sót phàn nàn gián tiếp / tách ngưỡng `room_type` & tối ưu 1,46M dòng calendar / kiểm toán CSV chống lệch biểu đồ).
  - *Mức 3:* Dẫn đúng số liệu & hàm (Bảng Page 5 `missing_price 5,6%/100%/5,3%/2,0%`, `kpi_delta = 0,0`; `ket_qua_evaluate.md` `0.9400` vs `0.8600`; `118,41 €`, `68,37%`, `low_avail_set` `O(1)`; `viz.py:load_data` dung sai `0.011`).
  - *Mức 4:* Nêu giới hạn (panel cố định 1.000 căn, `outlier()` chưa tách `room_type`, `100` nhãn tay thiếu lớp `negative`, thiếu `llm_review_count` ở `fig07`) và cách kiểm tra (`qa_report.csv`, `--skip-llm`, `print_summary_report()`, `pytest tests/test_viz.py -q`).

### Câu 2 (*Dạng 2 - Chương 2 & 3.1*): Tại sao gắn cờ `price_outlier` không xóa & tại sao KPI 2 tách `room_type`?
- **Hỏi:** *"Mục 2.2 giữ lại 77 cơ sở `price_outlier` (`Q3 + 1.5*IQR`), còn Mục 3.1 khi tính KPI 2 lại tách riêng trung vị `125,00 €` cho nguyên căn và `67,50 €` cho phòng riêng. Vì sao chọn cách làm này, và nếu xóa 77 cơ sở hoặc dùng chung `118,41 €` thì kết quả trong Chương 3 đổi thế nào?"*
- **Trả lời 4 mức:**
  - *Mức 1:* `price_outlier` là căn hộ cao cấp thật nên chỉ gắn cờ giữ đủ `1.000` phòng và dùng `Median/IQR`; KPI 2 tách theo `room_type` vì hai loại phòng khác phân khúc giá.
  - *Mức 2:* Xóa 77 căn làm hụt mẫu cố định `A01-A08`, làm méo cả các KPI không liên quan giá (KPI 3-6, tỷ trọng `87,50%` nguyên căn). Trong khi `Entire` (`125,00 €`) đắt gấp `1,85` lần `Private` (`67,50 €`) và tỷ lệ phòng riêng ở `A06` (`23,62%`) cao hơn hẳn `A01` (`3,28%`).
  - *Mức 3:* Dẫn `qa.py:L153-L158, L336`, `qa_report.csv` (`77/0/64/77`), `kpi.py:L349-L354, L610-L615`; trên Chương 3 `mean = 145,60 €` > `median = 118,41 €` (`+23%`), `A02` có `42,74%` giá mềm (`44,95%` nguyên căn vs `12,50%` phòng riêng).
  - *Mức 4:* Nếu xóa 77 căn thì `mean_price_eur` sụt và `low_price_listing_share_pct` tăng giả tạo (mẫu số giảm `980 -> 903`); nếu dùng chung `118,41 €` thì hầu hết phòng riêng (kể cả phòng riêng `A06` giá `69,00 € > 67,50 €`) bị gán sai là "giá thấp". Lưu ý thêm hạn chế: `qa.py:outlier()` hiện vẫn tính Tukey gộp toàn bảng chưa tách `room_type`.

### Câu 3 (*Dạng 3 - Chương 3.2, 3.3 & Chương 4*): Đọc kết quả vùng `A06` vs `A02` & bẫy giới hạn
- **Hỏi:** *"Trong Chương 3 và Chương 4, vùng `A06` có lịch mở bán `59,05%` (thấp nhất, `11,02%` khả dụng thấp), `A02` mở bán `75,61%` (`94,74%` đạt `>= 4,5` sao) nhưng bị chê nhiều về tiếng ồn/tiện nghi. Các con số này tính thế nào, và có kết luận được `A06` đông khách hơn `A02` hay `A02` có chất lượng kém không?"*
- **Trả lời 4 mức:**
  - *Mức 1:* Nêu tử/mẫu số của KPI 3 (`'t' / {'t','f'}`), KPI 4 (`listing <20% ngày / tổng listing có lịch`), KPI 5 (`rating >= 4.5 / rated_count`), KPI 8 (`criticized_count / total_classified`). **Không** kết luận `A06` đông khách hơn `A02`.
  - *Mức 2:* `A06` là vùng ngoại ô (`76,38%` nguyên căn, nhiều chủ nhà cá nhân `33,86%`), nguồn cung mở lịch ngắt quãng/thời vụ và gặp bất tiện di chuyển (`location` bị chê nhiều nhất); còn `A02` là lõi di sản thương mại hóa cực cao (`91,67%` đa căn, giá `131,50 €`) nên mở bán quanh năm nhưng chịu áp lực tiếng ồn phố đêm và nhà cổ thiếu tiện nghi.
  - *Mức 3:* Dẫn Bảng 3.2 (Page 8), `fig03_2` & `fig04` (Page 9), Bảng 3.3 (Page 10: `A02 94,74% = 108/114`), Chương 4 & CSV (`A06 location 7,32% = 3/41`; `A02 amenities 10,24%`, `noise 9,27%`).
  - *Mức 4:* Ba giới hạn bắt buộc: (a) `available = 'f'` không phân biệt khách đặt với chủ nhà khóa lịch -> không đo occupancy hay chứng minh mùa vụ; (b) không so ngang tỷ lệ rating trên `listing` (`1.000`) với tỷ lệ chê trên `review` (`1.000`, riêng `A06` chỉ có `41` review); (c) điểm sao `4,80` chịu *positivity bias*.

### Câu 4 (*Dạng 4 - Chương 2, 3, 4*): Xử lý `NaN` (giá/rating/schema drift) & sai lệch khi điền giá trị giả
- **Hỏi:** *"Trong Chương 2 & 3, `2025-12-25` khuyết 100% giá, 2 kỳ 2026 mất cột `price` trong `calendar`, và `2,50%` phòng ở `2026-06-23` chưa có điểm rating (`A04` phòng riêng tới `31,25%`). Hệ thống xử lý thế nào và chuyện gì xảy ra nếu điền `0` hay giá trị kỳ khác vào?"*
- **Trả lời 4 mức:**
  - *Mức 1:* Giữ nguyên `NaN` (không xóa dòng, không điền `0`/mean/kỳ khác); mỗi KPI lọc `.dropna()` trên đúng cột tính hoặc tách thành KPI 6 (`unrated`); ở `viz.py` hiển thị `"N/A"`, nền xám `#D9D9D9` và ngắt nét `reindex(freq="MS")`.
  - *Mức 2:* `NaN` là thiếu thông tin quan sát, khác hoàn toàn giá trị thực `0 EUR` hay `0` sao; tách KPI 6 tránh nhầm phòng mới chưa có đánh giá là phòng kém chất lượng.
  - *Mức 3:* Dẫn `qa.py:L255-263, L336-342`; `kpi.py:L339-365` (gán `np.nan` cho giá 3 mốc cũ), `L378-389` (`rated_count = 975` vs `unrated = 2,50%`); `viz.py:L166-167, L444, L399-401` (và `fig09` `"Tháng biên*"` `2027-07` chỉ 30 ngày).
  - *Mức 4:* Nếu `fillna(0)` cho `rating` trống, `A02` tụt `94,74% -> 90,00%` (`108/120`), Phòng riêng `A04` tụt `72,73% -> 50,00%` và KPI 6 biến mất về `0%`; nếu điền giá hè vào `2025-12-25` sẽ tạo dữ liệu mùa đông giả; nếu bỏ nền xám trên heatmap `"Blues"`, ô thiếu trùng màu trắng của `0%`.

### Câu 5 (*Dạng 5 - Chương 1, 2, 4 & `full_code`*): Truy vết sai lệch giữa Report PDF và kết quả chạy `run_pipeline.py`
- **Hỏi:** *"Khi chạy lại `python run_pipeline.py --skip-download`, nếu thấy số Chương 4 ra `16,30%` không hài lòng và `amenities 8,50%` (khác `16,00%` và `8,10%` trong PDF), hoặc bị hụt số dòng `reviews` từ `5.000` xuống `4.986`, bạn kiểm tra bước nào trước và bằng cách nào?"*
- **Trả lời 4 mức:**
  - *Mức 1:* Nếu lệch số Chương 4 (`16,30%` vs `16,00%`), kiểm tra `data/processed/llm_results.csv` + `llm_cache.jsonl` -> `kpi_*.csv`; nếu hụt `5.000 -> 4.986` reviews sau làm sạch, kiểm tra từ đầu vào tới bước `qa` (`src/qa.py` + `qa_report.csv`).
  - *Mức 2:* `kpi.py` và `viz.py` chỉ tổng hợp/vẽ lại từ `llm_results.csv` (`load_llm_cache`, `L198-L225`); chênh `16,30%` vs `16,00%` là do PDF giữ bản số liệu LLM cũ (đã được ghi nhận trong `AI_USAGE.md:L29`), còn `full_code` hiện hành tự nhất quán 100%. Còn hụt `4.986` reviews chỉ có thể xảy ra ở lọc ID đầu vào (`qa.py:L672`) hoặc xóa exact duplicate (`qa.py:L356`).
  - *Mức 3:* Kiểm tra: (1) `llm_results.csv` (`837 pos / 161 mix / 2 neg`, `85` amenities); (2) `qa_report.csv` dòng `__overall_kpi_impact__` (`review_rows` `kpi_before` vs `kpi_after`) và `duplicate_review_keys`; (3) `viz.py:load_data()` dung sai `0.011`.
  - *Mức 4:* Khắc phục: đồng bộ cập nhật lại số liệu Chương 4 & Phụ lục 5.2 trong Report PDF theo `kpi_*.csv` mới nhất; với lỗi hụt review thì chạy `download.py --force` + khóa `porto_reviews.csv` trong `configs/porto.yaml`.

---

## 5. LỘ TRÌNH ĐỌC KẾT HỢP GIỮA BÁO CÁO PDF & `docs_van_dap/`

| Bước | Thời lượng gợi ý | Đọc gì trong Report PDF (`2627-...-report.pdf`) | Đọc song song file nào trong `docs_van_dap/` & `full_code/` | Mục tiêu đạt được |
| :---: | :---: | :--- | :--- | :--- |
| **1** | 15 phút | **Trang 3-4** (Chương 1: `1.1`, `1.2`, `1.3`) & **Trang 15-16** (Chương 5: `5.1`, `5.2`) | [00_PHAN_VAI_VAN_DAP.md](00_PHAN_VAI_VAN_DAP.md)<br>[00_MASTER_OVERVIEW.md](00_MASTER_OVERVIEW.md)<br>[01_pipeline_va_config/README.md](01_pipeline_va_config/README.md) | Thuộc 6 kết luận neo, 3 giới hạn, 4 khuyến nghị PTA, phân vai 5 thành viên & thứ tự chuẩn 7 bước (`run_pipeline.py`). |
| **2** | 20 phút | **Trang 5-6** (Chương 2: `2.1`, `2.2`, `2.3` + Bảng 4 kỳ) | [02_download/README.md](02_download/README.md)<br>[03_qa/README.md](03_qa/README.md)<br>[03_qa/01_config_va_helpers.md](03_qa/01_config_va_helpers.md) (Mục 1, 2, 4, 5.3)<br>[03_qa/03_chinh_sach_va_dieu_phoi.md](03_qa/03_chinh_sach_va_dieu_phoi.md) (Mục 1, 4, 5)<br>[qa_report.csv](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/qa_report.csv) | Trả lời trôi chảy Soft-Cleaning, Two-pass `run_qa`, Schema Drift `calendar`, `price_outlier` Tukey, Dual-Resolution & debug Câu 5. |
| **3** | 25 phút | **Trang 7-11** (Chương 3: `3.1`-`3.3`, Bảng 4 kỳ, Bảng 9 vùng & `fig01_1`..`fig06`) | [07_kpi/README.md](07_kpi/README.md) (Mục 4 & 7)<br>[07_kpi/02_tinh_kpi_listing_calendar_llm.md](07_kpi/02_tinh_kpi_listing_calendar_llm.md)<br>[08_viz/README.md](08_viz/README.md)<br>[08_viz/01_helpers_va_load_data.md](08_viz/01_helpers_va_load_data.md) (Mục 4 & 5)<br>[viz_storytelling.md](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/viz_storytelling.md)<br>[data_dictionary.md](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/data_dictionary.md) | Thuộc công thức KPI 1-6, lý do tách `room_type`, dung sai `0.011`, giữ `NaN`, *điểm phần trăm*, và giới hạn occupancy/mùa vụ. |
| **4** | 20 phút | **Trang 12-14** (Chương 4: `4.1`, `4.2`, Bảng 7 khía cạnh, `fig07`, `fig08`) | [04_baseline/README.md](04_baseline/README.md)<br>[05_llm/README.md](05_llm/README.md)<br>[06_evaluate/03_dieu_phoi_va_chay_chinh.md](06_evaluate/03_dieu_phoi_va_chay_chinh.md)<br>[ket_qua_evaluate.md](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md)<br>[AI_USAGE.md](full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/AI_USAGE.md) (`L29`) | Bù phần `ket_qua_evaluate.md` PDF chưa in, nắm Pydantic + JSONL cache, và xử lý tự tin cặp sai lệch `16,00%/8,10%` vs `16,30%/8,50%`. |
| **5** | 10 phút | Đọc chuyên sâu nhánh của riêng mình (tùy vai) | [03_qa/02_cac_ham_kiem_tra.md](03_qa/02_cac_ham_kiem_tra.md), [03_qa/04_nap_du_lieu_phan_cong.md](03_qa/04_nap_du_lieu_phan_cong.md), [06_evaluate/01_load_va_metric_sentiment.md](06_evaluate/01_load_va_metric_sentiment.md), [06_evaluate/02_metric_aspect_va_bao_cao.md](06_evaluate/02_metric_aspect_va_bao_cao.md), [07_kpi/01_config_va_nap_du_lieu.md](07_kpi/01_config_va_nap_du_lieu.md), [07_kpi/03_xuat_bang_csv_kpi.md](07_kpi/03_xuat_bang_csv_kpi.md), [07_kpi/04_dieu_phoi_va_tong_hop.md](07_kpi/04_dieu_phoi_va_tong_hop.md), [08_viz/02_bieu_do_gia_va_phan_khuc.md](08_viz/02_bieu_do_gia_va_phan_khuc.md), [08_viz/03_bieu_do_kha_dung_va_rating.md](08_viz/03_bieu_do_kha_dung_va_rating.md), [08_viz/04_bieu_do_review_va_xu_huong_thang.md](08_viz/04_bieu_do_review_va_xu_huong_thang.md), [09_extract_reviews/README.md](09_extract_reviews/README.md) | Nắm chắc code từng dòng (`Lxx-Lyy`) và tự bấm 90s/câu theo [PHAN_TICH_DE_THI_THU.md](PHAN_TICH_DE_THI_THU.md). |
