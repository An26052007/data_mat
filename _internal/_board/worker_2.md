# Báo Cáo Tổng Hợp Công Việc Worker 2 (NLP Baseline, LLM, Evaluate, Extract Reviews)

| STT | Tệp tài liệu xuất | Phạm vi mã nguồn bao phủ | Tình trạng |
|---|---|---|---|
| 1 | `04_baseline/README.md` | `baseline.py` L1-L154 | Hoàn tất (Khung A, B, Line-by-Line, Dry-run, Bẫy vấn đáp) |
| 2 | `05_llm/README.md` | `llm.py` L1-L209 | Hoàn tất (Khung A, B, Schema, Cache JSONL, Retry, Dry-run) |
| 3 | `06_evaluate/README.md` | Overview toàn bộ module evaluate | Hoàn tất (Khung A, B, Mục lục 3 phần) |
| 4 | `06_evaluate/01_load_va_metric_sentiment.md` | `evaluate.py` L1-L115 | Hoàn tất (parse_aspects, merge, sentiment metrics, Dry-run) |
| 5 | `06_evaluate/02_metric_aspect_va_bao_cao.md` | `evaluate.py` L116-L205 | Hoàn tất (aspect metrics Micro/Macro, format report, Dry-run) |
| 6 | `06_evaluate/03_dieu_phoi_va_chay_chinh.md` | `evaluate.py` L206-L315 | Hoàn tất (run_evaluation, main candidate fallback) |
| 7 | `09_extract_reviews/README.md` | `extract_reviews.ipynb` Cell 1 L1-L89 | Hoàn tất (Khung A, B, Quét rglob gzip, lọc 100 ID, xuất Excel) |

### Các Điểm Neo Mã Nguồn Cốt Lõi (Source Code Anchors)
- baseline.py:L57 - Hàm predict phân loại sắc thái theo mệnh đề VADER compound.
- baseline.py:L73 - Hàm extract_aspects lọc ngưỡng thr=0.05 và khớp 7 khía cạnh regex.
- llm.py:L86 - Hàm trich_xuat kiểm tra cache JSONL, gọi Gemini và retry backoff.
- evaluate.py:L70 - Hàm compute_sentiment_metrics tính Accuracy, Confusion Matrix, Macro F1.
- evaluate.py:L117 - Hàm compute_aspect_metrics tính Micro và Macro F1 cho 7 khía cạnh.
