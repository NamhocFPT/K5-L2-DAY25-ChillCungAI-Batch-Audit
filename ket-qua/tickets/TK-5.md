# TK-5 · Lỗi cố hữu của model: Pedestrian lệch đáy/kích thước tản mạn (lo5) và box ma E6 ở vùng xa (≥ 15 m, nền 6 lô)

<!-- Phụ trách: P3 (trực tiếp phụ trách Vòng 1 lo5 & chủ trì T5) -->

- **Mã:** TK-5
- **Batch:** `lo5` (và lỗi nền `E6` xuất hiện xuyên suốt `lo1`, `lo3`, `lo4`, `lo6` + frame T1 `s01f01`)
- **Mức:** `chinh` (đáng kể — lỗi tự nhiên của model, không cấu thành lỗi cả lô `L-NONE`)
- **Trạng thái:** mở (chuyển đội model xử lý ở vòng huấn luyện/lọc ngưỡng kế tiếp)
- **Kiểu:** `E2`, `E3`, `E6` (lỗi lẻ của model)
- **Hiện tượng:** Dù `lo5` không mắc lỗi cả lô (`Car` `base_minus_ground = +0,143 m`, `69%` trong Bảng 4.3; `Cyclist` `+0,026 m`, `94%` trong bảng), PointPillars vẫn bộc lộ 2 điểm yếu cố hữu trên dữ liệu nền: (1) trên `Pedestrian` ở `lo5` (`n = 10`), trung vị đáy lệch `+0,494 m` nhưng tản mạn từ `-0,45 m` đến `+1,06 m` và **`80%` box ngoài Bảng 4.3** (trung vị dài `0,982 m` > ngưỡng `0,9 m`; 7 cờ `E2`, 3 cờ `E3`, 5 cờ `E7`); (2) box ma `E6` (< 5 điểm LiDAR) tập trung mạnh ở vùng xa — phân tích 4 lô có tọa độ (`lo1`, `lo3`, `lo4`, `lo6`) cho thấy **`36/39` cờ `E6` (92,3%) nằm ở cự ly `≥ 15 m`** (`18` ở `15–30 m`, `18` ở `30–50 m`, chỉ `3` ở `< 15 m`), tương đồng với `lo5` (`10` cờ `E6` trên `Car`, `ti_le_E6 = 0,055`) và T1 `s01f01` (`3` box ma đều có `pp_score ≤ 0,552`, trong đó `p24` ở xa `29,6 m`, `score = 0,327`).
- **Bằng chứng:** `ket-qua/batch_report.json` & `batch_report_sau_sua.json` (`lo5`: `base_minus_ground_pedestrian = 0,494`, `ti_le_trong_bang_pedestrian = 0,20`, `ngoai_bang_pedestrian = ["l"]`, `ti_le_E6 = 0,055` cao nhất 6 lô sau sửa); `ket-qua/script_note.md` (Mục 2 ghi nhận độ lệch `Pedestrian` lo5 tản mạn `-0,45..+1,06 m`); `ket-qua/flags.csv` (15 cờ trên 7/10 `Pedestrian` và 10 cờ `E6` trên `Car` ở `lo5`); `ket-qua/prelabel_report.md` (T1 `s01f01`: 3 box ma `pp_score ≤ 0,552`).
- **Ví dụ:**
  - `lo5` `Pedestrian`: `s01f18`, `p21` (`E2+E3+E7`); `s02f33`, `p4` (`E2+E3+E7`); `s05f19`, `p7` (`E2+E3+E7`)
  - `lo5` `Car` nghi `E6`: `s01f18`, `p9` (`E2+E6+E7`); `s02f33`, `p3` (`E2+E6+E7`); `s04f13`, `p7` (`E6`); `s04f58`, `p12` (`E6`)
  - Đối chứng T1 `s01f01`: `p24` (`pp_id=23`, `Car`, `score=0,327`, `29,6 m`, box ma) và `p20` (`pp_id=19`, `score=0,467`, `0,4 m` trên thân ego)
- **Tác động:** Không làm lô `lo5` bị hỏng toàn lô (nếu áp dịch toàn lô sẽ phá hỏng 123 `Car` và 49 `Cyclist` đang đúng), nhưng gây công xóa/sửa lẻ lặp đi lặp lại trên mọi lô (`0,3` công/box xóa, `0,5` công/box sửa) và làm giảm độ tin cậy nhận dạng người đi bộ (`Pedestrian`).
- **Đề nghị:** Đội model (1) tăng ngưỡng cắt `pp_score` theo khoảng cách (hoặc lọc hậu xử lý bỏ box có `pp_score < 0,45` và `< 5` điểm LiDAR ở `≥ 15 m`, cùng bộ lọc vùng thân xe ego `< 1,5 m`); (2) tinh chỉnh anchor chiều dài (`0,3–0,9 m`) và ước lượng cao độ Z trên vỉa hè cho class `Pedestrian`.
- **Đã làm:** Giữ nguyên pre-label gốc cho `lo5` (`L-NONE`, không chạy `fix_lot.py` toàn lô để tránh làm hỏng `Car`/`Cyclist`); 5 box mở Vòng 2 (P4) đều `OK` và QC T6 đạt **`9/9 OK`** → **Release**. Toàn bộ lỗi nền đã đưa vào báo cáo lỗi model `ket-qua/model_defect_report.md` để đội model xử lý ở vòng huấn luyện/lọc ngưỡng kế tiếp.
