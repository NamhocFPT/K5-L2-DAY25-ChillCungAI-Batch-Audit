# Kế hoạch kiểm định · Nhóm ChillCungAI

<!-- Phụ trách chính: P1 (chủ trì & push trước 15:00), P2 (chạy check_setup.py --counts), P3 & P4 (góp ý phân bổ ngân sách) -->

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- H1: `<batch nào / class nào / kiểu lỗi nào>` vì `<lý do>`. Bác bỏ nếu `<số>`.
- H2:
- H3:

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Truck, Bus, Cyclist, Pedestrian | đáy tham chiếu trong README & `ctx.ground_z` | |
| Trung vị dài/rộng/cao & tỉ lệ trong Bảng 4.3 | Tất cả class | Bảng 4.3 & các lô khác | |
| Độ lệch tâm box vs tâm điểm LiDAR (`ctx.points_in`) | Tất cả class | 0,3 m & các lô khác | |
| Tỉ lệ Cyclist ngược hướng (> 135° vs Car gần nhất ≤ 8 m) | Cyclist | `ctx.neighbors` + xem camera ≥ 2 lần | |
| Tỉ lệ box cảnh báo theo mã E | Tất cả class | Các lô khác | |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | | | | |
| lo2 | 0 | | | | |
| lo3 | 0 | | | | |
| lo4 | 0 | | | | |
| lo5 | 0 | | | | |
| lo6 | 0 | | | | |
| **Cộng** | **0** | | | | **40** |

Cách rút box: `<vd: 3 box bị cảnh báo nặng nhất + 2 box ngẫu nhiên (có seed) mỗi batch>`

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa 3 box, xem góc nhìn bên và camera để xác nhận trước khi sửa cả batch.
- Coi batch không có lỗi hàng loạt khi `<điều kiện>`; vẫn mở ngẫu nhiên `<n>` box để tránh bỏ sót.
- Kết luận là lỗi hàng loạt khi `<điều kiện>`.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

-
