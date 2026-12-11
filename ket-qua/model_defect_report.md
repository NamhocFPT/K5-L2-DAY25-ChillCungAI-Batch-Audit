# Báo cáo lỗi model · Nhóm ChillCungAI

<!-- Phụ trách chính: P3 · Tổng hợp đầy đủ từ batch_report.json, batch_report_sau_sua.json, flags.csv, audit_log.csv, fix_log.csv, prelabel_report.md và script_note.md -->

## 1. Tóm tắt

Trên toàn bộ 6 lô pre-label (36 frame, 1 092 box; `flags.csv` ghi nhận **783 cờ trên 577 box** trong bán kính 50 m), kết hợp đo tự động (`src/batch_checks.py`), mở xác minh trên CVAT (**`35/40` lượt** trong `audit_log.csv`, còn dư 5 lượt dự phòng) và kiểm định QC độc lập (**`60/60 OK`** trong `qc.csv`), nhóm xác nhận **4 lô bị lỗi cả lô** (`lo1`, `lo3`, `lo4`, `lo6`) và **2 lô không có lỗi cả lô** (`lo2`, `lo5`). Sau sửa hàng loạt và nâng cấp `batch_rule_base`, cả **`6/6` lô trong `batch_report_sau_sua.json` đều đạt `L-NONE`** và đều đủ điều kiện **Release**:
- **`lo1` (`L-XY`, mức `nang`, 220 box):** Cả 3 class (`Car`, `Cyclist`, `Pedestrian`) cùng lệch ngang theo một vector đồng nhất, gây `92` cờ `E7`. Sau khi sửa toàn lô `--dx -0.35 --dy 0.35` (`lo1_fixed.json`), cờ `E7` giảm **92 → 55 (−40,2%)**, tổng điểm LiDAR trong box tăng **30 406 → 45 760 (+50,5%)** và hết hẳn cờ `L-XY`. Lưu ý phiên bản script ban đầu báo nhầm `L-Z` ở riêng `Cyclist` (`+0,314 m` so với vòng ngoài lòng đường), nhưng sau khi bổ sung đo `base_minus_diem_thap` (đáy trừ điểm thấp nhất **bên trong box** = `-0,048 m`, do `Cyclist` đi trên vỉa hè), `batch_report_sau_sua.json` xác nhận `lo1` là **`L-NONE`**; xác minh CVAT sau sửa (`pp_id 64`) và QC **`14/14 OK`**.
- **`lo3` (`L-YAW` + lỗi lẻ `E6`, mức `nang`, 183 → 180 box):** Toàn bộ class `Cyclist` (38 box) bị lật ngược `180°` (xác nhận bằng camera trên 3 `Cyclist` thật `pp_id` 787, 101 và 439 ở cự ly `8,6 m` dù `pp_id=439` không bị script gắn cờ), đồng thời 3 box `Cyclist` điểm tin cậy thấp (`pp_id` 802, 957, 882; `score 0,27–0,37`) là box ma bụi cây. Sau khi áp dụng `--class Cyclist --dyaw 3.1416` và xóa 3 box ma (`lo3_fixed.json`), tỉ lệ `Cyclist` ngược chiều `Car` giảm **70% (7/10) → 43% (3/7)** và hết cờ `L-YAW`.
- **`lo4` (`L-SIZE`, mức `nang`, 135/170 box):** Riêng class `Car` bị co nhỏ đồng loạt cả 3 chiều (`3,540 × 1,486 × 1,274 m`, `0%` nằm trong Bảng 4.3, `49` cờ `E3`), xác nhận trên `pp_id 156, 405`. Sau khi phóng ngược `--class Car --scale-l 1.16 --scale-w 1.16 --scale-h 1.16 --keep-base` (`lo4_fixed.json`), trung vị `Car` đạt **`4,106 × 1,724 × 1,478 m`**, tỉ lệ trong Bảng 4.3 tăng **0% → 53%**, cờ `E3` giảm **49 → 2 (−95,9%)** và hết cờ `L-SIZE`.
- **`lo6` (`L-Z`, mức `nang`, 192 box):** Toàn lô bay cao hơn mặt đường cục bộ (`Car +0,518 m`, `Cyclist +0,555 m`, `135` cờ `E2`), xác nhận trên 3 box Vòng 2 (`pp_id 919, 612, 253`). Sau khi hạ `--dz -0.45` (`lo6_fixed.json`), `base_minus_ground` giảm xuống **`+0,068 m` (`Car`)** và **`+0,105 m` (`Cyclist`)**, cờ `E2` giảm **135 → 73 (−45,9%)**, điểm LiDAR tăng **40 497 → 45 884 (+13,3%)**, và 2 box xác minh Vòng 3 (`pp_id 500, 558`) đều đạt `OK` (khe đáy `0,12–0,15 m`, nóc khớp thân xe).
- **`lo2` và `lo5` (`L-NONE`):** Không mắc lỗi cả lô (giữ nguyên pre-label gốc). `lo2` có tỉ lệ cờ thấp nhất toàn bộ (`ti_le_E2 = 0,132`, `E6 = 0,009`, `E7 = 0,088`; 4 box mở ở `4,6–8,2 m` gồm 3 `Car` + 1 `Truck` đều `OK`, QC **`10/10 OK`**), nhưng thiếu `pp_id`/`score`/`warn` và có `Truck`/`Bus`. `lo5` sạch ở `Car`/`Cyclist` (5 box mở Vòng 2 đều `OK`, QC **`9/9 OK`**), chỉ có lỗi lẻ cố hữu của model trên `Pedestrian` (`n = 10`, đáy lệch tản mạn `-0,45..+1,06 m`, `80%` ngoài bảng) và `10` cờ `E6` ở `Car`.

## 2. Lỗi theo class × khoảng cách × batch

### 2.1. Bảng tỉ lệ box bị gắn cờ theo `Batch × Class × Khoảng cách` (bán kính ≤ 50 m)

*Định dạng ô khoảng cách: `số box bị cờ / tổng box trong dải (tỉ lệ %)`. Các lô có tệp `_fixed.json` (`lo1`, `lo3`, `lo4`, `lo6`) được tính chính xác tọa độ gốc `(x, y)` bằng cách ghép `flags.csv` với từng tệp JSON (với `lo1` đã đảo ngược phép dịch `(-0,35; +0,35)` về tọa độ pre-label gốc; với `lo3` đã khôi phục chỉ số trước khi xóa 3 box ma). Hai lô `L-NONE` (`lo2`, `lo5`) không sinh tệp `_fixed.json` nên ghi tổng cờ thực tế từ `flags.csv` và cự ly kiểm tra CVAT từ `audit_log.csv`.*

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Tổng cờ `flags.csv` (E2 / E3 / E6 / E7) | Nguồn số |
| --- | --- | ---: | ---: | ---: | --- | --- |
| lo1 | Car | 15/29 (52%) | 27/55 (49%) | 29/57 (51%) | 90 cờ (50 / 1 / 12 / 27) | `flags.csv` + `lo1_fixed.json` (gốc) |
| lo1 | Cyclist | 9/9 (100%) | 32/35 (91%) | 24/25 (96%) | 97 cờ (35 / 0 / 4 / 58) | `flags.csv` + `lo1_fixed.json` (gốc) |
| lo1 | Pedestrian | 1/1 (100%) | 3/3 (100%) | 4/5 (80%) | 15 cờ (5 / 1 / 2 / 7) | `flags.csv` + `lo1_fixed.json` (gốc) |
| lo2 | Car | 0/2 OK (`4,6–5,3 m`) | *(gộp 50 m: 10/55)* | *(n = 55 trong 50 m)* | 10 cờ (7 / 1 / 0 / 2) | `flags.csv` + `batch_report.json` + `audit_log.csv` |
| lo2 | Cyclist | *(gộp 50 m: 11/28)* | — | — | 16 cờ (5 / 8 / 0 / 3) | `flags.csv` + `batch_report.json` |
| lo2 | Pedestrian | *(gộp 50 m: 6/13)* | — | — | 8 cờ (2 / 0 / 1 / 5) | `flags.csv` + `batch_report.json` |
| lo2 | Truck | 0/1 OK (`8,2 m`) | *(gộp 50 m: 1/6)* | — | 1 cờ (1 / 0 / 0 / 0) | `flags.csv` + `audit_log.csv` |
| lo2 | Bus | *(gộp 50 m: 1/4)* | — | — | 1 cờ (0 / 1 / 0 / 0) | `flags.csv` + `audit_plan.md` |
| lo3 | Car | **5/31 (16%)** | **9/43 (21%)** | **29/64 (45%)** | 52 cờ (30 / 1 / 4 / 17) | `flags.csv` + `lo3_fixed.json` |
| lo3 | Cyclist | 4/9 (44%) | 7/13 (54%) | 7/13 (54%) | 27 cờ (15 / 0 / 0 / 12) + 3 `E1` + 3 `E6` (CVAT) | `flags.csv` + `lo3_fixed.json` + `audit_log.csv` |
| lo3 | Pedestrian | 0/0 (0%) | 2/3 (67%) | 3/4 (75%) | 7 cờ (2 / 1 / 0 / 4) | `flags.csv` + `lo3_fixed.json` |
| lo4 | Car | **18/28 (64%)** | **32/51 (63%)** | **29/56 (52%)** | 129 cờ (36 / 48 / 9 / 36) | `flags.csv` + `lo4_fixed.json` |
| lo4 | Cyclist | 3/4 (75%) | 11/16 (69%) | 2/10 (20%) | 22 cờ (14 / 0 / 0 / 8) | `flags.csv` + `lo4_fixed.json` |
| lo4 | Pedestrian | 0/0 (0%) | 2/2 (100%) | 2/3 (67%) | 7 cờ (2 / 1 / 0 / 4) | `flags.csv` + `lo4_fixed.json` |
| lo5 | Car | *(gộp 50 m: 48/114)* | — | — | 62 cờ (36 / 0 / 10 / 16) | `flags.csv` + `batch_report.json` |
| lo5 | Cyclist | *(gộp 50 m: 28/49)* | — | — | 34 cờ (18 / 0 / 0 / 16) | `flags.csv` + `batch_report.json` |
| lo5 | Pedestrian | *(gộp 50 m: 7/10)* | — | — | 15 cờ (7 / 3 / 0 / 5) | `flags.csv` + `batch_report.json` |
| lo6 | Car | **29/32 (91%)** | **37/51 (73%)** | **34/45 (76%)** | 119 cờ (91 / 0 / 8 / 20) | `flags.csv` + `lo6_fixed.json` |
| lo6 | Cyclist | **9/9 (100%)** | **27/31 (87%)** | **14/19 (74%)** | 66 cờ (40 / 0 / 0 / 26) | `flags.csv` + `lo6_fixed.json` |
| lo6 | Pedestrian | 0/0 (0%) | 2/3 (67%) | 2/2 (100%) | 5 cờ (4 / 0 / 0 / 1) | `flags.csv` + `lo6_fixed.json` |

### 2.2. Phân bố mã lỗi theo khoảng cách (gộp 4 lô có tọa độ: `lo1`, `lo3`, `lo4`, `lo6`)

| Mã lỗi | < 15 m | 15–30 m | 30–50 m | Quy luật rút ra |
| --- | ---: | ---: | ---: | --- |
| `E2` (lệch đáy) | 74 (22,9%) | 134 (41,5%) | 115 (35,6%) | Ở `lo6` lỗi phủ 91% ngay tại `< 15 m` (lỗi cả lô `L-Z`); ở lô sạch (`lo3 Car`) chỉ tăng ở vùng xa/đường nghiêng |
| `E3` (kích thước) | 16 (30,2%) | 20 (37,7%) | 17 (32,1%) | Phân bố gần như đều tuyệt đối ở cả 3 dải khoảng cách → dấu vân tay toán học của lỗi hệ thống `L-SIZE` ở `lo4` |
| `E6` (box ma < 5 điểm) | **3 (7,7%)** | **18 (46,2%)** | **18 (46,2%)** | **92,3% cờ `E6` rơi vào khoảng cách ≥ 15 m** nơi tia LiDAR thưa dần; lỗi tự nhiên của PointPillars, không phụ thuộc từng lô |
| `E7` (lệch tâm/ít điểm) | 33 (15,1%) | 98 (44,7%) | 88 (40,2%) | Ở `lo1` (`L-XY`) kéo cả `< 15 m` lên 52% (`Car`) và 100% (`Cyclist`); sau sửa giảm ngay từ 92 → 55 cờ |

**Phát hiện định lượng quan trọng nhất từ bảng khoảng cách:**
- **Lỗi cả lô bất biến theo khoảng cách:** Ở `lo1`, `lo4`, `lo6`, ngay cả xe rất gần `< 15 m` (nơi đám mây điểm LiDAR cực dày) tỉ lệ cờ vẫn đạt **52%–100%** (`lo1 Car 52%`, `lo4 Car 64%`, `lo6 Car 91%`, `lo1/lo6 Cyclist 100%`).
- **Lỗi tự nhiên của model tăng mạnh theo khoảng cách:** Ở `lo3 Car` (class không bị cài lỗi hình học/vị trí), tỉ lệ cờ tăng gần gấp 3 lần từ **`16% (< 15 m)` → `21% (15–30 m)` → `45% (30–50 m)`**; tương tự `92,3%` cờ `E6` xuất hiện ở `≥ 15 m`. Đây là chỉ dấu mạnh để phân biệt lỗi quy trình toàn lô với hạn chế vốn có của PointPillars.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (`nhãn` / `model` / `cảm biến` / `quy trình`) | Bằng chứng |
| --- | --- | --- |
| lo1 | `quy trình` | Toàn bộ 3 class (`Car`, `Cyclist`, `Pedestrian`) dịch ngang cùng một vector `(-0,35; +0,35) m` ở mọi dải khoảng cách (`52% / 49% / 51%` trên `Car`). Phép dịch ngược duy nhất giảm `E7` từ `92 → 55` và tăng tổng điểm LiDAR trong box `+50,5%` (`30 406 → 45 760`), chứng tỏ sai bước chuyển đổi/cộng offset tọa độ mặt bằng khi xuất lô (`quy trình`). |
| lo2 | `quy trình` *(chỉ về nguồn dữ liệu; lô không hỏng — `L-NONE`)* | `ti_le_E2 = 0,132`, `E6 = 0,009`, `E7 = 0,088` đều thấp nhất 6 lô; 3 box mở ở Vòng 2 (`s03f33:p4`, `s01f05:p14`, `s05f28:p15`) đều `OK`. Tuy nhiên `lo2` là lô duy nhất thiếu `pp_id`/`score`/`warn`, `Car` dài `4,386 m` (khác mức `4,0–4,1 m` của 5 lô kia) và có `Truck`/`Bus` → xuất từ nhánh pipeline/nguồn khác (`quy trình`), không có lỗi cả lô. |
| lo3 | `quy trình` (`L-YAW`) + `model` (`E6` bụi cây) | 3/3 `Cyclist` thật mở trên camera đều ngược đầu–đuôi `180°` (kể cả `pp_id=439` ở `8,6 m` không bị script gắn cờ) trong khi `Car` đúng chiều → sai quy ước dấu/góc `yaw` cho riêng class `Cyclist` ở khâu hậu xử lý (`quy trình`). Song song đó, 3 box `Cyclist` ma (`pp_id 802, 957, 882`; `score 0,27–0,37`) nhận nhầm bụi cây có 74–126 điểm LiDAR là hạn chế phân loại của `model`. |
| lo4 | `quy trình` | Chỉ riêng class `Car` (`135` box) bị co đồng loạt với hệ số gần như hằng số `~0,86×` ở cả 3 chiều (`3,54 × 1,49 × 1,27 m`, `0%` trong Bảng 4.3, `E3` chia đều `16 / 20 / 17` theo 3 dải khoảng cách) trong khi `Cyclist` vẫn `97%` trong bảng và đáy `Car` vẫn đúng (`+0,092 m`). Phóng ngược `1,16×` với `--keep-base` giảm `E3` từ `49 → 2` → sai hệ số scale/anchor của class `Car` khi xuất pre-label (`quy trình`). |
| lo5 | `model` *(lỗi lẻ cố hữu; lô `L-NONE`)* | `Car` (`+0,143 m`, `69%` trong bảng) và `Cyclist` (`+0,026 m`, `94%` trong bảng) đều đạt chuẩn. Các sai sót là đặc trưng tự nhiên của PointPillars: `Pedestrian` (`n = 10`) có đáy lệch tản mạn `-0,45..+1,06 m` và `80%` vượt chiều dài Bảng 4.3 (`0,982 m`), cộng thêm `10` cờ `E6` box ma trên `Car` (`ti_le_E6 = 0,055`). |
| lo6 | `quy trình` (hoặc `cảm biến`) | Toàn bộ 192 box của cả 3 class cùng bay cao `~+0,45 m` so với mặt đất cục bộ (`Car +0,518 m`, `Cyclist +0,555 m`, `135` cờ `E2`, lỗi `91%` ngay ở `< 15 m`). Hạ `--dz -0.45` đưa `base_minus_ground` về `+0,068 m` (`Car`) và `+0,105 m` (`Cyclist`), giảm `E2` từ `135 → 73`, xác minh Vòng 3 trên `pp_id 500, 558` đều `OK` → sai offset cao độ mặt đất/hiệu chuẩn trục Z toàn lô. |

## 4. So với Day 24

Ở Day 24 (người gán chỉnh từng box), lỗi phân bố **rời rạc, không đồng hướng** theo thao tác cá nhân; sang Day 25 (pre-label PointPillars hàng loạt), model lại rất nhất quán trên `Car` gần (ở T1 frame `s01f01`, **12/12 `Car` có `pp_score ≥ 0,80`** khớp 100% nhãn Day 24 v1, giúp tiết kiệm **70,0% công vẽ**: `8,4` so với `28,0` công) nhưng tiềm ẩn rủi ro **lỗi nhân bản cả lô** (`lo1`, `lo3`, `lo4`, `lo6`) nếu pipeline sai tham số. Đối chiếu trực tiếp **3 điểm yếu đã lộ ra ở Day 24 (và T1 `r2_L1_T.csv`):**

1. **Điểm yếu 1 — Sai cao độ đáy (`E2` / quy tắc `R_DAY` Day 24) và nhiễu vỉa hè/bị che:**
   - Ở Day 24 (`s01f01`), `checks.py` phải dùng `R_DAY` (`E2`) để bắt box `p14` (`pp_id=13`, score `0,759` — box duy nhất phải sửa ở Day 24 v1) và `p20` (box ma cách ego `0,4 m`).
   - Sang Day 25, lỗi cao độ `E2` tồn tại ở mức nền cao trên mọi lô PointPillars (`ti_le_E2 ≈ 0,256–0,335` ở `lo3`/`lo4`/`lo5`), đồng thời bùng phát thành lỗi cả lô `L-Z` ở `lo6` (`135` cờ `E2`). Nhờ bài học Day 24 không tin mù vào `REF_BASE` cố định, nhóm đã nâng cấp lên đo độ lệch so với `ctx.ground_z` cục bộ và kiểm tra thêm điểm thấp nhất **bên trong box** — nhờ đó tránh được bẫy sửa nhầm `lo1 Cyclist` (`+0,314 m` vòng ngoài vs `-0,05 m` bên trong box do vỉa hè).
2. **Điểm yếu 2 — Box ma điểm tin cậy thấp (`E6`) và vật bị bỏ sót (`E5`) lọt qua script tự động:**
   - Ở T1 so với Day 24 v1 (`s01f01`), **83,3% tổng công sửa (`7,0 / 8,4` công)** đến từ `7` vật thật bị model bỏ sót (`E5`) và `3` box ma (`E6`) đều có `pp_score ≤ 0,552` (trong đó `p24` ở xa `29,6 m`, score `0,327` hoàn toàn lọt qua `checks.py`).
   - Sang Day 25, đúng điểm yếu này tái diễn rõ rệt: `3` box ma `Cyclist` ở `lo3` (`pp_id 802, 957, 882`; score `0,27–0,37`) nhận nhầm bụi cây có **74–126 điểm LiDAR** nên lọt qua `rule_points` (`< 5` điểm) và làm phồng tín hiệu `L-YAW` từ `57%` lên `70%`; đồng thời `92,3%` cờ `E6` của 4 lô `lo1/3/4/6` tập trung ở `≥ 15 m`. Do đó, lọc theo ngưỡng `pp_score < 0,4–0,55` và kiểm tra trực quan ở T6 QC là bắt buộc.
3. **Điểm yếu 3 — Sai kích thước/hướng cục bộ (Day 24) vs sai hệ thống theo class (Day 25):**
   - Ở Day 24, lỗi kích thước `E3` và ngược hướng `E1` xảy ra rời rạc trên từng vật bị che khuất (`R_OCCLUDED_RAY` / `E8`). Sang Day 25, `E3` (`lo4 Car`, 135 box) và `E1` (`lo3 Cyclist`, 38 box) xảy ra đồng loạt trên **100% một class**, đòi hỏi chuyển tư duy từ sửa từng box sang kiểm định thống kê theo class + xác nhận camera trước khi dùng `fix_lot.py`.

## 5. Chưa xem

- **Box ngoài bán kính 50 m:** Cả `batch_checks.py` và quy trình QC chỉ xét vật thể trong `MAX_RANGE = 50 m`; chất lượng pre-label ở cự ly `> 50 m` chưa được đánh giá.
- **Các lỗi script không tự đo được (`E4` sai class, `E5` thiếu box, `E8` occluded sai):** `batch_checks.py` chỉ phát hiện `E2`, `E3`, `E6`, `E7`. Những lỗi này chỉ được soi trong mẫu mở CVAT ở T4 (`≤ 40` lượt) và sẽ cần tập trung bù ở mẫu QC T6 (`≥ 60` box).
- **Lật `180°` đồng loạt của class `Car` trên các frame chưa mở:** `batch_rule_yaw_axis` (PCA) chỉ bắt được lệch trục (như `90°`), không phân biệt được đầu–đuôi `180°`. Dù đã mở kiểm một số `Car` ở `lo1`, `lo2`, `lo4`, `lo6`, vẫn chưa kiểm hết toàn bộ 36 frame.
- **Các class quá ít mẫu (`Pedestrian` 5–14 box/lô, `Truck` 11 box và `Bus` 4 box chỉ có ở `lo2`):** Đều dưới ngưỡng `MIN_N = 20` nên không kết luận được lỗi cả lô bằng thống kê; cần dựa vào mẫu QC T6 và phiếu lỗi (`TK-5.md`).
- **Phân rã khoảng cách chi tiết `< 15 m / 15–30 m / 30–50 m` cho 2 lô `L-NONE` (`lo2`, `lo5`):** Do `lo2` và `lo5` giữ nguyên `prelabel.json` gốc (không tạo `_fixed.json` trong `ket-qua/`), bảng 2.1 tách chính xác 3 dải khoảng cách cho 4 lô đã sửa (`lo1`, `lo3`, `lo4`, `lo6`) và thống kê tổng hợp trong 50 m kèm cự ly mẫu mở CVAT cho `lo2`/`lo5`. Toàn bộ các lượt xác minh sau sửa (`35/40` lượt trong `audit_log.csv`) và mẫu QC độc lập T6 (`60/60 OK` trong `qc.csv`) đã hoàn tất đầy đủ trước khi khóa bài.
