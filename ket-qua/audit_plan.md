# Kế hoạch kiểm định · Nhóm ChillCungAI

<!-- Phụ trách chính: P1 (Nguyễn Hoài Nam) · Số liệu đầu vào từ `python check_setup.py --data data --counts` (chưa mở box, chưa đọc tọa độ prelabel.json) -->

## 0. Tổng quan số lượng box theo lô (từ `check_setup.py --counts`)

| Batch | Số frame | Car | Cyclist | Pedestrian | Truck | Bus | Tổng box |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| lo1 | 6 | 142 | 69 | 9 | 0 | 0 | 220 |
| lo2 | 6 | 82 | 34 | 14 | 11 | 4 | 145 |
| lo3 | 6 | 138 | 38 | 7 | 0 | 0 | 183 |
| lo4 | 6 | 135 | 30 | 5 | 0 | 0 | 170 |
| lo5 | 6 | 123 | 49 | 10 | 0 | 0 | 182 |
| lo6 | 6 | 128 | 59 | 5 | 0 | 0 | 192 |
| **Cộng** | **36** | **748** | **279** | **50** | **11** | **4** | **1 092** |

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (Lỗi độ cao cả lô `L-Z`):** Có ít nhất 1 lô (trong `lo1`–`lo6`) bị lệch trục Z hệ thống trên class chiếm đa số (`Car`, n ≥ 82 mỗi lô) do sai hiệu chuẩn chiều cao hoặc phép dịch Z, khiến box bay lơ lửng hoặc chìm xuống mặt đường. **Bác bỏ nếu** ở cả 6 lô, trung vị độ lệch đáy box so với mặt đất quanh box (`median((z - h/2) - ctx.ground_z)`) của class `Car` đều nằm trong khoảng `[-0,25; +0,25]` m và tỉ lệ box vi phạm `E2` (|lệch đáy| > 0,3 m) đều < 25%.
- **H2 (Lỗi kích thước cả lô `L-SIZE`):** Có ít nhất 1 lô bị co giãn kích thước hệ thống trên `Car` hoặc `Cyclist` (hoặc `Truck`/`Bus` ở `lo2`), làm các chiều dài/rộng/cao vượt ngoài Bảng 4.3. **Bác bỏ nếu** ở cả 6 lô, tỉ lệ box nằm trong Bảng 4.3 của mỗi class có n ≥ 10 đều ≥ 80% và trung vị kích thước (dài, rộng, cao) lệch < 10% so với trung vị chung của 6 lô (và so với Car chuẩn `4,42 × 1,80 × 1,55` m).
- **H3 (Lỗi lệch vị trí mặt bằng `L-XY`):** Có ít nhất 1 lô bị dịch ngang hệ thống theo trục X/Y giữa tâm box và cụm điểm LiDAR thực tế bên trong box (`ctx.points_in`). **Bác bỏ nếu** ở cả 6 lô, trung vị độ lệch ngang `hypot(dx, dy)` giữa tâm box và tâm điểm LiDAR của các class có n ≥ 10 đều ≤ 0,25 m và chênh lệch trung vị giữa các lô đều < 0,15 m.
- **H4 (Lỗi ngược hướng `L-YAW` trên `Cyclist`):** Có ít nhất 1 lô (đặc biệt các lô nhiều Cyclist như `lo1` có 69 box, `lo6` có 59 box, `lo5` có 49 box) bị ngược hướng yaw hệ thống trên `Cyclist`. **Bác bỏ nếu** ở cả 6 lô, tỉ lệ `Cyclist` có yaw lệch > 135° so với `Car` gần nhất trong bán kính 8 m (`ctx.neighbors`) đều < 30% **hoặc** khi mở xem ảnh camera ít nhất 2 box nghi ngờ ở lô bị cảnh báo thì đầu xe thực tế vẫn đúng chiều mũi tên box.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
| --- | --- | --- | --- |
| Trung vị đáy box (`z − h/2`) và `median((z − h/2) − ctx.ground_z)` | Car, Cyclist, Pedestrian, Truck, Bus (n ≥ 10; n < 10 chỉ ghi chú) | Đáy tham chiếu trong README (`Car −1,74`, `Truck −1,65`, `Bus −1,73`, `Cyclist −1,56`, `Pedestrian −1,46` m), `ctx.ground_z` và 5 lô còn lại | `|median_dz| > 0,25 m` hoặc tỉ lệ lỗi `E2` > 30% và cao hơn rõ rệt các lô khác |
| Trung vị dài, rộng, cao và tỉ lệ box trong Bảng 4.3 | Tất cả class (ưu tiên n ≥ 10) | Bảng 4.3 (README), Car chuẩn `4,42 × 1,80 × 1,55 m` và trung vị 5 lô còn lại | Tỉ lệ ngoài Bảng 4.3 > 25% hoặc trung vị lệch > 12% so với nhóm lô còn lại |
| Độ lệch tâm box vs tâm điểm LiDAR (`ctx.points_in`: `dx`, `dy`, `hypot(dx, dy)`) | Tất cả class (box có đủ điểm LiDAR) | 0,3 m (ngưỡng `E7`) và 5 lô còn lại | `median_dxy > 0,25 m` (hoặc `|median_dx| / |median_dy| > 0,20 m` cùng chiều) và vượt rõ các lô khác |
| Tỉ lệ `Cyclist` quay ngược (lệch yaw > 135° vs `Car` gần nhất trong 8 m) | Cyclist | `ctx.neighbors` và 5 lô còn lại (bắt buộc xác nhận bằng ảnh camera ≥ 2 box) | Tỉ lệ ngược hướng ≥ 35% (khi có ≥ 5 cặp lân cận) và cao hơn rõ các lô khác |
| Tỉ lệ box bị cảnh báo theo từng mã `E1–E8` | Tất cả class | Phân bố tỉ lệ mã E của 6 lô | Một mã E tập trung bất thường (> 30% trong 1 class) ở 1 lô so với nền chung |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 4 | 2 | 2 | 8 |
| lo3 | 0 | 3 | 2 | 1 | 6 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | **0** | **19** | **12** | **9** | **40** |

*Lý do phân bổ:* `lo2` có đủ cả 5 class (gồm 11 `Truck` và 4 `Bus` không có ở lô khác) nên dành 8 lượt; `lo1` (220 box, nhiều `Car` & `Cyclist` nhất) và `lo6` (192 box, 59 `Cyclist`) dành 7 lượt; các lô còn lại (`lo3`, `lo4`, `lo5`) dành 6 lượt.

Cách rút box:
- **Lô bị script cảnh báo:** Vòng 2 mở tối đa 3 box bị cảnh báo lệch rõ nhất (thuộc các frame khác nhau, trong bán kính 50 m) để xác nhận bằng góc nhìn bên và ảnh camera. Vòng 3 mở ít nhất 2 box **khác** với Vòng 2 sau khi chạy `fix_lot.py` để xác minh phép sửa.
- **Lô không bị script cảnh báo:** Vòng 2 mở ngẫu nhiên 2 box (chọn bằng seed `ChillCungAI`) + 1 box có chỉ số sát ngưỡng nhất (nếu cần) để tránh bỏ sót lỗi script không bắt được (như `L-YAW`, `E4`, `E6`).
- **Lượt dự phòng (9 lượt):** Chỉ dùng khi bằng chứng Vòng 2 mơ hồ, cần kiểm thêm class ít box (`Truck`/`Bus` ở `lo2`), hoặc phải xác minh lại sau khi hoàn tác/đổi tham số sửa. Mọi lần mở đều ghi `opened=Y` và mã vai `P1`–`P4` trong `audit_log.csv`.

## 4. Khi nào dừng, khi nào kết luận

- **Khi script cảnh báo một batch:** Mở tối đa **3 box** ở Vòng 2, xem góc nhìn bên (kiểm tra `L-Z`, `L-SIZE`) và ảnh camera (kiểm tra `L-YAW`, `L-XY`, `E4`, `E6`) để xác nhận trước khi sửa cả batch. Nếu cả 2–3 box đầu đã đồng nhất cùng một chiều lệch khớp với số liệu script thì **dừng mở thêm** và chuyển sang sửa cả lô.
- **Coi batch không có lỗi hàng loạt (`L-NONE`) khi:** Không có chỉ số nào của class đủ mẫu (n ≥ 10) vượt ngưỡng cảnh báo so với 5 lô còn lại và mở kiểm ngẫu nhiên 2–3 box không thấy cùng một lỗi lặp lại (chỉ có lỗi lẻ E5/E6 hoặc 0 lỗi). Dừng mở thêm để tiết kiệm ngân sách.
- **Kết luận là lỗi hàng loạt (`L-Z`, `L-SIZE`, `L-XY`, `L-YAW`, `L-OTHER`) khi:** Script cho thấy độ lệch hệ thống trên cả một class đủ mẫu (vượt ngưỡng ở Mục 2 và tách biệt rõ với các lô khác) **và** mở xem thực tế ≥ 2–3 box trên CVAT (góc nhìn bên/camera) xác nhận cùng một kiểu lỗi cùng chiều.
- **Dừng sửa / hoàn tác khi:** Chạy lại `batch_checks.py --fixed ket-qua` thấy chỉ số xấu đi hoặc Vòng 3 mở ≥ 2 box khác thấy bị lệch ngược lại; khi đó hoàn tác bản sửa và giữ lô ở **Hold** nếu chưa đủ bằng chứng.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 15:25: nâng ngưỡng số mẫu tối thiểu một class `MIN_N` từ `10` lên `20` và ngưỡng `L-Z` (`BASE_TOL`) từ `0,25 m` lên `0,30 m` trong `src/batch_checks.py` vì các class nhỏ (`Pedestrian` 5–10 box, `Truck` 11 box) và dao động mặt đường tự nhiên (`0,03–0,21 m`) gây cảnh báo nhầm khi dùng ngưỡng cũ.
- thay đổi 15:35: đổi cách đo `L-XY` từ độ lệch tâm điểm LiDAR thô sang dò lưới dịch ngang (`±0,8 m`, bước `0,1 m`) tối ưu số điểm LiDAR trong box (yêu cầu dịch `≥ 0,25 m`, tăng `≥ 25%` điểm và `≥ 2` class đồng hướng) vì LiDAR chỉ nhìn thấy mặt gần nên tâm điểm Car tự nhiên luôn lệch `0,9–1,2 m`, và box bị co nhỏ ở `lo4` cũng tạo lệch giả nếu chỉ xét 1 class.
- thay đổi 15:45: nâng ngưỡng `batch_rule_yaw_cyclist` lên tỉ lệ ngược `≥ 60%` với `≥ 8` cặp (bỏ cặp vuông góc) và bắt buộc xác nhận bằng camera vì mẫu cặp `Cyclist–Car` nhỏ và dễ lẫn box ma bụi cây.
- thay đổi 16:40: điều chỉnh phân bổ lượt soi thực tế giữa các lô (`lo1: 4`, `lo2: 4`, `lo3: 8`, `lo4: 4`, `lo5: 5`, `lo6: 10`; tổng **`35/40`** lượt, tiết kiệm 5 lượt dự phòng) vì cần mở thêm camera cho `lo3` (phát hiện 3 box ma bụi cây lẫn trong tín hiệu `L-YAW`) và kiểm kỹ view bên trên `lo6` (P4 + P1 + P2 xác minh Vòng 3).
- thay đổi 17:05: bổ sung điều kiện phụ `base_minus_diem_thap` (đáy box trừ điểm LiDAR thấp nhất **bên trong** box > `0,15 m`) vào `batch_rule_base` vì `lo1` sau sửa `L-XY` phát sinh cảnh báo nhầm `L-Z` trên riêng `Cyclist` (`+0,314 m` so với vòng ngoài lòng đường, nhưng `-0,048 m` so với điểm bánh xe bên trong box do xe đi trên vỉa hè).
