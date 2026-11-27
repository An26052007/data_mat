# Bộ Tài Liệu Đọc Hiểu Mã Nguồn & Ôn Tập Vấn Đáp Nhóm: Inside Airbnb Porto

Bộ tài liệu này được biên soạn đặc biệt dành cho sinh viên mới tiếp cận lập trình xử lý dữ liệu với Python (Python for Data Analysis). Toàn bộ mã nguồn của hệ thống xử lý Inside Airbnb thành phố Porto (Học phần LTXLDL, Học kỳ 1 năm học 2026-2027) được giải phẫu chi tiết từng dòng, giải thích dễ hiểu bằng tiếng Việt có dấu chuẩn xác kèm bảng theo dõi sự thay đổi biến số và các bẫy vấn đáp giảng viên thường hỏi.

Tài liệu phản ánh 100% mã nguồn thực tế trong thư mục `full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02`, bao gồm đầy đủ 7 giai đoạn xử lý dữ liệu, 29 quy tắc kiểm toán chất lượng (QA), bộ 8 chỉ số KPI nghiệp vụ đặt hàng bởi Hiệp hội Du lịch Porto và 12 biểu đồ trực quan hóa kể chuyện dữ liệu.

---

## 1. Cây Thư Mục Toàn Bộ Tài Liệu (`docs_van_dap/`)

Dưới đây là sơ đồ cây thư mục chi tiết toàn bộ bộ tài liệu. Mỗi tệp đều có liên kết tương đối trực tiếp để bạn đọc dễ dàng điều hướng:

- [README.md](./README.md): Mục lục tổng quan, bản đồ cây thư mục và lộ trình đọc tài liệu theo từng chặng.
- [00_MASTER_OVERVIEW.md](./00_MASTER_OVERVIEW.md): Kiến trúc tổng thể 7 giai đoạn (sơ đồ Mermaid), bản đồ phụ thuộc cấu hình `porto.yaml` và bộ 15 câu hỏi vấn đáp liên module.
- [00_PHAN_VAI_VAN_DAP.md](./00_PHAN_VAI_VAN_DAP.md): Bảng phân vai trả lời vấn đáp cho 4 thành viên nhóm kèm danh sách câu hỏi chéo bắt buộc.
- **`01_pipeline_va_config/` (Điều phối tổng thể & Thiết lập cấu hình):**
  - [01_pipeline_va_config/README.md](./01_pipeline_va_config/README.md): Giải phẫu `run_pipeline.py` (L1-L164) và chi tiết từng tham số trong `configs/porto.yaml` (L1-L41).
- **`02_download/` (Thu thập dữ liệu từ Inside Airbnb):**
  - [02_download/README.md](./02_download/README.md): Giải phẫu `src/download.py` (L1-L116), cơ chế tải gzip, ghi nguyên tử `.part` và kiểm tra tính hợp lệ của tệp nén qua Magic Bytes `b"\x1f\x8b"`.
- **`03_qa/` (Kiểm soát chất lượng & Chuẩn hóa dữ liệu):**
  - [03_qa/README.md](./03_qa/README.md): Tổng quan module QA, Khung A, Khung B và bản đồ 29 quy tắc kiểm toán.
  - [03_qa/01_config_va_helpers.md](./03_qa/01_config_va_helpers.md): Giải phẫu hàm trợ giúp và bộ phân giải tiền tệ đa quốc gia (`qa.py` L1-L180).
  - [03_qa/02_cac_ham_kiem_tra.md](./03_qa/02_cac_ham_kiem_tra.md): Giải phẫu 9 hàm kiểm tra tính toàn vẹn trên listings, calendar và reviews (`qa.py` L181-L330).
  - [03_qa/03_chinh_sach_va_dieu_phoi.md](./03_qa/03_chinh_sach_va_dieu_phoi.md): Chính sách làm sạch nhẹ (Soft-Cleaning) và điều phối 2 lượt `run_qa` (`qa.py` L331-L490).
  - [03_qa/04_nap_du_lieu_phan_cong.md](./03_qa/04_nap_du_lieu_phan_cong.md): Cơ chế phân giải kép (Dual-Resolution) nạp danh sách 1.000 listing và 8 phân vùng địa lý (`qa.py` L491-L700).
- **`04_baseline/` (Mô hình phân tích sắc thái truyền thống):**
  - [04_baseline/README.md](./04_baseline/README.md): Giải phẫu `src/baseline.py` (L1-L154), thư viện VADER Sentiment và trích xuất 7 khía cạnh bằng biểu thức chính quy regex.
- **`05_llm/` (Phân tích ngôn ngữ tự nhiên bằng mô hình ngôn ngữ lớn):**
  - [05_llm/README.md](./05_llm/README.md): Giải phẫu `src/llm.py` (L1-L209), schema Pydantic, gọi API Gemini, ghi/đọc cache JSONL và cơ chế retry exponential backoff.
- **`06_evaluate/` (Đánh giá & So sánh hiệu năng mô hình NLP):**
  - [06_evaluate/README.md](./06_evaluate/README.md): Tổng quan đánh giá mô hình, Khung A, Khung B và mục lục 3 phần.
  - [06_evaluate/01_load_va_metric_sentiment.md](./06_evaluate/01_load_va_metric_sentiment.md): Ghép tập 100 nhãn tay và tính Accuracy, Confusion Matrix, Macro F1 sắc thái (`evaluate.py` L1-L115).
  - [06_evaluate/02_metric_aspect_va_bao_cao.md](./06_evaluate/02_metric_aspect_va_bao_cao.md): Tính toán Micro F1 và Macro F1 cho 7 khía cạnh trải nghiệm khách hàng (`evaluate.py` L116-L205).
  - [06_evaluate/03_dieu_phoi_va_chay_chinh.md](./06_evaluate/03_dieu_phoi_va_chay_chinh.md): Điều phối đánh giá tự động và fallback ứng viên (`evaluate.py` L206-L315).
- **`07_kpi/` (Động cơ tính toán 8 chỉ số KPI nghiệp vụ):**
  - [07_kpi/README.md](./07_kpi/README.md): Tổng quan 8 KPI của Hiệp hội Du lịch Porto, Khung A, Khung B và bản đồ sinh 4 bảng CSV.
  - [07_kpi/01_config_va_nap_du_lieu.md](./07_kpi/01_config_va_nap_du_lieu.md): Cấu hình và nạp dữ liệu processed listings, calendar, llm cache (`kpi.py` L1-L304).
  - [07_kpi/02_tinh_kpi_listing_calendar_llm.md](./07_kpi/02_tinh_kpi_listing_calendar_llm.md): Thuật toán tính toán lõi bộ 8 KPI và tối ưu hóa vector hóa (`kpi.py` L305-L500).
  - [07_kpi/03_xuat_bang_csv_kpi.md](./07_kpi/03_xuat_bang_csv_kpi.md): Sinh bảng chi tiết khía cạnh LLM và xu hướng lịch đặt phòng theo tháng (`kpi.py` L501-L570).
  - [07_kpi/04_dieu_phoi_va_tong_hop.md](./07_kpi/04_dieu_phoi_va_tong_hop.md): Tổng hợp cấp thành phố ALL_PORTO và 8 khu vực địa lý A01-A08 (`kpi.py` L571-L811).
- **`08_viz/` (Trực quan hóa 12 biểu đồ báo cáo):**
  - [08_viz/README.md](./08_viz/README.md): Tổng quan module đồ họa, Khung A, Khung B về matplotlib/seaborn và danh mục đầy đủ 12 hình vẽ từ `fig01_1` đến `fig09`.
  - [08_viz/01_helpers_va_load_data.md](./08_viz/01_helpers_va_load_data.md): Hàm kiểm định dữ liệu load_data dung sai 0.011%, save_figure, room layout (`viz.py` L1-L260).
  - [08_viz/02_bieu_do_gia_va_phan_khuc.md](./08_viz/02_bieu_do_gia_va_phan_khuc.md): Giải phẫu các hàm vẽ biểu đồ giá và tỷ trọng phòng giá thấp fig01_1, fig01_2, fig02_1, fig02_2 (`viz.py` L261-L365).
  - [08_viz/03_bieu_do_kha_dung_va_rating.md](./08_viz/03_bieu_do_kha_dung_va_rating.md): Giải phẫu biểu đồ độ khả dụng, heatmap, phòng ít khả dụng và rating fig03_1, fig03_2, fig04, fig05, fig06 (`viz.py` L366-L536).
  - [08_viz/04_bieu_do_review_va_xu_huong_thang.md](./08_viz/04_bieu_do_review_va_xu_huong_thang.md): Giải phẫu biểu đồ đánh giá tiêu cực, phân tích khía cạnh và xu hướng lịch tháng fig07, fig08, fig09 (`viz.py` L537-L695).
- **`09_extract_reviews/` (Trích xuất 100 review mẫu gán nhãn tay):**
  - [09_extract_reviews/README.md](./09_extract_reviews/README.md): Giải phẫu chi tiết code cell trong notebook `extract_reviews.ipynb` phục vụ lọc 100 review làm Ground Truth.

> **Ghi chú nội bộ:** Thư mục `_internal/` lưu trữ tệp manifest AST (`_manifest.json`) và bảng tin trao đổi giữa các agent (`_board/`), phục vụ quá trình kiểm chứng tự động, sinh viên không cần đọc thư mục này.

---

## 2. Lộ Trình Đọc Tài Liệu Theo Từng Chặng

Để đạt kết quả cao nhất trong buổi báo cáo vấn đáp nhóm, các thành viên nên đọc tài liệu theo lộ trình 4 chặng sau:

```
Chặng 1: Kiến trúc & Điều phối (01, 02) -> Chặng 2: Kiểm toán QA (03, 09) -> Chặng 3: NLP & LLM (04, 05, 06) -> Chặng 4: KPI & Đồ họa (07, 08)
```

| Chặng | Nội dung trọng tâm | Các tài liệu cần đọc | Liên kết chéo sang báo cáo chính thức |
|---|---|---|---|
| **Chặng 1: Kiến trúc & Điều phối** | Nắm rõ quy trình 7 bước, cách chạy pipeline và cấu trúc tệp YAML | [01_pipeline_va_config/README.md](./01_pipeline_va_config/README.md)<br>[02_download/README.md](./02_download/README.md)<br>[00_MASTER_OVERVIEW.md](./00_MASTER_OVERVIEW.md) | [Báo cáo tổng thể (PDF)](./full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/2627-LTXLDL-Airbnb-dse2049_6-nhom02-report.pdf) |
| **Chặng 2: Kiểm soát chất lượng QA** | Hiểu rõ 29 quy tắc kiểm toán, bộ lọc phân công và chính sách làm sạch nhẹ | [03_qa/README.md](./03_qa/README.md)<br>[03_qa/01_config_va_helpers.md](./03_qa/01_config_va_helpers.md)<br>[03_qa/02_cac_ham_kiem_tra.md](./03_qa/02_cac_ham_kiem_tra.md)<br>[03_qa/03_chinh_sach_va_dieu_phoi.md](./03_qa/03_chinh_sach_va_dieu_phoi.md)<br>[03_qa/04_nap_du_lieu_phan_cong.md](./03_qa/04_nap_du_lieu_phan_cong.md)<br>[09_extract_reviews/README.md](./09_extract_reviews/README.md) | [Từ điển dữ liệu (Data Dictionary)](./full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/data_dictionary.md) |
| **Chặng 3: Xử lý NLP, LLM & Evaluate** | Hiểu logic gán nhãn sắc thái, trích xuất 7 khía cạnh, cache JSONL và F1-score | [04_baseline/README.md](./04_baseline/README.md)<br>[05_llm/README.md](./05_llm/README.md)<br>[06_evaluate/README.md](./06_evaluate/README.md)<br>[06_evaluate/01_load_va_metric_sentiment.md](./06_evaluate/01_load_va_metric_sentiment.md)<br>[06_evaluate/02_metric_aspect_va_bao_cao.md](./06_evaluate/02_metric_aspect_va_bao_cao.md)<br>[06_evaluate/03_dieu_phoi_va_chay_chinh.md](./06_evaluate/03_dieu_phoi_va_chay_chinh.md) | [Báo cáo đánh giá mô hình NLP](./full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md) |
| **Chặng 4: Tính toán KPI & Trực quan hóa** | Nắm công thức 8 KPI, logic gộp bảng Pivot/Groupby và 12 biểu đồ đồ họa | [07_kpi/README.md](./07_kpi/README.md)<br>[07_kpi/01_config_va_nap_du_lieu.md](./07_kpi/01_config_va_nap_du_lieu.md)<br>[07_kpi/02_tinh_kpi_listing_calendar_llm.md](./07_kpi/02_tinh_kpi_listing_calendar_llm.md)<br>[07_kpi/03_xuat_bang_csv_kpi.md](./07_kpi/03_xuat_bang_csv_kpi.md)<br>[07_kpi/04_dieu_phoi_va_tong_hop.md](./07_kpi/04_dieu_phoi_va_tong_hop.md)<br>[08_viz/README.md](./08_viz/README.md)<br>[08_viz/01_helpers_va_load_data.md](./08_viz/01_helpers_va_load_data.md)<br>[08_viz/02_bieu_do_gia_va_phan_khuc.md](./08_viz/02_bieu_do_gia_va_phan_khuc.md)<br>[08_viz/03_bieu_do_kha_dung_va_rating.md](./08_viz/03_bieu_do_kha_dung_va_rating.md)<br>[08_viz/04_bieu_do_review_va_xu_huong_thang.md](./08_viz/04_bieu_do_review_va_xu_huong_thang.md) | [Câu chuyện dữ liệu qua 12 biểu đồ](./full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/viz_storytelling.md) |
