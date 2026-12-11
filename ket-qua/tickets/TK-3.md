# TK-3 · Lô lo1 bị lệch vị trí mặt bằng XY đồng loạt trên cả 3 class (dx ≈ -0,4 m, dy ≈ +0,4 m)

<!-- Phụ trách: P4 & P3 (P3 chủ trì T5 & xác minh Vòng 3 lo1, P4/P2 đối chiếu sau T4) -->

- **Mã:** TK-3
- **Batch:** lo1
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-XY (gây 92 cờ E7 trên toàn lô)
- **Hiện tượng:** Toàn bộ các class trong `lo1` (220 box: 142 `Car`, 69 `Cyclist`, 9 `Pedestrian`) đều bị dịch ngang cùng một vector so với cụm điểm LiDAR: phép dò lưới tối ưu cho `Car` `(-0,4; +0,3) m` (+46% điểm trong box), `Cyclist` `(-0,4; +0,4) m` (+71% điểm), `Pedestrian` `(-0,5; +0,4) m` (+244% điểm), trong khi 5 lô còn lại độ tăng điểm đều ≈ `0%` (`0,0–0,01`).
- **Bằng chứng:** `ket-qua/batch_report.json` (mục `lo1`, `rule = batch_rule_xy`, `de_xuat_dx_dy = [-0,4, 0,4]`), `ket-qua/flags.csv` (92 cờ `E7`: 58 `Cyclist`, 27 `Car`, 7 `Pedestrian`; kéo theo 18 cờ `E6` do box trượt khỏi cụm điểm). `[CẬP NHẬT SAU T4: ghi dòng audit_log.csv khi P2 mở Vòng 2 và P3 mở xác minh Vòng 3 trên CVAT]`.
- **Ví dụ:** `s01f29:p6` (`Car`, E7), `s01f59:p7` (`Car`, E2+E7), `s03f49:p5` (`Car`, E2+E7), `s01f29:p1` (`Cyclist`, E7), `s01f59:p3` (`Cyclist`, E2+E7), `s03f21:p5` (`Cyclist`, E2+E7).
- **Tác động:** Ảnh hưởng toàn bộ 220 box của `lo1` (lô lớn nhất trong 6 lô). Độ lệch ngang `hypot(-0,4; 0,4) ≈ 0,57 m` vượt xa ngưỡng tâm 3D `0,3 m` (`E7`), đặc biệt làm các box nhỏ như `Cyclist` và `Pedestrian` trượt gần như hoàn toàn khỏi vật thể (IoU BEV sụt giảm nặng).
- **Đề nghị:** Đội model/pipeline rà soát lại bước biến đổi tọa độ mặt bằng (extrinsic / offset XY) của `lo1` trước khi xuất pre-label, và tích hợp bước kiểm tra độ khớp cụm điểm LiDAR đa class như `batch_rule_xy`.
- **Đã làm:** `[CẬP NHẬT SAU T4: ghi lệnh fix_lot.py --dx ... --dy ... tạo ket-qua/lo1_fixed.json, mức tăng điểm/số cờ E7 sau sửa trong batch_report_sau_sua.json, và ≥ 2 box khác mà P3 đã xác minh lại ở Vòng 3]`.
