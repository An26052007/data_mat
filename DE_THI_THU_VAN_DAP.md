# Đề thi thử vấn đáp bài tập lớn

**IAI · UET · VNU · UET.DSE2049 LẬP TRÌNH XỬ LÝ DỮ LIỆU · HỌC KỲ I, 2026-2027**

Đề viết cho một nhóm giả định để tập trước buổi vấn đáp (30/11-02/12/2026). Thi thật hỏi về sản phẩm của nhóm bạn, cùng năm loại câu và cùng cách chấm. **Cách tập.** Bạn đóng vai thành viên B. Một bạn khác đọc từng câu, bấm 90 giây mỗi câu. Trả lời thành tiếng, không xem tài liệu, rồi cùng xem câu trả lời đạt mức nào.

---

## Cách chấm mỗi câu

| Mức | Tiêu chí | Mức | Tiêu chí |
| :---: | :--- | :---: | :--- |
| **1** | Trả lời đúng điều được hỏi. | **3** | Dẫn số liệu, hình, quyết định hoặc code của nhóm. |
| **2** | Giải thích được vì sao. | **4** | Nêu giới hạn, hệ quả nếu làm khác, cách kiểm tra hay cách sửa. |

Mức cao chỉ được tính khi các mức dưới cũng đúng. Chưa nhớ chi tiết thì cứ nói bạn sẽ kiểm tra bằng cách nào.

---

## Nhóm giả định

Nhóm phân tích dữ liệu Inside Airbnb của thành phố X (giả định), giá tính bằng USD một đêm. Dữ liệu gồm bốn mốc chụp, mốc cuối là 15/06/2026. Danh sách được giao gồm 1.000 chỗ ở và 5.000 đánh giá, chia vào tám vùng A01-A08.

Phân công: A tải dữ liệu và chạy quy trình; B (bạn) làm kiểm soát chất lượng (QA) và chỉ số giá theo vùng; C gán nhãn đánh giá bằng LLM và làm nhãn tay; D làm hình, bảng và báo cáo.

### Quy tắc giá trong tệp cấu hình (bạn viết)

```yaml
qa:
  gia_toi_thieu: 10              # USD một đêm
  tran_gia_theo_loai_phong:      # vượt trần thì gắn cờ, không xoá dòng
    Entire home/apt: 1500
    Private room: 400
```

### Bảng 2 trong báo cáo (bạn D làm): chỗ ở có ít nhất một đánh giá trong 12 tháng trước mốc cuối

| Vùng | Số chỗ ở | Có đánh giá trong 12 tháng |
| :--- | :---: | :---: |
| A02 | 140 | 78% |
| A06 | 96 | 31% |
| Cả danh sách được giao | 1.000 | 59% |

---

## Câu hỏi

**Câu 1** *kể một việc của mình*
Nêu một việc bạn đã trực tiếp làm trong bài tập lớn. Việc đó giải quyết vấn đề gì và được kiểm tra bằng cách nào?

**Câu 2** *hỏi sâu vào việc của mình*
Trong tệp cấu hình, bạn đặt trần giá riêng cho chỗ ở nguyên căn và cho phòng riêng, dòng vượt trần chỉ bị gắn cờ. Vì sao bạn chọn như vậy, và nếu dùng chung trần 1.500 USD cho mọi loại phòng thì kết quả đổi thế nào?

**Câu 3** *đọc một kết quả ở phần của bạn khác*
Bảng 2 ghi vùng A06 chỉ có 31% chỗ ở có đánh giá trong 12 tháng trước mốc cuối, vùng A02 là 78%. Con số này tính thế nào, và cho biết gì về các chỗ ở ở A06?

**Câu 4** *khái niệm của môn trên dữ liệu nhóm*
Cột ngày có đánh giá đầu tiên để trống ở 12% số chỗ ở, vì các chỗ ở này chưa có đánh giá nào. Khi tính thời gian hoạt động trung bình theo vùng, bạn xử lý các ô trống này thế nào, và nếu điền ngày chụp vào đó thì kết quả đổi ra sao?

**Câu 5** *tình huống trong quy trình của nhóm*
Giả sử bạn A chạy lại toàn bộ quy trình trên máy khác và được 4.986 đánh giá sau làm sạch, trong khi máy bạn ra 5.000. Bạn sẽ kiểm tra bước nào trước, và kiểm tra bằng cách nào?

**Tập thêm.** Tự đặt năm câu cùng dạng trên sản phẩm của chính nhóm bạn, rồi tập trả lời đủ bốn mức.
