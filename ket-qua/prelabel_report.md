# Pre-label có tiết kiệm công không · Nhóm ChillCungAI

<!-- Phụ trách tổng hợp: P1 (Nguyễn Hoài Nam) · Dữ liệu từ Day 24 `r2_L1_T.csv` & `pp_L1.json` -->

Frame Day 24 đã đo: `s01f01` · bản CSV sau khi sửa: `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/day24_v1.csv --frame s01f01`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa (duyệt 10 box đầu `pp_id` 0–9) | 24 | 0 | 0 | 0 | 0,0 |
| pre-label → Day 24 v1 (`r2_L1_T.csv`) | 20 | 1 | 3 | 7 | 8,4 |
| bản bạn sửa → Day 24 v1 (`r2_L1_T.csv`) | 20 | 1 | 3 | 7 | 8,4 |

Vẽ mới toàn bộ tốn `1 × 28 = 28,0` công. Sửa pre-label tiết kiệm được: **`19,6` công (70,0%)** so với vẽ mới toàn bộ (`8,4 / 28,0 = 30,0%` chi phí gốc). Lưu ý 10 box đầu (`pp_id` 0–9, đều là `Car` với `pp_score ≥ 0,851`) đều giữ nguyên được 100%; phần công còn lại tập trung chủ yếu ở **7 vật có thật bị model bỏ sót (`E5`, 7,0 công)** và **3 box ma có `pp_score ≤ 0,552` (`E6`, 0,9 công)**.

Một lỗi `checks.py` bắt được: **`E2` (`R_DAY`) trên `p14` (`pp_id=13`, Car, score 0,759, lệch đáy khớp đúng box duy nhất phải sửa ở Day 24 v1) và `p20` (`pp_id=19`, Car, score 0,467, box ma cách ego 0,4 m)**. · Một lỗi nó bỏ sót: **`E6` box ma trên `p24` (`pp_id=23`, Car, score 0,327, dist 29,6 m) và toàn bộ 7 lỗi `E5` (thiếu box cho vật có thật)** do script chỉ kiểm trên box có sẵn.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s01f01 | p1 (`pp_id=0`) | Car | 0,953 | Điểm tin cậy cao nhất frame, không bị `checks.py` gắn cờ, khớp 100% nhãn Day 24 v1 (`id=3594`) |
| s01f01 | p5 (`pp_id=4`) | Car | 0,915 | Xe ở gần (`9,5 m`), điểm LiDAR dày, kích thước và vị trí khớp nguyên bản Day 24 v1 (`id=3598`) |
| s01f01 | p7 (`pp_id=6`) | Car | 0,908 | Xe rất gần (`4,3 m`), không có cờ lỗi, khớp trực tiếp nhãn Day 24 v1 (`id=3600`) |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s01f01 | p20 (`pp_id=19`) | Car | 0,467 | Cách tâm xe ego chỉ `0,4 m` (box ma ngay trên thân xe thu dữ liệu), bị `checks.py` gắn cờ `E2` (`R_DAY`) và bị xóa ở Day 24 v1 |
| s01f01 | p24 (`pp_id=23`) | Car | 0,327 | `pp_score` thấp nhất frame, ở xa `29,6 m`, là box ma (không khớp vật nào trong Day 24 v1) |
| s01f01 | p18 (`pp_id=17`) | Car | 0,552 | `pp_score` thấp, bị `checks.py` gắn cờ `E8` (`R_OCCLUDED_RAY`), không có vật thật tương ứng ở Day 24 v1 (bị xóa) |

Tôi tin model ở **class `Car` có `pp_score ≥ 0,80` trong bán kính 50 m** vì trong `s01f01`, cả **12/12 box** đạt ngưỡng này (`p1`–`p12`) đều khớp hoàn toàn Day 24 v1 (0 box phải sửa, 0 box ma); ngược lại, toàn bộ 3 box ma đều có `pp_score ≤ 0,552` và model vẫn bỏ sót 7 vật (`E5`) cần người kiểm tra bổ sung.
