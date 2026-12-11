# Báo cáo cá nhân · Day 25

- **Họ và tên:** Nguyễn Quang Thức
- **MSSV:** 2A202603116
- **Mã vai:** P4
- **Nhóm:** ChillCungAI (K5-L2)

## 1. Phần việc phụ trách

- **Vai trò chính:** Phụ trách QC & quyết định (rút mẫu QC ≥ 60 box `qc.csv`, `decision.md`, `diagnosis.json`, viết `TK-3.md`, ghép 5 slide `ket-qua/present.pdf`).
- **Task CVAT trên máy:** `lo6`
- **Xoay vòng T4:** Vòng 1 (`lo6`) → Vòng 2 (`lo5`) → Vòng 3 (`lo3, lo4`)

## 2. Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Pre-label giúp giảm công vẽ, nhưng các box điểm thấp vẫn cần kiểm trực tiếp | So sánh số box giữ/sửa/xóa trong `prelabel_report.md` | Ưu tiên box score thấp và box có cảnh báo trước khi QC |
| Lô của tôi ở vòng 1 (`lo6`) | Xác nhận lỗi hàng loạt L-Z: box Car và Cyclist bị nâng cao | Car +0.518 m, Cyclist +0.555 m; nhiều cờ E2; các box CVAT đều cho thấy đáy box cách mặt đất | Giữ phép hạ `dz=-0.45`, sau đó xác minh box khác trên bản sửa |
| Lô của tôi ở vòng 2 (`lo5`) | Không thấy lỗi hệ thống; các box kiểm tra đều đúng | 5 box mở trên CVAT đều `OK`; script cũng báo L-NONE | Giữ pre-label gốc, không tạo `lo5_fixed.json` |
| Lô của tôi ở vòng 3 (`lo3, lo4`) | Cả hai bản sửa đều đúng khi kiểm tra lại | `lo3`: hướng Cyclist khớp sau `dyaw=3.1416`; `lo4`: Car bao đúng vật thể sau scale 1.16 | Giữ hai file `_fixed.json` và chọn Release |
| Một cảnh báo của script mà tôi cho là nhầm | `lo1` ban đầu báo L-Z riêng Cyclist ở +0.314 m sau sửa | Chỉ vượt ngưỡng 0.30 m một chút do vỉa hè; Car +0.084 m, Pedestrian +0.135 m và đáy−điểm thấp bên trong box Cyclist là -0.048 m (về `L-NONE` sau khi nâng cấp rule) | Không áp dụng thêm dz cho cả lô; giữ `lo1_fixed.json` và Release (QC 14/14 OK) |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Một Car trong `lo6` bị nâng cao rõ rệt so với mặt đất | Đáy box cao khoảng +0.52 m; sau `dz=-0.45` khe đáy về vùng khoảng 0.1 m | Xác nhận phép sửa theo lô thay vì sửa lẻ từng box |

- **Một quyết định tôi đã đổi sau khi mở box (đưa vào slide 4):** Ban đầu cần giữ `lo6` ở trạng thái Hold để tránh phát hành box bị nâng cao. Sau khi kiểm các box và thấy cùng độ lệch theo trục Z, tôi giữ phép sửa `dz=-0.45` và chuyển lô sang Release sau xác minh.
- **Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu (sau T7):** Tôi giữ quyết định không hạ thêm `lo1` chỉ vì cảnh báo Cyclist +0.314 m; mức vượt ngưỡng rất nhỏ và có thể do mặt đường/vỉa hè, trong khi Car và Pedestrian đã nằm trong vùng bình thường.

## 3. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - Trả lời: Lỗi một box là lỗi rời rạc như E5/E6, chỉ xuất hiện ở một vài vật thể. Lỗi cả lô lặp lại cùng hướng trên nhiều box và nhiều class. Ví dụ `lo6 L-Z`: Car có `base_minus_ground=+0.518 m` trên 117 box và Cyclist `+0.555 m` trên 56 box, khác rõ 5 lô còn lại.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - Trả lời: Chỉ giữ phép sửa khi chỉ số sau sửa tốt hơn và box khác xác nhận trực tiếp. Với `lo6`, Car giảm `+0.518 → +0.068 m`, Cyclist `+0.555 → +0.105 m`, E2 giảm `135 → 73`, điểm LiDAR tăng `40,497 → 45,884`; hai box khác sau sửa vẫn khớp mặt đường.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Trả lời: Xem toàn bộ 7 box đủ điều kiện, chọn `Hold`, ghi lý do thiếu mẫu vào `qc_shortfall` trong `ket-qua/diagnosis.json`, đồng thời ghi `root_cause` hợp lệ. Mẫu QC sẽ bù box từ lô khác nếu cần đủ 60 box.
