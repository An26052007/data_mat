# 00. Bảng Hướng Dẫn Phân Vai Vấn Đáp Nhóm: Inside Airbnb Porto

Tài liệu này là bản Cheat-sheet tóm tắt phân vai trả lời vấn đáp theo **4 cụm chuyên môn** (đồng bộ với **5 thành viên thực tế** của nhóm trong `README.md` và `AI_USAGE.md`). Khi giảng viên hỏi sâu vào từng phần, thành viên được phân công sẽ trả lời chính; đồng thời tài liệu cung cấp danh sách các câu hỏi nền tảng mà bất kỳ thành viên nào cũng phải nắm chắc để hỗ trợ nhau.

---

## 1. Cheat-Sheet Phân Vai Trả Lời Theo 4 Cụm Chuyên Môn & 5 Thành Viên Thực Tế

| Cụm chuyên môn ôn tập | Thành viên phụ trách thực tế (theo `README.md` & `AI_USAGE.md`) | Phạm vi phụ trách chính & Tệp mã nguồn | 3 Từ khóa cốt lõi cần nhớ khi trả lời |
|---|---|---|---|
| **Vai 1: Kiến trúc, Pipeline & Kiểm toán QA** | **Lê Khoa Vũ** (25024178) - Data Pipeline Lead | Điều phối 7 giai đoạn, tải dữ liệu và 29 quy tắc kiểm toán: `run_pipeline.py`, `configs/porto.yaml`, `src/download.py`, `src/qa.py` | 1. **Dual-Resolution:** Phân giải kép chống lỗi thiếu file.<br>2. **Soft-Cleaning:** Không `dropna` mà gắn cờ `flag_*`.<br>3. **Two-pass QA:** Quét 2 lượt tính delta đồng nhất. |
| **Vai 2: NLP Baseline, LLM, Evaluate & Trích review** | **Lê Anh Đức** (25024093) - LLM Pipeline *(phối hợp **Lê Thảo Nguyên** ở phần trích 100 review mẫu & đối chiếu nhãn tay)* | Phân loại sắc thái, 7 khía cạnh trải nghiệm, API Gemini, chấm điểm và chuẩn bị Ground Truth: `src/baseline.py`, `src/llm.py`, `src/evaluate.py`, `notebooks/extract_reviews.ipynb` | 1. **Pydantic Schema:** Ràng buộc đầu ra LLM JSON hợp lệ.<br>2. **JSONL Cache:** Khóa `MODEL\|text` tiết kiệm phí và chống gián đoạn.<br>3. **Macro F1:** Đánh giá cân bằng cho khía cạnh hiếm. |
| **Vai 3: Động cơ tính toán Bộ 8 Chỉ số KPI Porto** | **Bùi Hoàng An** (25024059) - KPI & Data Layer | Tính toán 8 KPI, phân rã loại phòng, xu hướng lịch, xuất 4 bảng CSV và Từ điển dữ liệu: `src/kpi.py`, `reports/data_dictionary.md`, các key `kpi` trong `configs/porto.yaml` | 1. **Set Lookup O(1):** Tối ưu tính phòng khả dụng thấp (`< 20%`).<br>2. **Vectorized Pandas:** Tính toán nhanh trên 365.000 dòng.<br>3. **Simpson's Paradox:** Phân rã theo loại phòng riêng biệt. |
| **Vai 4: Trực quan hóa Storytelling 12 Biểu đồ** | **Cao Thành Vinh** (25024176) - Visualization | Thiết kế layout đồ họa, kiểm định dữ liệu và 12 hình vẽ báo cáo: `src/viz.py`, `reports/viz_storytelling.md`, `figures/fig01_1`..`fig09` | 1. **Load Validation:** Bắt lệch tỷ lệ lịch với dung sai `0.011` điểm %.<br>2. **True Comparison:** Tiêu đề so sánh từ số thật toàn mẫu.<br>3. **Single Snapshot:** Tránh cộng dồn làm đếm trùng review. |
| **Điều phối Tài liệu & Tái lập (Thành viên thứ 5)** | **Lê Thảo Nguyên** (25024149) - Docs & Reproducibility | Quản lý tài liệu tổng thể, minh bạch AI, trích 100 review và kiểm thử tái lập: `README.md`, `AI_USAGE.md`, `notebooks/extract_reviews.ipynb`, báo cáo PDF, Clone-and-run test | 1. **Reproducibility:** Clone repo mới, chạy lại toàn bộ pipeline.<br>2. **AI Transparency:** Nhật ký AI & kiểm chứng bởi con người.<br>3. **Ground Truth Prep:** Lọc 100 review qua 4 snapshot xuất Excel. |

---

## 2. Danh Sách Câu Hỏi Chéo Bất Kỳ Thành Viên Nào Cũng Phải Thuộc

Giảng viên rất hay chỉ định bất kỳ thành viên nào trong nhóm trả lời các câu hỏi tổng quan về dự án. Dưới đây là 5 câu hỏi bắt buộc:

### 1. Bối cảnh bài toán và bên đặt hàng nghiệp vụ là ai?
- **Trả lời:** Bên đặt hàng là **Hiệp hội Du lịch Porto (Porto Tourism Association - PTA)**. Nhóm phân tích tập mẫu chuẩn gồm đúng **1.000 căn hộ** (phân vào 8 khu vực địa lý `A01`-`A08`), **365.000 dòng lịch đặt phòng** mỗi mốc và **5.000 review** (chứa **1.000 mẫu đánh giá LLM** đánh dấu `Mẫu LLM = x` và **100 mẫu nhãn tay** đánh dấu `Nhãn tay = x`). Mục tiêu là cung cấp bức tranh toàn diện về giá cả, độ khả dụng và chất lượng dịch vụ phục vụ quy hoạch du lịch.

### 2. Dự án có bao nhiêu mốc dữ liệu và tại sao mốc `2026-06-23` đặc biệt?
- **Trả lời:** Có 4 mốc snapshot: `2025-09-21`, `2025-12-25`, `2026-03-26`, `2026-06-23`. Mốc `2026-06-23` (`primary_snapshot`) là mốc mới nhất và theo quy ước thống nhất của nhóm được dùng làm mốc chuẩn duy nhất để tính toán các KPI về giá tiền (KPI 1 & KPI 2; 3 mốc cũ để `NaN` nhằm đảm bảo tính trung thực dữ liệu do cột giá các mốc cũ không đồng nhất) và chạy phân tích đánh giá NLP (`baseline.py`, `llm.py`).

### 3. Cơ chế Phân giải kép (Dual-Resolution) hoạt động thế nào?
- **Trả lời:** Hệ thống luôn ưu tiên tìm các file riêng lẻ của thành phố Porto (`porto_listings.csv`, `porto_reviews.csv`, `porto_areas.csv` hoặc đường dẫn khai báo trong `configs/porto.yaml`). Nếu bị thiếu hoặc xóa mất, chương trình tự động mở file dùng chung của toàn khóa (84 mã dữ liệu trong `group_listings.csv`, `group_reviews.csv`, `group_areas.csv`) và lọc ra các dòng của nhóm (`datacode: DSE2049-C06-G02-porto` hoặc `city == 'porto'`). Nhờ đó hệ thống không bị crash do thiếu file phân công.

### 4. Vì sao quy trình QA không được xóa dòng (drop rows) khi phát hiện dữ liệu lỗi?
- **Trả lời:** Vì hệ thống quản lý một tập mẫu cố định 1.000 căn hộ đại diện cho Porto. Nếu xóa dòng tùy tiện sẽ làm méo mó kích thước mẫu và sai lệch tỷ lệ tính toán ở các module sau. Do đó, QA áp dụng chính sách Soft-Cleaning: gắn các cờ kiểm toán `flag_*`, chỉ chuyển giá trị bất hợp lệ về `NaN` khi cần thiết và chỉ loại bỏ dòng trùng lặp khóa chính hoàn toàn hoặc dòng calendar thiếu/lỗi ngày.

### 5. Bộ 4 bảng CSV do module KPI sinh ra và 12 biểu đồ có sự kết nối thế nào?
- **Trả lời:** Module `src/kpi.py` xuất ra 4 bảng CSV vào `data/processed/` (`kpi_by_area_and_snapshot.csv`, `kpi_by_room_type_and_snapshot.csv`, `kpi_llm_aspects_by_area.csv`, `kpi_calendar_monthly_trend.csv`). Module `src/viz.py` chỉ đọc duy nhất 4 bảng CSV này (không trực tiếp đọc dữ liệu thô), kiểm định tính toàn vẹn (bao gồm kiểm tra tỷ lệ lịch với dung sai `0.011` điểm %) rồi vẽ ra đúng 12 biểu đồ PNG (`fig01_1` đến `fig09`, độ phân giải 220 DPI) phục vụ báo cáo.
