# Báo cáo cá nhân · Day 23

- MSSV: 2A202603075
- Họ và tên: Nguyễn Xuân Khánh
- Tên nhóm: T045

## Phần việc và bằng chứng

**1. Viết `todo7_bai4_pose` trong `src/kiem_cabin.py` (Bài 4, pose 17 điểm).** Hàm duyệt từng `person` trong ảnh OMS và kiểm bốn điều, mỗi điều ứng với một mã quy tắc trong `docs/ma-quy-tac.md`:

- `thieu_pose`: người không có dòng nào trong `pose_points.csv`.
- `pose_occ_out`: có điểm vừa Occluded vừa Outside.
- `pose_thieu_scope`: dưới 6 điểm Visible mà scope chưa ghi `UNCERTAIN_SCOPE`.
- `pose_dao_lr`: x của điểm trái (7, 13) lớn hơn hoặc bằng x của điểm phải (6, 12). Quy tắc là L (số lẻ) phải nằm bên trái ảnh. Hàm không kiểm cổ tay vì khoanh tay là hợp lệ.

Kết quả trên lô luyện CAB-L01: nhóm đạt recall 26/26 và precision 89,7%. Các lỗi Bài 4 trong đáp án (`pose_dao_lr`, `pose_thieu_scope`) đều được bắt. Trên lô chấm CAB-B01, hàm cho 4 cờ: ảnh 23 `ann=160` (`pose_dao_lr`), ảnh 26 `ann=180` (`pose_occ_out`), ảnh 28 `ann=194` (`pose_thieu_scope`), ảnh 31 `ann=206` (`thieu_pose`). Cả 4 đều nằm trong `ket-qua/issue_list.csv` (I-009 đến I-012).

**2. Lập bản đầu `ket-qua/issue_list.csv`.** Bản đầu có 32 dòng gồm cờ OMS, DMS và hồ sơ; sau khi nhóm xác nhận toàn bộ 55 cờ và kiểm mẫu ngoài cờ, file được bổ sung thành 46 dòng (I-001 đến I-038 và 8 lỗi lọt L-001 đến L-008). Mỗi dòng ghi vị trí (ảnh, annotation hoặc tên bảng và khóa dòng), điều khoản guideline, quyết định `loi_that` hoặc `hop_le`, việc cần làm và người xử lý. Ví dụ một cờ hợp lệ: I-015, `cab_2019.mp4` có chữ "GPS tắt khi thu" nhưng không có tọa độ nên không lộ vị trí.

## Điều rút ra

**Cờ cần kiểm tay: ảnh 33 `ann=219` (`thieu_mat_na`).** Script báo người ở S5 có `belt=fastened` nhưng thiếu mặt nạ dây chéo. Mở ảnh bằng `python3 src/xem.py oms lo/CAB-B01 33` thì thấy ngực người này bị che hẳn (`occluded=True`), không có dây nào nhìn thấy. Nếu chỉ làm theo gợi ý của cờ và vẽ thêm mặt nạ thì sẽ vẽ cái không nhìn thấy, trái nguyên tắc "chỉ tô pixel nhìn thấy". Cách sửa đúng là đổi `belt=unknown`. Bài học: cờ chỉ cho biết nơi cần xem, không nói luôn cách sửa. Cờ ở ảnh 38 cũng đúng chỗ nhưng nguyên nhân khác: người #246 nghiêng đầu sang S4 nhưng hông (điểm 12/13, x≈958) nằm trong vùng S3, mà seat tính theo hông, nên phải đổi seat của người sang S3; hai mặt nạ S3 vẫn đúng (I-008).

**Lỗi có thể bỏ lọt.** `todo7_bai4_pose` chỉ kiểm trái/phải ở vai và hông. Nếu hai điểm cùng bị đảo đồng thời thì x vẫn có thể thỏa điều kiện trong một số góc nghiêng. Hàm cũng không kiểm điểm pose có nằm trong box person hay không, và không kiểm lỗi box lỏng hoặc thiếu nhãn child. Khi nhóm mở 10 ảnh OMS không bị cờ mức cao trong CAB-B01 bằng `xem.py oms`, thấy 2 lỗi bị lọt: ảnh 15 trẻ trong ghế trẻ em S4 bị gán S5 (L-007) và ảnh 36 có trẻ trong ghế trẻ em S3 nhưng không có nhãn person (L-008). Số này đã ghi vào Ô 4.