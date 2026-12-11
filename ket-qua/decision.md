# Quyết định cho 6 batch · Nhóm ChillCungAI

<!-- Phụ trách chính: P4 & P1 · Đồng bộ số liệu với audit_log.csv (35/40 lượt), fix_log.csv, batch_report_sau_sua.json (6/6 L-NONE) và qc.csv (60/60 OK) -->

Seed QC: `random.seed("ChillCungAI")` · lệnh: `python scripts/qc_sample.py draw data --group ChillCungAI --fixed ket-qua --out ket-qua/qc.csv` · số box: `60` (tất cả `lot_sha256` khớp tệp cuối, mỗi lô ≥ 8 box trong bán kính 50 m)

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
| --- | --- | --- | ---: | ---: | --- | --- |
| lo1 | **Release** | `L-XY` (Car/Cyclist/Pedestrian) | 0 | 0 | `quy trình` | Mở `4` lượt; sửa `lo1_fixed.json` (`dx=-0,35; dy=+0,35`), E7 `92 → 55`, điểm LiDAR `+50,5%`, sau sửa `L-NONE`; QC **`14/14` OK** |
| lo2 | **Release** | `L-NONE` | 0 | 0 | — *(khác nguồn/pipeline)* | Mở `4` lượt (3 Car, 1 Truck) đều OK; giữ pre-label gốc; QC **`10/10` OK** |
| lo3 | **Release** | `L-YAW` (Cyclist) + 3 box ma `E6` | 0 | 0 | `quy trình` (`L-YAW`) / `model` (`E6`) | Mở `8` lượt; sửa `lo3_fixed.json` (`dyaw=3,1416`, xóa 3 box ma), ngược hướng `70% → 43%`, sau sửa `L-NONE`; QC **`9/9` OK** |
| lo4 | **Release** | `L-SIZE` (Car) | 0 | 0 | `quy trình` | Mở `4` lượt; sửa `lo4_fixed.json` (`scale=1,16`, `--keep-base`), Car trong Bảng 4.3 `0% → 53%`, E3 `49 → 2`, sau sửa `L-NONE`; QC **`10/10` OK** |
| lo5 | **Release** | `L-NONE` | 0 | 0 | — *(lỗi lẻ `model` ghi `TK-5`)* | Mở `5` lượt đều OK; giữ pre-label gốc; QC **`9/9` OK** |
| lo6 | **Release** | `L-Z` (Car/Cyclist) | 0 | 0 | `quy trình` | Mở `10` lượt; sửa `lo6_fixed.json` (`dz=-0,45`), Car `+0,518 → +0,068 m`, E2 `135 → 73`, điểm `+13,3%`, sau sửa `L-NONE`; QC **`8/8` OK** |

**Luật quyết định nhóm dùng:** Giữ nguyên luật trong `README.md`. Quyết định áp trên tệp cuối sau khi sửa (`final_file`): một lô được **Release** khi (1) `batch_report_sau_sua.json` hết hẳn cảnh báo lỗi cả lô (`6/6` lô đều là **`L-NONE`** sau khi nâng cấp `batch_rule_base` kiểm thêm `base_minus_diem_thap` loại cảnh báo giả vỉa hè ở `lo1 Cyclist` `+0,314 m` vs `-0,048 m` bên trong box); (2) mẫu xác minh sau sửa ở `audit_log.csv` (`35/40` lượt, không vượt ngân sách) khớp thực tế; và (3) mẫu QC độc lập `60/60` box (`≥ 8` box mỗi lô) có `0` lỗi `nang`, `0` lỗi `chinh` lặp lại. Các lỗi lẻ cố hữu của model (`E5` bỏ sót, `E6` box ma ở vùng xa, `Pedestrian` tản mạn ở `lo5`) không làm hỏng lô và đã được lập 5 phiếu lỗi chi tiết (`TK-1`–`TK-5`) gửi đội model.
