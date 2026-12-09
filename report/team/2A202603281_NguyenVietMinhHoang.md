# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603281
- **Họ và tên:** Nguyễn Viết Minh Hoàng
- **Tên nhóm:** T045 (Lớp K5-L2)

## Phần việc và bằng chứng

- **Hoàn thiện TODO-5 (`todo5_bai3_cau_truc`) và TODO-6 (`todo6_bai2_mat_na`)** trong `src/kiem_cabin.py` (commit `c5629dc`):
  - **TODO-5 (Bài 3 — Facial Landmark 50):** kiểm tra 4 quy tắc theo từng `(clip, frame)` và gộp đoạn liền nhau bằng `gop_frame()`: lặp Point ID trong group (`trung_point_id`), thiếu hẳn một skeleton (`thieu_skeleton`), điểm vừa `occluded=1` vừa `outside=1` (`occ_va_out`), và đảo trái/phải theo ảnh (`dao_trai_phai`: trung bình `x` của `mattrai` 14–21 phải nhỏ hơn `matphai` 22–29; `longmaytrai` 0–4 nhỏ hơn `longmayphai` 5–9).
  - **TODO-6 (Bài 2 — Mặt nạ dây an toàn `seatbelt`):** chuyển polygon COCO sang mặt nạ nhị phân (`PIL.ImageDraw.polygon` + `numpy`) để kiểm tra 3 quy tắc: `person` có `belt=fastened` nhưng ghế đó không có mặt nạ `part=diagonal` (`thieu_mat_na`), cổ tay Visible (pose 10, 11) nằm bên trong mặt nạ dây chéo (`mat_na_phu_tay`), và hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn (`mat_na_trung`).
- **Kiểm thử trên lô luyện (`luyen/CAB-L01`) bằng `src/cham_report.py`:**
  - Tổng 38 cờ; phần bắt buộc đạt **precision 88.9%**, **recall 92.3% (24/26)**, **40/40 điểm script bắt buộc**.
  - Tất cả các loại lỗi thuộc TODO-5 (`trung_point_id`, `occ_va_out`, `dao_trai_phai`) và TODO-6 (`that_day_khong_mask`, `mask_phu_tay`) đều đạt recall **1/1**.
- **Chạy lại script trên lô chấm (`lo/CAB-B01`)** và cập nhật `ket-qua/report_CAB-B01.csv`:
  - Kết quả tổng 51 cờ mức `cao` (loại bỏ 54 cờ báo nhầm thiếu phiếu trên ảnh synthetic của bản CSV cũ).
  - Phần TODO-5 bắt được **4 cờ DMS (Bài 3)**: `cab_1002` (`30-60`, `dao_trai_phai`), `cab_1005` (`200-209`, `trung_point_id`), `cab_1006` (`20-80`, `thieu_skeleton` và `220-230`, `occ_va_out`).
  - Phần TODO-6 bắt được **5 cờ OMS (Bài 2)**: ảnh `17` (`ann=117`, `thieu_mat_na`), ảnh `19` (`ann=131;132`, `mat_na_trung`), ảnh `21` (`ann=146;145`, `mat_na_phu_tay`), ảnh `33` (`ann=219`, `thieu_mat_na`), ảnh `38` (`ann=246`, `thieu_mat_na`).

## Điều rút ra

- **Cờ đúng nhưng cần mở ảnh kiểm tay để xác định chỗ cần sửa:**
  - Khi chạy `todo6_bai2_mat_na` trên `lo/CAB-B01`, quy tắc `thieu_mat_na` gắn cờ cả 3 ảnh `17` (`ann=117`), `33` (`ann=219`) và `38` (`ann=246`), nhưng bản chất lỗi khác nhau:
    - Ở **ảnh 17 (`S2`, `ann=117`)**, người không bị che (`occluded=False`) và đã có mặt nạ `lap` (`ann=118`), chỉ thiếu mặt nạ `diagonal` → cần bổ sung mặt nạ dây chéo ở Bài 2.
    - Ở **ảnh 33 (`S5`, `ann=219`)**, `person` đang có `occluded=True` và hoàn toàn không có mặt nạ dây nào → phải mở ảnh bằng `src/xem.py oms lo/CAB-B01 33` để xác nhận: nếu vùng ngực bị che khuất không nhìn thấy dây thì lỗi nằm ở thuộc tính `belt=fastened` (phải sửa thành `unknown` theo guideline Bài 1), không phải lỗi quên vẽ mặt nạ.
    - Ở **ảnh 38 (`S4`, `ann=246`)**, không có mặt nạ ở `S4` nhưng lại có cặp mặt nạ `diagonal`/`lap` (`ann=247`, `ann=248`) gắn nhãn `seat=S3` dù `S3` không có người → mở ảnh kiểm tra để sửa đúng thuộc tính `seat` của mặt nạ (hoặc của `person`) thay vì vẽ thêm mặt nạ mới.
- **Lỗi script TODO-5/6 có thể bỏ lọt:**
  - `todo5_bai3_cau_truc` chỉ kiểm tra cấu trúc và thứ tự trái/phải, chưa phát hiện điểm landmark lệch nhẹ ra ngoài hộp mặt hoặc nhảy bất thường giữa hai frame liên tiếp (thuộc phần nâng cao Bài 3).
  - `todo6_bai2_mat_na` chỉ kiểm tra cổ tay (pose 10, 11) nằm trong mặt nạ dây chéo nên có thể bỏ lọt trường hợp cẳng tay, điện thoại hoặc đồ vật khác bị mặt nạ dây an toàn tô đè lên; vẫn cần kiểm tra mẫu bằng mắt trên ảnh OMS trước khi chốt lô.
