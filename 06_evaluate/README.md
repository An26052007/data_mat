<!-- covers: overview-only -->
# Tổng Quan Module Đánh Giá Hiệu Năng Mô Hình (evaluate)

Tệp mã nguồn: [evaluate.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/src/evaluate.py)
Báo cáo kết quả thực tế: [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md)
Tệp mô hình cơ sở: [baseline.py](../04_baseline/README.md)
Tệp mô hình LLM: [llm.py](../05_llm/README.md)
Tệp trích xuất tập mẫu: [extract_reviews.ipynb](../09_extract_reviews/README.md)

---

## KHUNG A: TỔNG QUAN MODULE EVALUATE

- **Mục tiêu và Vai trò**: Kiểm toán, đánh giá và so sánh hiệu năng định lượng của hai giải pháp NLP (Mô hình ngôn ngữ lớn Google Gemini vs Mô hình cơ sở VADER Rule-based) dựa trên tập dữ liệu chuẩn Nhãn tay (Ground Truth) gồm 100 mẫu review (`windows-1252`, phân bố thực tế `positive=84`, `mixed=16`, `negative=0`; đều nằm trong tập 1.000 mẫu LLM) được gán bởi sinh viên kiểm toán viên Porto.
- **Đầu vào**: Tệp nhãn tay chuẩn [nhan_tay.csv](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/data/samples/nhan_tay.csv) (`evaluate.py` tự động dò `nhan_tay_{city}.csv` -> `{city}_nhan_tay.csv` -> `nhan_tay.csv`, không tự dò `hand_labeled_reviews.csv` dù 2 file giống hệt nhau về byte), tệp kết quả dự đoán LLM `data/processed/llm_results.csv`, tệp kết quả dự đoán Baseline `data/processed/baseline_results.csv`, và tệp cấu hình [porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml).
- **Đầu ra**: Báo cáo đánh giá toàn diện định dạng Markdown tại [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md) chứa đầy đủ bảng Confusion Matrix, chi tiết Precision/Recall/F1 theo từng lớp sắc thái, cùng các chỉ số Micro/Macro Average cho 7 khía cạnh khen/chê.
- **Vị trí trong pipeline**: Là bước cuối cùng trong chu trình NLP (sau khi cả [baseline.py](../04_baseline/README.md) và [llm.py](../05_llm/README.md) đã chạy xong), đóng vai trò chứng nhận chất lượng dữ liệu đầu vào trước khi được đưa vào tính toán KPI trong [kpi.py](../07_kpi/README.md).

---

## KHUNG B: BẢNG CÚ PHÁP VÀ KỸ THUẬT CỐT LÕI (<= 10 CÚ PHÁP)

| STT | Cú pháp / Hàm | Ý nghĩa kỹ thuật | Giải thích cho người mới |
|---|---|---|---|
| 1 | `df.merge(..., suffixes=("_true", "_pred"))` | Ghép 2 bảng dữ liệu và tự động thêm hậu tố để phân biệt nhãn thực tế và nhãn dự đoán. | Giúp so sánh cột `sentiment_true` với `sentiment_pred` trên cùng một dòng review. |
| 2 | `Confusion Matrix (Ma trận nhầm lẫn)` | Bảng thống kê 2 chiều (Thực tế vs Dự đoán) đếm số lượng mẫu phân loại đúng/sai. | Cho biết rõ mô hình hay bị nhầm lẫn giữa nhãn nào với nhãn nào (ví dụ: nhầm từ Mixed sang Positive). |
| 3 | `Precision = TP / (TP + FP)` | Tỷ lệ dự đoán đúng trên tổng số lần mô hình báo là có nhãn đó (Độ chuẩn xác). | Trả lời câu hỏi: "Trong số những lần mô hình báo là Khen, có bao nhiêu phần trăm thực sự là Khen?". |
| 4 | `Recall = TP / (TP + FN)` | Tỷ lệ phát hiện đúng trên tổng số mẫu thực tế có mang nhãn đó (Độ bao phủ). | Trả lời câu hỏi: "Trong tất cả những review Khen thực tế, mô hình tìm ra được bao nhiêu phần trăm?". |
| 5 | `F1-Score = 2 * P * R / (P + R)` | Trung bình điều hòa giữa Precision và Recall để đánh giá tổng hòa sức mạnh mô hình. | Giúp cân bằng giữa độ chuẩn xác và khả năng bao phủ, đặc biệt khi dữ liệu bị lệch lớp. |
| 6 | `Macro-Average` | Tính chỉ số (P, R, F1) riêng biệt trên từng nhãn rồi lấy trung bình cộng bình đẳng. | Coi trọng tất cả các nhãn như nhau, giúp đánh giá xem mô hình có học đều các lớp hiếm hay không. |
| 7 | `Micro-Average` | Cộng dồn toàn bộ TP, FP, FN của tất cả các nhãn lại rồi mới tính một chỉ số chung. | Phản ánh độ chính xác tổng thể trên toàn bộ tập dữ liệu, thường bị chi phối bởi các lớp phổ biến. |
| 8 | `set(A) & set(B)` | Phép giao giữa 2 tập hợp khía cạnh để tìm ra các khía cạnh đoán trúng (True Positives). | So sánh danh sách khía cạnh khen/chê của mô hình với nhãn tay để tính toán điểm số. |
| 9 | `re.sub(r"[.]+", "", val)` | Xóa bỏ tất cả dấu chấm khỏi chuỗi khía cạnh trước khi tách. | Chuẩn hóa chuỗi, tránh việc từ khóa "cleanliness." bị sai khác với "cleanliness". |
| 10 | `np.mean(...)` | Tính trung bình cộng của mảng dữ liệu số bằng thư viện NumPy. | Tính Macro F1 nhanh chóng và chính xác trên mảng danh sách điểm số. |

---

## MỤC LỤC CÁC TÀI LIỆU GIẢI PHẪU CHI TIẾT

Module đánh giá được chia thành 3 phần tương ứng với 3 giai đoạn kỹ thuật trong `evaluate.py`:

1. [01_load_va_metric_sentiment.md](01_load_va_metric_sentiment.md) `<!-- covers: evaluate.py L1-L115 -->`
   - Imports và hằng số toàn cục (`COLS`, `DEFAULT_ASPECTS`, `SENTIMENT_CLASSES`).
   - Hàm xử lý chuỗi đa nhãn `parse_aspects`.
   - Hàm đọc tệp an toàn đa bảng mã `read_csv_safe`.
   - Hàm nạp và ghép nối dữ liệu kiểm toán `load_and_merge_data`.
   - Hàm tính toán ma trận nhầm lẫn và metric sắc thái đa lớp `compute_sentiment_metrics`.
   - Ví dụ Dry-run tính toán Accuracy, Precision, Recall, Macro F1 và Confusion Matrix.

2. [02_metric_aspect_va_bao_cao.md](02_metric_aspect_va_bao_cao.md) `<!-- covers: evaluate.py L116-L205 -->`
   - Hàm tính toán chỉ số đa nhãn Micro và Macro cho 7 khía cạnh `compute_aspect_metrics`.
   - Hàm định dạng báo cáo sắc thái ra bảng Markdown `format_sentiment_report`.
   - Hàm định dạng báo cáo khía cạnh khen/chê `format_aspect_report`.
   - Ví dụ Dry-run so sánh tính toán Micro F1 và Macro F1 trên tập dữ liệu đa nhãn mẫu.

3. [03_dieu_phoi_va_chay_chinh.md](03_dieu_phoi_va_chay_chinh.md) `<!-- covers: evaluate.py L206-L315 -->`
   - Hàm thực thi quy trình so sánh 2 cặp (LLM vs Nhãn tay, Baseline vs Nhãn tay) `run_evaluation`.
   - Cơ chế tự động dò tìm tệp Ground Truth hợp lệ theo tên thành phố Porto trong `main`.
   - Điểm vào thực thi chương trình `__main__`.
   - Phân tích kết quả kiểm toán thực tế tại [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md).
