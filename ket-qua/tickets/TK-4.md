# TK-4 · Lỗi lẻ của model trên Pedestrian (lệch đáy & kích thước tản mạn) và box ma E6 ở Car (lo5 và nền 6 lô)

<!-- Phụ trách: P3 (Nguyễn Quốc Thắng · trực tiếp phụ trách Vòng 1 lo5 và chủ trì T5) -->

- **Mã:** TK-4
- **Batch:** lo5 (lỗi nền cũng xuất hiện ở lo1, lo3, lo4, lo6)
- **Mức:** chinh
- **Trạng thái:** mở
- **Kiểu:** E2, E3, E6 (lỗi model cố hữu, không phải lỗi cả lô `L-NONE`)
- **Hiện tượng:** Dù `lo5` không có lỗi cả lô (`Car` đáy − đất `+0,143 m`, 69% trong Bảng 4.3; `Cyclist` `+0,026 m`, 94% trong Bảng 4.3), model PointPillars vẫn phát sinh hai nhóm lỗi lẻ rõ rệt: (1) trên `Pedestrian` (n = 10), trung vị đáy lệch mặt đất `+0,494 m` nhưng tản mạn từ `-0,45 m` đến `+1,06 m` và `80%` box ngoài Bảng 4.3 (trung vị dài `0,982 m` > ngưỡng `0,9 m`, 7 cờ E2, 3 cờ E3, 5 cờ E7); (2) trên `Car`, có `10` box bị cờ `E6` (< 5 điểm LiDAR trong box, chiếm `ti_le_E6 = 0,055` toàn lô; tương tự nền `0,042` ở các lô khác).
- **Bằng chứng:** `ket-qua/batch_report.json` (mục `lo5`: `base_minus_ground_pedestrian = 0,494`, `ti_le_trong_bang_pedestrian = 0,2`, `ngoai_bang_pedestrian = ["l"]`, `ti_le_E6 = 0,055`), `ket-qua/script_note.md` (Mục 2 ghi nhận độ lệch `Pedestrian` lo5 tản mạn `-0,45` đến `+1,06 m`), `ket-qua/flags.csv` (15 cờ trên 7/10 box `Pedestrian` và 10 cờ `E6` trên `Car` ở `lo5`). `[CẬP NHẬT SAU T4: ghi dòng audit_log.csv khi mở kiểm box Pedestrian/Car E6 trên CVAT để xác nhận box ma hay vật xa/bị che]`.
- **Ví dụ:** `Pedestrian`: `s01f18:p21` (E2+E3+E7), `s02f33:p4` (E2+E3+E7), `s05f19:p7` (E2+E3+E7). `Car` nghi box ma `E6`: `s01f18:p9` (E2+E6+E7), `s02f33:p3` (E2+E6+E7), `s04f13:p7` (E6), `s04f58:p12` (E6).
- **Tác động:** Không đủ cấu thành lỗi cả lô (vì `Pedestrian` chỉ 10 box và lệch không đồng hướng, `E6` rải rác ~4–5% ở hầu hết các lô cùng model), nhưng nếu không lọc bằng ngưỡng điểm/độ tin cậy `pp_score` sẽ làm tăng công xóa/sửa tay (0,3 công/box xóa, 0,5 công/box sửa) và gây nhiễu cho nhóm vật thể nhỏ dễ tổn thương (`Pedestrian`).
- **Đề nghị:** Đội model (1) tinh chỉnh ngưỡng điểm tự tin `pp_score` hoặc lọc tối thiểu số điểm LiDAR trong box để giảm `E6` box ma ở cự ly xa; (2) hiệu chỉnh lại anchor chiều dài và ước lượng cao độ Z cho class `Pedestrian` (đặc biệt trên vỉa hè).
- **Đã làm:** Không áp dụng phép dịch/co giãn toàn lô cho `lo5` vì dễ làm hỏng phần `Car`/`Cyclist` đang đúng (`L-NONE`). `[CẬP NHẬT SAU T4/T6: ghi rõ có dùng fix_lot.py --drop xóa box ma đã xác nhận hay giữ nguyên pre-label gốc + kết quả QC lo5]`.
