<!-- covers: extract_reviews.ipynb cell 1 -->
# Giải Phẫu Chi Tiết Notebook Trích Xuất Bình Luận (extract_reviews.ipynb)

Tệp mã nguồn: [extract_reviews.ipynb](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/notebooks/extract_reviews.ipynb)
Tệp nhãn tay kết quả: [nhan_tay.csv](../full_code/2627-LTXLDL-Airbnb-dse2049_6-nhom02/data/samples/nhan_tay.csv)
Tệp QA gốc: [qa.py](../03_qa/README.md)
Tệp mô hình LLM: [llm.py](../05_llm/README.md)
Tệp đánh giá hiệu năng: [evaluate.py](../06_evaluate/README.md)

---

## KHUNG A: TỔNG QUAN NOTEBOOK EXTRACT_REVIEWS

- **Mục tiêu và Vai trò**: Tự động quét toàn bộ các tệp nén `reviews.csv.gz` trong 4 mốc snapshot tại thư mục `data/raw/`, đối chiếu và lọc ra đúng nội dung văn bản (`comments`, `date`, `reviewer_name`) của 100 mã đánh giá được giao cho nhóm Porto, sau đó xuất ra tệp Excel `danh_sach_100_reviews_kem_noi_dung.xlsx` để các thành viên thực hiện dán nhãn thủ công (Ground Truth labeling).
- **Đầu vào**: Tệp trung gian chứa 100 mẫu cần gán nhãn tay `assigned_reviews_DSE2049-C06-G02-porto.csv` (trích từ 100 dòng có `Nhãn tay = x` trong `configs/assignments/porto_reviews.csv`) và 4 tệp nén đánh giá gốc của Porto (lưu ý chạy notebook với thư mục làm việc hiện tại là gốc repo để `Path("data") / "raw"` trỏ đúng):
  - `data/raw/2025-09-21/reviews.csv.gz`
  - `data/raw/2025-12-25/reviews.csv.gz`
  - `data/raw/2026-03-26/reviews.csv.gz`
  - `data/raw/2026-06-23/reviews.csv.gz`
- **Đầu ra**: Tệp bảng tính Excel `danh_sach_100_reviews_kem_noi_dung.xlsx` chứa đầy đủ nội dung bình luận để phục vụ việc gán nhãn tay, sau đó lưu kết quả dạng CSV (`windows-1252`) vào `data/samples/nhan_tay.csv` (kèm bản sao `hand_labeled_reviews.csv`).
- **Vị trí trong pipeline**: Là bước cầu nối tiền đề chạy ngoài `run_pipeline.py`, nối giữa nguồn dữ liệu thô (`data/raw/`) với giai đoạn huấn luyện/đánh giá AI ([llm.py](../05_llm/README.md) và [evaluate.py](../06_evaluate/README.md)). Nếu không có notebook này để lấy nội dung bình luận từ tệp nén gzip, nhóm sẽ không có tập nhãn tay chuẩn (Ground Truth) để kiểm toán mô hình.

---

## KHUNG B: BẢNG CÚ PHÁP VÀ KỸ THUẬT CỐT LÕI (<= 10 CÚ PHÁP)

| STT | Cú pháp / Hàm | Ý nghĩa kỹ thuật | Giải thích cho người mới |
|---|---|---|---|
| 1 | `RAW_DIR.rglob("reviews.csv.gz")` | Quét đệ quy tất cả các thư mục con bên trong `data/raw/` để tìm tệp nén thỏa mãn mẫu tên. | Tự động tìm ra tệp đánh giá ở cả 4 snapshot mà không cần gõ tay từng đường dẫn. |
| 2 | `pd.read_csv(file_path)` trên tệp `.gz` | Pandas tự động giải nén luồng dữ liệu gzip trong bộ nhớ RAM để đọc trực tiếp thành DataFrame. | Không cần phải dùng phần mềm giải nén WinRAR/7-Zip ra đĩa cứng, tiết kiệm dung lượng ổ nhớ. |
| 3 | `df["review_id"].astype(int)` | Ép kiểu cột ID đánh giá về số nguyên (Integer 64-bit). | Ngăn ngừa lỗi không khớp khóa do một bên là chuỗi (`"123"`) và một bên là số (`123`). |
| 4 | `df_target["review_id"].tolist()` | Chuyển cột Series của Pandas thành danh sách Python tiêu chuẩn (`list`). | Tạo danh sách `target_ids` để sử dụng trong phép lọc `.isin()`. |
| 5 | `df[df["review_id"].isin(target_ids)]` | Lọc giữ lại các dòng có `review_id` nằm trong tập 100 ID được giao (Boolean Masking). | Lọc dữ liệu cực nhanh trên hàng trăm nghìn dòng mà không cần vòng lặp for. |
| 6 | `pd.concat(extracted_list, ignore_index=True)` | Nối nhiều bảng DataFrame từ 4 snapshot thành một bảng tổng hợp duy nhất. | Gộp toàn bộ các đánh giá tìm thấy ở cả 4 mốc thời gian lại với nhau. |
| 7 | `df.drop_duplicates(subset=["review_id"], keep="first")` | Khử trùng lặp các review dựa trên khóa `review_id`, chỉ giữ lại bản ghi xuất hiện đầu tiên. | Do 1 review có thể lặp lại ở nhiều snapshot, lệnh này đảm bảo mỗi review chỉ xuất hiện 1 lần duy nhất. |
| 8 | `pd.merge(df_target, df_sub, on="review_id", how="left")` | Ghép nối LEFT JOIN giữ nguyên 100 dòng mẫu ban đầu và bổ sung thêm nội dung văn bản tìm được. | Đảm bảo không bị mất bất kỳ dòng nào trong danh sách 100 mẫu được giao ban đầu. |
| 9 | `lambda x: f"{int(x)}" if pd.notna(x)...` | Chuyển số thực thành số nguyên rồi ép thành chuỗi ký tự Text. | Tránh việc Excel tự động hiển thị ID thành số khoa học dạng `1.23E+17` gây hỏng dữ liệu. |
| 10 | `df.to_excel(output_path, index=False)` | Xuất DataFrame ra định dạng tệp Microsoft Excel (`.xlsx`). | Tạo giao diện trực quan, quen thuộc để sinh viên mở lên và gán nhãn bằng tay. |

---

## GIẢI PHẪU CHI TIẾT CODE CELL 1 THEO TỪNG DÒNG (CELL 1, DÒNG 1 - 89)

```python
 1 | import os
 2 | import pandas as pd
 3 | from pathlib import Path
 4 | 
 5 | # ==============================================================================
 6 | # 1. THIẾT LẬP ĐƯỜNG DẪN THƯ MỤC DATA/RAW (DÙNG PATHLIB)
 7 | # ==============================================================================
 8 | # Trỏ trực tiếp vào thư mục data/raw theo chuẩn pathlib
 9 | RAW_DIR = Path("data") / "raw"
10 | 
11 | # ==============================================================================
12 | # 2. ĐỌC FILE 100 MẪU ID CÓ SẴN CỦA BẠN
13 | # ==============================================================================
14 | # Thay 'danh_sach_100.xlsx' bằng tên file Excel/CSV chứa 100 ID của bạn
15 | file_mau_path = "assigned_reviews_DSE2049-C06-G02-porto.csv" 
16 | 
17 | df_target = pd.read_csv(file_mau_path)
18 | 
19 | # Ép kiểu cột review_id về số nguyên
20 | df_target["review_id"] = df_target["review_id"].astype(int)
21 | target_ids = df_target["review_id"].tolist()
22 | 
23 | # ==============================================================================
24 | # 3. TỰ ĐỘNG QUÉT TẤT CẢ FILE REVIEWS.CSV.GZ TRONG DATA/RAW
25 | # ==============================================================================
26 | review_files = sorted(list(RAW_DIR.rglob("reviews.csv.gz")))
27 | 
28 | print(f"--- ĐÃ TÌM THẤY {len(review_files)} FILE REVIEWS TRONG DATA/RAW ---")
29 | for f in review_files:
30 |     print(" -", f)
31 | 
32 | # ==============================================================================
33 | # 4. LỌC NỘI DUNG REVIEW TỪ CÁC SNAPSHOT
34 | # ==============================================================================
35 | extracted_list = []
36 | 
37 | for file_path in review_files:
38 |     print(f"\nĐang đọc và lọc trong: {file_path}...")
39 |     df_rev = pd.read_csv(file_path)
40 |     
41 |     # Đổi tên cột 'id' thành 'review_id' nếu có để đồng nhất
42 |     if "id" in df_rev.columns:
43 |         df_rev = df_rev.rename(columns={"id": "review_id"})
44 |         
45 |     df_rev["review_id"] = df_rev["review_id"].astype(int)
46 |     
47 |     # Lọc 100 review_id khớp với danh sách target
48 |     df_matched = df_rev[df_rev["review_id"].isin(target_ids)].copy()
49 |     extracted_list.append(df_matched)
50 | 
51 | # ==============================================================================
52 | # 5. GỘP DỮ LIỆU VÀ MERGE VÀO FILE 100 MẪU BAN ĐẦU
53 | # ==============================================================================
54 | if extracted_list:
55 |     # Nối dữ liệu tìm thấy từ các mốc
56 |     df_all_matched = pd.concat(extracted_list, ignore_index=True)
57 |     
58 |     # Loại bỏ review trùng lặp (vì 1 review_id sẽ lặp lại ở nhiều mốc snapshot)
59 |     df_all_matched = df_all_matched.drop_duplicates(subset=["review_id"], keep="first")
60 |     
61 |     # Lấy các cột thông tin chi tiết cần thiết (comments, date, reviewer_name...)
62 |     cols_to_keep = ["review_id", "date", "reviewer_name", "comments"]
63 |     cols_exist = [c for c in cols_to_keep if c in df_all_matched.columns]
64 |     df_sub = df_all_matched[cols_exist]
65 |     
66 |     # Ghép nội dung vào bảng 100 mẫu (giữ nguyên các cột 'listing_id', 'Mẫu LLM', 'Nhãn tay')
67 |     df_final = pd.merge(df_target, df_sub, on="review_id", how="left")
68 |     for col in ["review_id", "listing_id"]:
69 |         if col in df_final.columns:
70 |         # Chuyển số về số nguyên rồi ép thành Chuỗi (Text), ô trống giữ nguyên rỗng
71 |             df_final[col] = df_final[col].apply(
72 |                 lambda x: f"{int(x)}" if pd.notna(x) and str(x).strip() != "" else ""
73 |         )
74 |             
75 |     if "Nhãn tay" in df_final.columns:
76 |         df_final = df_final.sort_values(
77 |             by="Nhãn tay", 
78 |             ascending=False, 
79 |             na_position="last"
80 |         )
81 |     # ==========================================================================
82 |     # 6. XUẤT RA FILE EXCEL HOÀN CHỈNH
83 |     # ==========================================================================
84 |     output_path = "danh_sach_100_reviews_kem_noi_dung.xlsx"
85 |     df_final.to_excel(output_path, index=False)
86 |     
87 |     print(f"\n HOÀN TẤT! Đã ghép nội dung thành công và xuất file: {output_path}")
88 | else:
89 |     print("\n Không tìm thấy review nào trùng khớp!")
```

### Bảng giải phẫu chi tiết từng dòng (Line-by-Line)
| Dòng code | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| Cell 1, Dòng 1 | `import os` | Nạp module thao tác hệ thống. | Dùng cho các thao tác hệ thống tệp nếu cần. |
| Cell 1, Dòng 2 | `import pandas as pd` | Nạp thư viện Pandas xử lý bảng biểu. | Nhân tố cốt lõi để đọc CSV, lọc, ghép và xuất Excel. |
| Cell 1, Dòng 3 | `from pathlib import Path` | Nạp lớp `Path` xử lý đường dẫn tệp đa nền tảng. | Giúp đường dẫn tương thích tốt trên môi trường máy tính Windows và macOS/Linux. |
| Cell 1, Dòng 5-8 | Comment chú thích Mục 1: Thiết lập đường dẫn thư mục `data/raw`. | Không đổi biến. | Hỗ trợ tài liệu hóa mã nguồn. |
| Cell 1, Dòng 9 | `RAW_DIR = Path("data") / "raw"` | Thiết lập biến `RAW_DIR` trỏ tới thư mục chứa dữ liệu Inside Airbnb thô. | Định vị thư mục gốc chứa các snapshot tải về (yêu cầu chạy từ gốc repo). |
| Cell 1, Dòng 11-14 | Comment chú thích Mục 2: Đọc tệp 100 mẫu ID có sẵn của nhóm. | Không đổi biến. | Hướng dẫn thay đổi tên tệp mẫu phân công. |
| Cell 1, Dòng 15 | `file_mau_path = "assigned_reviews_DSE2049-C06-G02-porto.csv"` | Khai báo tên tệp CSV trung gian chứa danh sách ID được giao cho nhóm Porto (tệp phân công chính thức trong repo là `configs/assignments/porto_reviews.csv`). | Định danh tệp đầu vào khi trích xuất thủ công nội dung review cho nhóm DSE2049-C06-G02. |
| Cell 1, Dòng 17 | `df_target = pd.read_csv(file_mau_path)` | Đọc tệp phân công vào DataFrame `df_target`. | Nạp danh sách 100 review cần tìm nội dung. |
| Cell 1, Dòng 19 | Comment chú thích ép kiểu cột `review_id` về số nguyên. | Không đổi biến. | Giải thích lý do ép kiểu dữ liệu. |
| Cell 1, Dòng 20 | `df_target["review_id"] = df_target["review_id"].astype(int)` | Chuyển đổi cột `review_id` thành kiểu số nguyên. | Ngăn chặn lỗi lệch kiểu dữ liệu (string vs int) khi lọc và merge. |
| Cell 1, Dòng 21 | `target_ids = df_target["review_id"].tolist()` | Chuyển cột Series thành danh sách Python chứa 100 mã số nguyên. | Biến `target_ids` dùng làm tập hợp đích để so khớp nhanh trong các snapshot. |
| Cell 1, Dòng 23-25 | Comment chú thích Mục 3: Tự động quét tất cả tệp `reviews.csv.gz` trong `data/raw`. | Không đổi biến. | Hướng dẫn kỹ thuật quét tệp đệ quy. |
| Cell 1, Dòng 26 | `review_files = sorted(list(RAW_DIR.rglob("reviews.csv.gz")))` | Quét đệ quy toàn bộ cây thư mục `RAW_DIR`, tìm tất cả các tệp có tên `reviews.csv.gz` và sắp xếp theo tên mốc thời gian. | Tự động phát hiện đầy đủ 4 mốc thời gian (`2025-09-21`, `2025-12-25`, `2026-03-26`, `2026-06-23`) mà không phải hard-code. |
| Cell 1, Dòng 28 | In dòng tiêu đề số lượng tệp reviews tìm được ra màn hình console. | Hiển thị thông tin lên console. | Giúp người chạy kiểm tra xem có tìm thấy đủ cả 4 tệp snapshot hay không. |
| Cell 1, Dòng 29-30 | Vòng lặp in từng đường dẫn tệp tìm thấy ra màn hình. | In chi tiết từng đường dẫn. | Minh bạch hóa các tệp đầu vào sẽ được quét. |
| Cell 1, Dòng 32-34 | Comment chú thích Mục 4: Lọc nội dung review từ các snapshot. | Không đổi biến. | Giải thích quy trình lọc dữ liệu. |
| Cell 1, Dòng 35 | `extracted_list = []` | Khởi tạo danh sách rỗng để chứa các DataFrame con khớp được ở từng snapshot. | Chuẩn bị thu thập dữ liệu trước khi gộp chung. |
| Cell 1, Dòng 37 | `for file_path in review_files:` | Duyệt qua từng tệp nén `reviews.csv.gz` trong 4 mốc snapshot. | Thực hiện quét tuần tự từng mốc thời gian. |
| Cell 1, Dòng 38 | `print(f"\nĐang đọc và lọc trong: {file_path}...")` | In thông báo tiến độ tệp đang xử lý. | Giúp người dùng theo dõi tiến độ đọc tệp nén (vốn mất 5-10 giây mỗi tệp). |
| Cell 1, Dòng 39 | `df_rev = pd.read_csv(file_path)` | Pandas đọc trực tiếp tệp nén gzip thành DataFrame. | Nạp toàn bộ đánh giá của snapshot hiện tại vào bộ nhớ RAM. |
| Cell 1, Dòng 41 | Comment chú thích đổi tên cột `'id'` thành `'review_id'`. | Không đổi biến. | Giải thích chuẩn hóa tên cột. |
| Cell 1, Dòng 42-43 | `if "id" in df_rev.columns: df_rev = df_rev.rename(columns={"id": "review_id"})` | Nếu tệp gốc đặt tên là `id`, đổi tên thành `review_id` cho đồng nhất. | Tránh lỗi không tìm thấy cột `review_id` do Inside Airbnb dùng tên `id`. |
| Cell 1, Dòng 45 | `df_rev["review_id"] = df_rev["review_id"].astype(int)` | Ép kiểu `review_id` của bảng snapshot về số nguyên. | Đảm bảo kiểu dữ liệu trùng khớp 100% với `target_ids`. |
| Cell 1, Dòng 47 | Comment chú thích lọc 100 `review_id` khớp với danh sách target. | Không đổi biến. | Giải thích phép lọc tập con. |
| Cell 1, Dòng 48 | `df_matched = df_rev[df_rev["review_id"].isin(target_ids)].copy()` | Sử dụng Boolean Masking lọc giữ lại các dòng có `review_id` nằm trong `target_ids`, tạo bản sao độc lập bằng `.copy()`. | Tránh lỗi cảnh báo `SettingWithCopyWarning` của Pandas và chỉ giữ lại các review cần thiết. |
| Cell 1, Dòng 49 | `extracted_list.append(df_matched)` | Thêm DataFrame đã lọc vào danh sách `extracted_list`. | Tích lũy các review tìm được tại snapshot này. |
| Cell 1, Dòng 51-53 | Comment chú thích Mục 5: Gộp dữ liệu và merge vào tệp 100 mẫu ban đầu. | Không đổi biến. | Giải thích quy trình gộp và nối bảng. |
| Cell 1, Dòng 54 | `if extracted_list:` | Kiểm tra nếu danh sách có chứa dữ liệu (tìm thấy ít nhất 1 tệp snapshot). | Tránh lỗi khi không có tệp snapshot nào trong `RAW_DIR`. |
| Cell 1, Dòng 55 | Comment chú thích nối dữ liệu tìm thấy từ các mốc. | Không đổi biến. | Hỗ trợ đọc hiểu mã nguồn. |
| Cell 1, Dòng 56 | `df_all_matched = pd.concat(extracted_list, ignore_index=True)` | Gộp toàn bộ các DataFrame con từ các snapshot thành một bảng lớn duy nhất, đặt lại chỉ số dòng liên tục. | Biến `df_all_matched` chứa toàn bộ các dòng khớp tìm được ở cả 4 mốc thời gian. |
| Cell 1, Dòng 58 | Comment chú thích loại bỏ review trùng lặp qua các snapshot. | Không đổi biến. | Giải thích lý do phải khử trùng. |
| Cell 1, Dòng 59 | `df_all_matched = df_all_matched.drop_duplicates(subset=["review_id"], keep="first")` | Loại bỏ các bản ghi bị trùng `review_id`, chỉ giữ lại bản ghi đầu tiên. | Vì một đánh giá có thể xuất hiện lặp lại ở cả 4 snapshot, lệnh này loại bỏ các bản ghi thừa. |
| Cell 1, Dòng 61 | Comment chú thích lấy các cột thông tin chi tiết cần thiết. | Không đổi biến. | Định hướng lọc cột. |
| Cell 1, Dòng 62 | `cols_to_keep = ["review_id", "date", "reviewer_name", "comments"]` | Danh sách 4 cột chi tiết cần giữ lại. | Chỉ giữ lại thông tin cần thiết cho việc đọc hiểu nội dung đánh giá. |
| Cell 1, Dòng 63 | `cols_exist = [c for c in cols_to_keep if c in df_all_matched.columns]` | Kiểm tra và chỉ lấy những cột thực sự có mặt trong DataFrame. | Cơ chế phòng thủ tránh lỗi `KeyError` nếu tệp thiếu cột nào đó. |
| Cell 1, Dòng 64 | `df_sub = df_all_matched[cols_exist]` | Tạo DataFrame con chỉ chứa các cột hợp lệ. | Thu gọn kích thước bảng trước khi merge. |
| Cell 1, Dòng 66 | Comment chú thích ghép nội dung vào bảng 100 mẫu ban đầu. | Không đổi biến. | Hướng dẫn phép ghép nối bảng. |
| Cell 1, Dòng 67 | `df_final = pd.merge(df_target, df_sub, on="review_id", how="left")` | Thực hiện phép ghép LEFT JOIN giữa bảng 100 mẫu ban đầu và bảng nội dung chi tiết. | Giữ nguyên 100% số dòng và cột ban đầu (`listing_id`, `Mẫu LLM`, `Nhãn tay`) và bổ sung thêm nội dung bình luận. |
| Cell 1, Dòng 68-69 | `for col in ["review_id", "listing_id"]: if col in df_final.columns:` | Duyệt qua 2 cột định danh quan trọng. | Chuẩn bị tiền xử lý hiển thị số nguyên. |
| Cell 1, Dòng 70 | Comment chú thích chuyển số về số nguyên rồi ép thành chuỗi. | Không đổi biến. | Giải thích giải pháp chống lỗi định dạng khoa học của Excel. |
| Cell 1, Dòng 71-73 | Chuyển giá trị số thành chuỗi text dạng `"{int(x)}"`, giữ nguyên chuỗi rỗng nếu là NaN. | Cột ID chuyển thành kiểu chuỗi Text thuần túy. | Ngăn chặn việc Excel tự động hiển thị ID thành `1.23457E+17` làm mất mã ID gốc. |
| Cell 1, Dòng 75-80 | `if "Nhãn tay" in df_final.columns: df_final = df_final.sort_values(by="Nhãn tay", ascending=False, na_position="last")` | Nếu có cột `Nhãn tay`, sắp xếp các dòng đã có nhãn lên đầu, các dòng chưa nhãn xuống cuối. | Giúp người gán nhãn dễ dàng theo dõi tiến độ các dòng cần xử lý tiếp theo. |
| Cell 1, Dòng 81-83 | Comment chú thích Mục 6: Xuất ra tệp Excel hoàn chỉnh. | Không đổi biến. | Hướng dẫn xuất tệp. |
| Cell 1, Dòng 84 | `output_path = "danh_sach_100_reviews_kem_noi_dung.xlsx"` | Khai báo tên tệp Excel đầu ra. | Định danh tệp xuất giao diện để dán nhãn. |
| Cell 1, Dòng 85 | `df_final.to_excel(output_path, index=False)` | Ghi toàn bộ bảng DataFrame ra tệp Microsoft Excel mà không kèm cột index. | Hoàn tất việc tạo tệp Excel trên ổ đĩa. |
| Cell 1, Dòng 87 | In thông báo thành công và đường dẫn tệp xuất ra màn hình console. | Thông báo hoàn tất. | Báo hiệu quá trình trích xuất đã kết thúc tốt đẹp. |
| Cell 1, Dòng 88-89 | Khối `else`: In thông báo nếu không tìm thấy review nào trùng khớp. | In cảnh báo ra console. | Giúp phát hiện lỗi sai mã `review_id` hoặc sai đường dẫn thư mục data. |

---

## MẪU CHẠY THỬ TRÊN DỮ LIỆU THẬT (CELL 1: INPUT -> XỬ LÝ -> OUTPUT)

Dưới đây là kết quả truy vết trực tiếp **3 `review_id` thật** có `Nhãn tay == 'x'` trong `configs/assignments/porto_reviews.csv` (100 dòng nhãn tay trên tổng 5.000 dòng) đi qua từng bước của Cell 1:

1. **Đầu vào phân công (`df_target` - `porto_reviews.csv` / tệp 100 mẫu trung gian):**
   - `review_id = 9135962`, `listing_id = 1284759`, `Mẫu LLM = x`, `Nhãn tay = x` (ID ngắn 7 chữ số).
   - `review_id = 1012210977869467767`, `listing_id = 44677352`, `Mẫu LLM = x`, `Nhãn tay = x` (ID dài 19 chữ số).
   - `review_id = 1116587415393686060`, `listing_id = 15232934`, `Mẫu LLM = x`, `Nhãn tay = x` (ID dài 19 chữ số, câu đánh giá có cả khen và chê).
2. **Bước quét & lọc 4 tệp thô (`Dòng 26-49`):**
   - `RAW_DIR.rglob("reviews.csv.gz")` sắp xếp đúng thứ tự 4 snapshot: `2025-09-21` -> `2025-12-25` -> `2026-03-26` -> `2026-06-23`.
   - Cả 3 `review_id` này đều xuất hiện ở cả 4 tệp raw (`3 x 4 = 12` bản ghi trong `extracted_list`):
     - `9135962`: `date = "2013-12-09"`, `reviewer_name = "Owen"`, `comments = "Terrific apartment in a central location. Very spacious and modern..."`.
     - `1012210977869467767`: `date = "2023-10-28"`, `reviewer_name = "Juliana"`, `comments = "We had a great stay and Francisco was always very nice, polite and responsive..."`.
     - `1116587415393686060`: `date = "2024-03-20"`, `reviewer_name = "Helena"`, `comments = "The apartament is very well located in the heaet of historic Porto..."`.
3. **Bước gộp, khử trùng lặp & merge (`Dòng 56-67`):**
   - `pd.concat` gộp 12 dòng -> `drop_duplicates(subset=["review_id"], keep="first")` loại bỏ 9 bản ghi trùng ở 3 mốc sau, giữ lại đúng 3 dòng từ mốc sớm nhất `2025-09-21`.
   - `pd.merge(df_target, df_sub, on="review_id", how="left")` giữ nguyên cột `listing_id`, `Mẫu LLM`, `Nhãn tay` và ghép thêm `date`, `reviewer_name`, `comments`.
4. **Bước ép chuỗi ID chống lỗi Excel & kết quả sau gán nhãn (`Dòng 68-85` -> `data/samples/nhan_tay.csv`):**
   - Nếu không ép chuỗi ở `Dòng 71-73`, ID 19 chữ số `1012210977869467767` khi mở bằng Excel sẽ bị biến thành `1.01221E+18` và mất 4 chữ số cuối (`7767` bị làm tròn thành `0000`). Sau `f"{int(x)}"`, giá trị giữ nguyên text `"1012210977869467767"`.
   - Kết quả đối chiếu trong `data/samples/nhan_tay.csv` (mã hóa `windows-1252`, 100 dòng):
     - `9135962`: `sentiment = "positive"`, `aspects_positive = "location, amenities, host"`, `aspects_negative = NaN`.
     - `1012210977869467767`: `sentiment = "positive"`, `aspects_positive = "location, cleanliness, noise, amenities, host"`, `aspects_negative = NaN`.
     - `1116587415393686060`: `sentiment = "mixed"`, `aspects_positive = "location, cleanliness, noise, amenities"`, `aspects_negative = "amenities"` (chỉ trích cầu thang `stairs`).

---

## VỊ TRÍ KẾT NỐI VỚI PIPELINE QA, LLM VÀ EVALUATE

Quy trình vận hành của notebook `extract_reviews.ipynb` đóng vai trò bước chuẩn bị Ground Truth độc lập trong kiến trúc tổng thể:

```
[Inside Airbnb Raw Data]
(data/raw/*/reviews.csv.gz)
            |
            v
[extract_reviews.ipynb] <---- [assigned_reviews_DSE2049-C06-G02-porto.csv] (100 ID nhãn tay từ porto_reviews.csv)
            |
            v (Xuất file Excel kèm nội dung comment)
[danh_sach_100_reviews_kem_noi_dung.xlsx]
            |
            v (Kiểm toán viên gắn nhãn tay, lưu mã hóa windows-1252)
[data/samples/nhan_tay.csv] (Tập Ground Truth chuẩn, bản sao: hand_labeled_reviews.csv)
            |
            +------------------------+
            |                        |
            v                        v
    [src/baseline.py]         [src/llm.py]
            |                        |
            +------------+-----------+
                         |
                         v
                [src/evaluate.py]
                         |
                         v
          [reports/ket_qua_evaluate.md]
```

1. **Liên hệ với dữ liệu thô & Pipeline QA ([qa.py](../03_qa/README.md))**:
   - Notebook đọc trực tiếp từ nguồn thô `data/raw/*/reviews.csv.gz` (trước bước QA) để trích xuất nguyên văn bình luận cho 100 mẫu có `Nhãn tay = x` trong bộ 5.000 review phân công.
   - Cần lưu ý: theo chính sách **Soft-Cleaning** (`qa.py:L40-L45`), bước QA **không xóa bỏ** các review thiếu/sai ngày tháng, thiếu text hay chứa ký tự đặc biệt mà chỉ gắn cờ `flag_*` (QA chỉ xóa bản ghi trùng lặp khóa chính `duplicate_review_keys`). Do đó 5.000 review sau QA vẫn bảo toàn đầy đủ kích thước mẫu khớp với tập 100 mẫu nhãn tay.
2. **Kết nối với Module LLM ([llm.py](../05_llm/README.md))**:
   - Tập 100 review làm nhãn tay đều nằm trong tập 1.000 mẫu chạy LLM (cột `Mẫu LLM` đánh dấu `"x"` trong `configs/assignments/porto_reviews.csv`), tạo thành tập giao 100/100 mẫu giữa dự đoán của AI (`llm_results.csv`) và nhãn của con người.
3. **Kết nối với Module Đánh giá ([evaluate.py](../06_evaluate/README.md))**:
   - Sau khi thành viên hoàn tất gán nhãn trong Excel và xuất lưu vào `data/samples/nhan_tay.csv` (mã hóa `windows-1252`), tệp này trở thành thước đo chuẩn (Ground Truth) để `evaluate.py` (`read_csv_safe`, `load_and_merge_data`) đối chiếu với cả `llm_results.csv` và `baseline_results.csv`.

---

### Bẫy vấn đáp cho người mới
- **Câu hỏi 1**: Tại sao tại Dòng 71-73 lại phải dùng hàm lambda ép cột `review_id` và `listing_id` sang chuỗi Text bằng `f"{int(x)}"` trước khi xuất Excel?
  - *Đáp án*: Mã `listing_id` và `review_id` của Inside Airbnb là các số nguyên rất lớn (có thể lên tới 18-19 chữ số). Microsoft Excel mặc định chỉ hiển thị chính xác 15 chữ số cho kiểu Number và tự động làm tròn các số cuối thành số 0 hoặc hiển thị dạng khoa học `1.23457E+17`. Ép sang chuỗi Text giúp giữ nguyên vẹn từng chữ số của ID gốc.
- **Câu hỏi 2**: Tại sao cần sử dụng `keep="first"` trong hàm `drop_duplicates` ở Dòng 59?
  - *Đáp án*: Các snapshot được sắp xếp theo thời gian tăng dần qua hàm `sorted()` ở Dòng 26. `keep="first"` sẽ giữ lại bản ghi xuất hiện ở mốc thời gian sớm nhất mà review đó được Inside Airbnb ghi nhận, đảm bảo tính nguyên bản và tránh xáo trộn dữ liệu nếu nội dung comment bị sửa đổi ở các mốc sau.
- **Câu hỏi 3**: Tại sao khi chạy `extract_reviews.ipynb` từ bên trong thư mục `notebooks/` lại có thể không tìm thấy file nào?
  - *Đáp án*: Vì Cell 1 dòng 9 khai báo đường dẫn tương đối `RAW_DIR = Path("data") / "raw"`. Nếu thư mục làm việc hiện tại (CWD) không phải gốc repo thì `rglob("reviews.csv.gz")` trả về danh sách rỗng và chạy vào nhánh `else:` ở dòng 88-89.
