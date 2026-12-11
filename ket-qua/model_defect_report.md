# Báo cáo lỗi model · Nhóm ChillCungAI

<!-- Phụ trách chính: P3 · Bản nháp có số liệu thật từ batch_report.json, flags.csv, script_note.md và audit_plan.md.
     Các chỗ [CẬP NHẬT ...] cần điền sau khi có data/ (chạy local/p3_distance_stats.py), sau khi hoàn tất T4 (CVAT + fix_lot.py) và đối chiếu số liệu Day 24 của nhóm. -->

## 1. Tóm tắt

Trên 6 lô pre-label (36 frame, 1 092 box; `flags.csv` ghi nhận 783 cờ trên 577 box trong bán kính 50 m), script `src/batch_checks.py` phát hiện **4 lô nghi ngờ/bị lỗi cả lô** và **2 lô không có lỗi cả lô**:
- **`lo1` (`L-XY`):** Lệch vị trí mặt bằng đồng loạt trên cả 3 class (`Car`, `Cyclist`, `Pedestrian`) với phép dịch tối ưu quanh `dx ≈ -0,4 m, dy ≈ +0,4 m`, giúp tăng số điểm LiDAR trong box lần lượt +46%, +71%, +244% (5 lô còn lại ≈ 0%); phát sinh 92 cờ `E7`.
- **`lo4` (`L-SIZE`):** Class `Car` bị co nhỏ toàn bộ với trung vị `3,54 × 1,49 × 1,27 m` (0% nằm trong Bảng 4.3; 5 lô còn lại trung vị 51–69%), phát sinh 48 cờ `E3` trên `Car` (tỉ lệ so với các lô khác ≈ 0,85–0,88).
- **`lo6` (`L-Z`):** Box bay cao hơn mặt đất cục bộ đồng loạt trên `Car` (`+0,518 m`, n = 117) và `Cyclist` (`+0,555 m`, n = 56), so với trung vị 5 lô khác chỉ `+0,079 m` và `+0,116 m`; phát sinh 135 cờ `E2` (cao nhất 6 lô).
- **`lo3` (`L-YAW` — dấu hiệu cần xác minh camera):** 7/10 = 70% cặp `Cyclist–Car` trong 8 m bị ngược chiều > 135° (trung vị 5 lô khác 27%). Do mẫu nhỏ (10 cặp), cần xác nhận bằng ảnh camera ≥ 2 box ở T4 trước khi xoay cả class.
- **`lo2` và `lo5` (`L-NONE`):** Không có lỗi lặp trên class đủ mẫu (n ≥ 20). Riêng `lo5` có lỗi lẻ của model trên `Pedestrian` (n = 10, đáy lệch `+0,494 m` nhưng tản mạn từ `-0,45` đến `+1,06 m`, 80% ngoài Bảng 4.3) và `E6` box ma ở `Car` (10 cờ); `lo2` thiếu thuộc tính `pp_id`/`pp_score`/`warn`, có `Truck` (11) và `Bus` (4), `Car` dài hơn (`4,39 m`), dấu hiệu khác pipeline/model.
- **Đã sửa ở T4:** `[CẬP NHẬT SAU T4: ghi rõ các tệp lo<n>_fixed.json đã tạo, tham số đã áp dụng từ fix_log.csv và mức giảm cờ/độ lệch từ batch_report_sau_sua.json]`.

## 2. Lỗi theo class × khoảng cách × batch

> **Lưu ý cho P3:** Hiện máy chưa giải nén thư mục `data/`, nên các cột `< 15 m | 15–30 m | 30–50 m` chưa có tọa độ `(x, y)` để chia khoảng cách. Chạy `python local/p3_distance_stats.py --data data` trên máy có `data/` (máy chung P2) để sinh tự động đúng bảng dưới đây với số liệu chính xác theo khoảng cách rồi thay vào cột `[…]`. Các cột tổng cờ bên phải là số liệu thật đã trích từ `ket-qua/flags.csv` và `ket-qua/audit_plan.md`.

| Batch | Class | Tổng box (`audit_plan.md`) | Cờ `flags.csv` (E2 / E3 / E6 / E7) | < 15 m | 15–30 m | 30–50 m | Nguồn số |
| --- | --- | ---: | --- | ---: | ---: | ---: | --- |
| lo1 | Car | 142 | 90 cờ (50 / 1 / 12 / 27) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo1/prelabel.json` |
| lo1 | Cyclist | 69 | 97 cờ (35 / 0 / 4 / 58) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo1/prelabel.json` |
| lo1 | Pedestrian | 9 | 15 cờ (5 / 1 / 2 / 7) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo1/prelabel.json` |
| lo2 | Car | 82 | 10 cờ (7 / 1 / 0 / 2) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo2/prelabel.json` |
| lo2 | Cyclist | 34 | 16 cờ (5 / 8 / 0 / 3) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo2/prelabel.json` |
| lo2 | Pedestrian | 14 | 8 cờ (2 / 0 / 1 / 5) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo2/prelabel.json` |
| lo2 | Truck | 11 | 1 cờ (1 / 0 / 0 / 0) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo2/prelabel.json` |
| lo2 | Bus | 4 | 1 cờ (0 / 1 / 0 / 0) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo2/prelabel.json` |
| lo3 | Car | 138 | 52 cờ (30 / 1 / 4 / 17) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo3/prelabel.json` |
| lo3 | Cyclist | 38 | 27 cờ (15 / 0 / 0 / 12) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo3/prelabel.json` |
| lo3 | Pedestrian | 7 | 7 cờ (2 / 1 / 0 / 4) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo3/prelabel.json` |
| lo4 | Car | 135 | 129 cờ (36 / 48 / 9 / 36) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo4/prelabel.json` |
| lo4 | Cyclist | 30 | 22 cờ (14 / 0 / 0 / 8) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo4/prelabel.json` |
| lo4 | Pedestrian | 5 | 7 cờ (2 / 1 / 0 / 4) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo4/prelabel.json` |
| lo5 | Car | 123 | 62 cờ (36 / 0 / 10 / 16) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo5/prelabel.json` |
| lo5 | Cyclist | 49 | 34 cờ (18 / 0 / 0 / 16) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo5/prelabel.json` |
| lo5 | Pedestrian | 10 | 15 cờ (7 / 3 / 0 / 5) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo5/prelabel.json` |
| lo6 | Car | 128 | 119 cờ (91 / 0 / 8 / 20) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo6/prelabel.json` |
| lo6 | Cyclist | 59 | 66 cờ (40 / 0 / 0 / 26) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo6/prelabel.json` |
| lo6 | Pedestrian | 5 | 5 cờ (4 / 0 / 0 / 1) | `[cập nhật]` | `[cập nhật]` | `[cập nhật]` | `flags.csv` + `data/lo6/prelabel.json` |

*Ghi chú quy luật lỗi nền (xuyên suốt các lô không cài lỗi):*
- **`E2` nền (đáy box lệch mặt đất > 0,3 m):** Xuất hiện ở mọi lô của PointPillars (`lo3`: 47 cờ, `lo5`: 61 cờ — tỉ lệ `ti_le_E2 ≈ 0,306–0,335`), do mặt đường nghiêng/vỉa hè và sai số ước lượng Z tự nhiên của model; tuy nhiên ở `lo6` tăng vọt lên 135 cờ với độ lệch đồng chiều `+0,52..+0,56 m`.
- **`E6` box ma (< 5 điểm LiDAR trong box):** Rải rác ở mọi lô (`lo1`: 18, `lo5`: 10, `lo4`: 9, `lo6`: 8, `lo3`: 4, `lo2`: 1), tập trung mạnh ở `Car` và thường tăng ở khoảng cách xa `30–50 m` hoặc bị che khuất (cần xác nhận bằng bảng khoảng cách sau khi chạy `p3_distance_stats.py`).
- **`Pedestrian` và `Cyclist`:** Dễ bị `E7` (lệch tâm/ít điểm trong box) và `E2` (đi trên vỉa hè cao hơn mặt đường) hơn `Car`.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (`nhãn` / `model` / `cảm biến` / `quy trình`) | Bằng chứng |
| --- | --- | --- |
| lo1 | `quy trình` (hoặc `cảm biến` — kiểm lại trên CVAT ở T4) | Cả 3 class (`Car`, `Cyclist`, `Pedestrian`) cùng dịch một vector gần như giống hệt `(-0,4; +0,3..+0,4) m`, tăng số điểm trong box +46% / +71% / +244%, trong khi 5 lô còn lại ≈ 0%. Lệch tịnh tiến đồng nhất mọi class là dấu hiệu sai bước chuyển hệ tọa độ / ngoại tham khi xuất hoặc đẩy pre-label (`quy trình` / `cảm biến`), không phải lỗi nhận dạng từng vật thể. |
| lo2 | `quy trình` (nếu khác nguồn/pipeline) / `model` (lỗi lẻ) | Không có lỗi cả lô (`L-NONE`, `ti_le_E2 = 0,132`, `ti_le_E6 = 0,009`, `ti_le_E7 = 0,088` đều thấp nhất 6 lô). Tuy nhiên `lo2` không có `pp_id`/`pp_score`/`warn`, trung vị `Car` dài `4,386 m` (so với `4,0–4,1 m` ở các lô khác) và là lô duy nhất có `Truck` (11), `Bus` (4) → khả năng xuất từ nhánh model/quy trình khác (`quy trình`). `[Cập nhật sau khi mở CVAT Vòng 2/3]`. |
| lo3 | `quy trình` (hoặc `model` — xác nhận sau camera T4) | `batch_rule_yaw_cyclist` ghi nhận 7/10 = 70% `Cyclist` quay ngược (> 135°) so với `Car` gần nhất trong 8 m (trung vị 5 lô khác 27%), trong khi `Car` PCA bình thường (`~12°`). Nếu camera T4 xác nhận `Cyclist` bị lật 180° có hệ thống trong khi `Car` đúng chiều, nguyên nhân là sai quy ước góc yaw theo class ở bước hậu xử lý/chuyển đổi định dạng (`quy trình`) hoặc head dự đoán yaw riêng class `Cyclist` (`model`). `[Cập nhật sau khi P3 mở camera Vòng 2]`. |
| lo4 | `quy trình` | Chỉ riêng class `Car` bị co nhỏ đồng loạt cả 3 chiều (`3,54 × 1,49 × 1,27 m`, 0% trong Bảng 4.3, 48 cờ `E3`), trong khi `Cyclist` vẫn bình thường (`1,901 × 0,684 × 1,769 m`, 97% trong Bảng 4.3). Tỉ lệ co đồng đều ≈ 0,85–0,88× so với 5 lô khác trên đúng một class cho thấy sai hệ số scale / kích thước anchor của class `Car` trong bước xuất pre-label (`quy trình`). |
| lo5 | `model` | Không có lỗi cả lô (`L-NONE`: `Car` đáy − đất `+0,143 m`, 69% trong bảng; `Cyclist` `+0,026 m`, 94% trong bảng). Các bất thường là lỗi lẻ đặc trưng của PointPillars: `Pedestrian` (n = 10) lệch đáy tản mạn từ `-0,45` đến `+1,06 m` (không có 1 phép dịch chung), 80% chiều dài ngoài Bảng 4.3 (`0,982 m`), và 10 box `Car` bị cờ `E6` (< 5 điểm). |
| lo6 | `quy trình` (hoặc `cảm biến`) | Cả `Car` (`+0,518 m`, n = 117) và `Cyclist` (`+0,555 m`, n = 56) cùng bay cao hơn mặt đất cục bộ ≈ `+0,52..+0,56 m` (5 lô khác chỉ `+0,03..+0,21 m`), gây 135 cờ `E2` (91 Car, 40 Cyclist, 4 Pedestrian). Dịch trục Z đồng loạt trên mọi class là lỗi lệch cao độ chuẩn mặt đất / offset Z ở khâu tiền-hậu xử lý (`quy trình`) hoặc hiệu chuẩn độ cao cảm biến (`cảm biến`). |

## 4. So với Day 24

- **Khác biệt bản chất giữa lỗi người gán (Day 24) và lỗi model/pre-label (Day 25):**
  - Ở Day 24 (sửa/vẽ tay từng box), lỗi chủ yếu mang tính **cục bộ, không đồng hướng** giữa các annotator (mỗi người ước lượng đáy, biên dài/rộng hoặc hướng đầu xe khi bị che khác nhau trên từng box).
  - Ở Day 25 (pre-label hàng loạt từ PointPillars), ngoài các lỗi lẻ cố hữu của model (box ma `E6` ở vùng thưa điểm, lệch Z cục bộ ở vỉa hè, kích thước `Pedestrian` kém ổn định), rủi ro lớn nhất là **lỗi hệ thống cả lô** (`L-Z`, `L-SIZE`, `L-XY`, `L-YAW`) lặp lại cùng chiều trên hàng trăm box — gây hư hại nặng nếu Release thẳng nhưng lại có thể sửa nhanh bằng một phép biến đổi toàn lô (`fix_lot.py`) sau khi xác minh bằng vài box.
- **Đối chiếu ít nhất 2 điểm yếu của nhóm ở Day 24** *(P3 điền số liệu thật từ báo cáo Day 24 của nhóm ChillCungAI trước khi khóa `lock-d25`)*:
  1. **Điểm yếu 1 ở Day 24 (`[Tên lỗi / mã E, ví dụ: E2 lệch đáy hoặc E1 ngược hướng ở vật bị che]`):** Ở Day 24 nhóm gặp `[số liệu cụ thể Day 24]`. Sang Day 25, lỗi tương ứng trên pre-label biểu hiện như thế nào (`[đối chiếu số liệu Day 25, ví dụ: E2 nền 30–33% ở lo3/lo5 và đột biến 135 cờ ở lo6; hoặc E1 Cyclist 70% ở lo3]`) và nhóm đã đổi cách kiểm (đo bằng `ctx.ground_z` cục bộ, bắt buộc xem view bên & camera trước khi sửa).
  2. **Điểm yếu 2 ở Day 24 (`[Tên lỗi / mã E thứ hai, ví dụ: E3 kích thước hoặc E5/E6 bỏ sót/box ma ở > 30 m]`):** Ở Day 24 nhóm gặp `[số liệu cụ thể Day 24]`. Sang Day 25, pre-label vẫn lặp lại/khác biệt ở điểm `[đối chiếu số liệu Day 25, ví dụ: Car lo4 co nhỏ 0% trong Bảng 4.3; E6 xuất hiện 10–18 box/lô ở lo1/lo5]` → cần giữ bước kiểm tra QC có chọn lọc thay vì tin tuyệt đối `pp_score`.

## 5. Chưa xem

- **Box ngoài bán kính 50 m:** Cả `batch_checks.py` và QC đều chỉ xét box trong `MAX_RANGE = 50 m`; chất lượng pre-label ở cự ly > 50 m chưa được đo vì ngoài phạm vi đánh giá của bài.
- **Các mã lỗi script không đo được (`E4` sai class, `E5` thiếu box, `E8` đánh dấu `occluded` sai):** `batch_checks.py` chỉ phát cờ `E2`, `E3`, `E6`, `E7`. Những lỗi này chỉ được kiểm trên tập mẫu mở ở T4 (≤ 40 box) và mẫu QC ở T6 (≥ 60 box), nên không đảm bảo bao phủ hết 1 092 box.
- **Lật 180° đồng loạt ở class `Car`:** `batch_rule_yaw_axis` dùng PCA chỉ đo được trục chính (bắt được xoay ~90°, không phân biệt đầu–đuôi), còn so với `Car` lân cận cũng không phát hiện được nếu toàn bộ `Car` cùng lật. Nhóm bù bằng cách mở kiểm ≥ 1–2 `Car` có ảnh camera rõ ở từng lô, nhưng không kiểm toàn bộ các frame.
- **Các class quá ít mẫu (`Pedestrian` 5–14 box/lô, `Truck` 11 box và `Bus` 4 box chỉ có ở `lo2`):** Đều dưới ngưỡng `MIN_N = 20` nên script không thể kết luận lỗi cả lô một cách có ý nghĩa thống kê; mới chỉ theo dõi qua cờ từng box và QC.
- **Khác biệt nguồn dữ liệu ở `lo2`:** `lo2` thiếu `pp_id`, `pp_score`, `warn` nên không phân tích được tương quan lỗi theo độ tin cậy `pp_score` như các lô khác, và việc so sánh chéo với 5 lô còn lại ở `lo2` có độ tin cậy thấp hơn.
- **Tất cả frame/box chưa được mở trong ngân sách 40 lượt:** Vì giới hạn ngân sách 40 lượt soi ở T4, nhóm ưu tiên mở các box đại diện ở các frame khác nhau cho 4 lô có cờ và mẫu kiểm chéo ở `lo2`/`lo5`; các lỗi lẻ nằm ở những box không nằm trong mẫu T4 và mẫu QC T6 có thể chưa được phát hiện.
