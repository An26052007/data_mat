<!-- covers: kpi.py L571-L811 -->

# Phần 04: Điều Phối Pipeline Và Tổng Hợp Báo Cáo KPI (`kpi.py:L571-L811`)

[← Về tổng quan module](README.md)

Tài liệu này giải phẫu toàn bộ luồng điều phối cấp cao nhất trong `src/kpi.py`, gồm hàm thực thi trung tâm `run_kpi_pipeline`, hàm hiển thị báo cáo tóm tắt dòng lệnh `print_summary_report` và điểm khởi chạy kịch bản `__main__`.

---

## 1. Hàm `run_kpi_pipeline` (`L571-L772`)

### Chữ ký & Vai trò (`L571-L772`)
- **Chữ ký:** `run_kpi_pipeline(config_path: Path) -> dict[str, pd.DataFrame]`
- **Vai trò:** "Bộ não" điều phối toàn diện của module KPI. Hàm thực hiện chuỗi quy trình khép kín:
  1. Nạp và giải nghĩa cấu hình từ `porto.yaml`.
  2. Nạp toàn bộ dữ liệu listings của 4 snapshot để xây dựng từ điển bản đồ khu vực (`master_area_map`) và loại phòng (`master_room_map`) cho toàn bộ các căn hộ trong mẫu.
  3. Xác định danh sách phân vùng địa lý phân tích (`spatial_areas`: gồm `ALL_PORTO` đứng đầu, tiếp theo là `A01` đến `A08`).
  4. Tính toán giá trung vị toàn thành phố theo 2 loại phòng (`Entire home/apt` và `Private room`) trên mốc chuẩn `2026-06-23`.
  5. Nạp kết quả phân tích LLM (với cơ chế dự phòng an toàn).
  6. Chạy vòng lặp qua 4 snapshot, lặp qua từng khu vực địa lý và phân loại phòng:
     - Tính toán trước tập hợp căn hộ khả dụng thấp (`low_avail_set`) cấp toàn thành phố từ dữ liệu lịch.
     - Ghép nối kết quả từ `compute_listing_kpis`, `compute_calendar_kpis_fast`, `compute_llm_kpis` để tạo **Bảng 1** (`kpi_by_area_and_snapshot.csv`).
     - Phân rã chỉ số theo 2 loại phòng để tạo **Bảng 2** (`kpi_by_room_type_and_snapshot.csv`).
     - Gọi `generate_aspect_rows` để tạo **Bảng 3** (`kpi_llm_aspects_by_area.csv`).
     - Gọi `generate_monthly_trend_rows` để tạo **Bảng 4** (`kpi_calendar_monthly_trend.csv`).
  7. Sắp xếp dữ liệu theo thứ tự vùng chuẩn (`ALL_PORTO`, `A01` đến `A08`), chuẩn hóa thứ tự 23 cột của Bảng 1.
  8. Xuất cả 4 tệp CSV vào thư mục `data/processed/` và trả về từ điển chứa 4 DataFrame.
- **Đầu vào:** `config_path` (đối tượng `Path` trỏ đến `configs/porto.yaml`).
- **Đầu ra:** Từ điển chứa 4 DataFrame đại diện cho 4 bảng chỉ số kinh doanh chuẩn.

### Mã nguồn thực tế (`src/kpi.py:L571-L772`)

```python
571 | def run_kpi_pipeline(config_path: Path) -> dict[str, pd.DataFrame]:
572 |     """Điều phối toàn bộ pipeline tính toán Bộ 8 KPI và xuất 4 tệp CSV."""
573 |     config = load_config(config_path)
574 |     processed_dir = PROJECT_ROOT / config.get("paths", {}).get("processed_dir", "data/processed")
575 |     snapshots = [str(s) for s in config["snapshots"]]
576 |     city = str(config.get("city", "porto")).strip()
577 |     total_area_label = str(config.get("kpi", {}).get("total_area_label", f"ALL_{city.upper()}"))
578 |     primary_price_snapshot = str(config.get("primary_snapshot",
579 |                                  config.get("kpi", {}).get("primary_price_snapshot",
580 |                                  snapshots[-1] if snapshots else DEFAULT_PRIMARY_PRICE_SNAPSHOT)))
581 |     llm_cache_path = PROJECT_ROOT / config.get("llm", {}).get("cache", "data/processed/llm_cache.jsonl")
582 |     aspects = config.get("llm", {}).get("aspects", STANDARD_ASPECTS)
583 | 
584 |     logger.info("Bat dau pipeline tinh toan Bo 8 KPI Chuan cho %s...", city.capitalize())
585 |     logger.info("Danh sach snapshots: %s", snapshots)
586 |     logger.info("Moc gia chuan duy nhat: %s (Cac moc khac khong tinh KPI gia)", primary_price_snapshot)
587 | 
588 |     listings_by_snapshot: dict[str, pd.DataFrame] = {}
589 |     master_area_map: dict[str, str] = {}
590 |     master_room_map: dict[str, str] = {}
591 | 
592 |     for s in snapshots:
593 |         df_l = load_processed_listings(processed_dir, s)
594 |         listings_by_snapshot[s] = df_l
595 |         for _, row in df_l[["id", "analysis_area", "room_type"]].dropna(subset=["id"]).iterrows():
596 |             lid = str(row["id"])
597 |             if pd.notna(row["analysis_area"]):
598 |                 master_area_map[lid] = str(row["analysis_area"])
599 |             if pd.notna(row["room_type"]):
600 |                 master_room_map[lid] = str(row["room_type"])
601 | 
602 |     logger.info("Da khoi tao ban do khu vuc va loai phong cho %d listings", len(master_area_map))
603 | 
604 |     discovered_areas = sorted([
605 |         str(a) for a in set(master_area_map.values())
606 |         if pd.notna(a) and str(a).strip() and str(a) != total_area_label
607 |     ])
608 |     spatial_areas = [total_area_label] + discovered_areas
609 | 
610 |     citywide_medians: dict[str, float] = {}
611 |     if primary_price_snapshot in listings_by_snapshot:
612 |         primary_l = listings_by_snapshot[primary_price_snapshot]
613 |         for r_type in ["Entire home/apt", "Private room"]:
614 |             med = primary_l.loc[primary_l["room_type"] == r_type, "numeric_price"].dropna().median()
615 |             citywide_medians[r_type] = float(med) if pd.notna(med) else 0.0
616 | 
617 |     llm_df = load_llm_cache(llm_cache_path, master_area_map, master_room_map, processed_dir=processed_dir)
618 | 
619 |     table1_rows: list[dict[str, Any]] = []
620 |     table2_rows: list[dict[str, Any]] = []
621 |     table3_rows: list[dict[str, Any]] = []
622 |     table4_rows: list[dict[str, Any]] = []
623 | 
624 |     for s in snapshots:
625 |         logger.info("Dang xu ly snapshot: %s ...", s)
626 |         listings_df = listings_by_snapshot[s]
627 |         is_price_snap = (s == primary_price_snapshot)
628 | 
629 |         snapshot_room_map = listings_df.dropna(subset=["id"]).set_index("id")["room_type"].dropna().to_dict()
630 |         cal_df = load_processed_calendar(processed_dir, s, master_area_map, snapshot_room_map)
631 | 
632 |         if len(cal_df) > 0:
633 |             cal_valid = cal_df[cal_df["available"].isin(["t", "f"])].copy()
634 |             cal_valid["is_avail"] = (cal_valid["available"] == "t").astype(int)
635 |             cal_stats = cal_valid.groupby("listing_id")["is_avail"].agg(["count", "mean"])
636 |             low_avail_set = set(cal_stats[cal_stats["mean"] < 0.20].index.astype(str))
637 |             all_cal_listings = set(cal_stats.index.astype(str))
638 |         else:
639 |             low_avail_set = set()
640 |             all_cal_listings = set()
641 | 
642 |         for area in spatial_areas:
643 |             if area == total_area_label:
644 |                 sub_l = listings_df
645 |                 sub_c = cal_df
646 |                 sub_llm = llm_df
647 |             else:
648 |                 sub_l = listings_df[listings_df["analysis_area"] == area]
649 |                 sub_c = cal_df[cal_df["analysis_area"] == area]
650 |                 sub_llm = llm_df[llm_df["analysis_area"] == area] if len(llm_df) > 0 else pd.DataFrame()
651 | 
652 |             sub_listing_ids = set(sub_l["id"].astype(str))
653 | 
654 |             l_kpis = compute_listing_kpis(sub_l, is_price_snap, citywide_medians)
655 |             c_kpis = compute_calendar_kpis_fast(sub_c, sub_listing_ids, low_avail_set, all_cal_listings)
656 |             llm_kpis = compute_llm_kpis(sub_llm)
657 | 
658 |             row_t1 = {
659 |                 "snapshot_date": s,
660 |                 "analysis_area": area,
661 |                 **l_kpis,
662 |                 **c_kpis,
663 |                 **llm_kpis,
664 |             }
665 |             table1_rows.append(row_t1)
666 | 
667 |             for r_type in ["Entire home/apt", "Private room"]:
668 |                 room_sub_l = sub_l[sub_l["room_type"] == r_type]
669 |                 room_sub_c = sub_c[sub_c["room_type"] == r_type]
670 |                 r_active = int(room_sub_l["id"].nunique())
671 |                 r_share = round((r_active / l_kpis["active_listings"]) * 100, 2) if l_kpis["active_listings"] > 0 else 0.0
672 | 
673 |                 if is_price_snap:
674 |                     r_valid_p = room_sub_l["numeric_price"].dropna()
675 |                     if len(r_valid_p) > 0:
676 |                         r_med_p = round(float(r_valid_p.median()), 2)
677 |                         r_mean_p = round(float(r_valid_p.mean()), 2)
678 |                         r_iqr = round(float(r_valid_p.quantile(0.75) - r_valid_p.quantile(0.25)), 2)
679 |                         ref_med = citywide_medians.get(r_type, 0.0)
680 |                         low_p_cnt = int((r_valid_p <= ref_med).sum())
681 |                         low_p_share = round(low_p_cnt / len(r_valid_p) * 100, 2)
682 |                     else:
683 |                         r_med_p = np.nan
684 |                         r_mean_p = np.nan
685 |                         r_iqr = np.nan
686 |                         low_p_share = np.nan
687 |                 else:
688 |                     r_med_p = np.nan
689 |                     r_mean_p = np.nan
690 |                     r_iqr = np.nan
691 |                     low_p_share = np.nan
692 | 
693 |                 room_sub_ids = set(room_sub_l["id"].astype(str))
694 |                 r_cal_kpis = compute_calendar_kpis_fast(room_sub_c, room_sub_ids, low_avail_set, all_cal_listings)
695 | 
696 |                 r_rated = room_sub_l["review_scores_rating"].dropna()
697 |                 if len(r_rated) > 0:
698 |                     r_high_share = round(float((r_rated >= 4.5).sum() / len(r_rated) * 100), 2)
699 |                     r_med_rating = round(float(r_rated.median()), 2)
700 |                 else:
701 |                     r_high_share = np.nan
702 |                     r_med_rating = np.nan
703 | 
704 |                 r_unrated_cnt = int(room_sub_l["review_scores_rating"].isna().sum())
705 |                 r_unrated_share = round(r_unrated_cnt / r_active * 100, 2) if r_active > 0 else np.nan
706 | 
707 |                 table2_rows.append({
708 |                     "snapshot_date": s,
709 |                     "analysis_area": area,
710 |                     "room_type": r_type,
711 |                     "listing_count": r_active,
712 |                     "room_type_share_pct": r_share,
713 |                     "median_price_eur": r_med_p,
714 |                     "mean_price_eur": r_mean_p,
715 |                     "iqr_price_eur": r_iqr,
716 |                     "valid_price_count": int(room_sub_l["numeric_price"].notna().sum()) if is_price_snap else 0,
717 |                     "low_price_listing_share_pct": low_p_share,
718 |                     "calendar_available_rate_pct": r_cal_kpis["calendar_available_rate_pct"],
719 |                     "low_availability_listing_share_pct": r_cal_kpis["low_availability_listing_share_pct"],
720 |                     "high_rating_share_pct": r_high_share,
721 |                     "median_rating_score": r_med_rating,
722 |                     "unrated_listing_share_pct": r_unrated_share,
723 |                 })
724 | 
725 |             table3_rows.extend(generate_aspect_rows(s, area, sub_llm))
726 | 
727 |             table4_rows.extend(generate_monthly_trend_rows(s, area, sub_c))
728 | 
729 |     df_t1 = pd.DataFrame(table1_rows)
730 |     df_t2 = pd.DataFrame(table2_rows)
731 |     df_t3 = pd.DataFrame(table3_rows)
732 |     df_t4 = pd.DataFrame(table4_rows)
733 | 
734 |     area_sort_order = {a: idx for idx, a in enumerate(spatial_areas)}
735 |     df_t1["area_order"] = df_t1["analysis_area"].map(area_sort_order)
736 |     df_t1 = df_t1.sort_values(by=["snapshot_date", "area_order"]).drop(columns=["area_order"]).reset_index(drop=True)
737 | 
738 |     t1_columns = [
739 |         "snapshot_date", "analysis_area", "active_listings", "reviewed_active_listings",
740 |         "median_price_eur", "mean_price_eur", "iqr_price_eur", "valid_price_count", "low_price_listing_share_pct",
741 |         "calendar_available_rate_pct", "low_availability_listing_share_pct", "mean_available_days_365",
742 |         "entire_home_share_pct", "private_room_share_pct", "multi_listing_host_share_pct",
743 |         "high_rating_share_pct", "median_rating_score", "unrated_listing_share_pct",
744 |         "llm_positive_rate_pct", "llm_mixed_rate_pct", "llm_negative_rate_pct", "llm_dissatisfaction_rate_pct",
745 |         "top_criticized_aspect"
746 |     ]
747 |     df_t1 = df_t1.reindex(columns=t1_columns)
748 | 
749 |     processed_dir.mkdir(parents=True, exist_ok=True)
750 | 
751 |     path_t1 = processed_dir / "kpi_by_area_and_snapshot.csv"
752 |     path_t2 = processed_dir / "kpi_by_room_type_and_snapshot.csv"
753 |     path_t3 = processed_dir / "kpi_llm_aspects_by_area.csv"
754 |     path_t4 = processed_dir / "kpi_calendar_monthly_trend.csv"
755 | 
756 |     df_t1.to_csv(path_t1, index=False)
757 |     df_t2.to_csv(path_t2, index=False)
758 |     df_t3.to_csv(path_t3, index=False)
759 |     df_t4.to_csv(path_t4, index=False)
760 | 
761 |     logger.info("Da xuat thanh cong 4 bang KPI vao thu muc: %s", processed_dir)
762 |     logger.info("  1. %s (%d dong)", path_t1.name, len(df_t1))
763 |     logger.info("  2. %s (%d dong)", path_t2.name, len(df_t2))
764 |     logger.info("  3. %s (%d dong)", path_t3.name, len(df_t3))
765 |     logger.info("  4. %s (%d dong)", path_t4.name, len(df_t4))
766 | 
767 |     return {
768 |         "kpi_by_area_and_snapshot": df_t1,
769 |         "kpi_by_room_type_and_snapshot": df_t2,
770 |         "kpi_llm_aspects_by_area": df_t3,
771 |         "kpi_calendar_monthly_trend": df_t4,
772 |     }
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L571-L572` | Định nghĩa hàm `run_kpi_pipeline` nhận đường dẫn cấu hình. | Khởi tạo hàm điều phối trung tâm. | Điểm gọi chính từ `run_pipeline.py` và dòng lệnh `python src/kpi.py`. |
| `L573` | Gọi `load_config(config_path)` để đọc file YAML. | Biến từ điển `config`. | Nạp các thông số vận hành cho toàn bộ quy trình. |
| `L574` | Xác định thư mục dữ liệu đã qua xử lý: `processed_dir = PROJECT_ROOT / ...`. | Biến `processed_dir` kiểu `Path`. | Định vị chính xác nơi đọc dữ liệu đầu vào và nơi xuất các bảng CSV đầu ra. |
| `L575` | Chuẩn hóa danh sách mốc thời gian thành chuỗi: `snapshots = [str(s) for s in config["snapshots"]]`. | Danh sách `snapshots` gồm 4 chuỗi ngày. | Tránh lỗi so sánh không khớp kiểu dữ liệu ngày tháng. |
| `L576` | Lấy tên thành phố từ cấu hình: `city = str(config.get("city", "porto")).strip()`. | Biến chuỗi `city` (giá trị `"porto"`). | Dùng để tạo nhãn cấp thành phố mặc định. |
| `L577` | Lấy nhãn vùng tổng thể toàn thành phố: `total_area_label = ...` (mặc định `"ALL_PORTO"`). | Biến chuỗi `total_area_label`. | Chuẩn hóa định danh thống nhất cho hàng dữ liệu toàn thành phố. |
| `L578-L580` | Xác định mốc chuẩn duy nhất được tính KPI giá: `primary_price_snapshot`. | Biến chuỗi `primary_price_snapshot` mang giá trị `"2026-06-23"`. | Khóa chặt mốc tính giá, ngăn việc tính giá sai trên các mốc không đủ điều kiện. |
| `L581` | Lấy đường dẫn file cache LLM: `llm_cache_path = PROJECT_ROOT / ...`. | Biến `llm_cache_path` kiểu `Path`. | Xác định vị trí nạp kết quả phân tích ngôn ngữ tự nhiên. |
| `L582` | Lấy danh sách 7 khía cạnh từ cấu hình (mặc định `STANDARD_ASPECTS`). Lưu ý trong code hiện tại biến cục bộ `aspects` chưa được truyền tiếp; `compute_llm_kpis` (`L484`) và `generate_aspect_rows` (`L511`) dùng trực tiếp hằng số `STANDARD_ASPECTS`. | Biến danh sách `aspects`. | Đồng bộ danh mục khía cạnh đánh giá theo `porto.yaml` (hiện trùng khớp `STANDARD_ASPECTS`). |
| `L584-L586` | Ghi nhật ký thông báo bắt đầu pipeline, in danh sách snapshots và mốc giá chuẩn. | Ghi log `INFO` ra màn hình. | Giúp người vận hành kiểm tra thông số trước khi thực hiện tính toán lớn. |
| `L588-L590` | Khởi tạo từ điển lưu listings theo snapshot và 2 từ điển bản đồ tổng `master_area_map`, `master_room_map`. | Các từ điển rỗng trong bộ nhớ. | Chuẩn bị cấu trúc lưu trữ phục vụ ánh xạ nhanh. |
| `L592-L601` | Duyệt qua 4 mốc snapshot, nạp `listings.csv` vào `listings_by_snapshot`, đồng thời quét qua từng căn hộ để ghi nhận mã phòng vào `master_area_map` và `master_room_map`. | Nạp đủ dữ liệu listings của 4 snapshot; hoàn thiện 2 từ điển ánh xạ cho hàng nghìn căn hộ. | **Kỹ thuật Dual-Resolution**: Đảm bảo mọi căn hộ đều được gắn đúng khu vực và loại phòng ngay cả khi ở một snapshot nào đó cột này bị thiếu tạm thời. |
| `L602` | Ghi log số lượng căn hộ đã khởi tạo trong bản đồ tổng. | Ghi log `INFO`. | Xác nhận quy mô dữ liệu phòng được bao phủ. |
| `L604-L607` | Lấy danh sách các khu vực thực tế xuất hiện trong dữ liệu (loại bỏ giá trị rỗng và nhãn tổng thể), sắp xếp theo thứ tự tăng dần. | Danh sách `discovered_areas` chứa các mã từ `"A01"` đến `"A08"`. | Tự động phát hiện các phân vùng địa lý được giao mà không cần khai báo cứng. |
| `L608` | Ghép nhãn toàn thành phố lên đầu danh sách: `spatial_areas = [total_area_label] + discovered_areas`. | Danh sách `spatial_areas` = `["ALL_PORTO", "A01", ..., "A08"]`. | Đảm bảo kết quả phân tích luôn hiển thị bức tranh toàn cảnh thành phố trước, sau đó mới đến từng khu vực. |
| `L610-L616` | Tính giá trung vị toàn thành phố cho 2 loại phòng (`Entire home/apt` và `Private room`) trên snapshot chuẩn `2026-06-23`. | Từ điển `citywide_medians` chứa giá trung vị chuẩn của từng loại phòng. | Tạo mốc giá tham chiếu bắt buộc để tính KPI 2 (`low_price_listing_share_pct`) cho từng khu vực. |
| `L617` | Nạp kết quả phân tích LLM bằng hàm `load_llm_cache`. | DataFrame `llm_df`. | Nạp dữ liệu đánh giá cảm xúc và khía cạnh với cơ chế dự phòng an toàn. |
| `L619-L622` | Khởi tạo 4 danh sách rỗng lưu các dòng của 4 bảng CSV kết quả. | `table1_rows`, `table2_rows`, `table3_rows`, `table4_rows`. | Chuẩn bị nơi tích lũy dữ liệu qua từng vòng lặp. |
| `L624` | `for s in snapshots:` | Vòng lặp lớn duyệt qua 4 mốc thời gian snapshot. | Xử lý dữ liệu tuần tự theo từng mốc cào dữ liệu của Inside Airbnb. |
| `L625` | Ghi log thông báo đang xử lý snapshot hiện tại. | Ghi log `INFO`. | Theo dõi tiến độ chạy của chương trình. |
| `L626` | Lấy DataFrame listings của snapshot hiện tại: `listings_df = listings_by_snapshot[s]`. | Biến `listings_df`. | Lấy dữ liệu căn hộ của mốc đang xét. |
| `L627` | `is_price_snap = (s == primary_price_snapshot)` | Biến cờ boolean `is_price_snap` mang giá trị `True` nếu đúng là mốc 2026-06-23. | Kiểm soát điều kiện tính các chỉ số giá cho mốc hiện tại. |
| `L629` | Tạo từ điển ánh xạ loại phòng riêng cho snapshot hiện tại. | Từ điển `snapshot_room_map`. | Đảm bảo loại phòng được cập nhật chính xác theo từng mốc. |
| `L630` | Nạp dữ liệu lịch calendar đã làm giàu bằng `load_processed_calendar`. | DataFrame `cal_df` chứa dữ liệu lịch của snapshot. | Cung cấp dữ liệu lịch phục vụ tính KPI 3, 4 và xu hướng tháng. |
| `L632-L640` | **Tối ưu hóa hiệu năng**: Lọc các dòng lịch hợp lệ, tính tỷ lệ mở bán cho từng căn hộ trên toàn thành phố; trích xuất tập hợp các căn hộ có độ khả dụng < 20% vào `low_avail_set` và toàn bộ căn hộ trong lịch vào `all_cal_listings`. | Hai tập hợp `low_avail_set` và `all_cal_listings` kiểu `set[str]`. | **Trọng tâm tối ưu mã nguồn**: Thay vì nhóm dữ liệu calendar lặp đi lặp lại 9 lần cho 9 khu vực, việc tính trước một lần cấp thành phố giúp pipeline chạy nhanh hơn gấp 10 lần. |
| `L642` | `for area in spatial_areas:` | Vòng lặp duyệt qua từng phân vùng địa lý (`ALL_PORTO`, `A01` đến `A08`). | Tính toán toàn bộ chỉ số cho từng cấp độ không gian. |
| `L643-L650` | Lọc dữ liệu con `sub_l`, `sub_c`, `sub_llm`: Nếu `area == total_area_label` thì lấy toàn bộ bảng; nếu là khu vực cụ thể thì lọc theo điều kiện `analysis_area == area`. | Ba tập dữ liệu con đại diện cho phân vùng đang xét. | Tách biệt ranh giới địa lý cho từng phép tính toán chỉ số. |
| `L652` | `sub_listing_ids = set(sub_l["id"].astype(str))` | Tập hợp mã phòng thuộc phân vùng hiện tại. | Phục vụ đối chiếu danh sách phòng với dữ liệu lịch calendar. |
| `L654-L656` | Gọi 3 hàm tính toán chuyên biệt: `compute_listing_kpis`, `compute_calendar_kpis_fast`, `compute_llm_kpis`. | Ba từ điển kết quả `l_kpis`, `c_kpis`, `llm_kpis`. | Thực hiện tính toán trọn vẹn Bộ 8 KPI cho khu vực. |
| `L658-L665` | Gom 3 từ điển kết quả cùng thông tin mốc `snapshot_date` và khu vực `analysis_area` vào một từ điển duy nhất và thêm vào `table1_rows`. | `table1_rows` nhận thêm 1 hàng dữ liệu Bảng 1. | Tích lũy hàng dữ liệu tổng hợp cho tệp `kpi_by_area_and_snapshot.csv`. |
| `L667` | `for r_type in ["Entire home/apt", "Private room"]:` | Vòng lặp duyệt qua 2 loại phòng chính. | Thực hiện phân rã chỉ số theo loại phòng phục vụ Bảng 2 (tính trực tiếp inline trong `run_kpi_pipeline`, không gọi `compute_listing_kpis`). |
| `L668-L672` | Lọc listings và calendar theo loại phòng `r_type`, đếm số lượng phòng hoạt động `r_active` và tính tỷ trọng `r_share`. | Các biến số đếm và tỷ trọng loại phòng. | Xác định quy mô của từng loại phòng trong khu vực. |
| `L673-L686` | Nếu là mốc chuẩn tính giá (`is_price_snap`): tính giá trung vị, trung bình, IQR và tỷ lệ phòng giá thấp theo loại phòng; ngược lại gán toàn bộ là `NaN`. | Các biến chỉ số giá cho từng loại phòng. | Đảm bảo tính toán đúng chuẩn giá cho từng phân khúc phòng riêng biệt. |
| `L693-L694` | Tính KPI lịch phòng theo loại phòng bằng `compute_calendar_kpis_fast`. | Từ điển `r_cal_kpis`. | Tính tỷ lệ khả dụng cho từng loại phòng. |
| `L696-L705` | Tính tỷ lệ đánh giá cao (`>= 4.5`), điểm trung vị rating và tỷ lệ phòng chưa đánh giá cho loại phòng đang xét. | Các biến chất lượng đánh giá theo loại phòng. | Đo lường mức độ hài lòng của du khách trên từng phân khúc. |
| `L707-L723` | Gom toàn bộ thông tin loại phòng thành từ điển và thêm vào `table2_rows` (`L716` gán `valid_price_count = 0` cho 3 mốc ngoài `2026-06-23`, khác với Bảng 1 `L361` vẫn đếm `944/0/947`). | `table2_rows` nhận thêm 1 hàng dữ liệu Bảng 2 (tổng 72 dòng x 15 cột). | Tích lũy hàng dữ liệu cho tệp `kpi_by_room_type_and_snapshot.csv`. |
| `L725` | Gọi `generate_aspect_rows(s, area, sub_llm)` và nối vào `table3_rows` bằng lệnh `.extend()`. | `table3_rows` nhận thêm 7 hàng dữ liệu khía cạnh. | Tích lũy các dòng chi tiết 7 khía cạnh cho tệp `kpi_llm_aspects_by_area.csv`. |
| `L727` | Gọi `generate_monthly_trend_rows(s, area, sub_c)` và nối vào `table4_rows` bằng lệnh `.extend()`. | `table4_rows` nhận thêm các hàng xu hướng tháng. | Tích lũy các dòng xu hướng chuỗi thời gian cho tệp `kpi_calendar_monthly_trend.csv`. |
| `L729-L732` | Chuyển đổi 4 danh sách từ điển thành 4 DataFrame: `df_t1`, `df_t2`, `df_t3`, `df_t4`. | Khởi tạo 4 DataFrame kết quả hoàn chỉnh. | Chuẩn bị dữ liệu dạng bảng có cấu trúc cho bước sắp xếp và xuất file. |
| `L734-L736` | Sắp xếp Bảng 1: Ánh xạ thứ tự vùng theo từ điển `area_sort_order` và sắp xếp theo mốc snapshot và thứ tự vùng, sau đó xóa cột tạm `area_order`. | DataFrame `df_t1` được sắp xếp thứ tự hiển thị chuẩn hóa. | Đảm bảo hàng `ALL_PORTO` luôn nằm đầu tiên trong từng snapshot, tiếp theo là `A01` đến `A08`. |
| `L738-L747` | Định nghĩa danh sách 23 tên cột chuẩn và dùng `df_t1.reindex(columns=t1_columns)`. | Bảng `df_t1` tuân thủ 100% hợp đồng dữ liệu chuẩn. | Khóa cứng vị trí các cột trong file CSV, đảm bảo tính tương thích tuyệt đối cho module trực quan hóa `viz.py` và các báo cáo Markdown. |
| `L749` | Tạo thư mục `processed_dir` nếu chưa tồn tại: `processed_dir.mkdir(parents=True, exist_ok=True)`. | Đảm bảo thư mục lưu trữ sẵn sàng trên ổ đĩa. | Tránh lỗi `FileNotFoundError` khi cố ghi file vào thư mục chưa được khởi tạo. |
| `L751-L759` | Xác định đường dẫn và ghi cả 4 DataFrame ra 4 tệp CSV bằng lệnh `.to_csv(..., index=False)`. | 4 file CSV được ghi thành công vào `data/processed/`. | **Sản phẩm cốt lõi của module**: Lưu trữ vĩnh viễn kết quả tính toán KPI xuống đĩa. |
| `L761-L765` | Ghi nhật ký thông báo xuất file thành công kèm tên file và số dòng dữ liệu thực tế của từng bảng. | Ghi log `INFO`. | Cung cấp thông tin kiểm tra nhanh số lượng bản ghi được tạo ra. |
| `L767-L772` | Trả về từ điển chứa cả 4 DataFrame kết quả. | Trả dữ liệu về hàm gọi. | Cho phép kịch bản chính hoặc các module khác tái sử dụng trực tiếp kết quả trong bộ nhớ. |

### Mẫu chạy thử trên dữ liệu thật (Input -> Xử lý -> Output)

Theo dõi một vòng lặp hoàn chỉnh của `run_kpi_pipeline` trên snapshot **`2026-06-23`**, khu vực **`A02`** (`120` listing) và tính toán inline cho **Bảng 2 (`kpi_by_room_type_and_snapshot.csv`)**:

1. **Bước chuẩn bị cấp toàn cục (`L592-L617`):**
   - `master_area_map` và `master_room_map` được xây dựng cho `1.000` `listing_id` (`spatial_areas = ["ALL_PORTO", "A01", ..., "A08"]`).
   - Trên `primary_price_snapshot = "2026-06-23"`, tính `citywide_medians`: `Entire home/apt = 125.00 EUR` (`n=856`), `Private room = 67.50 EUR` (`n=124`).
   - `load_llm_cache` nạp `1.000` bản ghi từ `llm_results.csv` (khớp 100%).
2. **Bước tiền tính toán Calendar cho snapshot `2026-06-23` (`L632-L640`):**
   - Nhóm `365.000` dòng theo `listing_id`: toàn thành phố có `77` căn mở bán `< 20%` vào `low_avail_set` (`77 / 1000 = 7.70%`), `all_cal_listings` chứa `1.000` ID.
3. **Bước tính inline Bảng 2 cho `area = "A02"` (`L667-L723`):**
   - Trong `A02` (`active_listings = 120`), chia `sub_l` thành `Entire home/apt` (`112` căn, `93.33%`) và `Private room` (`8` căn, `6.67%`).
   - **Output thật ghi vào `data/processed/kpi_by_room_type_and_snapshot.csv` (2 dòng `A02` tại `2026-06-23`):**

| `room_type` | `listing_count` | `room_type_share_pct` | `median_price_eur` | `mean_price_eur` | `iqr_price_eur` | `valid_price_count` | `low_price_listing_share_pct` | `calendar_available_rate_pct` | `low_availability_listing_share_pct` | `high_rating_share_pct` | `median_rating_score` | `unrated_listing_share_pct` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Entire home/apt` | `112` | `93.33` | `136.50` | `158.41` | `71.00` | `109` | `44.95` | `74.89` | `2.68` | `96.26` | `4.78` | `4.46` |
| `Private room` | `8` | `6.67` | `93.50` | `104.22` | `49.40` | `8` | `12.50` | `85.58` | `0.00` | `71.43` | `4.65` | `12.50` |

*(Ghi chú kiểm chứng: tại `A02` `Private room`, chỉ có `1/8 = 12.50%` phòng có giá `<= 67.50 EUR`, và `0/8 = 0.00%` nằm trong `low_avail_set`; ở các mốc ngoài `2026-06-23`, `valid_price_count` của Bảng 2 nhận `0` theo `L716`).*

---

## 2. Hàm `print_summary_report` (`L775-L797`)

### Chữ ký & Vai trò (`L775-L797`)
- **Chữ ký:** `print_summary_report(dfs: dict[str, pd.DataFrame], total_area_label: str = DEFAULT_TOTAL) -> None`
- **Vai trò:** Trích xuất các dòng cấp toàn thành phố (`ALL_PORTO`) qua 4 snapshot từ Bảng 1, định dạng thành bảng văn bản trực quan và in ra màn hình terminal. Giúp người kiểm thử hoặc giảng viên chấm vấn đáp có thể kiểm tra nhanh kết quả tính toán 8 KPI mà không cần mở file CSV.
- **Đầu vào:** Từ điển chứa 4 DataFrame kết quả `dfs`, nhãn toàn thành phố `total_area_label`.
- **Đầu ra:** Không có giá trị trả về (`None`), in thông tin ra màn hình dòng lệnh.

### Mã nguồn thực tế (`src/kpi.py:L775-L797`)

```python
775 | def print_summary_report(dfs: dict[str, pd.DataFrame], total_area_label: str = DEFAULT_TOTAL) -> None:
776 |     """In bảng tóm tắt rõ ràng ra console phục vụ kiểm tra nhanh theo đúng 8 KPI."""
777 |     df_t1 = dfs["kpi_by_area_and_snapshot"]
778 | 
779 |     print("\n" + "=" * 115)
780 |     print(f"           BAO CAO TONG HOP BO 8 KPI KINH DOANH CHUAN - AIRBNB ({total_area_label} QUA CAC MOC)")
781 |     print("=" * 115)
782 |     cols_display = [
783 |         "snapshot_date", "active_listings",
784 |         "median_price_eur", "low_price_listing_share_pct",
785 |         "calendar_available_rate_pct", "low_availability_listing_share_pct",
786 |         "high_rating_share_pct", "unrated_listing_share_pct"
787 |     ]
788 |     city_overall = df_t1[df_t1["analysis_area"] == total_area_label]
789 |     if not city_overall.empty:
790 |         print(city_overall[cols_display].to_string(index=False))
791 |     print("=" * 115)
792 |     print("Ghi chu theo quy uoc thong nhat cua nhom:")
793 |     print("  - KPI 1 & KPI 2 (Gia ca): Chi ap dung cho moc chuan; cac moc khac de NaN theo quy uoc.")
794 |     print("  - KPI 3 & KPI 4 (Kha dung): available_rate_pct la ty le ngay mo ban, KHONG phai occupancy rate.")
795 |     print("  - KPI 5 & KPI 6 (Chat luong): high_rating_share_pct tinh theo nguong >= 4.5/5 theo thong nhat cua nhom.")
796 |     print("  - Khong tinh tang truong so luong listing hay gia giua cac snapshot do mau 1.000 listing la co dinh.")
797 |     print("=" * 115 + "\n")
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L775` | Định nghĩa hàm `print_summary_report` với tham số nhãn thành phố mặc định. | Khởi tạo hàm in báo cáo tóm tắt. | Cung cấp công cụ báo cáo nhanh trên terminal. |
| `L777` | Lấy DataFrame Bảng 1 từ từ điển: `df_t1 = dfs["kpi_by_area_and_snapshot"]`. | Biến `df_t1`. | Trích xuất bảng dữ liệu KPI tổng hợp. |
| `L779-L781` | In thanh ngăn cách thẩm mỹ và tiêu đề báo cáo Bộ 8 KPI chuẩn cho Porto qua các mốc. | In văn bản ra console. | Giúp người dùng dễ đọc và nhận biết khối kết quả chính. |
| `L782-L787` | Khai báo danh sách các cột tiêu biểu cần hiển thị: mốc ngày, số phòng, KPI 1 (giá), KPI 2 (tỷ lệ giá thấp), KPI 3 (khả dụng), KPI 4 (khả dụng thấp), KPI 5 (đánh giá cao), KPI 6 (chưa đánh giá). | Biến danh sách `cols_display`. | Chọn lọc các chỉ số cốt lõi nhất để hiển thị vừa vặn chiều ngang của màn hình dòng lệnh. |
| `L788` | Lọc các dòng thuộc cấp toàn thành phố: `city_overall = df_t1[df_t1["analysis_area"] == total_area_label]`. | DataFrame `city_overall` gồm 4 dòng (tương ứng 4 snapshot). | Trích xuất bức tranh tổng thể toàn địa bàn Porto. |
| `L789-L790` | Nếu bảng không rỗng, in nội dung các cột hiển thị bằng lệnh `.to_string(index=False)`. | Bảng dữ liệu định dạng thẳng cột in ra màn hình. | Bỏ cột chỉ mục (index) giúp giao diện báo cáo sạch sẽ, chuyên nghiệp. |
| `L791-L797` | In thanh ngăn cách và 4 dòng ghi chú nghiệp vụ quan trọng về quy ước thống nhất của nhóm (mốc tính giá, ý nghĩa KPI 3, ngưỡng đánh giá cao 4.5/5 và mẫu 1.000 căn hộ cố định). | In các dòng ghi chú nghiệp vụ ra console. | Nhắc nhở người vận hành về các quy ước phân tích đã thống nhất với stakeholder. |

---

## 3. Khối Điểm Khởi Chạy `__main__` (`L800-L811`)

### Chữ ký & Vai trò (`L800-L811`)
- **Chữ ký:** `if __name__ == "__main__":`
- **Vai trò:** Điểm thực thi chính khi chạy tệp kịch bản trực tiếp từ dòng lệnh (`python src/kpi.py`). Khối này phân tích tham số dòng lệnh `--config`, giải quyết đường dẫn tuyệt đối an toàn, nạp cấu hình và kích hoạt toàn bộ quy trình tính toán cùng báo cáo tóm tắt.

### Mã nguồn thực tế (`src/kpi.py:L800-L811`)

```python
800 | if __name__ == "__main__":
801 |     parser = argparse.ArgumentParser(description="Unified 8 Business KPIs Engine")
802 |     parser.add_argument("--config", type=str, default="configs/porto.yaml", help="Duong dan toi file config yaml")
803 |     args = parser.parse_args()
804 | 
805 |     cfg_path = PROJECT_ROOT / args.config if not Path(args.config).is_absolute() else Path(args.config)
806 |     config = load_config(cfg_path)
807 |     city = str(config.get("city", "porto")).strip()
808 |     total_label = str(config.get("kpi", {}).get("total_area_label", f"ALL_{city.upper()}"))
809 | 
810 |     results = run_kpi_pipeline(cfg_path)
811 |     print_summary_report(results, total_area_label=total_label)
```

### Bảng giải thích chi tiết từng dòng (Line-by-Line)

| Dòng | Lệnh làm gì (Tiếng Việt dễ hiểu) | Bảng / Biến thay đổi ra sao | Tại sao phải viết thế? (Bỏ đi thì lỗi gì?) |
|---|---|---|---|
| `L800` | Kiểm tra xem tệp kịch bản có đang được thực thi trực tiếp hay không: `if __name__ == "__main__":`. | Rẽ nhánh thực thi cấp kịch bản. | Ngăn việc tự động chạy pipeline khi module được import từ một file khác (như `run_pipeline.py`). |
| `L801-L803` | Tạo trình phân giải tham số dòng lệnh `argparse.ArgumentParser` và khai báo cờ tùy chọn `--config` (mặc định trỏ về `"configs/porto.yaml"`). | Biến `args` chứa tham số truyền từ terminal. | Cho phép người dùng linh hoạt chỉ định file cấu hình khác nhau khi chạy thử nghiệm mà không cần sửa code. |
| `L805` | Giải quyết đường dẫn cấu hình: nếu đường dẫn truyền vào là tương đối thì ghép với `PROJECT_ROOT`, nếu là tuyệt đối thì giữ nguyên. | Biến `cfg_path` kiểu `Path` chuẩn xác. | Đảm bảo chương trình luôn tìm thấy file cấu hình bất kể terminal đang đứng ở thư mục nào. |
| `L806-L808` | Gọi `load_config(cfg_path)` để lấy tên thành phố và nhãn tổng thể toàn thành phố. | Biến `config`, `city`, `total_label`. | Chuẩn bị thông tin định danh cho báo cáo tóm tắt. |
| `L810` | Kích hoạt toàn bộ pipeline tính toán bằng lệnh `results = run_kpi_pipeline(cfg_path)`. | Thực thi toàn bộ quy trình và lưu 4 DataFrame kết quả vào biến `results`. | Bước xử lý tính toán trung tâm của toàn bộ script. |
| `L811` | Gọi hàm `print_summary_report` để hiển thị kết quả tóm tắt ra màn hình console. | In bảng báo cáo trực quan ra màn hình. | Cung cấp phản hồi trực quan ngay lập tức cho người chạy lệnh. |

---

## 4. Bẫy Vấn Đáp Cho Người Mới Khi Bảo Vệ Đồ Án

1. **Bẫy về kiến trúc sắp xếp dữ liệu (Dòng L734-L736):**
   - **Câu hỏi xoáy:** Tại sao sau khi tạo DataFrame Bảng 1, mã nguồn lại phải tạo cột phụ `area_order` bằng cách map với một từ điển thứ tự rồi mới gọi `.sort_values()`, thay vì chỉ cần sắp xếp theo tên khu vực `analysis_area`?
   - **Đáp án chốt:** Nếu sắp xếp theo bảng chữ cái thông thường, nhãn `ALL_PORTO` sẽ bị đẩy xuống sau các mã khu vực bắt đầu bằng chữ số hoặc chữ A (ví dụ `A01`, `A02`), làm mất đi cấu trúc báo cáo chuẩn mực (cấp thành phố phải nằm trên cùng). Việc dùng từ điển chỉ mục gán thứ tự giúp đảm bảo `ALL_PORTO` luôn đứng đầu tiên trong mỗi mốc snapshot, tiếp theo là thứ tự tự nhiên từ A01 đến A08.

2. **Bẫy về kỹ thuật tối ưu hóa lịch phòng (Dòng L632-L640):**
   - **Câu hỏi xoáy:** Nếu xóa bỏ đoạn tiền tính toán `low_avail_set` ở cấp snapshot mà đưa logic đó vào trong từng vòng lặp khu vực thì chương trình có cho ra kết quả khác không? Tại sao lại phải viết như vậy?
   - **Đáp án chốt:** Kết quả số liệu đầu ra hoàn toàn không thay đổi, nhưng thời gian chạy chương trình sẽ bị kéo dài gấp 8 đến 10 lần. Bảng dữ liệu lịch calendar chứa tới 365.000 dòng mỗi snapshot; việc nhóm dữ liệu `groupby("listing_id")` một lần duy nhất ở cấp thành phố rồi dùng cấu trúc dữ liệu `set` để tra cứu O(1) trong từng khu vực là kỹ thuật tối ưu hóa hiệu năng kinh điển trong xử lý dữ liệu lớn.

3. **Bẫy về quy ước mẫu dữ liệu cố định (Dòng L796):**
   - **Câu hỏi xoáy:** Tại sao trong báo cáo tổng kết, nhóm lại ghi chú "Không tính tăng trưởng số lượng listing hay giá giữa các snapshot"?
   - **Đáp án chốt:** Vì tập dữ liệu kiểm toán của Porto được cung cấp theo mẫu cố định đúng 1.000 căn hộ qua cả 4 mốc thời gian để phục vụ đối sánh đặc tính lịch và chất lượng. Do quy mô mẫu được giữ nguyên nhân tạo, việc tính tỷ lệ tăng trưởng số lượng listing giữa các mốc là vô nghĩa về mặt kinh tế học và sẽ dẫn đến kết luận ngụy biện về quy mô thị trường.
