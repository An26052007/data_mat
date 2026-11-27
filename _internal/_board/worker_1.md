# Báo Cáo Tổng Kết Worker 1: Pipeline, Download và QA
- Phạm vi hoàn thành: 7/7 tài liệu giải phẫu tại `01_pipeline_va_config/`, `02_download/`, `03_qa/`.
- Quy tắc tuân thủ: 100% tiếng Việt có dấu chuẩn xác, dùng ASCII dash (-), liên kết tương đối, có bảng Line-by-Line, Dry-run và bẫy vấn đáp.

## Bảng Ánh Xạ Tiến Trình Và Dữ Liệu Sinh Ra
| Giai đoạn | Tệp mã nguồn | Tệp data/processed/* sinh ra |
|---|---|---|
| 01. Pipeline & Config | `run_pipeline.py`, `porto.yaml` | Điều phối toàn bộ pipeline theo thứ tự phụ thuộc |
| 02. Download Dữ liệu | `src/download.py` | `data/raw/{snapshot}/{listings,calendar,reviews}.csv.gz` |
| 03. Kiểm soát chất lượng QA | `src/qa.py` | `data/processed/{snapshot}/listings.csv` (1.000 dòng + analysis_area) |
| 03. Kiểm soát chất lượng QA | `src/qa.py` | `data/processed/{snapshot}/calendar.csv` (365.000 dòng) |
| 03. Kiểm soát chất lượng QA | `src/qa.py` | `data/processed/{snapshot}/reviews.csv` (5.000 dòng + cờ QA) |
| 03. Báo cáo kiểm toán | `src/qa.py` | `reports/qa_report.csv` (29 quy tắc x 4 snapshot + KPI delta) |

## 5 Điểm Neo Quan Trọng Trong qa.py
- `qa.py:L13-L51`: Từ điển 29 quy tắc kiểm toán tập trung `RULES` (condition, reason, action).
- `qa.py:L100-L141`: Bộ phân giải tiền tệ đa quốc gia và thập phân châu Âu `parse_price_value()`.
- `qa.py:L332-L359`: Chính sách làm sạch nhẹ (Soft-Cleaning Policy) `apply_qa_policy()`.
- `qa.py:L392-L490`: Bộ điều phối 2 lượt (Two-pass Architecture) gắn cờ đồng nhất `run_qa()`.
- `qa.py:L497-L572`: Cơ chế Phân giải kép (Dual-Resolution) nạp dữ liệu phân công 1.000 listing.
