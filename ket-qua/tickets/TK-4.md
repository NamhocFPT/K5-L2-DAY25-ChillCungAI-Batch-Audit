# TK-4 · Lỗi ngược hướng hệ thống (L-YAW) trên class Cyclist và box ma bụi cây (E6) ở lô lo3

<!-- Phụ trách: P3 & P2 (P3 chủ trì T5, số liệu đồng bộ từ audit_log.csv, fix_log.csv, script_note.md, batch_report_sau_sua.json) -->

- **Mã:** TK-4
- **Batch:** `lo3`
- **Mức:** `nang` (nặng)
- **Trạng thái:** đã sửa hàng loạt & xác minh xong (Release)
- **Kiểu:** `L-YAW` (`E1` lặp toàn bộ class `Cyclist`) + `E6` (box ma bụi cây điểm tin cậy thấp)
- **Hiện tượng:** Toàn bộ **38 box `Cyclist`** của `lo3` bị lật ngược đầu–đuôi `180°` (script `batch_rule_yaw_cyclist` ghi nhận `7/10 = 70%` ngược chiều `Car` trong 8 m, trung vị 5 lô khác `27%`). Khi mở kiểm 6 box `Cyclist` trên camera (P2), nhóm phát hiện đồng thời **2 vấn đề**: (1) **3/3 `Cyclist` thật** (gồm cả 1 box gần `8,6 m` không bị script gắn cờ) đều có mũi tên ngược hướng di chuyển → xác nhận lỗi cả class **`L-YAW`**; (2) **3 box `Cyclist` điểm tin cậy thấp** (`score 0,27–0,37`) thực chất là bụi cây/cây có `74–126` điểm LiDAR (`E6`), lọt qua `rule_points` (`< 5` điểm) và làm phồng tỉ lệ ngược của script từ `4/7 (57%)` lên `7/10 (70%)`.
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_yaw_cyclist`, `lo3`: `7/10 = 70%`); `ket-qua/audit_log.csv` (dòng 11–16, `reviewer=P2`: 3 dòng `E1` xác nhận ngược hướng trên camera và 3 dòng `E6` xác nhận bụi cây/cây); `ket-qua/script_note.md` (Mục 2 & Mục 3); `ket-qua/fix_log.csv` (2 dòng `lo3`: `--dyaw 3.1416` và `--drop 3 box`); `ket-qua/batch_report_sau_sua.json` (`lo3`: `L-NONE`).
- **Ví dụ:**
  - Lỗi `L-YAW` (`E1` xác nhận camera): `s03f14`, `p25` (`Cyclist`, `pp_id=787`, `26,6 m`); `s03f14`, `p17` (`Cyclist`, `pp_id=101`, `27,1 m`); `s01f33`, `p3` (`Cyclist`, `pp_id=439`, `score=0,2699`, `8,6 m`, script không cờ vẫn ngược hướng)
  - Lỗi `E6` box ma bụi cây (đã xóa): `s01f33`, `p23` (`pp_id=802`, bụi cây), `s03f45`, `p3` (`pp_id=957`, không có vật), `s01f33`, `p6` (`pp_id=882`, cây) — đều có `score 0,27–0,37` và `74–126` điểm LiDAR
- **Tác động:** Ảnh hưởng toàn bộ **38 box `Cyclist`** (20,8% tổng 183 box của `lo3`). Lật ngược `180°` vượt xa ngưỡng `10°` của rubric công sửa, khiến toàn bộ nhãn `Cyclist` bị sai hướng di chuyển (`E1`); đồng thời các box ma bụi cây làm tăng nhiễu và công xóa thủ công.
- **Đề nghị:** Đội model / quy trình (1) kiểm tra lại quy ước góc `yaw` khi xuất riêng class `Cyclist` cho `lo3`; (2) tăng ngưỡng lọc `pp_score` (ví dụ `≥ 0,40`) hoặc bổ sung phân loại hình học bụi cây/cây cho đầu dự đoán `Cyclist` để giảm `E6` có nhiều điểm LiDAR.
- **Đã làm:** Nhóm đã thực hiện 2 bước trên `lo3` tạo `ket-qua/lo3_fixed.json` (`183 → 180` box): (1) xoay `180°` toàn bộ class `Cyclist` (`--class Cyclist --dyaw 3.1416`, 38 box); (2) xóa 3 box ma đã xác nhận (`--drop s01f33:p23 s03f45:p3 s01f33:p6`). Sau sửa (`batch_report_sau_sua.json`), `lo3` chuyển về **`L-NONE`**: tỉ lệ `Cyclist` ngược giảm **`7/10 (70%) → 3/7 (43%)`**, `ti_le_E2 = 0,256`, `ti_le_E6 = 0,022`, `ti_le_E7 = 0,178` đều tốt hơn trung vị 5 lô còn lại. P4 đã xác minh Vòng 3 trên 2 box khác (`s01f33:p1`, `s01f33:p2` → `OK`, hướng khớp vật thể) và QC T6 đạt **`9/9 OK`** → quyết định **Release**.
