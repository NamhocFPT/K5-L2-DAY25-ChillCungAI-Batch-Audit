# TK-1 · Lỗi độ cao hệ thống (L-Z) toàn lô lo6 (+0,45 m)

<!-- Phụ trách: P1 (Nguyễn Hoài Nam) -->

- **Mã:** TK-1
- **Batch:** `lo6`
- **Mức:** `nang` (nặng)
- **Trạng thái:** đã sửa hàng loạt & xác minh xong (Release)
- **Kiểu:** `L-Z` (`E2` lặp toàn lô)
- **Hiện tượng:** Toàn bộ 192 box của `lo6` (cả `Car`, `Cyclist`, `Pedestrian`) bị dịch cao lên khoảng **+0,45 m** so với mặt đường cục bộ và so với nền của 5 lô còn lại (`base_minus_ground` của `Car` đạt `+0,518 m` so với trung vị 5 lô khác `+0,079 m`; `Cyclist` đạt `+0,555 m` so với `+0,116 m`), gây ra **135 cờ `E2`**.
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_base`, `lo6`: `n_car=117`, `median_base_car=-1,23 m` vs tham chiếu `-1,74 m`; `n_cyclist=56`, `median_base_cyclist=-0,89 m` vs `-1,56 m`); `ket-qua/audit_log.csv` (3 dòng `pass=2, reviewer=P1`); `ket-qua/fix_log.csv` (dòng `lo6`, `dz=-0,45`).
- **Ví dụ:**
  - `s01f43`, `p3` (`Car`, `pp_id=919`): đáy `-1,43 m` so với mặt đất `-1,82 m` (lệch `+0,39 m`)
  - `s01f56`, `p2` (`Cyclist`, `pp_id=612`): đáy `-0,42 m` so với mặt đất `-1,26 m` (lệch `+0,84 m`)
  - `s02f34`, `p7` (`Car`, `pp_id=253`): đáy `-1,78 m` so với mặt đất `-2,30 m` (lệch `+0,52 m`)
- **Tác động:** Ảnh hưởng toàn bộ **192 box** (`128 Car`, `59 Cyclist`, `5 Pedestrian`). Nếu Release bản gốc, phần lớn box sẽ lệch tâm 3D > 0,3 m (`E2`), đẩy công sửa thủ công lên rất cao và làm sai lệch dữ liệu huấn luyện 3D (đặc biệt chiều cao gắn mặt đường).
- **Đề nghị:** Đội model / quy trình kiểm tra lại phép hiệu chuẩn trục Z (chiều cao cảm biến LiDAR hoặc phép đổi hệ tọa độ sau suy luận) khi sinh pre-label cho `lo6`, đồng thời thêm bước tự kiểm trung vị `(z - h/2) - ground_z` theo lô trước khi xuất pre-label.
- **Đã làm:** Nhóm đã áp dụng phép dịch hàng loạt `python scripts/fix_lot.py data/lo6/prelabel.json --out ket-qua/lo6_fixed.json --dz -0.45` trên toàn bộ 192 box. Sau sửa, `batch_checks.py` báo `L-NONE`: `base_minus_ground_car` giảm `+0,518 → +0,068 m`, `base_minus_ground_cyclist` giảm `+0,555 → +0,105 m`, cờ `E2` giảm **135 → 73** (−46%), và tổng điểm LiDAR trong box tăng **40 497 → 45 884 (+13,3%)**. P2 đã xác minh Vòng 3 trên 2 box khác (`s05f41:p7` `pp_id=500`, `s04f47:p8` `pp_id=558`: khe đáy `0,12–0,15 m`, nóc khớp xe → `OK`) và QC T6 đạt **`8/8 OK`** → quyết định **Release**.
