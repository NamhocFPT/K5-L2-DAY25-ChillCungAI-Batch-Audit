# TEAM · Day 25

- Mã nhóm: ChillCungAI
- Lớp: K5-L2

Mỗi người có một mã vai `P1` … `P4`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 2A202603186 | Nguyễn Hoài Nam | P1 | Phụ trách hướng dẫn: kế hoạch (`audit_plan.md`), mã lỗi, luật quyết định, nguyên nhân gốc, Git/tag, báo cáo nhóm |
| 2A202603187 | Đỗ Hoàng Anh | P2 | Phụ trách script (máy chung 6 lô): `batch_checks.py`, `script_note.md`, `fix_lot.py`, `batch_report*.json` |
| 2A202603158 | Nguyễn Quốc Thắng | P3 | Phụ trách nhật ký & lỗi model: `audit_log.csv` (canh ngân sách 40), `fix_log.csv`, `model_defect_report.md`, phiếu lỗi |
| 2A202603116 | Nguyễn Quang Thức | P4 | Phụ trách QC & quyết định: QC ≥ 60 box, `qc.csv`, `decision.md`, `diagnosis.json`, slide `present.html`/`present.pdf` |

## Chia vòng

**Nhóm 3 người**

| Vòng | P1 | P2 | P3 |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa | lo3, lo4 | lo5, lo6 | lo1, lo2 |

**Nhóm 4 người**

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

## Vai trò tóm tắt

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 · Nguyễn Hoài Nam (`2A202603186`) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P2 · Đỗ Hoàng Anh (`2A202603187`) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P3 · Nguyễn Quốc Thắng (`2A202603158`) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P4 · Nguyễn Quang Thức (`2A202603116`) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | *(Nhóm 4 người: P1 nhắc giờ/đổi vòng/tên tệp, P4 ghép slide)* |

**Chia máy CVAT gốc:** Máy chung (giữ đủ `lo1`–`lo6` để chạy script & QC): **P2**. Task CVAT gốc: **P1** (`lo1, lo2`), **P2** (`lo3, lo4`), **P3** (`lo5`), **P4** (`lo6`).

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
