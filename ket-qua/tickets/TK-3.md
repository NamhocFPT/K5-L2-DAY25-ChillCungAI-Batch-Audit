# TK-3 · Lỗi lệch vị trí mặt bằng hệ thống (L-XY) toàn lô lo1 (dx = -0,35 m, dy = +0,35 m)

<!-- Phụ trách: P3 & P4 (P3 chủ trì T5 & xác minh Vòng 3 lo1, số liệu đồng bộ từ audit_log.csv, fix_log.csv, batch_report_sau_sua.json) -->

- **Mã:** TK-3
- **Batch:** `lo1`
- **Mức:** `nang` (nặng)
- **Trạng thái:** đã sửa hàng loạt & xác minh xong (Release)
- **Kiểu:** `L-XY` (`E7` lặp đồng loạt cả 3 class)
- **Hiện tượng:** Toàn bộ **220 box** của `lo1` (`142 Car`, `69 Cyclist`, `9 Pedestrian`) bị lệch vị trí ngang theo cùng một vector so với cụm điểm LiDAR: lưới dò tối ưu cho `Car (-0,4; +0,3)` (+46% điểm), `Cyclist (-0,4; +0,4)` (+71% điểm), `Pedestrian (-0,5; +0,4)` (+244% điểm), trong khi 5 lô còn lại độ tăng điểm đều ≈ `0%`. Lỗi gây ra **`92` cờ `E7`** (58 `Cyclist`, 27 `Car`, 7 `Pedestrian`) và phủ đều cả 3 dải khoảng cách (`Car`: `52% < 15 m | 49% 15–30 m | 51% 30–50 m`; `Cyclist`: `100% | 91% | 96%`).
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_xy`, `lo1`: `de_xuat_dx_dy = [-0,4, 0,4]`); `ket-qua/audit_log.csv` (dòng 2–4, `pass=1, reviewer=P1` xác nhận 3 box `E7` lệch đồng chiều và dòng 35, `pass=2, reviewer=P2` xác minh sau sửa trên `s04f15:p1` `pp_id=64` đạt `OK`); `ket-qua/fix_log.csv` (dòng `lo1`, `dx=-0,35; dy=0,35`); `ket-qua/batch_report_sau_sua.json` (`lo1`: `L-NONE`, `base_minus_diem_thap_cyclist = -0,048 m`) và `ket-qua/qc.csv` (`14/14 OK`).
- **Ví dụ:**
  - `s01f29`, `p1` (`Cyclist`, `pp_id=252`, `score=0,3142`): lệch ngang `~0,35 m`; sau dịch `(-0,35; +0,35)` số điểm LiDAR trong box tăng **`61 → 115`** (+88,5%)
  - `s01f29`, `p4` (`Car`, `pp_id=727`, `score=0,2175`): box trượt hoàn toàn khỏi cụm điểm xe; sau dịch tăng **`0 → 29`** điểm LiDAR
  - `s01f29`, `p6` (`Car`, `pp_id=313`, `score=0,1736`): lệch cùng chiều, sau dịch tăng **`8 → 10`** điểm
- **Tác động:** Ảnh hưởng toàn bộ **220 box** (lô đông box nhất trong 6 lô). Độ lệch `hypot(-0,35; 0,35) ≈ 0,495 m` vượt xa ngưỡng tâm 3D `0,3 m` (`E7`), khiến các vật nhỏ như `Cyclist` (69 box) và `Pedestrian` (9 box) trượt gần như hoàn toàn khỏi vật thể thật và làm rớt IoU BEV xuống dưới `0,5`.
- **Đề nghị:** Đội model / quy trình rà soát phép biến đổi tọa độ mặt bằng (extrinsic / offset XY) của khâu xuất pre-label `lo1`, đồng thời đưa quy tắc tối ưu độ phủ điểm LiDAR đa class (`batch_rule_xy`) vào bước kiểm tra tự động trước khi bàn giao.
- **Đã làm:** Nhóm đã áp dụng `python scripts/fix_lot.py data/lo1/prelabel.json --out ket-qua/lo1_fixed.json --dx -0.35 --dy 0.35` trên toàn bộ 220 box. Sau sửa, cờ `E7` giảm **`92 → 55` (−40,2%)**, tổng điểm LiDAR trong box tăng **`30 406 → 45 760` (+50,5%)** và hết hẳn `L-XY`. Sau khi bổ sung kiểm tra điểm thấp nhất **bên trong box** vào `batch_rule_base`, `base_minus_diem_thap_cyclist = -0,048 m` (bình thường; `Car` `+0,084 m`) và `batch_report_sau_sua.json` xác nhận `lo1` về **`L-NONE`** (tín hiệu `+0,314 m` ban đầu là do `Cyclist` đi trên vỉa hè cao hơn lòng đường). Đã xác minh trực tiếp trên CVAT sau sửa (`s04f15:p1` `pp_id=64`, `6,1 m` → `OK`, box ôm khít xe) và QC T6 đạt **`14/14 OK`** → quyết định **Release**.
