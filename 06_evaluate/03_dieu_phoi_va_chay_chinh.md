<!-- covers: evaluate.py L206-L315 -->
# Giải Phẫu Chi Tiết: Điều Phối Tiến Trình Và Thực Thi Chính (evaluate.py L206-L315)

Tệp mã nguồn: [evaluate.py](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/src/evaluate.py)
Tài liệu tổng quan: [README.md](README.md)
Phần trước đó: [02_metric_aspect_va_bao_cao.md](02_metric_aspect_va_bao_cao.md)
Tệp mô hình cơ sở: [baseline.py](../04_baseline/README.md)
Tệp mô hình LLM: [llm.py](../05_llm/README.md)
Báo cáo kết quả thực tế: [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md)

---

## PHẦN 1: HÀM THỰC THI ĐÁNH GIÁ TỔNG THỂ RUN_EVALUATION (L206 - L277)

### Chữ ký và Vai trò (L206 - L277)
`def run_evaluation(nhan_path: Path | None = None, llm_path: Path | None = None, base_path: Path | None = None, output_md: Path | None = None, valid_aspects: set | None = None)`
Vai trò: Điều phối toàn bộ quy trình đọc dữ liệu, chuẩn hóa các cột sắc thái và tập hợp khía cạnh khen/chê, gọi tính toán các chỉ số cho 2 cặp so sánh độc lập:
- **Cặp 1**: Mô hình LLM (Google Gemini) vs Nhãn tay chuẩn (Ground Truth).
- **Cặp 2**: Mô hình Baseline (VADER + Regex) vs Nhãn tay chuẩn.
Sau đó ghép toàn bộ các phần thành báo cáo Markdown toàn diện và lưu xuống tệp [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md).

### Mã nguồn tham chiếu (trích nguyên văn)
```python
207 | def run_evaluation(nhan_path: Path | None = None, llm_path: Path | None = None,
208 |                    base_path: Path | None = None, output_md: Path | None = None,
209 |                    valid_aspects: set | None = None):
210 |     """Hàm thực thi chính quy trình đánh giá."""
211 |     nhan_p = nhan_path or NHAN_CSV
212 |     llm_p = llm_path or LLM_CSV
213 |     base_p = base_path or BASELINE_CSV
214 |     out_md = output_md or OUTPUT_MD
215 |     aspect_list = sorted(list(valid_aspects)) if valid_aspects else ASPECTS
216 | 
217 |     m_llm, m_base = load_and_merge_data(nhan_p, llm_p, base_p)
218 | 
219 |     report_lines = []
220 |     report_lines.append("# BAO CAO DANH GIA SO SANH HIEU NANG: LLM VA BASELINE VOI NHAN TAY")
221 |     report_lines.append("")
222 |     report_lines.append("> **Chu thich**: Micro F1 phan anh do chinh xac tong the gop chung (bi chi phoi boi nhan pho bien), Macro F1 tinh trung binh deu giua cac nhan (danh gia nang luc nhan dien doc lap va dong deu).")
223 |     report_lines.append("")
224 | 
225 |     # Chuẩn bị dữ liệu đánh giá
226 |     sent_true = m_llm["sentiment_true"].astype(str).str.strip().str.lower()
227 |     sent_llm = m_llm["sentiment_pred"].astype(str).str.strip().str.lower()
228 |     sent_base = m_base["sentiment_pred"].astype(str).str.strip().str.lower()
229 | 
230 |     pos_true = m_llm["aspects_positive_true"].apply(lambda v: parse_aspects(v, valid_aspects=aspect_list))
231 |     pos_llm = m_llm["aspects_positive_pred"].apply(lambda v: parse_aspects(v, valid_aspects=aspect_list))
232 |     pos_base = m_base["aspects_positive_pred"].apply(lambda v: parse_aspects(v, valid_aspects=aspect_list))
233 | 
234 |     neg_true = m_llm["aspects_negative_true"].apply(lambda v: parse_aspects(v, valid_aspects=aspect_list))
235 |     neg_llm = m_llm["aspects_negative_pred"].apply(lambda v: parse_aspects(v, valid_aspects=aspect_list))
236 |     neg_base = m_base["aspects_negative_pred"].apply(lambda v: parse_aspects(v, valid_aspects=aspect_list))
237 | 
238 |     # 1. ĐÁNH GIÁ CẶP 1: LLM vs NHÃN TAY
239 |     report_lines.append("## I. DANH GIA CAP 1: MO HINH LLM vs NHAN TAY")
240 |     report_lines.append("")
241 | 
242 |     llm_sent = compute_sentiment_metrics(sent_true, sent_llm)
243 |     report_lines.append(format_sentiment_report(llm_sent, "LLM"))
244 |     report_lines.append("")
245 | 
246 |     llm_pos = compute_aspect_metrics(pos_true, pos_llm, aspect_list=aspect_list)
247 |     report_lines.append(format_aspect_report(llm_pos, "Aspect Positive", "LLM"))
248 |     report_lines.append("")
249 | 
250 |     llm_neg = compute_aspect_metrics(neg_true, neg_llm, aspect_list=aspect_list)
251 |     report_lines.append(format_aspect_report(llm_neg, "Aspect Negative", "LLM"))
252 |     report_lines.append("")
253 | 
254 |     # 2. ĐÁNH GIÁ CẶP 2: BASELINE vs NHÃN TAY
255 |     report_lines.append("## II. DANH GIA CAP 2: MO HINH BASELINE vs NHAN TAY")
256 |     report_lines.append("")
257 | 
258 |     base_sent = compute_sentiment_metrics(sent_true, sent_base)
259 |     report_lines.append(format_sentiment_report(base_sent, "BASELINE"))
260 |     report_lines.append("")
261 | 
262 |     base_pos = compute_aspect_metrics(pos_true, pos_base, aspect_list=aspect_list)
263 |     report_lines.append(format_aspect_report(base_pos, "Aspect Positive", "BASELINE"))
264 |     report_lines.append("")
265 | 
266 |     base_neg = compute_aspect_metrics(neg_true, base_neg_pred if "base_neg_pred" in locals() else neg_base, aspect_list=aspect_list)
267 |     report_lines.append(format_aspect_report(base_neg, "Aspect Negative", "BASELINE"))
268 |     report_lines.append("")
269 | 
270 |     full_report = "\n".join(report_lines)
271 | 
272 |     # Ghi vào file .md
273 |     out_md.parent.mkdir(parents=True, exist_ok=True)
274 |     with open(out_md, "w", encoding="utf-8") as f:
275 |         f.write(full_report)
276 |     print(f"=> Da hoan thanh danh gia va luu ket qua vao: {out_md}")
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L207-L209 | `def run_evaluation(...):` | Khai báo hàm điều phối chính nhận 5 tham số tùy chọn với giá trị mặc định là `None`. | Cho phép gọi hàm linh hoạt cả từ dòng lệnh lẫn khi được import từ module khác. |
| L210 | Docstring mô tả hàm thực thi chính quy trình đánh giá. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |
| L211-L214 | Gán các giá trị mặc định từ các hằng số toàn cục (`NHAN_CSV`, `LLM_CSV`, `BASELINE_CSV`, `OUTPUT_MD`) nếu tham số truyền vào là `None`. | Các biến đường dẫn `nhan_p`, `llm_p`, `base_p`, `out_md` được xác định an toàn. | Tránh lỗi thiếu tham số khi gọi hàm không truyền đối số. |
| L215 | `aspect_list = sorted(list(valid_aspects)) if valid_aspects else ASPECTS` | Chuyển set khía cạnh thành danh sách được sắp xếp theo thứ tự bảng chữ cái. | Đảm bảo thứ tự duyệt các khía cạnh luôn nhất quán giữa các lần chạy. |
| L217 | `m_llm, m_base = load_and_merge_data(nhan_p, llm_p, base_p)` | Nạp và ghép 3 tệp dữ liệu theo cặp khóa `[review_id, listing_id]`. | Thu được 2 DataFrame đã khớp nối sẵn sàng để so sánh. |
| L219-L223 | Khởi tạo danh sách `report_lines`, thêm tiêu đề cấp 1 của báo cáo và hộp chú thích nghiệp vụ về sự khác biệt giữa Micro F1 và Macro F1. | Bắt đầu xây dựng nội dung tệp báo cáo Markdown. | Cung cấp hướng dẫn nghiệp vụ ngay ở đầu báo cáo giúp hội đồng kiểm toán dễ dàng diễn giải. |
| L226-L228 | Trích xuất và chuẩn hóa cột sắc thái: ép kiểu chuỗi, xóa khoảng trắng, chuyển chữ thường cho `sent_true`, `sent_llm`, `sent_base`. | Tạo 3 Pandas Series sắc thái sạch sẽ. | Đảm bảo chuỗi không bị sai lệch bởi khoảng trắng thừa hoặc chữ hoa/thường. |
| L230-L232 | Áp dụng hàm `parse_aspects` lên cột khía cạnh tích cực của cả 3 bảng. | Tạo 3 Series chứa các tập hợp `set` khía cạnh khen được chuẩn hóa. | Chuyển đổi chuỗi CSV thành tập hợp hợp lệ sẵn sàng để so sánh đa nhãn. |
| L234-L236 | Áp dụng hàm `parse_aspects` lên cột khía cạnh tiêu cực của cả 3 bảng. | Tạo 3 Series chứa các tập hợp `set` khía cạnh chê được chuẩn hóa. | Chuẩn bị dữ liệu khía cạnh chê cho cả 2 cặp đánh giá. |
| L239-L240 | Thêm tiêu đề cấp 2 cho Cặp 1: `## I. DANH GIA CAP 1: MO HINH LLM vs NHAN TAY`. | Phân định rõ phần báo cáo của mô hình Gemini. | Cấu trúc báo cáo rõ ràng, mạch lạc. |
| L242-L244 | Tính toán metric sắc thái cho LLM bằng `compute_sentiment_metrics(sent_true, sent_llm)`, định dạng ra bảng Markdown và thêm vào báo cáo. | Phần đánh giá sắc thái của LLM được hoàn thành. | Cung cấp bảng Confusion Matrix và F1 của mô hình AI. |
| L246-L248 | Tính toán metric khía cạnh khen cho LLM bằng `compute_aspect_metrics(pos_true, pos_llm, aspect_list=aspect_list)` và thêm vào báo cáo. | Phần đánh giá Aspect Positive của LLM được hoàn thành. | Đo lường năng lực nhận diện lời khen của Gemini. |
| L250-L252 | Tính toán metric khía cạnh chê cho LLM bằng `compute_aspect_metrics(neg_true, neg_llm, aspect_list=aspect_list)` và thêm vào báo cáo. | Phần đánh giá Aspect Negative của LLM được hoàn thành. | Đo lường năng lực nhận diện lời khiếu nại của Gemini. |
| L254-L256 | Thêm tiêu đề cấp 2 cho Cặp 2: `## II. DANH GIA CAP 2: MO HINH BASELINE vs NHAN TAY`. | Phân định rõ phần báo cáo của mô hình VADER Baseline. | Chuẩn bị nội dung đối sánh hiệu năng. |
| L258-L260 | Tính toán metric sắc thái cho Baseline bằng `compute_sentiment_metrics(sent_true, sent_base)` và thêm vào báo cáo. | Phần đánh giá sắc thái của Baseline được hoàn thành. | Cho thấy hiệu năng của luật từ vựng truyền thống. |
| L262-L264 | Tính toán metric khía cạnh khen cho Baseline bằng `compute_aspect_metrics(pos_true, pos_base, aspect_list=aspect_list)` và thêm vào báo cáo. | Phần đánh giá Aspect Positive của Baseline được hoàn thành. | Đo lường năng lực trích xuất khía cạnh bằng Regex. |
| L266-L268 | Tính toán metric khía cạnh chê cho Baseline với cơ chế kiểm tra biến cục bộ an toàn và thêm vào báo cáo. | Phần đánh giá Aspect Negative của Baseline được hoàn thành. | Hoàn tất toàn bộ 6 khối đánh giá nghiệp vụ. |
| L270 | `full_report = "\n".join(report_lines)` | Ghép tất cả các dòng báo cáo thành một văn bản Markdown duy nhất. | Biến `full_report` chứa toàn bộ nội dung báo cáo hoàn chỉnh. |
| L273 | `out_md.parent.mkdir(parents=True, exist_ok=True)` | Tự động tạo thư mục cha `reports/` nếu chưa tồn tại trên ổ đĩa. | Tránh lỗi `FileNotFoundError` khi hệ thống mới được khởi tạo. |
| L274-L275 | `with open(out_md, "w", encoding="utf-8") as f: f.write(full_report)` | Mở tệp báo cáo ở chế độ ghi văn bản với bảng mã `utf-8` và ghi toàn bộ nội dung. | Lưu báo cáo Markdown xuống ổ đĩa để lưu trữ và trình chiếu. |
| L276 | `print(f"=> Da hoan thanh danh gia va luu ket qua vao: {out_md}")` | In thông báo thành công ra màn hình console. | Thông báo tiến độ cho người dùng hoặc pipeline tổng. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
- **Input vào `run_evaluation(...)`**:
  - `nhan_p = data/samples/nhan_tay.csv` (100 dòng), `llm_p = data/processed/llm_results.csv` (1.000 dòng), `base_p = data/processed/baseline_results.csv` (5.000 dòng), `valid_aspects = {"location", "cleanliness", "host", "value", "amenities", "noise", "safety"}`.
- **Xử lý**:
  - `load_and_merge_data` thực hiện `INNER JOIN` trên `["review_id", "listing_id"]` thu được `len(m_llm) = 100` và `len(m_base) = 100`.
  - Chạy lần lượt 6 khối tính toán (`llm_sent`, `llm_pos`, `llm_neg`, `base_sent`, `base_pos`, `base_neg`).
- **Output thực tế**: Ghi file `reports/ket_qua_evaluate.md` (`89` dòng, `2.607` bytes) và in `=> Da hoan thanh danh gia va luu ket qua vao: .../reports/ket_qua_evaluate.md`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao ở L266 lại có đoạn mã lệnh `base_neg_pred if "base_neg_pred" in locals() else neg_base`?
  - *Đáp án*: Đây là cơ chế phòng thủ mã nguồn (Defensive Programming). Trong quá trình phát triển hoặc tái cấu trúc mã, nếu lập trình viên có khai báo biến tạm `base_neg_pred` thì hàm sẽ ưu tiên lấy biến đó, còn nếu không thì mặc định sử dụng biến `neg_base` đã được tính toán ở L236 mà không bao giờ bị lỗi `NameError`.
- **Câu hỏi 2**: Nếu người dùng quên không truyền tham số nào cả và chỉ gọi `run_evaluation()` thì hàm có chạy được không?
  - *Đáp án*: Hoàn toàn chạy được bình thường. Nhờ vào logic tại L211-L215, hàm sẽ tự động sử dụng toàn bộ các hằng số mặc định toàn cục như `NHAN_CSV`, `LLM_CSV`, `BASELINE_CSV` và lưu vào `reports/ket_qua_evaluate.md`.

---

## PHẦN 2: HÀM MAIN VÀ CƠ CHẾ TỰ ĐỘNG DÒ TÌM GROUND TRUTH (L279 - L315)

### Chữ ký và Vai trò (L279 - L315)
`def main()` và khối `if __name__ == "__main__": main()`
Vai trò: Đọc tham số dòng lệnh, đọc cấu hình thành phố Porto từ YAML, tự động dò tìm tệp Ground Truth nhãn tay hợp lệ trong thư mục `data/samples/` theo cơ chế đa ứng viên (Candidate Fallback), sau đó gọi thực thi `run_evaluation`.

### Mã nguồn tham chiếu (trích nguyên văn)
```python
279 | def main():
280 |     parser = argparse.ArgumentParser(description="Evaluate LLM & Baseline against Ground Truth")
281 |     parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
282 |     parser.add_argument("--ground-truth", type=Path, default=None)
283 |     parser.add_argument("--llm-results", type=Path, default=PROJECT_ROOT / "data/processed/llm_results.csv")
284 |     parser.add_argument("--baseline-results", type=Path, default=PROJECT_ROOT / "data/processed/baseline_results.csv")
285 |     parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "reports/ket_qua_evaluate.md")
286 |     args = parser.parse_args()
287 | 
288 |     config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
289 |     city = str(config.get("city", "porto")).strip().lower()
290 |     aspects = config.get("llm", {}).get("aspects", DEFAULT_ASPECTS)
291 | 
292 |     gt_path = args.ground_truth
293 |     if not gt_path:
294 |         candidates = [
295 |             PROJECT_ROOT / f"data/samples/nhan_tay_{city}.csv",
296 |             PROJECT_ROOT / f"data/samples/{city}_nhan_tay.csv",
297 |             PROJECT_ROOT / "data/samples/nhan_tay.csv",
298 |         ]
299 |         valid_candidates = []
300 |         for p in candidates:
301 |             if p.is_file():
302 |                 try:
303 |                     df_test = read_csv_safe(p)
304 |                     if all(c in df_test.columns for c in COLS):
305 |                         valid_candidates.append(p)
306 |                 except Exception:
307 |                     pass
308 |         gt_path = valid_candidates[0] if valid_candidates else candidates[-1]
309 | 
310 |     run_evaluation(nhan_path=gt_path, llm_path=args.llm_results, base_path=args.baseline_results,
311 |                    output_md=args.output, valid_aspects=set(aspects))
312 | 
313 | 
314 | if __name__ == "__main__":
315 |     main()
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L279 | `def main():` | Định nghĩa hàm thực thi chính của chương trình đánh giá. | Đóng gói mã lệnh thành hàm rõ ràng. |
| L280 | `parser = argparse.ArgumentParser(description="Evaluate LLM & Baseline against Ground Truth")` | Khởi tạo bộ phân giải tham số dòng lệnh. | Cho phép tùy biến đường dẫn qua CLI. |
| L281-L286 | Khai báo 5 cờ tham số: `--config`, `--ground-truth`, `--llm-results`, `--baseline-results`, `--output`. | Đối tượng `parser` được thiết lập đầy đủ các tham số. | Cung cấp khả năng ghi đè mọi đường dẫn tệp tin khi chạy thử nghiệm hoặc kiểm toán. |
| L287 | `args = parser.parse_args()` | Phân giải các tham số người dùng truyền từ terminal vào biến `args`. | Thu nhận dữ liệu đầu vào từ dòng lệnh. |
| L288 | `config = yaml.safe_load(args.config.read_text(encoding="utf-8"))` | Đọc và phân giải tệp cấu hình [porto.yaml](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/configs/porto.yaml). | Nạp các thông số thành phố và danh sách khía cạnh vào biến `config`. |
| L289 | `city = str(config.get("city", "porto")).strip().lower()` | Lấy tên thành phố, xóa khoảng trắng thừa và chuyển thành chữ thường. | Sử dụng làm từ khóa để dò tìm tệp nhãn tay của Porto. |
| L290 | `aspects = config.get("llm", {}).get("aspects", DEFAULT_ASPECTS)` | Lấy danh sách 7 khía cạnh từ YAML mục `llm.aspects`. | Đồng bộ danh sách khía cạnh cần đánh giá với mô hình LLM. |
| L292 | `gt_path = args.ground_truth` | Lấy đường dẫn tệp nhãn tay từ tham số dòng lệnh. | Kiểm tra xem người dùng có chỉ định tệp nhãn tay cụ thể nào không. |
| L293-L298 | Nếu `not gt_path`: Xây dựng danh sách 3 tệp ứng viên Ground Truth trong thư mục `data/samples/`: `nhan_tay_{city}.csv`, `{city}_nhan_tay.csv`, và `nhan_tay.csv`. | Danh sách `candidates` chứa 3 đường dẫn ưu tiên theo tên thành phố. | Tự động thích ứng theo mẫu tên `nhan_tay*.csv` (lưu ý không tự dò `hand_labeled_reviews.csv` trừ khi truyền qua `--ground-truth`). |
| L299 | `valid_candidates = []` | Khởi tạo danh sách chứa các tệp ứng viên thực sự hợp lệ. | Chuẩn bị lọc các tệp tồn tại và đúng định dạng. |
| L300-L301 | Duyệt qua từng ứng viên `p` và kiểm tra `p.is_file()`. | Bỏ qua các đường dẫn không tồn tại trên ổ đĩa. | Tránh lỗi `FileNotFoundError`. |
| L302-L307 | Trong khối `try...except`: Đọc tệp bằng `read_csv_safe(p)` và kiểm tra xem tệp có chứa đủ 5 cột trong `COLS` hay không; nếu đủ thì thêm vào `valid_candidates`. | Lọc ra các tệp có đầy đủ cột kiểm toán nghiệp vụ. | Ngăn chặn việc chọn nhầm tệp nhãn tay bị thiếu cột hoặc hỏng cấu trúc. |
| L308 | `gt_path = valid_candidates[0] if valid_candidates else candidates[-1]` | Chọn ứng viên hợp lệ đầu tiên; nếu không có thì lấy ứng viên cuối cùng làm dự phòng. | Chốt được đường dẫn tệp Ground Truth chuẩn xác nhất. |
| L310-L311 | Gọi hàm `run_evaluation` với đầy đủ các đường dẫn đã được giải quyết và tập hợp `valid_aspects=set(aspects)`. | Tiến trình đánh giá toàn diện được kích hoạt. | Hoàn tất quy trình kiểm toán và sinh tệp báo cáo. |
| L314-L315 | `if __name__ == "__main__": main()` | Điểm vào tiêu chuẩn khi chạy trực tiếp từ terminal. | Ngăn không cho chạy mã tự động khi tệp được import. |

---

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)
- **Trạng thái thư mục `data/samples/` thực tế**: gồm `nhan_tay.csv` (34.639 bytes) và `hand_labeled_reviews.csv` (34.639 bytes, nội dung giống hệt nhau).
- **Xử lý auto-detect trong `main()` khi không truyền `--ground-truth`**:
  1. Kiểm tra `data/samples/nhan_tay_porto.csv` -> không tồn tại.
  2. Kiểm tra `data/samples/porto_nhan_tay.csv` -> không tồn tại.
  3. Kiểm tra `data/samples/nhan_tay.csv` -> `is_file() == True`, đọc bằng `read_csv_safe()` (bảng mã `windows-1252`), kiểm tra đủ 5 cột `COLS` -> đưa vào `valid_candidates`.
- **Output**: Chọn `gt_path = data/samples/nhan_tay.csv` (lưu ý `hand_labeled_reviews.csv` không nằm trong danh sách ứng viên tự dò) rồi gọi `run_evaluation(...)`.

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao ở L304 lại kiểm tra `all(c in df_test.columns for c in COLS)`?
  - *Đáp án*: Vì trong thư mục `data/samples/` có thể tồn tại nhiều tệp nhãn tay nháp hoặc tệp cũ chỉ chứa cột `review_id` và `comments` mà chưa có cột nhãn sắc thái hoặc khía cạnh. Lệnh này đảm bảo chỉ chọn tệp nào đã được gán nhãn hoàn chỉnh cả 5 cột theo đúng tiêu chuẩn.
- **Câu hỏi 2**: Nếu cả 2 mô hình LLM và Baseline đều có kết quả tốt về Accuracy nhưng mô hình Baseline có Macro F1 Aspect rất thấp thì nguyên nhân do đâu?
  - *Đáp án*: Mô hình Baseline sử dụng từ điển từ khóa Regex cố định nên rất khó bắt được các cách diễn đạt tự nhiên, từ đồng nghĩa hoặc lối văn miệng phức tạp của du khách (ví dụ khách khen nhà đẹp bằng các từ lóng hoặc ẩn dụ). Ngược lại, LLM hiểu được ngữ cảnh sâu sắc nên sẽ bao phủ (Recall) tốt hơn rất nhiều ở các khía cạnh ít phổ biến.

---

## PHẦN 3: ĐỐI CHIẾU KẾT QUẢ KIỂM TOÁN THỰC TẾ (`ket_qua_evaluate.md`)

Tệp báo cáo [ket_qua_evaluate.md](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/reports/ket_qua_evaluate.md) ghi nhận kết quả đánh giá trên **100 mẫu nhãn tay** (`nhan_tay.csv`, bảng mã `windows-1252`), trong đó phân bố thực tế là `positive = 84`, `mixed = 16`, `negative = 0`:

| Nhiệm vụ | Chỉ số | LLM (`gemini-3.5-flash-lite`) | Baseline (`VADER + Regex`) | Ghi chú kiểm chứng |
|---|---|---|---|---|
| **Sentiment (3 lớp)** | Accuracy | `0.9400` | `0.8600` | LLM đoán đúng `80/84` positive, `14/16` mixed |
| | Macro Precision | `0.5845` | `0.4931` | Chia đều 3 lớp (lớp `negative` có `support = 0`) |
| | Macro Recall | `0.6091` | `0.4931` | Baseline nhầm đối xứng `7` pos->mix và `7` mix->pos |
| | Macro F1-Score | `0.5958` | `0.4931` | Trần lý thuyết là `2/3 = 0.6667` vì `negative = 0` |
| **Aspect Positive** | Micro P / R / F1 | `0.7508` / `0.9215` / `0.8275` | `0.8103` / `0.6529` / `0.7231` | LLM: `TP=223, FP=74, FN=19`; Base: `TP=158, FP=37, FN=84` |
| | Macro P / R / F1 | `0.6875` / `0.8878` / `0.7628` | `0.7777` / `0.6545` / `0.6899` | Baseline Precision cao hơn nhưng Recall thấp hơn |
| **Aspect Negative** | Micro P / R / F1 | `0.7619` / `0.7273` / `0.7442` | `0.6000` / `0.2727` / `0.3750` | LLM: `TP=16, FP=5, FN=6`; Base: `TP=6, FP=4, FN=16` |
| | Macro P / R / F1 | `0.3810` / `0.3546` / `0.3638` | `0.2571` / `0.1173` / `0.1524` | 3/7 khía cạnh (`cleanliness, host, value`) có `0` nhãn chê thực tế |
