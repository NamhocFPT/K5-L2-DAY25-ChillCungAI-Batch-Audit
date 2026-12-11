# Báo cáo cá nhân · Day 25

- **Họ và tên:** Nguyễn Hoài Nam
- **MSSV:** 2A202603186
- **Mã vai:** P1
- **Nhóm:** ChillCungAI (K5-L2)

## 1. Phần việc phụ trách

- **Vai trò chính:** Phụ trách hướng dẫn & kế hoạch (`audit_plan.md`, mã lỗi, luật quyết định, nguyên nhân gốc, quản lý Git/tag `lock-d25` & `submit-d25`, tổng hợp `group_report.md`, viết `TK-1.md`).
- **Task CVAT trên máy:** `lo1`, `lo2`
- **Xoay vòng T4:** Vòng 1 (`lo1, lo2`) → Vòng 2 (`lo6`) → Vòng 3 (`lo5`)

## 2. Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Pre-label giúp tiết kiệm 70% công vẽ trên `s01f01` (8,4 vs 28,0 công); tin được Car có `pp_score ≥ 0,80`, không tin box `pp_score ≤ 0,55`. | 12/12 Car `pp_score ≥ 0,80` khớp Day 24 v1; 3 box ma đều có `pp_score ≤ 0,552` (gồm `p20` cách ego 0,4 m); model bỏ sót 7 vật (`E5`). | Giữ chiến lược ưu tiên kiểm các box `pp_score` thấp và tìm vật thiếu ở bước QC T6. |
| Lô của tôi ở vòng 1 (`lo1, lo2`) | `lo1`: nghi lỗi cả lô `L-XY` (cả 3 class lệch cùng hướng `dx≈-0.4, dy≈+0.4`). `lo2`: `L-NONE` (không có chỉ số vượt ngưỡng). | `lo1`: dịch `(-0.4, +0.4)` tăng +46% điểm LiDAR trên Car, +71% Cyclist, +244% Pedestrian (5 lô khác ≈0%); có 92 cờ `E7`. `lo2`: `base-ground` Car `+0.079 m`, Car `4.39×1.83×1.56 m`, `tang_diem=0%`, `ti_le_nguoc=0%`, nhưng thiếu `pp_id/score/warn` và có 11 Truck + 4 Bus. | Giao P2 (Vòng 2): mở 3 box `E7` của `lo1` (`s01f29:p1`, `p4`, `p6`) xác nhận dịch ngang rồi sửa `dx=-0.4, dy=+0.4`; với `lo2` mở 2–3 box ngẫu nhiên (gồm Car xem camera kiểm ngược hướng 180° + Truck/Bus). |
| Lô của tôi ở vòng 2 (`lo6`) | Xác nhận lỗi cả lô `L-Z` (toàn lô bay cao ~0,45 m); đã chạy `fix_lot.py --dz -0.45` tạo `lo6_fixed.json` (192 box). | 3 box kiểm (`s01f43:p3` +0.39 m, `s01f56:p2` +0.84 m, `s02f34:p7` +0.52 m) đều bay cao; sau sửa `dz=-0.45`, `base-ground` Car `+0.518→+0.068 m`, Cyclist `+0.555→+0.105 m`, cờ `E2` giảm 135→73, điểm LiDAR tăng +13.3%, hết cờ `L-Z` (`L-NONE`). | Bàn giao P2 (Vòng 3) mở ≥ 2 box khác trên `lo6_fixed.json` để xác minh sau sửa. |
| Lô của tôi ở vòng 3 (`lo5`) | Xác nhận `lo5` là `L-NONE`, giữ nguyên pre-label gốc và chọn Release. | Đối chiếu báo cáo Vòng 1–2 (5 box P4 mở ở Vòng 2 đều `OK`, `Car` `+0,143 m` 69% trong bảng, `Cyclist` `+0,026 m` 94% trong bảng) và QC T6 `9/9 OK`; chỉ còn lỗi lẻ `Pedestrian` (`n=10` tản mạn) và `E6` Car. | Không chạy `fix_lot.py` toàn lô để tránh làm hỏng `Car`/`Cyclist`; tổng hợp lỗi lẻ của `lo5` vào `TK-5.md` và `group_report.md`. |
| Một cảnh báo của script mà tôi cho là nhầm | Sau khi sửa `lo1` (`dx=-0.35, dy=+0.35`), `batch_rule_base` báo `lo1` mắc `L-Z` ở riêng `Cyclist` (`0.314 > 0.30`). | `base_minus_ground` của `Car` trên `lo1_fixed.json` là `+0.084 m` (khớp 5 lô khác `+0.091 m`), `Pedestrian` `+0.135 m`; chỉ riêng `Cyclist` vượt ngưỡng 0,014 m do đi trên vỉa hè. | Không áp dụng `dz` lên `lo1` (tránh làm hỏng 142 box `Car`); ghi nhận giới hạn ngưỡng 0,30 m của `batch_rule_base` với `Cyclist`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Box `lo6` `s01f43:p3` (`Car`, `pp_id=919`): nhìn BEV tưởng khớp xe nhưng chuyển sang view bên thấy đáy bay cao `+0,39 m` so với mặt đường (`-1,43` vs `-1,82 m`). | Cùng với `s01f56:p2` (`+0,84 m`) và `s02f34:p7` (`+0,52 m`), toàn bộ lô bị dịch cao đồng nhất trục Z (`135` cờ `E2`). | Không giữ nguyên bản gốc mà áp dụng `--dz -0.45` cho toàn bộ 192 box `lo6`, đưa `E2` từ `135 → 73` và xác minh Vòng 3 + QC `8/8 OK`. |

- **Một quyết định tôi đã đổi sau khi mở box (đưa vào slide 4):** Sau khi sửa `lo1` (`dx=-0,35, dy=+0,35`), bản `batch_report_sau_sua.json` đầu tiên báo `L-Z` trên riêng `Cyclist` (`+0,314 m`), ban đầu nhóm định cân nhắc hạ thêm trục Z; nhưng khi kiểm tra `Car` (`+0,084 m`) và đo thêm điểm thấp nhất **bên trong box** (`-0,048 m`), nhóm đổi quyết định **không hạ Z cho `lo1`** để tránh làm chìm 142 box `Car` và giữ **Release** (`14/14` QC OK).
- **Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu (sau T7):** Tôi giữ nguyên quyết định **Release cả 6 lô** vì mọi chỉ số sau sửa đều về `L-NONE` và QC đạt `60/60 OK`, nhưng vẫn còn lưu ý `lo2` thiếu `pp_id`/`score`/`warn` (khác nguồn/pipeline so với 5 lô còn lại) và các box ma nhiều điểm LiDAR như bụi cây ở `lo3` (`score 0,27–0,37`) — cần bổ sung bước kiểm lọc theo `pp_score` và ảnh camera trong quy trình các đợt sau.

## 3. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - Trả lời: **Lỗi một box (lỗi lẻ)** xuất hiện rời rạc trên từng vật thể (ví dụ 1 box ma `E6` hay 1 box bị che thiếu `E5`) và có thể gặp ở bất kỳ lô nào của model, phải sửa lẻ hoặc ghi phiếu lỗi. **Lỗi cả lô (`L-*`)** là sai lệch hệ thống lặp lại cùng kiểu, cùng chiều trên phần lớn box của một class đủ mẫu (hoặc toàn bộ lô), tách biệt rõ so với các lô còn lại và sửa được bằng một phép biến đổi chung (`fix_lot.py`).
   - Ví dụ xác minh được: Mã **`L-Z`** trên **`lo6`** — số đo `median((z - h/2) - ground_z)` của `Car` (n = 117) là **`+0,518 m`** và `Cyclist` (n = 56) là **`+0,555 m`**, cao hơn ~`+0,44 m` so với trung vị 5 lô còn lại (`+0,079 m` với Car, `+0,116 m` với Cyclist), gây **135 cờ `E2`**. Bất kỳ ai chạy `python src/batch_checks.py data` đều ra đúng các số này và xác minh được trên 3 box `s01f43:p3` (+0,39 m), `s01f56:p2` (+0,84 m), `s02f34:p7` (+0,52 m).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - Trả lời: Chỉ **giữ** phép sửa khi chạy lại `batch_checks.py --fixed ket-qua` thấy lỗi cả lô biến mất (hoặc chỉ số tiến sát nền các lô bình thường), số cờ lỗi giảm mạnh, không làm xấu đi class khác **và** mở xác minh trực tiếp trên ≥ 2 box **khác** với các box Vòng 2 thấy khớp thực tế; nếu chỉ số xấu đi hoặc box xác minh bị lệch ngược lại thì **hoàn tác** ngay.
   - Ví dụ trên **`lo6`** với phép sửa `--dz -0.45`: trước sửa `base_minus_ground_car = +0,518 m`, `base_minus_ground_cyclist = +0,555 m`, **135 cờ `E2`**, tổng điểm LiDAR trong box **40 497**; sau sửa (`lo6_fixed.json`) còn **`+0,068 m`** (Car) và **`+0,105 m`** (Cyclist), cờ `E2` giảm **135 → 73** (−46%), tổng điểm tăng **45 884 (+13,3%)**, hết cờ `L-Z` (`L-NONE`). Cách xác minh: người Vòng 3 (P2) mở ít nhất 2 box **khác** với 3 box P1 đã mở ở Vòng 2 (`s01f43:p3`, `s01f56:p2`, `s02f34:p7`) trên `lo6_fixed.json` ở góc nhìn bên trong CVAT để kiểm tra đáy box đã chạm mặt đường chưa, rồi ghi kết quả vào `audit_log.csv` (`pass=3`).

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Trả lời: Vì lô có **dưới 8 box** đủ điều kiện QC (trong bán kính ngang 50 m), nhóm xem hết toàn bộ 7 box đó (và lệnh `qc_sample.py draw` sẽ tự bù thêm từ các lô khác cho đủ 60 box), bắt buộc chọn quyết định **Hold** (giữ **Hold** cho tới lúc nộp `submit-d25`), và ghi lý do thiếu mẫu vào trường **`qc_shortfall`** của lô đó trong **`ket-qua/diagnosis.json`** (ví dụ `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`), đồng thời ghi `root_cause` hợp lệ (như `"quy trình"`).
