# Báo cáo nhóm · Day 25

- **Mã nhóm:** ChillCungAI
- **Lớp / Level:** K5-L2
- **Phân công:** Xem chi tiết tại [TEAM.md](../../TEAM.md)
- **Ngân sách mở box T4:** **`35 / 40`** lượt soi hợp lệ (`budget_left = 5`, không vượt ngân sách; `P1: 9`, `P2: 12`, `P4: 14`; P3 đối soát nhật ký, phân tích khoảng cách & chủ trì T5)
- **Đo mốc đối chiếu T1 (`s01f01`):** Sửa pre-label tốn `8,4` công so với `28,0` công vẽ mới (tiết kiệm **`70,0%`**); `12/12` `Car` có `pp_score ≥ 0,80` khớp 100% Day 24 v1; `3` box ma đều có `pp_score ≤ 0,552` và `7` vật bị bỏ sót (`E5`).

## 1. Tổng hợp 6 batch

| Batch | Chẩn đoán ban đầu (`L-*`) | Phép sửa giữ lại | Kết quả sau sửa (`batch_report_sau_sua.json`) | Kết quả QC (`qc.csv`, seed `"ChillCungAI"`) | Quyết định (`lock-d25`) | Quyết định cuối (`submit-d25`) | Nguyên nhân gốc |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lo1 | **`L-XY`** (Car/Cyclist/Pedestrian, 92 `E7`) | `lo1_fixed.json`: `--dx -0.35 --dy 0.35` (220 box) | **`L-NONE`** · `E7` `92 → 55` (−40,2%), điểm LiDAR `30 406 → 45 760` (+50,5%); Cyclist đáy−điểm thấp trong box `= -0,048 m` | **`14/14` OK** (0 `nang`, 0 `chinh`) | **Release** | **Release** | `quy trình` |
| lo2 | **`L-NONE`** (thiếu `pp_id`/`score`/`warn`, có Truck/Bus) | Giữ nguyên pre-label gốc | **`L-NONE`** · `ti_le_E2=0,132`, `E6=0,009`, `E7=0,088` thấp nhất 6 lô; 4 box mở OK | **`10/10` OK** (0 `nang`, 0 `chinh`) | **Release** | **Release** | — *(khác nguồn/pipeline)* |
| lo3 | **`L-YAW`** (Cyclist 7/10 ngược Car) + 3 box ma `E6` | `lo3_fixed.json`: `--class Cyclist --dyaw 3.1416` (38 box) + `--drop` 3 box ma bụi cây (`pp_id 802, 957, 882`) | **`L-NONE`** · tỉ lệ ngược `70% → 43%` (3/7), `183 → 180` box, `ti_le_E6 = 0,022` | **`9/9` OK** (0 `nang`, 0 `chinh`) | **Release** | **Release** | `quy trình` (`L-YAW`) / `model` (`E6`) |
| lo4 | **`L-SIZE`** (Car `3,54×1,49×1,27 m`, 0% Bảng 4.3, 49 `E3`) | `lo4_fixed.json`: `--class Car --scale-l 1.16 --scale-w 1.16 --scale-h 1.16 --keep-base` (135 box) | **`L-NONE`** · Car `4,11×1,72×1,48 m`, trong Bảng 4.3 `0% → 53%`, `E3` `49 → 2` (−95,9%) | **`10/10` OK** (0 `nang`, 0 `chinh`) | **Release** | **Release** | `quy trình` |
| lo5 | **`L-NONE`** (lỗi lẻ `Pedestrian` n=10 tản mạn & 10 `E6` Car) | Giữ nguyên pre-label gốc | **`L-NONE`** · Car `+0,143 m` (69% bảng), Cyclist `+0,026 m` (94% bảng); 5 box mở OK | **`9/9` OK** (0 `nang`, 0 `chinh`) | **Release** | **Release** | — *(lỗi lẻ `model` ghi `TK-5`)* |
| lo6 | **`L-Z`** (Car `+0,518 m`, Cyclist `+0,555 m`, 135 `E2`) | `lo6_fixed.json`: `--dz -0.45` (192 box) | **`L-NONE`** · Car `+0,068 m`, Cyclist `+0,105 m`, `E2` `135 → 73` (−45,9%), điểm LiDAR `40 497 → 45 884` (+13,3%) | **`8/8` OK** (0 `nang`, 0 `chinh`) | **Release** | **Release** | `quy trình` |

## 2. Dẫn chứng trong thư mục bài nộp

- Kế hoạch & ngân sách (kèm 5 dòng `thay đổi` sau khóa): [audit_plan.md](../../ket-qua/audit_plan.md)
- Đo mốc đối chiếu T1: [prelabel_report.md](../../ket-qua/prelabel_report.md)
- Script & ghi chú: [batch_checks.py](../../src/batch_checks.py), [script_note.md](../../ket-qua/script_note.md), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv)
- Nhật ký mở box & sửa: [audit_log.csv](../../ket-qua/audit_log.csv) (`35/40` lượt), [fix_log.csv](../../ket-qua/fix_log.csv), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json) (`6/6 L-NONE`), và 4 tệp đã sửa `lo1_fixed.json`, `lo3_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json`
- Báo cáo lỗi model & 5 phiếu lỗi: [model_defect_report.md](../../ket-qua/model_defect_report.md), [TK-1.md](../../ket-qua/tickets/TK-1.md), [TK-2.md](../../ket-qua/tickets/TK-2.md), [TK-3.md](../../ket-qua/tickets/TK-3.md), [TK-4.md](../../ket-qua/tickets/TK-4.md), [TK-5.md](../../ket-qua/tickets/TK-5.md)
- QC & quyết định: [qc.csv](../../ket-qua/qc.csv) (`60/60 OK`), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json)
- Slide trình bày 5 trang: [present.pdf](../../ket-qua/present.pdf)
- Báo cáo cá nhân & Exit Ticket (4/4 thành viên): [P1 · 2A202603186](2A202603186_NguyenHoaiNam.md), [P2 · 2A202603187](2A202603187_DoHoangAnh.md), [P3 · 2A202603158](2A202603158_NguyenQuocThang.md), [P4 · 2A202603116](2A202603116_NguyenQuangThuc.md)

## 3. Kết luận sau phản biện và điều nhóm bỏ sót

- **Điều nhóm bỏ sót & giới hạn tự nhận diện:**
  1. **Box ma có nhiều điểm LiDAR lọt qua script:** Ở `lo3`, `rule_points` (`< 5` điểm) bỏ sót `3` box ma `Cyclist` (`pp_id 802, 957, 882`; `score 0,27–0,37`) vì bụi cây/cây vẫn có `74–126` điểm, khiến tín hiệu `L-YAW` ban đầu bị phồng từ `4/7 (57%)` lên `7/10 (70%)`. Chỉ khi mở ảnh camera mới tách được box ma và xác nhận `3/3` `Cyclist` thật (kể cả `pp_id=439` ở `8,6 m` không bị cờ) thực sự ngược `180°`.
  2. **Thiên lệch mặt đất vòng ngoài trên vỉa hè:** Phiên bản đầu của `batch_rule_base` báo nhầm `L-Z` cho `lo1 Cyclist` sau sửa (`+0,314 m > 0,30 m`) vì lòng đường thấp hơn vỉa hè; bổ sung đo `base_minus_diem_thap` (đáy trừ điểm thấp nhất **bên trong box** `= -0,048 m`) đã loại bỏ cảnh báo giả và tránh sửa hỏng 220 box của `lo1`.
  3. **Vùng chưa kiểm hết:** Nhóm chưa đo chất lượng box ngoài bán kính `50 m`, chưa rà toàn bộ `E4`/`E5`/`E8` trên 1 092 box (chỉ soi qua `35` lượt T4 và `60` box QC), và chưa có đủ mẫu (`n < 20`) để kết luận thống kê cả lô cho `Pedestrian`, `Truck`, `Bus`. Ngoài ra `lo2` thiếu `pp_id`/`score`/`warn` nên cần theo dõi riêng nguồn dữ liệu ở vòng sau.
- **Lý do giữ nguyên quyết định (`6/6 Release`, không tạo `verdict_revised.json`):**
  - Toàn bộ `4` lô lỗi hệ thống (`lo1`, `lo3`, `lo4`, `lo6`) đều đã được xác nhận trực quan bằng CVAT trước sửa, sửa đúng phạm vi bằng `fix_lot.py`, đưa cả **`6/6` lô về `L-NONE`** trên `batch_report_sau_sua.json`, xác minh lại trên các box mới (`OK`) và vượt qua mẫu QC độc lập **`60/60 OK`** (`≥ 8` box mỗi lô, `0` lỗi `nang`, `0` lỗi `chinh`, `lot_sha256` khớp bản cuối).
  - Các sai số còn lại (`E5` bỏ sót, `E6` box ma tập trung `92,3%` ở `≥ 15 m`, `Pedestrian` tản mạn ở `lo5`) là lỗi lẻ tự nhiên của model, không làm lô hỏng và đã được lập 5 phiếu lỗi `TK-1`–`TK-5` gửi đội model.
