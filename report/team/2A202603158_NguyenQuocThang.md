# Báo cáo cá nhân · Day 25

- **Họ và tên:** Nguyễn Quốc Thắng
- **MSSV:** 2A202603158
- **Mã vai:** P3
- **Nhóm:** ChillCungAI (K5-L2)

## 1. Phần việc phụ trách

- **Vai trò chính:** Phụ trách nhật ký & báo cáo lỗi model: quản lý `ket-qua/audit_log.csv` (canh ngân sách ≤ 40 lượt soi bằng `scripts/audit_report.py`), quản lý `ket-qua/fix_log.csv`, chủ trì T5 với `ket-qua/model_defect_report.md` và điều phối/soạn bộ phiếu lỗi `ket-qua/tickets/TK-1.md` … `TK-4.md`.
- **Task CVAT trên máy:** `lo5`
- **Xoay vòng T4:** Vòng 1 (`lo5`) → Vòng 2 (`lo3, lo4`) → Vòng 3 (`lo1, lo2`)

## 2. Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | `[ĐIỀN SAU KHI CÓ SỐ T1]` | `[ĐIỀN số giữ/sửa/xóa/thêm và công sửa từ prelabel.py cost]` | `[Đối chiếu với ket-qua/prelabel_report.md]` |
| Lô của tôi ở vòng 1 (`lo5`) | **`L-NONE` (không có lỗi cả lô)**; chỉ có lỗi lẻ của model trên `Pedestrian` và `E6` rải rác ở `Car`. | Trong `batch_report.json`: `Car` (n = 114) có `base_minus_ground = +0,143 m`, kích thước `4,116 × 1,741 × 1,504 m` (69% trong Bảng 4.3), `tang_diem_trong_box = 0,0`; `Cyclist` (n = 49) có `base_minus_ground = +0,026 m`, 94% trong bảng, `ti_le_nguoc = 23%` (3/13 cặp). Riêng `Pedestrian` (n = 10) lệch đáy `+0,494 m` nhưng tản mạn (`-0,45` đến `+1,06 m`, `script_note.md`), 80% ngoài bảng; `Car` có 10 cờ `E6`. | Không chạy phép biến đổi toàn lô cho `lo5`. Bàn giao Vòng 2 (P4) mở 2–3 box kiểm tra chéo (1 `Car` E6 như `s01f18:p9` hoặc `s04f13:p7`, 1 `Pedestrian` như `s01f18:p21`, 1 `Car` ngẫu nhiên xem camera đầu–đuôi); đưa lỗi lẻ `Pedestrian`/`E6` vào `TK-4.md`. |
| Lô của tôi ở vòng 2 (`lo3, lo4`) | `[ĐIỀN SAU KHI MỞ CVAT VÒNG 2 — sơ bộ: lo4 có dấu hiệu rất rõ L-SIZE trên Car; lo3 nghi L-YAW trên Cyclist cần camera xác nhận]` | Từ `batch_report.json`: **`lo4`** có `Car` trung vị `3,540 × 1,486 × 1,274 m`, 0% trong Bảng 4.3 (48 cờ `E3`), `Cyclist` vẫn 97% trong bảng; **`lo3`** có 7/10 = 70% `Cyclist` ngược chiều `Car` trong 8 m (trung vị lô khác 27%). | Mở tối đa 3 box/lô trên máy giữ task gốc (máy P2) theo danh sách `local/p3_audit_shortlist.md`: xem ảnh camera `lo3` (`Cyclist`) để chốt có xoay `dyaw = 3,1416` không; xem view bên `lo4` (`Car`) để chốt scale + `--keep-base` rồi ghi `audit_log.csv` và `fix_log.csv`. |
| Lô của tôi ở vòng 3 (`lo1, lo2`) | `[ĐIỀN SAU KHI MỞ CVAT VÒNG 3 — mục tiêu xác minh lo1_fixed.json sau dịch XY và kiểm chéo lo2 L-NONE]` | Từ `batch_report.json`: **`lo1`** gốc lệch ngang đồng loạt cả 3 class (`de_xuat_dx_dy = [-0,4, +0,4]`, 92 cờ `E7`); **`lo2`** gốc `L-NONE` nhưng thiếu `pp_id`/`pp_score`/`warn`, `Car` dài `4,386 m` và có `Truck`/`Bus`. | Mở ≥ 2 box **khác Vòng 2** trên bản `lo1_fixed.json` (và kiểm lại `batch_report_sau_sua.json`) để xác nhận giữ hay hoàn tác; kiểm chéo 2 box `lo2` (gồm `Truck`/`Bus` hoặc `Car` xem camera đầu–đuôi) rồi ghi `audit_log.csv`. |
| Một cảnh báo của script mà tôi cho là nhầm | Cờ `E2`/`L-Z` trên `Pedestrian` của `lo5` (7/10 box bị `rule_base` gắn cờ, trung vị `+0,494 m`) **không phải lỗi cả lô**; tương tự phép dò dịch `lo4 Car` `(-0,4; -0,1)` (+21% điểm) là **cảnh báo giả `L-XY`** do box `Car` bị co nhỏ. | Trong `script_note.md`, độ lệch đáy `Pedestrian` ở `lo5` tản mạn từ `-0,45 m` tới `+1,06 m` (chỉ có n = 10 < `MIN_N = 20`, không tồn tại một phép `dz` chung); còn ở `lo4`, `Cyclist`/`Pedestrian` dịch ≈ `0%` nên dịch `Car` chỉ là hiệu ứng phụ của `L-SIZE`. | Giữ `lo5` là `L-NONE` (đưa `Pedestrian` vào phiếu lỗi `TK-4.md`); với `lo4`, chỉ sửa `L-SIZE` cho `Car` trước, không dịch XY theo nhiễu phụ, rồi đo lại `batch_report_sau_sua.json`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `[ĐIỀN SAU KHI MỞ CVAT T4]` | `[Ghi rõ lot, frame, box_id, class và dấu hiệu thấy trên view bên / ảnh camera]` | `[Ghi cách xử lý đã cập nhật trong audit_log.csv / fix_log.csv]` |

- **Một quyết định tôi đã đổi sau khi mở box (đưa vào slide 4):** `[ĐIỀN SAU KHI MỞ CVAT T4 — ví dụ: đổi nhận định trên lo3 Cyclist hoặc chọn/bỏ --keep-base trên lo4 sau khi xem view bên & camera, kèm số liệu cụ thể]`.
- **Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu (sau T7):** `[ĐIỀN SAU T7 KHI COACH CÔNG BỐ ĐÁP ÁN]`.

## 3. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - Trả lời:
     - **Khác biệt bản chất:** **Lỗi một box** (`E1–E8`) là sai sót cục bộ, rời rạc hoặc lệch theo nhiều hướng khác nhau trên từng vật thể riêng lẻ (thường do giới hạn tự nhiên của model như vật xa/bị che gây box ma `E6`, hay `Pedestrian` ở `lo5` chỉ có 10 box nhưng lệch đáy tản mạn từ `-0,45 m` đến `+1,06 m`), không sửa được bằng một phép biến đổi chung. Ngược lại, **lỗi cả lô** (`L-Z`, `L-SIZE`, `L-XY`, `L-YAW`, `L-OTHER`) là sai lệch mang tính **hệ thống**, lặp lại **cùng một chiều và biên độ tương đồng** trên phần lớn box của ít nhất một class đủ mẫu (`n ≥ 20`), tách biệt rõ so với các lô còn lại của cùng model (thường bắt nguồn từ sai `quy trình` hoặc `cảm biến`) và có thể khắc phục hàng loạt bằng một phép dịch/xoay/co giãn (`fix_lot.py`).
     - **Ví dụ có số đo xác minh được — mã `L-Z` ở `lo6`:** Chạy `python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv` cho kết quả (`batch_rule_base`): trung vị độ lệch đáy box so với mặt đất cục bộ `median((z - h/2) - ctx.ground_z)` của `Car` là **`+0,518 m`** (`n = 117`, đáy trung vị `-1,230 m` so với tham chiếu `-1,74 m`) và của `Cyclist` là **`+0,555 m`** (`n = 56`), trong khi trung vị 5 lô còn lại chỉ là **`+0,079 m`** (`Car`) và **`+0,116 m`** (`Cyclist`), đồng thời `flags.csv` ghi nhận **`135` cờ `E2`** trên `lo6` (cao hơn hẳn mức `15–61` ở 5 lô khác). Bất kỳ ai chạy lại lệnh trên và mở view bên 2–3 box (ví dụ `s01f43:p3`, `s01f56:p3`) đều xác minh được ngay toàn bộ box cùng bay cao ~`+0,52 m`.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - Trả lời:
     - **Tiêu chí giữ hay hoàn tác:** Một phép sửa toàn lô chỉ được **giữ lại** khi thỏa đồng thời 2 lớp bằng chứng độc lập:
       1. **Bằng chứng định lượng toàn lô (`batch_report_sau_sua.json`):** Chạy lại `python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json`; cờ `L-*` của lô phải biến mất, chỉ số mục tiêu tiến sát về mức nền của các lô tốt, và không làm tăng đột biến các mã lỗi E khác hay ảnh hưởng xấu sang class khác.
       2. **Bằng chứng trực quan trên CVAT (Vòng 3):** Mở kiểm lại **ít nhất 2 box khác hoàn toàn với các box đã mở ở Vòng 2** (chọn ở các frame khác nhau trong bán kính 50 m, đẩy `lo<n>_fixed.json` lên task kiểm tra và ghi đủ `opened=Y` vào `audit_log.csv`); nhìn từ góc nhìn bên, BEV và ảnh camera xác nhận box mới ôm đúng cụm điểm LiDAR, đáy chạm mặt đường và đúng hướng đầu xe.
       - Nếu chỉ số sau sửa không cải thiện/xấu đi, xuất hiện lệch ngược chiều ở box xác minh Vòng 3, hoặc làm công sửa tệp cuối tăng lên (vượt 1,2 lần bản gốc sẽ bị tính là lô hỏng), phải **hoàn tác** ngay (xóa/đưa bản thử khỏi `ket-qua/` về `local/` rồi hiệu chỉnh lại tham số hoặc giữ `Hold`).
     - **Ví dụ chỉ số trước và sau sửa + cách xác minh trên box khác:** Với **`lo6` (`L-Z`)** (hoặc **`lo1` (`L-XY`)** mà P3 trực tiếp xác minh ở Vòng 3):
       - **Trước sửa (`batch_report.json`):** Ở `lo6`, `base_minus_ground_car = +0,518 m`, `base_minus_ground_cyclist = +0,555 m`, có `135` cờ `E2`. (Ở `lo1`, dịch tốt nhất `(-0,4; +0,3..+0,4) m` cho `tang_diem_trong_box_car = +46%`, `cyclist = +71%`, `pedestrian = +244%` và `92` cờ `E7`.)
       - **Sau sửa (`batch_report_sau_sua.json`):** `[CẬP NHẬT SỐ THỰC TẾ SAU T4 — ví dụ sau fix_lot.py --dz -0.52 (lo6) hoặc --dx -0.4 --dy 0.4 (lo1): ghi rõ giá trị chỉ số mới nằm trong dung sai ±0,1 m / tăng điểm ≈ 0% và số cờ E2/E7 giảm xuống bao nhiêu]`.
       - **Xác minh trên box khác:** Chọn tối thiểu 2 box thuộc các frame chưa mở ở Vòng 2 (ví dụ với `lo1` Vòng 3: `s03f49:p5`, `s04f15:p21` hoặc `s03f21:p5` — khác hoàn toàn các box Vòng 2 ở `s01f29`/`s01f59`), mở xem trên CVAT đối chiếu cụm điểm LiDAR & camera và ghi kết quả vào `audit_log.csv` (`pass=3`, `reviewer=P3`, `opened=Y`) và cột `rechecked` của `fix_log.csv`.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Trả lời:
     - **Cách kiểm QC:** Vì 7 box nhỏ hơn ngưỡng tối thiểu 8 box/lô trong bán kính 50 m, lệnh `qc_sample.py draw` sẽ rút **toàn bộ 7 box** đủ điều kiện của lô đó (và bù thêm từ các lô khác cho đủ tổng ≥ 60 box); nhóm phải **xem hết cả 7 box** này.
     - **Quyết định chọn:** Chọn **`Hold`** và **giữ nguyên `Hold` cho đến lúc nộp cuối (`submit-d25`)** (không được đổi sang `Release` hay `Rework` trong `verdict_revised.json` vì không đủ mẫu QC để kết luận).
     - **Ghi ở đâu:**
       1. Trong **`ket-qua/diagnosis.json`**: tại mục của lô đó, đặt `"verdict": "Hold"`, điền trường **`"qc_shortfall"`** nêu rõ lý do thiếu mẫu (ví dụ: `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`), và điền `"root_cause"` hợp lệ (`nhãn`, `model`, `cảm biến` hoặc `quy trình`).
       2. Trong **`ket-qua/decision.md`**: ghi rõ số box QC thực tế (7 box), seed rút mẫu (`random.seed("ChillCungAI")`) và lý do giữ `Hold` cho lô đó.
