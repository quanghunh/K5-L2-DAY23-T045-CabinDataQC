# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603281
- **Họ và tên:** Nguyễn Viết Minh Hoàng
- **Tên nhóm:** T045 (Lớp K5-L2)

## Phần việc và bằng chứng

- **Hoàn thiện TODO-5 (`todo5_bai3_cau_truc`) và TODO-6 (`todo6_bai2_mat_na`)** trong `src/kiem_cabin.py` (commit `c5629dc`):
  - **TODO-5 (Bài 3 — Facial Landmark 50):** kiểm tra 4 quy tắc theo từng `(clip, frame)` và gộp đoạn liền nhau bằng `gop_frame()`: lặp Point ID trong group (`trung_point_id`), thiếu hẳn một skeleton (`thieu_skeleton`), điểm vừa `occluded=1` vừa `outside=1` (`occ_va_out`), và đảo trái/phải theo ảnh (`dao_trai_phai`: trung bình `x` của `mattrai` 14–21 phải nhỏ hơn `matphai` 22–29; `longmaytrai` 0–4 nhỏ hơn `longmayphai` 5–9).
  - **TODO-6 (Bài 2 — Mặt nạ dây an toàn `seatbelt`):** chuyển polygon COCO sang mặt nạ nhị phân (`PIL.ImageDraw.polygon` + `numpy`) để kiểm tra 3 quy tắc: `person` có `belt=fastened` nhưng ghế đó không có mặt nạ `part=diagonal` (`thieu_mat_na`), cổ tay Visible (pose 10, 11) nằm bên trong mặt nạ dây chéo (`mat_na_phu_tay`), và hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn (`mat_na_trung`).
- **Kiểm thử trên lô luyện (`luyen/CAB-L01`) bằng `src/cham_report.py`:**
  - Tại mốc commit `c5629dc` (trước khi ghép TODO-7): tổng 38 cờ; phần bắt buộc đạt **precision 88.9%**, **recall 92.3% (24/26)**, **40/40 điểm script bắt buộc**; toàn bộ lỗi thuộc TODO-5 (`trung_point_id`, `occ_va_out`, `dao_trai_phai`) và TODO-6 (`that_day_khong_mask`, `mask_phu_tay`) đều đạt recall **1/1**.
  - Sau khi nhóm tích hợp đủ TODO-1 đến TODO-7 (bản nộp cuối cùng): lô luyện đạt **recall bắt buộc 100% (26/26)**, **precision bắt buộc 89.7%** và `tests/test_qc.py` pass **8/8**.
- **Chạy lại script trên lô chấm (`lo/CAB-B01`)** và cập nhật `ket-qua/report_CAB-B01.csv`:
  - Tại mốc commit `c5629dc`: kết quả 51 cờ mức `cao` (loại bỏ 54 cờ báo nhầm thiếu phiếu trên ảnh synthetic của bản CSV cũ); sau khi ghép thêm 4 cờ TODO-7, bản nộp cuối `ket-qua/report_CAB-B01.csv` có tổng **55 cờ** (khớp với `report/team/group_report.md`).
  - Phần TODO-5 bắt được **4 cờ DMS (Bài 3)**: `cab_1002` (`30-60`, `dao_trai_phai`), `cab_1005` (`200-209`, `trung_point_id`), `cab_1006` (`20-80`, `thieu_skeleton` và `220-230`, `occ_va_out`).
  - Phần TODO-6 bắt được **5 cờ OMS (Bài 2)**: ảnh `17` (`ann=117`, `thieu_mat_na`, **I-004**), ảnh `19` (`ann=131;132`, `mat_na_trung`), ảnh `21` (`ann=146;145`, `mat_na_phu_tay`), ảnh `33` (`ann=219`, `thieu_mat_na`, **I-007**), ảnh `38` (`ann=246`, `thieu_mat_na`, **I-008**).

## Điều rút ra

- **Cờ đúng nhưng cần mở ảnh kiểm tay để xác định chỗ cần sửa:**
  - Khi chạy `todo6_bai2_mat_na` trên `lo/CAB-B01`, quy tắc `thieu_mat_na` gắn cờ cả 3 ảnh `17` (`ann=117`), `33` (`ann=219`) và `38` (`ann=246`), nhưng bản chất lỗi khác nhau (đã đối chiếu trong `ket-qua/issue_list.csv` và `report/team/group_report.md`):
    - **I-004 — Ảnh 17 (`S2`, `ann=117`):** người không bị che (`occluded=False`) và đã có mặt nạ `lap` (`ann=118`), chỉ thiếu mặt nạ `diagonal` → vẽ bổ sung mặt nạ dây chéo ở Bài 2.
    - **I-007 — Ảnh 33 (`S5`, `ann=219`):** `person` có `occluded=True` (vai 6/7 và ngực bị vật che) và không có mặt nạ dây nào → khi mở ảnh xác nhận không thấy dây thì lỗi nằm ở thuộc tính `belt=fastened`, phải sửa thành `belt=unknown` (Bài 1), không vẽ thêm mặt nạ.
    - **I-008 — Ảnh 38 (`S4`, `ann=246`):** không có mặt nạ ở `S4` nhưng có cặp mặt nạ `diagonal`/`lap` (`ann=247`, `ann=248`) ở `S3` → mở ảnh kiểm tra thấy đầu nghiêng sang `S4` nhưng hông (`pose 12/13`) nằm trong vùng `S3`, nên phải sửa `seat` của `person` từ `S4` về `S3` và giữ nguyên mặt nạ `S3`.
- **Lỗi script TODO-5/6 có thể bỏ lọt:**
  - `todo5_bai3_cau_truc` chỉ kiểm tra cấu trúc và thứ tự trái/phải, chưa phát hiện điểm landmark lệch nhẹ ra ngoài hộp mặt hoặc nhảy bất thường giữa hai frame liên tiếp (thuộc phần nâng cao Bài 3).
  - `todo6_bai2_mat_na` chỉ kiểm tra cổ tay (pose 10, 11) nằm trong mặt nạ dây chéo nên có thể bỏ lọt trường hợp cẳng tay, điện thoại hoặc đồ vật khác bị mặt nạ dây an toàn tô đè lên; vẫn cần kiểm tra mẫu bằng mắt trên ảnh OMS trước khi chốt lô.
