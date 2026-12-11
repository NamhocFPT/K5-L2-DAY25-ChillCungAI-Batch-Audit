# TK-2 · Lỗi co nhỏ kích thước hệ thống (L-SIZE) trên toàn bộ class Car ở lô lo4 (~0,86×)

<!-- Phụ trách: P2 & P3 (P3 chủ trì T5, số liệu đồng bộ từ audit_log.csv, fix_log.csv, batch_report_sau_sua.json) -->

- **Mã:** TK-2
- **Batch:** `lo4`
- **Mức:** `nang` (nặng)
- **Trạng thái:** đã sửa hàng loạt & xác minh xong (Release)
- **Kiểu:** `L-SIZE` (`E3` lặp toàn bộ class `Car`)
- **Hiện tượng:** Toàn bộ **135 box `Car`** của `lo4` bị co nhỏ đồng loạt cả 3 chiều với trung vị **`3,540 × 1,486 × 1,274 m`**, dẫn đến **`0,0%`** box `Car` nằm trong Bảng 4.3 (`3,8–5,3 × 1,7–2,1 × 1,4–2,1 m`) và phát sinh **`49` cờ `E3`** (48 `Car`, 1 `Pedestrian`), trong khi 5 lô còn lại đạt trung vị **`57%`** trong bảng (`~4,02–4,12 × 1,73 × 1,50 m`) và `Cyclist` ngay trong `lo4` vẫn bình thường (`97%` trong bảng). Tỉ lệ cờ trên `Car` phủ đều ở mọi dải khoảng cách (`64% < 15 m | 63% 15–30 m | 52% 30–50 m`), xác nhận lỗi hệ thống toàn class.
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_size`, `lo4`: `ngoai_bang_car = ["l", "w", "h"]`, tỉ lệ so với lô khác `1,14 / 1,16 / 1,18` và so độ trải điểm LiDAR `Car ≤ 20 m` là `1,17 / 1,14 / 1,16`); `ket-qua/audit_log.csv` (dòng 17–18, `reviewer=P2`, xác nhận 2 `Car` bị hụt, điểm LiDAR thò ra ngoài đầu xe); `ket-qua/fix_log.csv` (dòng `lo4`, `scale = 1,16`, `--keep-base`); `ket-qua/batch_report_sau_sua.json` (`lo4`: `L-NONE`).
- **Ví dụ:**
  - `s04f07`, `p6` (`Car`, `pp_id=156`): trước sửa `4,06 × 1,58 × 1,29 m` (hụt rộng/cao, điểm LiDAR thò ra ngoài đầu xe); sau scale `1,16×` đạt `4,71 × 1,83 × 1,49 m`
  - `s04f27`, `p7` (`Car`, `pp_id=405`, `score=0,9173`): trước sửa `3,92 × 1,57 × 1,23 m` (box hụt không bao hết thân xe); sau scale `1,16×` đạt `4,55 × 1,83 × 1,43 m`
  - `s02f06`, `p12` (`Car`, `pp_id=726`, `score=0,912`, cờ `E3`) và `s03f52`, `p4` (`Car`, `pp_id=702`, cờ `E2+E3+E7`)
- **Tác động:** Ảnh hưởng toàn bộ **135 box `Car`** (79,4% tổng số 170 box của `lo4`). Nếu Release bản gốc, cả 3 cạnh của mọi box `Car` đều lệch > 0,2 m / > 15% (`E3`), đồng thời làm kéo theo 36 cờ `E7` do điểm thân xe rơi ra ngoài box.
- **Đề nghị:** Đội model / quy trình kiểm tra lại hệ số scale hoặc kích thước anchor của riêng class `Car` khi xuất pre-label `lo4`, và thêm kiểm tra tự động trung vị `l/w/h` so với Bảng 4.3 theo từng class trước khi giao lô.
- **Đã làm:** Nhóm đã chạy `python scripts/fix_lot.py data/lo4/prelabel.json --out ket-qua/lo4_fixed.json --class Car --scale-l 1.16 --scale-w 1.16 --scale-h 1.16 --keep-base` (giữ nguyên đáy vì `base_minus_ground_car` gốc đã đúng `+0,092 m`). Sau sửa (`batch_report_sau_sua.json`), `lo4` về **`L-NONE`**: trung vị `Car` tăng **`3,54 × 1,49 × 1,27 → 4,106 × 1,724 × 1,478 m`**, tỉ lệ trong Bảng 4.3 tăng **`0% → 53%`**, cờ `E3` giảm **`49 → 2` (−95,9%)**, `ti_le_E7` giảm xuống `0,165` (thấp hơn trung vị 5 lô khác `0,198`). Còn lại 2 box `E3` lẻ ở mức nền. P4 đã xác minh Vòng 3 trên 2 box khác (`s02f06:p1`, `s02f06:p2` → `OK`, box bao đúng thân xe) và QC T6 đạt **`10/10 OK`** → quyết định **Release**.
