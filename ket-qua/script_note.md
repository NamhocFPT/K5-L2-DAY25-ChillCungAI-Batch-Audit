# Ghi chú script · Nhóm ChillCungAI

<!-- Phụ trách chính: P2 (Đỗ Hoàng Anh) -->

Lệnh: `python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv` (≈ 9 giây cho 6 lô). Chỉ xét box trong 50 m. Một class chỉ được kết luận lỗi cả lô khi có ≥ 20 box (`MIN_N`). Mỗi số trong `evidence` có kèm trung vị của 5 lô còn lại (`trung_vi_lo_khac`).

## 1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào

| Quy tắc | Đo gì (theo class, theo lô) | Ngưỡng cảnh báo | Kết quả lần chạy đầu |
|---|---|---|---|
| `batch_rule_base` → L-Z | Trung vị (đáy box − mặt đất quanh box, `ctx.ground_z`) | \|trung vị\| > 0,30 m | **lo6**: Car +0,52 m (n=117), Cyclist +0,56 m (n=56); 5 lô khác 0,03–0,14 m (Car), 0,03–0,21 m (Cyclist). Đề xuất dz ≈ −0,52 |
| `batch_rule_size` → L-SIZE | Trung vị dài/rộng/cao, tỉ lệ box trong Bảng 4.3 | ≥ 2 trong 3 trung vị nằm ngoài Bảng 4.3 | **lo4**: Car 3,54 × 1,49 × 1,27 m, cả 3 cạnh ngoài bảng, 0 % box trong bảng (lô khác: 4,02 × 1,73 × 1,50, 51–69 %). Tỉ lệ so với lô khác ≈ 0,88 / 0,86 / 0,85 |
| `batch_rule_xy` → L-XY | Dò lưới dịch ngang ±0,8 m bước 0,1 m, chọn phép dịch cho nhiều điểm LiDAR nằm trong box nhất | Dịch ≥ 0,25 m, tăng ≥ 25 % số điểm, và ≥ 2 class cùng hướng (lệch ≤ 0,25 m) | **lo1**: Car (−0,4; +0,3) +46 %, Cyclist (−0,4; +0,4) +71 %, Pedestrian (−0,5; +0,4) +244 %; lô khác ≈ 0 %. Đề xuất dx ≈ −0,4, dy ≈ +0,4 |
| `batch_rule_yaw_cyclist` → L-YAW | Cyclist ngược chiều (> 135°) so với Car gần nhất trong 8 m; bỏ cặp vuông góc | Tỉ lệ ngược ≥ 60 % và ≥ 8 cặp | **lo3**: 7/10 = 70 % (lô khác: 0–48 %, trung vị 27 %). Mới là **dấu hiệu**, phải xem camera ≥ 2 box |
| `batch_rule_yaw_axis` → L-YAW | Góc giữa yaw của Car và trục chính (PCA) của điểm LiDAR | Trung vị > 30° | Không lô nào (cả 6 lô 9–14°) |
| `batch_rule_ecodes` | Tỉ lệ box mang từng mã E2/E3/E6/E7 | Không tự cảnh báo, chỉ để so lô | lo6 E2 cao nhất (135 box), lo4 E3 = 49 box, lo1 E7 = 92 box |

Box rule thêm: `rule_points_outside` (E7: < 25 % điểm quanh box nằm trong box).

## 2. Cảnh báo nhầm đã thấy (batch nào, vì sao)

- **Quy tắc mẫu cũ** (so trung vị đáy với `REF_BASE`, ngưỡng 0,25 m) báo L-Z ở lo1, lo3, lo4, lo6. lo1/lo4 bị báo vì Cyclist (−1,18 / −1,14) và lo3 vì Pedestrian (n = 7): mặt đường mỗi frame cao thấp khác nhau, Cyclist hay đi trên vỉa hè. Đã thay bằng đáy − mặt đất cục bộ và yêu cầu n ≥ 20 → chỉ còn lo6.
- **lo5 Pedestrian**: đáy − mặt đất = +0,49 m, 80 % box ngoài Bảng 4.3, nhưng chỉ 10 box và độ lệch tản mạn từ −0,45 đến +1,06 m (không phải một phép dịch chung) → coi là lỗi lẻ, không báo lỗi cả lô; ghi phiếu lỗi.
- **lo4 Car** cũng cho phép dịch (−0,4; −0,1) tăng 21 % điểm: box bị co nhỏ nên dịch đi đâu cũng "ăn" thêm điểm. Không báo L-XY vì chỉ một class (Cyclist/Pedestrian lo4 ≈ 0 %).
- **Tâm điểm LiDAR lệch tâm box ~0,9–1,2 m với Car ở mọi lô**: LiDAR chỉ thấy mặt gần của xe, đây là thiên lệch tự nhiên, nên không dùng độ lệch tâm thô mà dùng dò lưới số điểm.

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **Lật 180° của cả class Car**: PCA chỉ cho trục, không cho đầu/đuôi; so với Car hàng xóm cũng không thấy vì mọi Car cùng lật. Bù: mỗi lô mở 1–2 Car gần, xem camera trước/sau.
- **L-YAW lo3 chỉ dựa trên 10 cặp Cyclist–Car**: mẫu nhỏ, cần mở ≥ 2 Cyclist bị cờ ngược trong lo3, xem ảnh camera để xác nhận trước khi xoay cả class.
- **Pedestrian, Truck, Bus** quá ít box (≤ 14) nên không bao giờ bị kết luận lỗi cả lô; lỗi của các class này phải tìm bằng QC/mở box.
- **E4 sai class, E5 thiếu box, E8 occluded**: script không đo. Bù bằng QC ≥ 60 box và ghi phiếu lỗi.
- **lo2** không có `pp_id`, `warn` và `score` (khác các lô còn lại), Car dài hơn (4,39 m so với 4,0 m) → có thể đến từ model/quy trình khác; so "với các lô khác cùng model" ở lô này kém tin cậy.
- Ngưỡng được đặt sau khi nhìn 6 lô (không phải trước), nên có thể khớp quá với chính bộ dữ liệu này.
- Ước lượng phép sửa (dz, dx/dy, hệ số co giãn) ở bước lưới 0,1 m; cần tinh chỉnh khi chạy `fix_lot.py` và xác minh lại bằng `batch_report_sau_sua.json`.
