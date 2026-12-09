# Báo cáo cá nhân · Day 23

- MSSV: 2A202603113
- Họ và tên: Huỳnh Nhật Quang
- Tên nhóm: T045

## Phần việc và bằng chứng

- **Chạy check và đối chiếu report.**
  - Chạy `kiem_cabin.py` trên lô luyện: recall bắt buộc 100% (26/26), precision 89,7%.
  - Chạy lại trên CAB-B01: ra 55 cờ, khớp từng dòng với `ket-qua/report_CAB-B01.csv`.
  - `tests/test_qc.py` pass 8/8.
- **Xác nhận cờ.** Mở cả 55 cờ (xem `ket-qua/issue_list.csv`, I-001 đến I-038).
  - 12 cờ OMS mức cao: mở ảnh bằng `xem.py oms`, ảnh cắt lưu ở `ket-qua/issue/`.
  - 16 cờ DMS: đối chiếu `frames.csv`, `events.csv`, `face_points.csv`; mở `xem.py ear` / `xem.py dms` cho cab_1003, cab_1004, cab_1008.
  - 27 cờ hồ sơ: soát theo khóa dòng trong manifest, phiếu, chia tập và ma trận.
  - Kết quả: 54 cờ đúng, 1 cờ nhầm (I-015). Sửa lại quyết định ở 3 ca "cờ đúng chỗ nhưng sửa khác" (I-007, I-008, I-032) và sửa cách xử lý của I-002 (`age=adult`).
- **Ước lượng phần lọt.** Mở 10 ảnh OMS ngoài cờ, chạy quét phụ MAR và vị trí Bài 3 trên 8 clip, đọc toàn bộ `ghi_chu`. Tìm được 8 lỗi lọt (L-001 đến L-008).
- **Ô 4 và quyết định lô.** Viết `report/team/group_report.md` và chốt **HOLD**. Lý do chính là đồng ý, danh tính và độ phủ (I-016 đến I-024, L-001 đến L-003); phần nhãn mở phiếu Rework song song.
- **Quy tắc nhờ AI.** `ket-qua/prompt_ai.md` (danh tính nâng cao): thử 5 ca sai ra 5 cờ, 5 ca đúng ra 0 cờ; trên CAB-B01 bắt đủ 5 lỗi danh tính, gồm 3 lỗi bản cơ bản bỏ lọt.

## Điều rút ra

Cờ `thieu_mat_na` ở ảnh 38 (ann=246) là ví dụ rõ nhất cho việc **báo cáo là câu hỏi**. Script báo "S4 belt=fastened nhưng thiếu mặt nạ diagonal". Bản nháp issue của nhóm định sửa bằng cách đổi seat của hai mặt nạ #247/#248 từ S3 sang S4.

Khi mở ảnh và đọc toạ độ pose, mình thấy người này nghiêng đầu sang S4, nhưng trung điểm hông (điểm 12/13) ở x≈958, nằm trong vùng S3 của `so_do_ghe.json`. Theo guideline, seat tính theo hông, nên lỗi thật là **seat của người** phải đổi sang S3; hai mặt nạ S3 vẫn đúng.

Nếu sửa theo bản nháp, ta sẽ biến một nhãn đúng thành sai và làm mất cờ của lỗi thật. Từ ca này mình rút ra: với `thieu_mat_na`, luôn kiểm thêm hông (seat) và vai bị che (belt=unknown) trước khi vẽ thêm mặt nạ. Hai kiểm tra này nên đưa vào script dưới dạng quy tắc tùy chọn `seat_theo_hong` và `belt_khong_can_cu`.
