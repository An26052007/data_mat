<!-- covers: qa.py L181-L330 -->
# GIẢI PHẪU QA PHẦN 02: HỆ THỐNG 9 HÀM KIỂM TRA LOGIC VÀ GẮN CỜ CẢNH BÁO (L181-L330)

## MỤC ĐÍCH VÀ PHẠM VI TÀI LIỆU
Tài liệu này mổ xẻ chi tiết toàn bộ 9 hàm kiểm tra chất lượng dữ liệu từ dòng 181 đến dòng 330 trong `src/qa.py`. Đây là "trái tim" của hệ thống kiểm toán dữ liệu, thực thi các phép kiểm tra logic trên từng cột, kết hợp các điều kiện kiểm tra đa cột bằng boolean mask để phát hiện bất thường và xuất ra các DataFrame chứa cờ cảnh báo (True/False).

---

## 1. Hàm `check_price` (L181-L191)
- **Chữ ký và Vai trò (L181-L191)**: `def check_price(listings: pd.DataFrame) -> pd.DataFrame`: Kiểm tra toàn diện 4 quy tắc về giá cho tập dữ liệu listings: giá bị thiếu, giá không thể ép về số, giá không dương (<= 0), và giá ngoại lai (outlier).
- **Mã nguồn thực tế (`src/qa.py` L181-L191)**:

```python
181 | def check_price(listings: pd.DataFrame) -> pd.DataFrame:
182 |     missing = blank(listings["price"])
183 |     to_numeric = listings["numeric_price"]
184 |     
185 |     result = {
186 |         "missing_price" : missing ,
187 |         "invalid_price" : ~missing & to_numeric.isna() ,
188 |         "invalid_price_domain" : (to_numeric <= 0).fillna(False),
189 |         "price_outlier" : outlier(to_numeric)
190 |     }
191 |     return pd.DataFrame(result , index= listings.index)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L181 | Khai báo hàm `check_price` nhận vào DataFrame `listings`. | Khởi tạo khung thực thi của hàm. | Giúp hàm tập trung kiểm tra nghiệp vụ giá phòng. |
| L182 | `missing = blank(listings["price"])` | Series boolean `missing` (`True` nếu ô giá để trống hoặc chứa chuỗi rỗng). | Phát hiện cả null vật lý lẫn ô chứa khoảng trắng. |
| L183 | `to_numeric = listings["numeric_price"]` | Series số thực `to_numeric` lấy từ cột giá đã qua xử lý bởi `parse_price_value`. | Sử dụng cột đã làm sạch giúp việc kiểm tra miền giá trị thuận lợi hơn. |
| L185-L190 | Khởi tạo từ điển `result` gồm 4 cờ cảnh báo: | Từ điển `result` chứa 4 Series boolean. | Tạo đồng loạt các điều kiện lọc Đúng/Sai trên cả cột cùng lúc mà không cần vòng lặp for. |
| L186 | `"missing_price": missing` | Cờ đánh dấu giá bị để trống hoặc chuỗi rỗng. | Quy tắc 02 trong RULES. |
| L187 | `"invalid_price": ~missing & to_numeric.isna()` | Cờ đánh dấu giá có nội dung nhưng không thể phân giải sang số (chuỗi lỗi). | Phép toán `~missing & ...` giúp tách bạch rõ ràng giữa "giá thiếu" và "giá hỏng chuỗi". |
| L188 | `"invalid_price_domain": (to_numeric <= 0).fillna(False)` | Cờ đánh dấu giá phòng <= 0. | Giá phòng phải là số dương; `.fillna(False)` giúp loại trừ giá trị NaN tránh lỗi tính toán. |
| L189 | `"price_outlier": outlier(to_numeric)` | Cờ đánh dấu giá ngoại lai vượt quá Q3 + 1.5 * IQR. | Phát hiện các mức giá bất thường cao bằng phương pháp Tukey. |
| L191 | `return pd.DataFrame(result, index=listings.index)` | Trả về DataFrame chứa 4 cột cờ với cùng chỉ mục như `listings`. | Giữ nguyên chỉ mục giúp đồng nhất dữ liệu khi ghép các cờ sau này. |

- **Mẫu chạy thử trên dữ liệu thật (`2026-06-23/listings.csv.gz` -> 4 cột cờ `check_price`)**:

| `id` thật | `price` thô | `numeric_price` | `missing_price` | `invalid_price` | `invalid_price_domain` | `price_outlier` (> 263.5) |
|---|---|---:|:---:|:---:|:---:|:---:|
| `1368894140019715095` | `"$42.73"` | `42.73` | `False` | `False` | `False` | `False` |
| `35304928` | `NaN` | `NaN` | `True` | `False` (`~missing & isna()`) | `False` | `False` |
| `45270999` | `"$530.00"` | `530.0` | `False` | `False` | `False` | `True` |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao ở dòng 187 phải viết `~missing & to_numeric.isna()` mà không viết trực tiếp `to_numeric.isna()`?
    *Đáp án*: Vì nếu viết trực tiếp `to_numeric.isna()`, những dòng vốn đã bị thiếu giá (`missing_price`) cũng sẽ bị đánh dấu là `invalid_price`, dẫn đến việc một lỗi bị đếm trùng hai lần ở hai quy tắc khác nhau.
  - *Câu hỏi 2*: Cờ `invalid_price_domain` phát hiện trường hợp nào trong thực tế?
    *Đáp án*: Phát hiện các chủ nhà để giá phòng bằng 0 Euro hoặc âm tiền do lỗi hệ thống, vì về mặt kinh doanh không ai cho thuê phòng với giá 0 đồng.

---

## 2. Hàm `check_nights` (L193-L202)
- **Chữ ký và Vai trò (L193-L202)**: `def check_nights(listings : pd.DataFrame , config : dict[str , Any] ) -> pd.DataFrame`: Kiểm tra logic về số đêm lưu trú tối thiểu và tối đa: số đêm âm, không phải số, số đêm tối thiểu lớn hơn tối đa, và số đêm vượt quá trần quy định (365 đêm).
- **Mã nguồn thực tế (`src/qa.py` L193-L202)**:

```python
193 | def check_nights(listings : pd.DataFrame , config : dict[str , Any] ) -> pd.DataFrame :
194 |     min_nights_cap = config["qa"]["min_nights_cap"]
195 |     mini , maxi = number(listings["minimum_nights"]) , number(listings["maximum_nights"])
196 |     
197 |     result = {
198 |         "invalid_min_nights" : ( (mini < 0) | (listings["minimum_nights"].notna()) & (mini.isna())).fillna(False) ,
199 |         "inconsistent_nights" : (mini > maxi).fillna(False) ,
200 |         "suspicious_min_nights" : (mini > min_nights_cap).fillna(False)
201 |     }
202 |     return pd.DataFrame(result , index= listings.index)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L193 | Khai báo hàm `check_nights` nhận DataFrame và từ điển cấu hình `config`. | Khởi tạo hàm kiểm tra số đêm. | Cần `config` để đọc tham số ngưỡng `min_nights_cap`. |
| L194 | `min_nights_cap = config["qa"]["min_nights_cap"]` | Biến số nguyên `min_nights_cap` (giá trị là 365). | Đọc ngưỡng giới hạn số đêm lưu trú từ tệp YAML. |
| L195 | `mini, maxi = number(listings["minimum_nights"]), number(listings["maximum_nights"])` | Hai Series số thực: `mini` và `maxi`. | Ép kiểu an toàn về số, biến các giá trị chữ lỗi thành `NaN`. |
| L197-L201 | Tạo từ điển `result` chứa 3 cột cờ kiểm tra: | Từ điển `result` chứa 3 điều kiện logic. | Tạo điều kiện lọc Đúng/Sai đồng loạt trên cột số đêm. |
| L198 | `"invalid_min_nights": ((mini < 0) &#124; (listings["minimum_nights"].notna() & mini.isna())).fillna(False)` | Cờ đánh dấu số đêm âm hoặc ô có dữ liệu nhưng không phải số. | Ngăn ngừa số đêm lưu trú là số âm hoặc chuỗi lỗi văn bản. |
| L199 | `"inconsistent_nights": (mini > maxi).fillna(False)` | Cờ đánh dấu số đêm tối thiểu lớn hơn số đêm tối đa. | Phát hiện sự bất nhất nghiệp vụ (ví dụ: tối thiểu 5 đêm nhưng tối đa chỉ cho ở 3 đêm). |
| L200 | `"suspicious_min_nights": (mini > min_nights_cap).fillna(False)` | Cờ đánh dấu số đêm tối thiểu vượt trần 365 đêm. | Căn phòng yêu cầu ở trên 1 năm (365 đêm) là đáng nghi ngờ trên nền tảng Airbnb. |
| L202 | `return pd.DataFrame(result, index=listings.index)` | Trả về DataFrame chứa 3 cột cờ theo chỉ mục của bảng listings. | Đồng bộ hóa chỉ mục với dữ liệu gốc. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Trường hợp một căn hộ có `minimum_nights = 7` và `maximum_nights = 2` thì sẽ bị đánh cờ gì?
    *Đáp án*: Sẽ bị bắt bởi cờ `inconsistent_nights = True` (số đêm tối thiểu lớn hơn số đêm tối đa).
  - *Câu hỏi 2*: Tại sao số đêm > 365 lại chỉ đặt tên là `suspicious_min_nights` (đáng nghi ngờ) mà không gọi là `invalid` (không hợp lệ)?
    *Đáp án*: Vì trên thực tế có thể chủ nhà muốn cho thuê dài hạn theo năm, đây là một hạn chế nghiệp vụ chứ không hẳn là lỗi kỹ thuật sai kiểu, nên chỉ gắn cờ cảnh báo chứ không hủy bỏ căn hộ.

---

## 3. Hàm `check_rating` (L204-L215)
- **Chữ ký và Vai trò (L204-L215)**: `def check_rating(listings: pd.DataFrame , config: dict[str , Any]) -> pd.DataFrame`: Kiểm tra tính hợp lệ của điểm đánh giá (phải nằm trong thang 1.0 đến 5.0) và phát hiện sự bất thường: căn hộ có đánh giá của khách nhưng điểm rating lại bị để trống.
- **Mã nguồn thực tế (`src/qa.py` L204-L215)**:

```python
204 | def check_rating(listings: pd.DataFrame , config: dict[str , Any]) -> pd.DataFrame :
205 |     min_rating = config["qa"]["min_score_rating"] 
206 |     max_rating = config["qa"]["max_score_rating"]
207 |     
208 |     rating = number(listings["review_scores_rating"])
209 |     invalid_rating = ((rating < min_rating) | (rating > max_rating) | (rating.isna() & ~blank(listings["review_scores_rating"]))).fillna(False)
210 |     missing_rating_with_reviews = (number(listings["number_of_reviews"]) > 0 ) & (listings["review_scores_rating"].isna())
211 |     
212 |     return pd.DataFrame({
213 |         "invalid_rating" : invalid_rating ,
214 |         "missing_rating_with_reviews" : missing_rating_with_reviews
215 |     }, index=listings.index)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L204 | Khai báo hàm `check_rating` nhận DataFrame và `config`. | Khởi tạo hàm kiểm tra điểm đánh giá. | Tham số `config` cung cấp ngưỡng min/max rating. |
| L205-L206 | Lấy `min_rating = config["qa"]["min_score_rating"]` (1.0) và `max_rating = config["qa"]["max_score_rating"]` (5.0). | Hai biến số thực `min_rating` và `max_rating`. | Lấy ngưỡng chuẩn từ YAML thay vì hardcode số 1.0 và 5.0 vào mã nguồn. |
| L208 | `rating = number(listings["review_scores_rating"])` | Series số thực `rating`. | Ép kiểu điểm rating về số. |
| L209 | `invalid_rating = ((rating < min_rating) &#124; (rating > max_rating) &#124; (rating.isna() & ~blank(listings["review_scores_rating"]))).fillna(False)` | Series boolean `invalid_rating`. | Phát hiện điểm rating nhỏ hơn 1, lớn hơn 5 hoặc có văn bản nhưng không chuyển được thành số. |
| L210 | `missing_rating_with_reviews = (number(listings["number_of_reviews"]) > 0) & (listings["review_scores_rating"].isna())` | Series boolean `missing_rating_with_reviews`. | Phát hiện sự bất nhất: phòng đã có người ở và viết review nhưng hệ thống lại thiếu điểm tổng kết. |
| L212-L215 | Tạo DataFrame chứa 2 cột cờ và trả về theo chỉ mục của `listings`. | Trả về DataFrame cờ chứa kết quả kiểm tra rating. | Đảm bảo khớp chỉ mục để ghép với các bộ cờ khác. |

- **Mẫu chạy thử trên dữ liệu thật (`2026-06-23/listings.csv.gz`)**:

| `id` thật | `review_scores_rating` | `number_of_reviews` | `invalid_rating` | `missing_rating_with_reviews` | Giải thích |
|---|---:|---:|:---:|:---:|---|
| `1368894140019715095` | `NaN` | `0` | `False` | `False` | Chưa có review nên rating trống là hợp lệ nghiệp vụ |
| `35304928` | `4.7` | `106` | `False` | `False` | Nằm trong `[1.0, 5.0]` |
| `45270999` | `4.95` | `241` | `False` | `False` | Nằm trong `[1.0, 5.0]` |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Nếu căn hộ chưa từng có khách nào đến ở (`number_of_reviews = 0`) và `review_scores_rating` bị để trống (NaN) thì có bị gắn cờ `missing_rating_with_reviews` không?
    *Đáp án*: Không bị gắn cờ, vì điều kiện `number(listings["number_of_reviews"]) > 0` sẽ trả về `False`, căn hộ chưa có review thì chưa có điểm rating là hoàn toàn hợp lý về mặt nghiệp vụ.

---

## 4. Hàm `check_availability` (L217-L224)
- **Chữ ký và Vai trò (L217-L224)**: `def check_availability(listings: pd.DataFrame) -> pd.DataFrame`: Kiểm tra cột số ngày phòng trống trong năm (`availability_365`) có nằm đúng trong đoạn từ 0 đến 365 ngày hay không, và có bị thiếu hay không.
- **Mã nguồn thực tế (`src/qa.py` L217-L224)**:

```python
217 | def check_availability(listings: pd.DataFrame) -> pd.DataFrame:
218 |     available = number(listings["availability_365"])
219 |     
220 |     result = {
221 |         "invalid_availability" : ~(available.between(0 , 365)) & listings["availability_365"].notna() ,
222 |         "missing_availability" : listings["availability_365"].isna()
223 |     }
224 |     return pd.DataFrame(result)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L217 | Khai báo hàm `check_availability`. | Khởi tạo hàm kiểm tra số ngày sẵn sàng. | Chuyên biệt hóa việc kiểm tra availability. |
| L218 | `available = number(listings["availability_365"])` | Series số thực `available`. | Ép kiểu cột số ngày sang số thực. |
| L220-L223 | Tạo từ điển `result` với 2 cờ: | Từ điển `result` chứa 2 điều kiện kiểm tra. | Tạo điều kiện kiểm tra nhanh trên toàn cột. |
| L221 | `"invalid_availability": ~(available.between(0, 365)) & listings["availability_365"].notna()` | Cờ đánh dấu số ngày < 0 hoặc > 365 (nhưng không tính ô bị null). | Một năm chỉ có tối đa 365 ngày; số ngày ngoài phạm vi này là sai logic vật lý. |
| L222 | `"missing_availability": listings["availability_365"].isna()` | Cờ đánh dấu ô availability bị để trống. | Phát hiện thiếu dữ liệu về tình trạng sẵn sàng đón khách. |
| L224 | `return pd.DataFrame(result)` | Trả về DataFrame chứa 2 cột cờ. | Cung cấp kết quả kiểm tra sẵn sàng. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Phương thức `available.between(0, 365)` có bao gồm hai đầu mút 0 và 365 không?
    *Đáp án*: Có. Mặc định phương thức `between` trong Pandas là đoạn đóng `[inclusive=True]`, tức là cả 0 và 365 đều được tính là hợp lệ.

---

## 5. Hàm `check_duplicate` (L226-L231)
- **Chữ ký và Vai trò (L226-L231)**: `def check_duplicate(listings: pd.DataFrame , config: dict[str , Any] ) -> pd.DataFrame`: Phát hiện các căn hộ bị trùng lặp khóa chính (`id`) kết hợp với thời điểm thu thập (`last_scraped`) theo cấu hình `dedupe_keys`.
- **Mã nguồn thực tế (`src/qa.py` L226-L231)**:

```python
226 | def check_duplicate(listings: pd.DataFrame , config: dict[str , Any] ) -> pd.DataFrame :
227 |     dedupe_keys = config["qa"]["dedupe_keys"]
228 |     ids = id_key(listings["id"])
229 |     return pd.DataFrame({
230 |         "duplicate_listing_key" : (ids.notna() & listings.assign(id= ids).duplicated(subset= dedupe_keys , keep= False))
231 |     } , index= listings.index)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L226 | Khai báo hàm `check_duplicate` nhận DataFrame và `config`. | Khởi tạo hàm kiểm tra trùng lặp. | Thông số cột kiểm tra được lấy từ YAML. |
| L227 | `dedupe_keys = config["qa"]["dedupe_keys"]` | Danh sách các cột: `['id', 'last_scraped']`. | Cho phép tùy biến bộ khóa xác định trùng lặp mà không sửa mã nguồn. |
| L228 | `ids = id_key(listings["id"])` | Series ID đã được chuẩn hóa loại bỏ đuôi `.0` và khoảng trắng. | Ngăn chặn việc nhận sai trùng lặp do khác biệt định dạng chuỗi/số. |
| L229-L231 | Gán `id = ids` tạm thời và gọi `.duplicated(subset=dedupe_keys, keep=False)`. Kiểm tra thêm `ids.notna()`. | Trả về DataFrame chứa cột cờ `duplicate_listing_key`. | `keep=False` giúp đánh dấu TẤT CẢ các dòng bị lặp (cả dòng gốc lẫn dòng trùng) để hệ thống ghi nhận vi phạm đầy đủ. |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tham số `keep=False` trong hàm `.duplicated()` có ý nghĩa gì?
    *Đáp án*: Nếu để mặc định `keep='first'`, Pandas sẽ chỉ đánh dấu dòng trùng thứ hai trở đi là `True`, còn dòng đầu tiên là `False`. Dùng `keep=False` sẽ đánh dấu `True` cho toàn bộ các bản ghi tham gia vào nhóm trùng, giúp thống kê báo cáo đánh giá đúng số lượng dòng bị ảnh hưởng bởi vấn nạn trùng lặp.

---

## 6. Hàm `check_listings` (L234-L252)
- **Chữ ký và Vai trò (L234-L252)**: `def check_listings(listings : pd.DataFrame , config : dict[str , Any]) -> pd.DataFrame`: Hàm tổng hợp kiểm toán toàn diện cho bảng listings: xác thực đầy đủ cột cần thiết, chuẩn hóa giá, gọi lần lượt các hàm kiểm tra riêng lẻ, kiểm tra loại phòng, và ghép thành bảng cờ hoàn chỉnh đúng 14 quy tắc trong `RULES["listings"]`.
- **Mã nguồn thực tế (`src/qa.py` L234-L252)**:

```python
234 | def check_listings(listings : pd.DataFrame , config : dict[str , Any]) -> pd.DataFrame:
235 |     require(listings , {"id", "price", "minimum_nights", "maximum_nights", "review_scores_rating",
236 |     "number_of_reviews", "availability_365", "room_type"} , "listings")
237 |     df = standardize(listings)
238 |     
239 |     price_flags = check_price(df)
240 |     nights_flags = check_nights(df , config)
241 |     rating_flags = check_rating(df ,config) 
242 |     availability_flags = check_availability(df)
243 |     duplicate_key_flags = check_duplicate(df , config) 
244 |     room_types_flags = pd.DataFrame({
245 |         "invalid_room_types" : ~df["room_type"].isin(ROOM_TYPES) 
246 |     } , index= df.index)
247 |     
248 |     id_flags = pd.DataFrame({"missing_listing_id": id_key(df["id"]).isna()}, index=df.index)
249 |     flag_result = [id_flags, price_flags , nights_flags , rating_flags , availability_flags , duplicate_key_flags , room_types_flags]
250 |     
251 |     result = pd.concat( flag_result, axis= "columns")
252 |     return result.reindex(columns=list(RULES["listings"]), fill_value=False).fillna(False)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L234 | Khai báo hàm `check_listings`. | Khởi tạo hàm tổng hợp kiểm tra listings. | Điểm vào duy nhất cho việc kiểm tra listings của mỗi snapshot. |
| L235-L236 | Gọi hàm `require` với tập hợp 8 cột bắt buộc: `{"id", "price", "minimum_nights", "maximum_nights", "review_scores_rating", "number_of_reviews", "availability_365", "room_type"}`. | Kiểm tra schema dữ liệu. | Ném lỗi ngay nếu thiếu bất kỳ cột nào trong số 8 cột trên, ngăn chặn lỗi ở các hàm con. |
| L237 | `df = standardize(listings)` | Biến `df` chứa bản sao có thêm cột `numeric_price`. | Chuẩn bị dữ liệu giá đã ép về số thực. |
| L238-L243 | Lần lượt gọi 5 hàm kiểm tra con: `check_price`, `check_nights`, `check_rating`, `check_availability`, `check_duplicate`. | 5 DataFrame chứa các cờ cảnh báo chuyên biệt. | Chia để trị: tách logic kiểm tra thành từng module nhỏ để dễ bảo trì và kiểm thử. |
| L244-L246 | Kiểm tra loại phòng: `~df["room_type"].isin(ROOM_TYPES)`. | DataFrame cờ `invalid_room_types`. | Kiểm tra phòng có thuộc 4 loại chuẩn: Entire home/apt, Private room, Shared room, Hotel room. |
| L248 | Kiểm tra ID thiếu: `id_key(df["id"]).isna()`. | DataFrame cờ `missing_listing_id`. | Phát hiện các dòng listings không có ID hợp lệ. |
| L249 | Gom tất cả 7 DataFrame cờ thành danh sách: `flag_result`. | Danh sách chứa 7 bảng cờ. | Chuẩn bị ghép nối. |
| L251 | `result = pd.concat(flag_result, axis="columns")` | Ghép nối tất cả các bảng cờ theo chiều cột thành một bảng duy nhất. | Tạo DataFrame cờ chứa đầy đủ tất cả các cờ kiểm tra. |
| L252 | `return result.reindex(columns=list(RULES["listings"]), fill_value=False).fillna(False)` | Trả về DataFrame đã được sắp xếp lại đúng thứ tự 14 cột của `RULES["listings"]`. | Đảm bảo thứ tự các cột cờ luôn nhất quán tuyệt đối qua các snapshot, điền `False` vào ô trống. |

- **Mẫu chạy thử trên dữ liệu thật (`check_listings` trên 3 căn thật `2026-06-23`)**:
  - `require()` kiểm đủ 8 cột bắt buộc; `standardize()` tạo `numeric_price` (`42.73`, `NaN`, `530.0`); `room_type` (`Private room` cho `1368894140019715095`, `Entire home/apt` cho `35304928` và `45270999`) đều nằm trong `ROOM_TYPES` -> `invalid_room_types = False`; `id_key(id).isna()` đều `False`.
  - Bảng cờ đầu ra đúng 14 cột theo `RULES["listings"]`: căn `35304928` chỉ bật `missing_price = True`, căn `45270999` chỉ bật `price_outlier = True`, căn `1368894140019715095` toàn `False` (12 cột còn lại đều `0` dòng vi phạm trên cả 1.000 căn).

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao cần gọi `.reindex(columns=list(RULES["listings"]), fill_value=False)` ở dòng 252?
    *Đáp án*: Để cố định thứ tự và số lượng cột cờ chính xác 100% theo đúng danh mục 14 quy tắc đã khai báo trong `RULES["listings"]`, không bị phụ thuộc vào thứ tự ghép nối của các hàm con.

---

## 7. Hàm `check_calendar` (L254-L276)
- **Chữ ký và Vai trò (L254-L276)**: `def check_calendar(calendar: pd.DataFrame ) -> pd.DataFrame`: Kiểm tra logic trên tập dữ liệu lịch phòng (365.000 dòng/snapshot): xác thực ngày, kiểm tra giá phòng trên lịch (nếu có), kiểm tra cờ sẵn sàng ('t' hoặc 'f'), và kiểm tra trùng lặp cặp khóa `(listing_id, date)`.
- **Mã nguồn thực tế (`src/qa.py` L254-L276)**:

```python
254 | def check_calendar(calendar: pd.DataFrame ) -> pd.DataFrame:
255 |     require(calendar , {"date" , "available", "listing_id"} , "calendar")
256 |     date = _date(calendar["date"])
257 |     if "price" in calendar.columns:
258 |         missing_price = blank(calendar["price"])
259 |         numeric_price = price(calendar["price"])
260 |         invalid_price = ((~missing_price & numeric_price.isna()) | (numeric_price <= 0)).fillna(False)
261 |     else:
262 |         missing_price = pd.Series(False, index=calendar.index)
263 |         invalid_price = pd.Series(False, index=calendar.index)
264 |     available = calendar["available"].astype("string").str.lower().str.strip()
265 |     key = pd.DataFrame({"listing_id" : calendar["listing_id"] , "date" : date} , index= calendar.index)
266 |     ids = id_key(key["listing_id"])
267 |     flags = pd.DataFrame({
268 |         "missing_listing_id": ids.isna(),
269 |         "missing_calendar_price" : missing_price ,
270 |         "invalid_calendar_price" : invalid_price,
271 |         "invalid_calendar_availability" : ~(available.isin({"t" , "f"})) ,
272 |         "missing_calendar_date" : blank(calendar["date"]) ,
273 |         "invalid_calendar_date" : ~blank(calendar["date"]) & date.isna() ,
274 |         "duplicate_calendar_keys" : (key.assign(listing_id= ids).duplicated(["listing_id" , "date"], keep= False)) & date.notna() & ids.notna() 
275 |     } , index= calendar.index)
276 |     return flags.reindex(columns=list(RULES["calendar"])).fillna(False)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L254 | Khai báo hàm `check_calendar` nhận DataFrame `calendar`. | Khởi tạo hàm kiểm tra lịch phòng. | Thực hiện kiểm toán tập dữ liệu lớn nhất hệ thống. |
| L255 | Gọi `require(calendar, {"date", "available", "listing_id"}, "calendar")`. | Xác thực 3 cột bắt buộc trên bảng calendar. | Ngăn chặn chạy trên tập calendar bị sai schema. |
| L256 | `date = _date(calendar["date"])` | Series `datetime64` chứa ngày đã ép kiểu. | Chuyển chuỗi ngày về đối tượng thời gian để kiểm tra tính hợp lệ. |
| L257-L263 | Kiểm tra cột `price`: nếu có cột giá thì gọi `blank` và `price` để tìm `missing_price` và `invalid_price`. Nếu schema không có cột `price` thì tạo Series toàn `False`. | Hai Series boolean `missing_price` và `invalid_price`. | Tính linh hoạt cao: có snapshot của Inside Airbnb không cung cấp cột giá trong calendar mà chỉ có cột tình trạng phòng. |
| L264 | `available = calendar["available"].astype("string").str.lower().str.strip()` | Series chuỗi chữ thường đã cắt khoảng trắng. | Chuẩn hóa về dạng `'t'` hoặc `'f'`. |
| L265-L266 | Tạo DataFrame `key` chứa cặp cột `(listing_id, date)` và chuẩn hóa ID bằng `id_key`. | Bảng cặp khóa định danh và Series `ids`. | Chuẩn bị cho việc kiểm tra trùng lặp lịch phòng. |
| L267-L275 | Khởi tạo DataFrame `flags` chứa 7 cột cờ cho calendar: | Bảng `flags` đầy đủ 7 quy tắc kiểm tra. | Tạo đồng loạt các cờ trên toàn bộ bảng lịch. |
| L268 | `"missing_listing_id": ids.isna()` | Cờ ID căn hộ trên lịch bị thiếu hoặc sai định dạng. | Dòng lịch không biết gắn vào căn hộ nào. |
| L269-L270 | `"missing_calendar_price"` và `"invalid_calendar_price"` | Cờ thiếu giá hoặc giá <= 0 trên lịch phòng. | Kiểm soát chất lượng giá phòng từng ngày. |
| L271 | `"invalid_calendar_availability": ~(available.isin({"t", "f"}))` | Cờ đánh dấu giá trị availability khác 't' (true) và 'f' (false). | Quy chuẩn chỉ chấp nhận hai giá trị logic. |
| L272-L273 | `"missing_calendar_date"` và `"invalid_calendar_date"` | Cờ thiếu ngày hoặc chuỗi ngày sai không ép được về định dạng YYYY-MM-DD. | Ngày là cột then chốt của bảng lịch; sai ngày không thể phân tích được. |
| L274 | `"duplicate_calendar_keys": (key.assign(listing_id=ids).duplicated(["listing_id", "date"], keep=False)) & date.notna() & ids.notna()` | Cờ đánh dấu một căn hộ bị lặp 2 bản ghi lịch trong cùng một ngày. | Một căn hộ chỉ có thể có duy nhất 1 trạng thái trong 1 ngày cụ thể. |
| L276 | `return flags.reindex(columns=list(RULES["calendar"])).fillna(False)` | Trả về DataFrame cờ đã được sắp xếp đúng 7 quy tắc của `RULES["calendar"]`. | Đồng nhất thứ tự cột cờ. |

- **Mẫu chạy thử trên dữ liệu thật (So sánh `2025-09-21/calendar.csv.gz` vs `2026-06-23/calendar.csv.gz`)**:

| Snapshot | Dòng mẫu đầu vào thô | Xử lý nhánh `if "price" in calendar.columns:` | Cờ đầu ra trong `flags` & file processed |
|---|---|---|---|
| `2025-09-21` | `listing_id='7081211', date='2025-09-21', available='f', price=NaN, adjusted_price=NaN, minimum_nights=3, maximum_nights=1125` | Có cột `price` (`True`) -> gọi `blank(price)` trả về `True` (365.000/365.000 dòng đều rỗng) | `missing_calendar_price=True`, 6 cờ còn lại `False` -> xuất `flag_missing_calendar_price=True` |
| `2026-06-23` | `listing_id='105347', date='2026-06-25', available='f', minimum_nights=4, maximum_nights=30` | Không có cột `price` (`False`) -> nhánh `else` gán `missing_price=False, invalid_price=False` | Toàn bộ 7 cờ `False` -> Pass 2 vẫn giữ cột `flag_missing_calendar_price=False` để đồng nhất schema |

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Tại sao một số snapshot lại không có cột `price` trong `calendar.csv.gz`? Mã nguồn xử lý thế nào?
    *Đáp án*: Inside Airbnb đôi khi lưu dữ liệu lịch thu gọn không chứa cột giá để giảm dung lượng. Mã nguồn xử lý rất tinh tế ở dòng 257-263 bằng cách kiểm tra `if "price" in calendar.columns:`, nếu không có sẽ tự tạo Series toàn `False` và sau đó ở bước tổng hợp sẽ ghi chú rõ sự khác biệt schema vào báo cáo mà không bị dừng pipeline.

---

## 8. Hàm `check_review` (L279-L292)
- **Chữ ký và Vai trò (L279-L292)**: `def check_review(reviews: pd.DataFrame) -> pd.DataFrame`: Kiểm tra logic trên tập dữ liệu đánh giá khách hàng (Reviews): kiểm tra ngày review, nội dung nhận xét (`comments`), tính hợp lệ của Review ID, Listing ID và phát hiện trùng lặp khóa review trong cùng một snapshot.
- **Mã nguồn thực tế (`src/qa.py` L279-L292)**:

```python
279 | def check_review(reviews: pd.DataFrame) -> pd.DataFrame:
280 |     require(reviews , {"id" , "listing_id" , "date" , "comments" , } , "reviews")
281 |     date = _date(reviews["date"])
282 |     ids = id_key(reviews["id"])
283 |     
284 |     result = pd.DataFrame({
285 |         "missing_review_date" : blank(reviews["date"] ) ,
286 |         "invalid_review_date" : ~blank(reviews["date"]) & date.isna() ,
287 |         "missing_review_text" : blank(reviews["comments"]) ,
288 |         "invalid_review_id" : ids.isna() ,
289 |         "missing_listing_id": id_key(reviews["listing_id"]).isna(),
290 |         "duplicate_review_keys" : ids.duplicated(keep= False) & ids.notna()
291 |     } , index= reviews.index)
292 |     return result.reindex(columns=list(RULES["reviews"])).fillna(False)
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L279 | Khai báo hàm `check_review`. | Khởi tạo hàm kiểm tra nhận xét khách hàng. | Chuyên trách kiểm toán tập dữ liệu văn bản. |
| L280 | Gọi `require(reviews, {"id", "listing_id", "date", "comments"}, "reviews")`. | Xác thực 4 cột bắt buộc trên tập reviews. | Đảm bảo đầy đủ các trường cần thiết cho cả Baseline và LLM. |
| L281 | `date = _date(reviews["date"])` | Series ngày review đã ép kiểu datetime. | Kiểm tra ngày viết đánh giá có hợp chuẩn YYYY-MM-DD hay không. |
| L282 | `ids = id_key(reviews["id"])` | Series Review ID đã chuẩn hóa về số nguyên dạng chuỗi. | Chuẩn hóa ID phục vụ kiểm tra trùng lặp. |
| L284-L291 | Tạo DataFrame `result` với 6 cờ quy tắc: | Bảng kết quả chứa 6 cờ đánh giá. | Tạo điều kiện lọc trên toàn bộ 5.000 dòng review. |
| L285 | `"missing_review_date": blank(reviews["date"])` | Cờ đánh dấu ngày review bị rỗng. | Review không có ngày sẽ không xác định được thời điểm. |
| L286 | `"invalid_review_date": ~blank(reviews["date"]) & date.isna()` | Cờ ngày đánh giá có chuỗi nhưng sai cú pháp. | Phát hiện chuỗi ngày hỏng. |
| L287 | `"missing_review_text": blank(reviews["comments"])` | Cờ đánh dấu nội dung nhận xét bị để trống. | Không thể trích xuất khía cạnh nếu khách không viết nhận xét nào. |
| L288 | `"invalid_review_id": ids.isna()` | Cờ Review ID không hợp lệ hoặc bị khuyết thiếu. | Không thể định danh đánh giá. |
| L289 | `"missing_listing_id": id_key(reviews["listing_id"]).isna()` | Cờ thiếu ID căn hộ. | Không thể gắn đánh giá này vào căn hộ nào trên địa bàn Porto. |
| L290 | `"duplicate_review_keys": ids.duplicated(keep=False) & ids.notna()` | Cờ đánh dấu ID đánh giá bị lặp lại trong cùng một snapshot. | Phát hiện bản ghi bị duplicate khóa chính trong cùng một tệp. |
| L292 | `return result.reindex(columns=list(RULES["reviews"])).fillna(False)` | Trả về DataFrame cờ đúng thứ tự 6 quy tắc của `RULES["reviews"]`. | Đồng nhất định dạng cờ. |

- **Mẫu chạy thử trên dữ liệu thật (`2026-06-23/reviews.csv.gz`)**:
  - Lấy 2 dòng thật `id='8103561'` (`listing_id='1657483'`, `date='2013-10-15'`, `comments` có nội dung tiếng Anh) và `id='977456428494521626'` (`listing_id='105347'`, `date='2023-09-10'`).
  - `_date()` parse thành công về `Timestamp`, `id_key()` giữ nguyên `'8103561'` và `'977456428494521626'`, `blank(comments)` là `False`, `duplicated` là `False` -> cả 6 cờ nội tại đều `False` (khớp `0` dòng vi phạm trên 5.000 reviews ở `qa_report.csv`).

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi*: Nếu một khách hàng chỉ chấm điểm mà không viết bất kỳ chữ nào trong ô `comments` thì sẽ bị đánh cờ gì?
    *Đáp án*: Sẽ bị đánh cờ `missing_review_text = True`. Chính sách QA sẽ vẫn giữ dòng này nhưng các module NLP (như Baseline và LLM) sẽ bỏ qua vì không có văn bản để phân tích khía cạnh.

---

## 9. Hàm `check_cross_snapshots` (L295-L330)
- **Chữ ký và Vai trò (L295-L330)**: `def check_cross_snapshots(data_by_snapshot: Mapping[str , Mapping[str , pd.DataFrame]])`: Thực hiện phép kiểm toán xuyên không gian - thời gian (Cross-Snapshot Audit) trên toàn bộ 4 mốc snapshot: phát hiện đánh giá xuất hiện lặp lại ở nhiều mốc (`repeated_review_id_cross_snapshot`) và phát hiện xung đột định danh nghiêm trọng khi cùng một Review ID nhưng ở các mốc khác nhau lại khác nhau về Listing ID hoặc Date (`conflicting_identity_cross_snapshot`).
- **Mã nguồn thực tế (`src/qa.py` L295-L330)**:

```python
295 | def check_cross_snapshots(data_by_snapshot: Mapping[str , Mapping[str , pd.DataFrame]]):
296 |     all_reviews = []
297 |     for snapshot , dataset in data_by_snapshot.items():
298 |         df = dataset["reviews"]
299 |         require(df , {"id" , "listing_id" , "date"} , "reviews" )
300 |         tempo = df[["id" , "listing_id" , "date"]].copy().reset_index(drop= True)
301 |         tempo["listing_id"] = id_key(tempo["listing_id"])
302 |         tempo["id"] = id_key(tempo["id"])
303 |         tempo["snapshot"] = str(snapshot)
304 |         tempo["total_rows"] = len(tempo)
305 |         all_reviews.append(tempo)
306 |     if not all_reviews:
307 |         return {}
308 |     
309 |     combined = pd.concat(all_reviews , ignore_index= True)
310 |     mask = combined["id"].notna()
311 |     counts = combined[mask].groupby("id")["snapshot"].nunique()
312 |     repeating_ids = set(counts[counts > 1].index)
313 |     
314 |     canon = combined[mask].copy()
315 |     canon["date"] = _date(canon["date"])
316 |     conflicting = canon.groupby("id").agg(
317 |         listing_id = ("listing_id" , "nunique") ,
318 |         dates = ("date" , "nunique")
319 |     )
320 |     conflicting_ids = set(conflicting[(conflicting["listing_id"] > 1) | (conflicting["dates"] > 1)].index) & repeating_ids
321 |     
322 |     result = {}
323 |     for snapshot , dataset in data_by_snapshot.items():
324 |         ids = id_key(dataset["reviews"]["id"].reset_index(drop= True))
325 |         result[str(snapshot)] = pd.DataFrame({
326 |             "repeated_review_id_cross_snapshot" : ids.isin(repeating_ids) ,
327 |             "conflicting_identity_cross_snapshot" : ids.isin(conflicting_ids)
328 |         } , index= ids.index)
329 |     
330 |     return result
```

- **Bảng Line-by-Line**:

| Dòng | Lệnh làm gì | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| L295 | Khai báo hàm `check_cross_snapshots` nhận từ điển dữ liệu của cả 4 snapshot. | Khởi tạo hàm kiểm toán xuyên mốc thời gian. | Cần dữ liệu của tất cả snapshot để so sánh đối chiếu chéo. |
| L296 | `all_reviews = []` | Danh sách chứa DataFrame đánh giá rút gọn của các snapshot. | Chuẩn bị gom dữ liệu về một bảng duy nhất để phân tích xuyên snapshot. |
| L297-L305 | Vòng lặp duyệt từng `(snapshot, dataset)`: lấy 3 cột `["id", "listing_id", "date"]`, chuẩn hóa ID bằng `id_key`, thêm cột `snapshot` và đưa vào `all_reviews`. | Danh sách `all_reviews` tích lũy dữ liệu 4 mốc. | Rút gọn chỉ giữ lại các trường định danh cần thiết giúp tiết kiệm bộ nhớ RAM. |
| L306-L307 | Kiểm tra nếu `not all_reviews`: trả về từ điển rỗng `{}`. | Thoát an toàn nếu không có dữ liệu. | Tránh lỗi khi chạy kiểm thử trên tập dữ liệu trống. |
| L309 | `combined = pd.concat(all_reviews, ignore_index=True)` | Bảng `combined` gộp toàn bộ review của cả 4 snapshot. | Biến toàn bộ dữ liệu thành một bảng lớn để thực hiện gom nhóm Pivot. |
| L310-L312 | Lọc `mask = combined["id"].notna()`, gom nhóm bằng `groupby("id")["snapshot"].nunique()`. Tìm các ID có `nunique > 1`. | Tập hợp `repeating_ids` chứa các ID đánh giá xuất hiện từ 2 snapshot trở lên. | Thực hiện gom nhóm tương tự Pivot Table để đếm số snapshot chứa mỗi review. |
| L314-L319 | Tạo bản sao `canon`, ép kiểu ngày bằng `_date`, gom nhóm theo `id` và đếm số lượng giá trị duy nhất: `listing_id = ("listing_id", "nunique")` và `dates = ("date", "nunique")`. | Bảng tổng hợp `conflicting` chứa số lượng listing khác nhau và số ngày khác nhau cho mỗi Review ID. | Đây là phép kiểm tra tính nhất quán của định danh: cùng một mã đánh giá thì không thể hôm nay thuộc căn hộ này, ngày mai lại thuộc căn hộ khác. |
| L320 | `conflicting_ids = set(conflicting[(conflicting["listing_id"] > 1) &#124; (conflicting["dates"] > 1)].index) & repeating_ids` | Tập hợp `conflicting_ids` chứa các ID bị xung đột danh tính. | Giao với `repeating_ids` để xác định đúng các ID có mặt xuyên snapshot bị thay đổi nội dung. |
| L322-L328 | Vòng lặp duyệt lại từng snapshot: tạo DataFrame chứa 2 cột cờ xuyên snapshot: `repeated_review_id_cross_snapshot` và `conflicting_identity_cross_snapshot`. | Từ điển `result` ánh xạ từ tên snapshot sang DataFrame cờ. | Chuyển kết quả kiểm toán toàn cục trở về từng snapshot riêng lẻ để ghi báo cáo. |
| L330 | Trả về từ điển `result`. | Hoàn tất kiểm toán xuyên snapshot. | Cung cấp hai cột cờ đặc biệt cho tập dữ liệu reviews. |

- **Mẫu chạy thử trên dữ liệu thật (`review_id = 8103561` xuyên 4 snapshot)**:
  - **Input từ 4 kỳ (`2025-09-21`, `2025-12-25`, `2026-03-26`, `2026-06-23`):** Ở cả 4 kỳ, dòng `id='8103561'` đều có `listing_id='1657483'` và `date='2013-10-15'`.
  - **Xử lý gom nhóm:** `combined.groupby("id")["snapshot"].nunique()` trả về `4 > 1` -> `'8103561'` nằm trong `repeating_ids`. Tiếp theo `canon.groupby("id").agg(...)` cho `listing_id = 1` và `dates = 1` (không `> 1`) -> không nằm trong `conflicting_ids`.
  - **Output trong `data/processed/{snapshot}/reviews.csv` & `qa_report.csv`:** cả 4 kỳ gắn `flag_repeated_review_id_cross_snapshot = True` (5.000/5.000 = 100%) và `conflicting_identity_cross_snapshot = False` (0/5.000).

- **Bẫy vấn đáp cho người mới**:
  - *Câu hỏi 1*: Tại sao một Review ID xuất hiện ở cả 4 snapshot lại là "hiện tượng bình thường" chứ không phải lỗi?
    *Đáp án*: Vì dữ liệu Inside Airbnb được thu thập định kỳ (ví dụ mỗi quý một lần), một đánh giá đã được khách viết từ tháng 8/2025 sẽ tiếp tục tồn tại trên web và được quét vào tệp của cả 4 mốc tiếp theo; do đó việc lặp lại là quy luật tích lũy tự nhiên của lịch sử đánh giá.
  - *Câu hỏi 2*: `conflicting_identity_cross_snapshot` xảy ra khi nào và mức độ nguy hiểm ra sao?
    *Đáp án*: Xảy ra khi cùng một Review ID nhưng ở snapshot tháng 9 gắn với Listing X, sang snapshot tháng 12 lại gắn với Listing Y hoặc bị thay đổi ngày viết. Đây là lỗi toàn vẹn nghiêm trọng của dữ liệu nguồn hoặc do Inside Airbnb quét bị lệch, cần phải gắn cờ để truy vết khi phân tích đánh giá khách hàng.
