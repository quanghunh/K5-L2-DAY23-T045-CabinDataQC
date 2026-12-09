# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: T045
- Level/lớp: L2
- URL fork public: https://github.com/quanghunh/K5-L2-DAY23-T045-CabinDataQC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603214 | Vũ Việt Anh | TODO-1 (phiếu đồng ý: thiếu phiếu, sai người, phiếu không hợp lệ, bỏ qua synthetic) và TODO-2 (synthetic ở test, rò rỉ người, ô ma trận thiếu); đối chiếu cờ hồ sơ trên bảng manifest/phiếu | Huỳnh Nhật Quang |
| 2A202603122 | Võ Khắc Xuân Nguyên | TODO-3 (sự kiện ↔ nhãn frame, giá trị ngoài tập, sự kiện chồng) và TODO-4 (EAR theo từng clip, từng mắt) | Huỳnh Nhật Quang |
| 2A202603281 | Nguyễn Viết Minh Hoàng | TODO-5 (cấu trúc Bài 3) và TODO-6 (mặt nạ dây Bài 2); tích hợp và chạy lại `report_CAB-B01.csv` | Huỳnh Nhật Quang |
| 2A202603075 | Nguyễn Xuân Khánh | TODO-7 (pose Bài 4); lập bản đầu `ket-qua/issue_list.csv` (32 dòng) | Huỳnh Nhật Quang |
| 2A202603113 | Huỳnh Nhật Quang | Chạy lại script và grader, xác nhận toàn bộ 55 cờ, kiểm mẫu ngoài cờ (8 lỗi lọt), hoàn thiện issue list, Ô 4 và quyết định lô HOLD, `prompt_ai.md`, soát fork | Nguyễn Xuân Khánh |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Nguyễn Viết Minh Hoàng (tích hợp); Vũ Việt Anh, Võ Khắc Xuân Nguyên, Nguyễn Xuân Khánh (từng TODO) | `src/kiem_cabin.py`; lô luyện CAB-L01: recall bắt buộc 100% (26/26), precision 89,7%; `tests/test_qc.py` 8/8 pass |
| Đối chiếu cờ DMS, OMS và hồ sơ | Huỳnh Nhật Quang (cùng Nguyễn Xuân Khánh, Vũ Việt Anh ở bản đầu) | `ket-qua/issue_list.csv` (46 dòng: I-001…I-038 phủ đủ 55 cờ, L-001…L-008 lỗi lọt); ảnh cắt `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Huỳnh Nhật Quang | `report/team/group_report.md` — quyết định **HOLD**, dẫn mã issue |
| Soát fork và hồ sơ nộp | Huỳnh Nhật Quang | Chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` khớp 55 cờ; `git status --short` trước khi push |
