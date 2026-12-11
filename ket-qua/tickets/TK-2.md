# TK-2 · Lô lo4 bị co nhỏ kích thước cả class Car (0% nằm trong Bảng 4.3)

<!-- Phụ trách: P2 & P3 (P3 chủ trì T5, P2/P3 đối chiếu sau khi mở CVAT Vòng 2 & chạy fix_lot.py) -->

- **Mã:** TK-2
- **Batch:** lo4
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-SIZE (gây 48 cờ E3 và 36 cờ E7 trên Car)
- **Hiện tượng:** Riêng class `Car` (135 box) ở `lo4` bị co nhỏ đồng loạt cả 3 chiều với trung vị `3,540 × 1,486 × 1,274 m`, dẫn đến `0,0%` box `Car` nằm trong Bảng 4.3 (`3,8–5,3 × 1,7–2,1 × 1,4–2,1 m`), trong khi 5 lô còn lại đạt trung vị `57%` trong bảng (`~4,02 × 1,73 × 1,50 m`) và `Cyclist` ngay trong `lo4` vẫn bình thường (`97%` trong bảng).
- **Bằng chứng:** `ket-qua/batch_report.json` (mục `lo4`, `rule = batch_rule_size`, `ngoai_bang_car = ["l", "w", "h"]`, tỉ lệ so với 5 lô khác ≈ `0,88 / 0,86 / 0,85`), `ket-qua/flags.csv` (48 cờ `E3`, 36 cờ `E7`, 36 cờ `E2` trên 79/135 box `Car`). `[CẬP NHẬT SAU T4: ghi dòng audit_log.csv khi P3 mở xem view bên/BEV trên CVAT ở Vòng 2 và xác minh ở Vòng 3]`.
- **Ví dụ:** `s02f06:p12` (`Car`, E3), `s02f27:p10` (`Car`, E2+E3), `s03f52:p4` (`Car`, E2+E3+E7), `s04f07:p2` (`Car`, E3), `s04f27:p1` (`Car`, E3).
- **Tác động:** Ảnh hưởng toàn bộ 135 box `Car` (chiếm 79,4% tổng 170 box của `lo4`). Box nhỏ hơn xe thật khiến nhiều điểm thân xe nằm ngoài box (kéo theo 36 cờ `E7`) và sai cả 3 cạnh vượt ngưỡng > 0,2 m / > 15%.
- **Đề nghị:** Đội model/pipeline kiểm tra lại hệ số scale hoặc kích thước anchor cho class `Car` ở bước xuất pre-label `lo4`, và bổ sung kiểm định phân vị kích thước `l/w/h` theo Bảng 4.3 trước khi bàn giao.
- **Đã làm:** `[CẬP NHẬT SAU T4: ghi lệnh fix_lot.py --class Car --scale-l ... --scale-w ... --scale-h ... (--keep-base nếu đáy đã đúng) tạo ket-qua/lo4_fixed.json, trung vị l/w/h & ti_le_trong_bang_car sau sửa trong batch_report_sau_sua.json, và ≥ 2 box đã xác minh lại ở Vòng 3]`.
