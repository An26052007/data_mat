<!-- covers: evaluate.py L116-L205 -->
# Giải Phẫu Chi Tiết: Tính Metric Đa Nhãn Khía Cạnh Và Định Dạng Báo Cáo (evaluate.py L116-L205)

Tệp mã nguồn: [evaluate.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/src/evaluate.py)
Tài liệu tổng quan: [README.md](README.md)
Phần trước đó: [01_load_va_metric_sentiment.md](01_load_va_metric_sentiment.md)
Phần tiếp theo: [03_dieu_phoi_va_chay_chinh.md](03_dieu_phoi_va_chay_chinh.md)
Tệp mô hình cơ sở: [baseline.py](../04_baseline/README.md)
Tệp mô hình LLM: [llm.py](../05_llm/README.md)
Báo cáo kết quả thực tế: [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md)

---

## PHẦN 1: HÀM TÍNH TOÁN METRIC KHÍA CẠNH ĐA NHÃN COMPUTE_ASPECT_METRICS (L116 - L166)

### Chữ ký và Vai trò (L116 - L166)
`def compute_aspect_metrics(true_series, pred_series, aspect_list=None)`
Vai trò: Tính toán các chỉ số đánh giá cho bài toán trích xuất đa nhãn (Multi-label Aspect Extraction) trên 7 khía cạnh quản lý lưu trú của Porto, bao gồm cả hai góc nhìn thống kê:
1. **Micro-Average**: Gộp chung toàn bộ số lượng TP, FP, FN của tất cả các khía cạnh để tính độ chính xác trên tổng thể toàn bộ lần xuất hiện.
2. **Macro-Average**: Tính Precision, Recall, F1 độc lập cho từng khía cạnh riêng lẻ rồi tính trung bình cộng bình đẳng, đánh giá mức độ nhận diện đồng đều giữa các khía cạnh phổ biến và khía cạnh hiếm gặp.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
117 | def compute_aspect_metrics(true_series, pred_series, aspect_list=None):
118 |     """Tính các chỉ số tổng thể (Micro F1, Macro F1) cho khía cạnh."""
119 |     target_aspects = aspect_list if aspect_list is not None else ASPECTS
120 |     tot_tp, tot_fp, tot_fn = 0, 0, 0
121 |     prec_list, rec_list, f1_list = [], [], []
122 | 
123 |     for a in target_aspects:
124 |         tp = sum(1 for t, p in zip(true_series, pred_series) if a in t and a in p)
125 |         fp = sum(1 for t, p in zip(true_series, pred_series) if a not in t and a in p)
126 |         fn = sum(1 for t, p in zip(true_series, pred_series) if a in t and a not in p)
127 | 
128 |         prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
129 |         rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
130 |         f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
131 | 
132 |         prec_list.append(prec)
133 |         rec_list.append(rec)
134 |         f1_list.append(f1)
135 | 
136 |         tot_tp += tp
137 |         tot_fp += fp
138 |         tot_fn += fn
139 | 
140 |     # Chỉ số Micro (tổng gộp TP, FP, FN toàn bộ khía cạnh)
141 |     micro_prec = tot_tp / (tot_tp + tot_fp) if (tot_tp + tot_fp) > 0 else 0.0
142 |     micro_rec = tot_tp / (tot_tp + tot_fn) if (tot_tp + tot_fn) > 0 else 0.0
143 |     micro_f1 = (2 * micro_prec * micro_rec / (micro_prec + micro_rec)) if (micro_prec + micro_rec) > 0 else 0.0
144 | 
145 |     # Chỉ số Macro
146 |     num_aspects = len(target_aspects) if len(target_aspects) > 0 else 1
147 |     macro_prec = sum(prec_list) / num_aspects
148 |     macro_rec = sum(rec_list) / num_aspects
149 |     macro_f1 = sum(f1_list) / num_aspects
150 | 
151 |     return {
152 |         "micro": {
153 |             "precision": micro_prec,
154 |             "recall": micro_rec,
155 |             "f1": micro_f1,
156 |             "tp": tot_tp,
157 |             "fp": tot_fp,
158 |             "fn": tot_fn,
159 |         },
160 |         "macro": {
161 |             "precision": macro_prec,
162 |             "recall": macro_rec,
163 |             "f1": macro_f1,
164 |         },
165 |     }
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L117 | `def compute_aspect_metrics(true_series, pred_series, aspect_list=None):` | Khai báo hàm nhận chuỗi tập hợp nhãn thực tế, chuỗi tập hợp nhãn dự đoán và danh sách khía cạnh tùy chọn. | Định nghĩa hàm đánh giá đa nhãn tổng quát, tái sử dụng được cho cả khía cạnh khen và chê. |
| L118 | Docstring mô tả chức năng tính các chỉ số tổng thể (Micro F1, Macro F1) cho khía cạnh. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |
| L119 | `target_aspects = aspect_list if aspect_list is not None else ASPECTS` | Chọn danh sách khía cạnh được truyền vào hoặc lấy danh sách 7 khía cạnh mặc định. | Linh hoạt theo cấu hình hệ thống. |
| L120 | `tot_tp, tot_fp, tot_fn = 0, 0, 0` | Khởi tạo 3 biến đếm tổng số True Positive, False Positive, False Negative gộp chung toàn bộ khía cạnh. | Chuẩn bị biến tích lũy để tính chỉ số Micro-Average. |
| L121 | `prec_list, rec_list, f1_list = [], [], []` | Khởi tạo 3 danh sách chứa Precision, Recall và F1 của từng khía cạnh riêng lẻ. | Chuẩn bị mảng dữ liệu để tính chỉ số Macro-Average. |
| L123 | `for a in target_aspects:` | Duyệt qua từng khía cạnh trong danh sách 7 khía cạnh (location, cleanliness, host, ...). | Tính toán thống kê độc lập cho từng khía cạnh. |
| L124 | `tp = sum(1 for t, p in zip(true_series, pred_series) if a in t and a in p)` | Đếm số review mà cả nhãn tay (`t`) và mô hình (`p`) đều có chứa khía cạnh `a`. | True Positive của khía cạnh `a`: Mô hình đoán đúng khía cạnh có mặt trong thực tế. |
| L125 | `fp = sum(1 for t, p in zip(true_series, pred_series) if a not in t and a in p)` | Đếm số review mà thực tế không có khía cạnh `a` nhưng mô hình lại dự đoán có. | False Positive của khía cạnh `a`: Mô hình bị ảo giác hoặc gán thừa nhãn. |
| L126 | `fn = sum(1 for t, p in zip(true_series, pred_series) if a in t and a not in p)` | Đếm số review mà thực tế có khía cạnh `a` nhưng mô hình lại bỏ sót không dự đoán. | False Negative của khía cạnh `a`: Mô hình bỏ sót yếu tố du khách nhắc tới. |
| L128 | `prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0` | Tính Precision của khía cạnh `a` (kiểm tra mẫu số > 0 tránh chia cho 0). | Độ chuẩn xác: Tỷ lệ nhận diện đúng trên tổng số lần mô hình báo có khía cạnh `a`. |
| L129 | `rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0` | Tính Recall của khía cạnh `a` (kiểm tra mẫu số > 0). | Độ bao phủ: Tỷ lệ tìm được trên tổng số lần khía cạnh `a` thực sự xuất hiện. |
| L130 | `f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0` | Tính F1-Score của khía cạnh `a` bằng trung bình điều hòa. | Đánh giá hiệu quả cân bằng giữa chuẩn xác và bao phủ của khía cạnh `a`. |
| L132-L134 | `prec_list.append(prec); rec_list.append(rec); f1_list.append(f1)` | Thêm các chỉ số vừa tính của khía cạnh `a` vào danh sách tương ứng. | Tích lũy dữ liệu để tính Macro trung bình cộng ở phía dưới. |
| L136-L138 | `tot_tp += tp; tot_fp += fp; tot_fn += fn` | Cộng dồn số lượng TP, FP, FN của khía cạnh `a` vào biến tổng toàn cục. | Tích lũy để tính Micro-Average trên toàn bộ sự kiện nhãn. |
| L141 | `micro_prec = tot_tp / (tot_tp + tot_fp) if (tot_tp + tot_fp) > 0 else 0.0` | Tính Micro Precision tổng hợp bằng tổng TP chia tổng số lần dự đoán dương tính. | Chỉ số độ chuẩn xác tổng thể gộp chung. |
| L142 | `micro_rec = tot_tp / (tot_tp + tot_fn) if (tot_tp + tot_fn) > 0 else 0.0` | Tính Micro Recall tổng hợp bằng tổng TP chia tổng số nhãn thực tế xuất hiện. | Chỉ số độ bao phủ tổng thể gộp chung. |
| L143 | `micro_f1 = (2 * micro_prec * micro_rec / (micro_prec + micro_rec)) if ... else 0.0` | Tính Micro F1-Score tổng hợp từ Micro Precision và Micro Recall. | Chỉ số sức mạnh tổng thể của bộ trích xuất trên toàn bộ kho dữ liệu. |
| L146 | `num_aspects = len(target_aspects) if len(target_aspects) > 0 else 1` | Xác định số lượng khía cạnh được đánh giá (tránh chia cho 0). | Mẫu số để tính trung bình cộng Macro. |
| L147 | `macro_prec = sum(prec_list) / num_aspects` | Tính Macro Precision bằng trung bình cộng Precision của tất cả các khía cạnh. | Độ chuẩn xác trung bình, đánh giá công bằng giữa các khía cạnh. |
| L148 | `macro_rec = sum(rec_list) / num_aspects` | Tính Macro Recall bằng trung bình cộng Recall của tất cả các khía cạnh. | Độ bao phủ trung bình giữa các khía cạnh. |
| L149 | `macro_f1 = sum(f1_list) / num_aspects` | Tính Macro F1-Score bằng trung bình cộng F1 của tất cả các khía cạnh. | Chỉ số quan trọng nhất đánh giá độ đồng đều giữa 7 khía cạnh. |
| L151-L165 | Trả về dictionary có cấu trúc gồm hai nhánh `micro` (precision, recall, f1, tp, fp, fn) và `macro` (precision, recall, f1). | Trả về đối tượng kết quả hoàn chỉnh. | Cung cấp dữ liệu cho hàm định dạng báo cáo Markdown. |

---

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
Chạy `compute_aspect_metrics` trên đúng 3 dòng mẫu thật từ `nhan_tay.csv` / `llm_results.csv` / `baseline_results.csv` (`9135962`, `1115174689691534873`, `1426800546913171768`):

1. **Aspect Positive (tổng 8 nhãn thực: `location` x2, `amenities` x3, `host` x3)**:
   - **LLM**: đoán trúng đủ `8/8` (`TP=8, FP=0, FN=0`) -> `Micro P = 1.0000`, `Micro R = 1.0000`, **`Micro F1 = 1.0000`**. Do 4/7 khía cạnh còn lại (`cleanliness, value, noise, safety`) có `0` nhãn nên `Macro F1 = 3 / 7 = 0.4286`.
   - **Baseline**: `9135962` chỉ bắt `location` (sót `amenities, host`); `1115174689691534873` bắt `host`, đoán thừa `location`, sót `amenities`; `1426800546913171768` bắt đủ `3/3` -> **`TP=5, FP=1, FN=3`** -> `Micro P = 5/6 = 0.8333`, `Micro R = 5/8 = 0.6250`, **`Micro F1 = 0.7143`**, `Macro F1 = 0.3000`.
2. **Aspect Negative (tổng 1 nhãn thực: `amenities` ở dòng `1426800546913171768`)**:
   - **LLM**: đoán nhầm thành `cleanliness` -> `TP=0, FP=1, FN=1` -> `Micro F1 = 0.0000`, `Macro F1 = 0.0000`.
   - **Baseline**: bắt đúng `amenities` ở `1426800546913171768`, nhưng đoán nhầm thêm `location` ở `1115174689691534873` -> `TP=1, FP=1, FN=0` -> `Micro P = 0.5000`, `Micro R = 1.0000`, `Micro F1 = 0.6667`, `Macro F1 = 0.1429`.
3. **Đối chiếu tổng 100 dòng thật trong `reports/ket_qua_evaluate.md`**:
   - **Aspect Positive**: LLM (`TP=223, FP=74, FN=19`) đạt Micro F1 `0.8275` / Macro F1 `0.7628`; Baseline (`TP=158, FP=37, FN=84`) đạt Micro F1 `0.7231` / Macro F1 `0.6899`.
   - **Aspect Negative**: LLM (`TP=16, FP=5, FN=6`) đạt Micro F1 `0.7442` / Macro F1 `0.3638`; Baseline (`TP=6, FP=4, FN=16`) đạt Micro F1 `0.3750` / Macro F1 `0.1524`.

## VÍ DỤ DRY-RUN MINI (GIẢ ĐỊNH) CHO COMPUTE_ASPECT_METRICS (TRƯỚC -> SAU)

Giả sử tập kiểm toán mini gồm 3 dòng đánh giá đối với 2 khía cạnh: `location` và `noise`:

| Dòng | Nhãn tay thực tế (true) | Mô hình dự đoán (pred) |
|---|---|---|
| 1 | `{"location", "noise"}` | `{"location"}` (bỏ sót noise!) |
| 2 | `{"location"}` | `{"location", "noise"}` (đoán thừa noise!) |
| 3 | `{"location"}` | `{"location"}` (đúng hoàn toàn) |

### Bước 1: Tính toán cho từng khía cạnh
- **Khía cạnh `location`**:
  - Dòng 1: true có, pred có -> $TP += 1$
  - Dòng 2: true có, pred có -> $TP += 1$
  - Dòng 3: true có, pred có -> $TP += 1$
  - Kết quả `location`: $TP = 3, FP = 0, FN = 0$.
  - $Precision = 3 / (3 + 0) = 1.0000$ (100%).
  - $Recall = 3 / (3 + 0) = 1.0000$ (100%).
  - $F1 = 1.0000$.
- **Khía cạnh `noise`**:
  - Dòng 1: true có, pred không -> $FN += 1$ (bỏ sót)
  - Dòng 2: true không, pred có -> $FP += 1$ (đoán nhầm)
  - Dòng 3: true không, pred không -> không tính
  - Kết quả `noise`: $TP = 0, FP = 1, FN = 1$.
  - $Precision = 0 / (0 + 1) = 0.0000$.
  - $Recall = 0 / (0 + 1) = 0.0000$.
  - $F1 = 0.0000$.

### Bước 2: Tính Micro-Average (Gộp chung)
- Tổng hợp số lượng:
  - $tot\_tp = 3 + 0 = 3$
  - $tot\_fp = 0 + 1 = 1$
  - $tot\_fn = 0 + 1 = 1$
- $Micro\ Precision = 3 / (3 + 1) = 0.7500$ (75.0%).
- $Micro\ Recall = 3 / (3 + 1) = 0.7500$ (75.0%).
- $Micro\ F1 = 2 \times 0.75 \times 0.75 / (0.75 + 0.75) = 0.7500$ (75.0%).

### Bước 3: Tính Macro-Average (Bình đẳng từng khía cạnh)
- Số lượng khía cạnh: $num\_aspects = 2$.
- $Macro\ Precision = (1.0000 + 0.0000) / 2 = 0.5000$ (50.0%).
- $Macro\ Recall = (1.0000 + 0.0000) / 2 = 0.5000$ (50.0%).
- $Macro\ F1 = (1.0000 + 0.0000) / 2 = 0.5000$ (50.0%).

Nhận xét qua ví dụ: Micro F1 đạt 75.0% vì số lượng nhãn `location` áp đảo kéo điểm số lên cao. Tuy nhiên, Macro F1 chỉ đạt 50.0% vì mô hình hoàn toàn bất lực trước khía cạnh `noise`. Đây là minh chứng rõ ràng nhất cho thấy tại sao hội đồng chuyên gia yêu cầu phải báo cáo song song cả Micro lẫn Macro!

---

## PHẦN 2: ĐỊNH DẠNG BÁO CÁO SẮC THÁI VÀ KHÍA CẠNH RA MARKDOWN (L168 - L205)

### Chữ ký và Vai trò (L168 - L205)
- `def format_sentiment_report(metrics, model_name)`: Chuyển đổi toàn bộ kết quả từ hàm `compute_sentiment_metrics` thành các bảng Markdown chuyên nghiệp gồm: bảng tổng hợp các chỉ số, bảng chi tiết từng lớp kèm Support và bảng Ma trận nhầm lẫn (Confusion Matrix).
- `def format_aspect_report(metrics, aspect_type, model_name)`: Chuyển đổi kết quả từ hàm `compute_aspect_metrics` thành bảng Markdown so sánh Micro-Average và Macro-Average kèm thông số chi tiết TP, FP, FN.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
168 | def format_sentiment_report(metrics, model_name):
169 |     lines = []
170 |     lines.append(f"### 1. Sentiment Classification ({model_name})")
171 |     lines.append("")
172 |     lines.append(f"- **Overall Accuracy**: `{metrics['accuracy']:.4f}`")
173 |     lines.append(f"- **Macro Precision**: `{metrics['macro']['precision']:.4f}`")
174 |     lines.append(f"- **Macro Recall**: `{metrics['macro']['recall']:.4f}`")
175 |     lines.append(f"- **Macro F1-Score**: `{metrics['macro']['f1']:.4f}`")
176 |     lines.append("")
177 |     lines.append("#### Chi tiet theo tung lop:")
178 |     lines.append("| Lop | Precision | Recall | F1-Score | Support |")
179 |     lines.append("|---|---|---|---|---|")
180 |     for c in SENTIMENT_CLASSES:
181 |         pc = metrics["per_class"][c]
182 |         lines.append(f"| {c.capitalize()} | {pc['precision']:.4f} | {pc['recall']:.4f} | {pc['f1']:.4f} | {pc['support']} |")
183 |     lines.append("")
184 |     lines.append("#### Confusion Matrix (Thuc te \\ Du doan):")
185 |     lines.append("| Thuc te \\ Du doan | Positive | Mixed | Negative |")
186 |     lines.append("|---|---|---|---|")
187 |     for r in SENTIMENT_CLASSES:
188 |         cm_r = metrics["confusion_matrix"][r]
189 |         lines.append(f"| **{r.capitalize()}** | {cm_r['positive']} | {cm_r['mixed']} | {cm_r['negative']} |")
190 |     return "\n".join(lines)
191 | 
192 | 
193 | def format_aspect_report(metrics, aspect_type, model_name):
194 |     lines = []
195 |     lines.append(f"### 2. {aspect_type} Extraction ({model_name})")
196 |     lines.append("")
197 |     lines.append("| Metric | Micro-Average | Macro-Average |")
198 |     lines.append("|---|---|---|")
199 |     lines.append(f"| Precision | `{metrics['micro']['precision']:.4f}` | `{metrics['macro']['precision']:.4f}` |")
200 |     lines.append(f"| Recall | `{metrics['micro']['recall']:.4f}` | `{metrics['macro']['recall']:.4f}` |")
201 |     lines.append(f"| F1-Score | `{metrics['micro']['f1']:.4f}` | `{metrics['macro']['f1']:.4f}` |")
202 |     lines.append("")
203 |     lines.append(f"*(Chi tiet TP={metrics['micro']['tp']}, FP={metrics['micro']['fp']}, FN={metrics['micro']['fn']})*")
204 |     return "\n".join(lines)
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L168 | `def format_sentiment_report(metrics, model_name):` | Khai báo hàm nhận dictionary metrics và chuỗi tên mô hình (ví dụ "LLM" hoặc "BASELINE"). | Chuẩn hóa định dạng báo cáo Markdown cho cả 2 mô hình. |
| L169 | `lines = []` | Khởi tạo danh sách chứa từng dòng văn bản Markdown. | Gom các dòng trước khi ghép thành một chuỗi hoàn chỉnh bằng `\n`. |
| L170 | `lines.append(f"### 1. Sentiment Classification ({model_name})")` | Thêm tiêu đề cấp 3 kèm tên mô hình. | Định vị rõ phần báo cáo của mô hình nào trong tệp đánh giá tổng hợp. |
| L171 | `lines.append("")` | Thêm dòng trống Markdown. | Đảm bảo định dạng đoạn văn chuẩn không bị dính chữ. |
| L172-L175 | Thêm 4 gạch đầu dòng thể hiện Overall Accuracy, Macro Precision, Macro Recall và Macro F1 làm tròn 4 chữ số thập phân (`:.4f`). | Danh sách `lines` được bổ sung 4 dòng thông số tổng thể. | Hiển thị trực quan các chỉ số cốt lõi nhất ở đầu mục để hội đồng dễ theo dõi. |
| L176-L177 | Thêm tiêu đề và dòng trống cho bảng chi tiết từng lớp. | Thêm dòng Markdown. | Phân tách rõ ràng giữa các bảng biểu. |
| L178-L179 | `lines.append("&#124; Lop &#124; Precision &#124; Recall &#124; F1-Score &#124; Support &#124;"); lines.append("&#124;---&#124;---&#124;---&#124;---&#124;---&#124;")` | Tạo tiêu đề cột và đường kẻ ngang của bảng Markdown. | Xây dựng bảng biểu chuẩn theo cú pháp GitHub Flavored Markdown. |
| L180-L182 | Duyệt qua 3 lớp (`positive`, `mixed`, `negative`), lấy số liệu từ `metrics["per_class"]` và thêm từng dòng vào bảng. | Bảng Markdown được điền đầy đủ 3 dòng cho 3 lớp sắc thái. | Trình bày chi tiết hiệu năng phân loại riêng của từng sắc thái. |
| L183-L185 | Thêm tiêu đề và header bảng Confusion Matrix 3 cột: Positive, Mixed, Negative. | Tạo bảng ma trận nhầm lẫn trong Markdown. | Chuẩn bị bảng thống kê trực quan hướng nhầm lẫn. |
| L186-L189 | Duyệt qua từng dòng thực tế `r`, lấy số liệu đếm từ `metrics["confusion_matrix"][r]` và thêm vào bảng. | Bảng Confusion Matrix được hoàn tất với 3 dòng số liệu. | Cung cấp bảng số liệu gốc phục vụ kiểm chứng chéo số liệu. |
| L190 | `return "\n".join(lines)` | Ghép toàn bộ các dòng thành một chuỗi Markdown duy nhất và trả về. | Trả về chuỗi văn bản sẵn sàng để ghi xuống tệp hoặc in ra console. |
| L193 | `def format_aspect_report(metrics, aspect_type, model_name):` | Khai báo hàm nhận metrics khía cạnh, kiểu khía cạnh (ví dụ "Aspect Positive") và tên mô hình. | Tạo mẫu báo cáo đa nhãn chuẩn hóa. |
| L194-L195 | Khởi tạo danh sách `lines` và thêm tiêu đề cấp 3. | Bắt đầu phần báo cáo khía cạnh. | Phân biệt giữa khía cạnh khen và khía cạnh chê. |
| L197-L198 | Thêm tiêu đề bảng so sánh Micro và Macro: `&#124; Metric &#124; Micro-Average &#124; Macro-Average &#124;`. | Xây dựng khung bảng 2 cột so sánh. | Định hình cấu trúc so sánh hai góc nhìn thống kê. |
| L199-L201 | Thêm 3 dòng số liệu cho Precision, Recall và F1-Score lấy từ `metrics['micro']` và `metrics['macro']` làm tròn 4 số thập phân. | Bảng được điền đủ các thông số so sánh. | Cung cấp số liệu trực quan giúp dễ dàng so sánh giữa Micro và Macro. |
| L203 | `lines.append(f"*(Chi tiet TP={metrics['micro']['tp']}, FP={metrics['micro']['fp']}, FN={metrics['micro']['fn']})*")` | Thêm chú thích chữ nghiêng số liệu tổng gộp True Positive, False Positive, False Negative. | Giúp người xem biết được số liệu tuyệt đối bên cạnh các tỷ lệ phần trăm. |
| L204 | `return "\n".join(lines)` | Ghép và trả về chuỗi Markdown hoàn chỉnh. | Hoàn tất báo cáo trích xuất khía cạnh. |

---

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao trong `format_sentiment_report` lại cần hiển thị cột `Support` ở bảng chi tiết từng lớp?
  - *Đáp án*: Cột `Support` thể hiện tổng số lượng mẫu thực tế của lớp đó ($Support = TP + FN$). Nếu không có `Support`, người đọc sẽ không thể biết một lớp có F1 cao là do mô hình thực sự giỏi hay do lớp đó chỉ có rất ít mẫu (ví dụ chỉ có 1-2 mẫu và tình cờ đoán đúng).
- **Câu hỏi 2**: Trong bảng Confusion Matrix, các con số nằm ngoài đường chéo chính mang ý nghĩa gì?
  - *Đáp án*: Tất cả các con số nằm ngoài đường chéo chính đều là các trường hợp mô hình dự đoán sai (Errors / Misclassifications). Ví dụ: ô tại dòng `Mixed`, cột `Positive` thể hiện số mẫu mà khách thực tế vừa khen vừa chê, nhưng mô hình lại phân loại nhầm thành chỉ toàn khen ngợi.
