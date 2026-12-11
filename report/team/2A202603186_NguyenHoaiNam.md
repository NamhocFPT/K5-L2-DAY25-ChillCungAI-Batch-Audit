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
| T1 · Frame đo mốc đối chiếu | | | |
| Lô của tôi ở vòng 1 (`lo1, lo2`) | `lo1`: nghi lỗi cả lô `L-XY` (cả 3 class lệch cùng hướng `dx≈-0.4, dy≈+0.4`). `lo2`: `L-NONE` (không có chỉ số vượt ngưỡng). | `lo1`: dịch `(-0.4, +0.4)` tăng +46% điểm LiDAR trên Car, +71% Cyclist, +244% Pedestrian (5 lô khác ≈0%); có 92 cờ `E7`. `lo2`: `base-ground` Car `+0.079 m`, Car `4.39×1.83×1.56 m`, `tang_diem=0%`, `ti_le_nguoc=0%`, nhưng thiếu `pp_id/score/warn` và có 11 Truck + 4 Bus. | Giao P2 (Vòng 2): mở 3 box `E7` của `lo1` (`s01f29:p1`, `p4`, `p6`) xác nhận dịch ngang rồi sửa `dx=-0.4, dy=+0.4`; với `lo2` mở 2–3 box ngẫu nhiên (gồm Car xem camera kiểm ngược hướng 180° + Truck/Bus). |
| Lô của tôi ở vòng 2 (`lo6`) | Xác nhận lỗi cả lô `L-Z` (toàn lô bay cao ~0,45 m); đã chạy `fix_lot.py --dz -0.45` tạo `lo6_fixed.json` (192 box). | 3 box kiểm (`s01f43:p3` +0.39 m, `s01f56:p2` +0.84 m, `s02f34:p7` +0.52 m) đều bay cao; sau sửa `dz=-0.45`, `base-ground` Car `+0.518→+0.068 m`, Cyclist `+0.555→+0.105 m`, cờ `E2` giảm 135→73, điểm LiDAR tăng +13.3%, hết cờ `L-Z` (`L-NONE`). | Bàn giao P2 (Vòng 3) mở ≥ 2 box khác trên `lo6_fixed.json` để xác minh sau sửa. |
| Lô của tôi ở vòng 3 (`lo5`) | | | |
| Một cảnh báo của script mà tôi cho là nhầm | | | |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | | | |

- **Một quyết định tôi đã đổi sau khi mở box (đưa vào slide 4):**
- **Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu (sau T7):**

## 3. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - Trả lời:

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - Trả lời:

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Trả lời:
