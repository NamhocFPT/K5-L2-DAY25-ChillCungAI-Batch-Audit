# Báo cáo cá nhân · Day 25

- Họ và tên: Đỗ Hoàng Anh
- MSSV: 2A202603187
- Mã vai: P2
- Nhóm: ChillCungAI (K5-L2)

## 1. Phần việc phụ trách

- Vai trò chính: phụ trách script và máy chung giữ đủ 6 lô. Tôi viết `src/batch_checks.py`, chạy ra `batch_report.json`, `flags.csv`, `batch_report_sau_sua.json`, viết `script_note.md` và phiếu lỗi TK-2.
- Task CVAT trên máy tôi: lo3 và lo4, cùng dữ liệu đủ 6 lô trong `data/`.
- Xoay vòng T4: vòng 1 lo3 và lo4, vòng 2 lo1 và lo2, vòng 3 lo6.

## 2. Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | P1 đo T1 trên frame s01f01. Tôi dùng kết quả đó: pre-label giúp tiết kiệm khoảng 70% công sửa, và box có score thấp đáng nghi. | Trong báo cáo T1 của P1, cả 3 box ma đều có score dưới 0,55. | Ở vòng 1, box ma trong lo3 cũng có score thấp (0,27 đến 0,37), nên tôi ưu tiên nghi các box có score dưới 0,4. |
| Lô của tôi ở vòng 1 (lo3, lo4) | lo3 bị L-YAW: cả class Cyclist bị lật ngược hướng. lo4 bị L-SIZE: Car bị co nhỏ. | lo3: script đếm 7 trên 10 Cyclist đi ngược chiều Car gần nhất (70%), các lô khác trung vị 27%. Tôi mở 6 box: 3 box là box ma (pp_id 802, 957, 882), 3 Cyclist thật (787, 101, 439) đều có mũi tên ngược hướng di chuyển khi xem camera. lo4: Car trung vị 3,54 x 1,49 x 1,27 m, không box nào nằm trong Bảng 4.3, trong khi các lô khác là 4,02 x 1,73 x 1,50 m. Hai box tôi mở (156, 405) đều hụt, điểm LiDAR thò ra ngoài đầu xe. | lo3: xoay toàn bộ Cyclist 180 độ và xoá 3 box ma, tỉ lệ ngược còn 3 trên 7. lo4: phóng to Car 1,16 lần và giữ nguyên đáy. Hệ số này đo bằng hai cách cho kết quả gần nhau (1,14 đến 1,18). Sau sửa Car còn 4,11 x 1,72 x 1,48 m, số box lỗi kích thước giảm từ 49 xuống 2. Chờ P4 xác minh. |
| Lô của tôi ở vòng 2 (lo1, lo2) | lo1 bị L-XY, nhóm dịch toàn lô dx -0,35 m và dy +0,35 m (làm trên máy P1). lo2 không có lỗi cả lô. | lo1: script đề xuất dịch khoảng (-0,4; +0,4). Khi dịch như vậy, số điểm LiDAR nằm trong box tăng 46% với Car, 71% với Cyclist và 244% với Pedestrian, các lô khác gần như không tăng. 3 box mở ở frame s01f29 lệch cùng một hướng. Sau sửa hết cảnh báo. lo2: 3 box mở (2 Car, 1 Truck) đều đúng. Lô này không có pp_id, score và warn, Car dài hơn các lô khác (4,39 m). | Hai bộ tham số -0,35/+0,35 và -0,40/+0,40 chỉ cách nhau 0,07 m, nằm trong dung sai 0,15 m. lo2 có thể đến từ model hoặc quy trình khác, cần ghi vào báo cáo lỗi model. Chờ P3 xác minh lo1. |
| Lô của tôi ở vòng 3 (lo6) | Giữ phép sửa hạ toàn lô 0,45 m, không hạ thêm. | Trên task chứa bản đã sửa, tôi mở box 500 (frame s05f41) và 558 (frame s04f47). Khe giữa đáy box và mặt đường còn 0,12 và 0,15 m, trước khi sửa là 0,57 và 0,60 m. Nóc box khớp với nóc xe. Car ở các lô khác cũng cách mặt đường 0,05 đến 0,14 m. | Nếu hạ thêm thì nóc box sẽ cắt vào xe. Khe khoảng 10 cm là thói quen chung của model (vẽ box hơi thấp), nên ghi vào báo cáo lỗi model chứ không sửa. |
| Một cảnh báo của script mà tôi cho là nhầm | Sau khi sửa, lo1 bị báo L-Z trên Cyclist. | Đáy box cao hơn mặt đất xung quanh 0,31 m, vừa vượt ngưỡng 0,30 m. Nhưng so với điểm thấp nhất bên trong box (chỗ bánh xe chạm đất) thì đáy box thấp hơn 0,05 m, bình thường như các lô khác. Lý do là xe đạp đi trên vỉa hè cao hơn lòng đường. Cyclist ở lo4 cũng có hiện tượng này (0,23 m). | Không sửa lo1. Lần sau nên cho script đo cả hai cách trước khi báo L-Z. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Box 439 ở lo3, frame s01f33 (Cyclist, cách xe 8,6 m, 739 điểm). | Script không đánh dấu box này vì không có Car nào trong 8 m để so sánh. Nhưng khi xem camera, mũi tên của box ngược với hướng xe đạp đi. | Box này cho thấy lỗi nằm ở cả class Cyclist chứ không chỉ ở các box bị đánh dấu, nên nhóm xoay toàn bộ 38 Cyclist. |

- Một quyết định tôi đã đổi sau khi mở box (đưa vào slide 4): Lúc đầu tôi chỉ coi lo3 là một dấu hiệu và nghĩ có thể phải để Hold, vì script chỉ dựa trên 10 cặp Cyclist và Car. Khi mở box, 3 trong 5 box bị đánh dấu hoá ra là box ma, nên tín hiệu của script thực chất chỉ còn 4 trên 7 (57%), dưới ngưỡng. Tuy vậy, cả 3 Cyclist thật mà tôi xem, kể cả box 439 không bị đánh dấu, đều ngược hướng. Vì vậy tôi đổi sang kết luận L-YAW và sửa cả class. Sau sửa, tỉ lệ ngược còn 3 trên 7, gần với mức của các lô khác.
- Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu (sau T7): Tôi giữ nguyên toàn bộ 4 phép sửa (`lo1`, `lo3`, `lo4`, `lo6`) và quyết định `6/6 Release` vì sau khi nâng cấp `batch_rule_base` đo thêm điểm thấp nhất trong box, cả 6 lô đều về `L-NONE` và QC đạt `60/60 OK`. Điểm tôi còn phân vân là ngưỡng script được tinh chỉnh sau khi quan sát 6 lô nên dễ khớp riêng bộ này, và ở `lo3` các box ma bụi cây vẫn có 74–126 điểm LiDAR nên cần thêm bộ lọc `pp_score < 0,4` kết hợp kiểm tra camera ở các đợt sau.

## 3. Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - Trả lời: Lỗi một box xuất hiện rải rác, mỗi box sai một kiểu, và model nào cũng có. Ví dụ 3 Cyclist ma trên cây ở lo3. Lỗi cả lô là cùng một sai lệch lặp lại trên cả một class, lệch rõ so với các lô khác và sửa được bằng một phép biến đổi chung. Ví dụ lo4 bị L-SIZE: trung vị kích thước của 135 Car là 3,54 x 1,49 x 1,27 m, cả ba cạnh đều nằm ngoài Bảng 4.3 và không box nào nằm trong bảng. Ở 5 lô khác, Car trung vị là 4,02 x 1,73 x 1,50 m và 51 đến 69% box nằm trong bảng. Ai chạy lại `python src/batch_checks.py data` cũng ra đúng các số này trong `batch_report.json`.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - Trả lời: Tôi giữ phép sửa khi đủ hai điều. Thứ nhất, chạy lại script trên bản đã sửa thì chỉ số về đúng mức các lô khác, hết cảnh báo, và không làm class khác xấu đi. Thứ hai, mở ít nhất 2 box khác với những box đã xem trước đó và thấy box khớp với vật thật. Nếu chỉ số xấu đi hoặc box xác minh lệch theo hướng ngược lại thì hoàn tác. Ví dụ lo6 được hạ 0,45 m: khoảng cách từ đáy box Car đến mặt đất giảm từ 0,52 m xuống 0,07 m, ngang các lô khác (0,05 đến 0,14 m). Tôi mở 2 box chưa ai xem (500 và 558): khe đáy giảm từ khoảng 0,6 m xuống 0,12 và 0,15 m, nóc box khớp nóc xe, nên giữ phép sửa. Hạ thêm thì nóc box sẽ cắt vào xe.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Trả lời: Nhóm xem hết 7 box đó (lệnh rút mẫu QC tự lấy thêm box từ lô khác cho đủ 60), chọn Hold và giữ Hold đến lúc nộp. Trong `ket-qua/diagnosis.json`, ghi trường `qc_shortfall` cho lô đó, ví dụ "Còn 7 box trong bán kính 50 m sau sửa", kèm nguyên nhân gốc hợp lệ (nhãn, model, cảm biến hoặc quy trình). Lý do cũng được ghi trong `decision.md`.
