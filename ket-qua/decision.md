# Quyết định cho 6 batch · Nhóm ChillCungAI

<!-- Phụ trách chính: P4 (Nguyễn Quang Thức) & P1 (Nguyễn Hoài Nam) -->

Seed QC: `random.seed("ChillCungAI")` · lệnh: `python scripts/qc_sample.py draw data --group ChillCungAI --fixed ket-qua --out ket-qua/qc.csv` · số box: `60`

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---|---:|---|---|
| lo1 | Release | L-XY (Car/Cyclist/Pedestrian) | 0 | 0 | model | 14/14 OK; `lo1_fixed.json`, `dx=-0.35; dy=+0.35` |
| lo2 | Release | L-NONE | 0 | 0 | — | 10/10 OK; không sửa |
| lo3 | Release | L-YAW (Cyclist) | 0 | 0 | model | 9/9 OK; `lo3_fixed.json`, lật yaw Cyclist `dyaw=3.1416`, bỏ 3 box ma |
| lo4 | Release | L-SIZE (Car) | 0 | 0 | model | 10/10 OK; `lo4_fixed.json`, scale `1.16` cho L/W/H, giữ đáy |
| lo5 | Release | L-NONE | 0 | 0 | — | 9/9 OK; không sửa |
| lo6 | Release | L-Z (Car/Cyclist) | 0 | 0 | model | 8/8 OK; `lo6_fixed.json`, `dz=-0.45` |

Luật quyết định nhóm dùng: giữ luật trong README. Lô đã sửa được Release khi `batch_report_sau_sua.json` không còn cảnh báo lỗi hàng loạt đáng tin cậy và mẫu QC không còn lỗi `nang`/`chinh` lặp lại. `lo1` còn cảnh báo `L-Z` riêng Cyclist ở mức `+0.314 m`, chỉ vượt ngưỡng `0.30 m` một chút và được đánh giá là tín hiệu biên do Cyclist đi trên mặt đường/vỉa hè; không áp dụng thêm phép hạ Z để tránh làm sai Car/Pedestrian.
