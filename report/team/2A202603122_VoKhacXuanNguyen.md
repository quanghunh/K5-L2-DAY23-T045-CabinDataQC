# Báo cáo cá nhân · Day 23

- MSSV: 2A202603122
- Họ và tên: Võ Khắc Xuân Nguyên
- Tên nhóm: T045

## Phần việc và bằng chứng

- **Phần việc thực hiện**: Hoàn thiện **TODO-3** (`todo3_dms_su_kien_vs_frame`) và **TODO-4** (`todo4_dms_ear`) trong `src/kiem_cabin.py`:
  - **TODO-3 (DMS)**: Đối chiếu hai chiều giữa `events.csv` và nhãn từng frame trong `frames.csv` (`su_kien_vs_frame`, `frame_thieu_su_kien`), bổ sung kiểm tra nhãn ngoài tập `GIA_TRI` (`gia_tri_khong_hop_le`) và hai sự kiện cùng loại chồng nhau (`chong_lan`).
  - **TODO-4 (DMS × Bài 3)**: Tính EAR từng mắt (`mattrai`, `matphai`) bằng `ear_mat()`, lấy ngưỡng riêng cho từng clip và từng mắt (`0.45 * median(EAR khi eye=open)`), bắt các đoạn liên tục `>= 5` frame có `eye=open` nhưng EAR dưới ngưỡng (`ear_vs_nhan`).
- **Bằng chứng kiểm thử trên lô luyện (`luyen/CAB-L01`)**:
  - Phần DMS sinh 11 cờ (trong tổng 40 cờ toàn lô), trong đó 6 cờ từ TODO-3 & TODO-4:
    - `su_kien_vs_frame` (2 cờ): `cab_9001` (`156-213`), `cab_9004` (`142-159`).
    - `frame_thieu_su_kien` (2 cờ): `cab_9001` (`56-113`), `cab_9002` (`80-123`).
    - `ear_vs_nhan` (2 cờ): `cab_9004` (`142-159`, mắt trái `< 0.13` và mắt phải `< 0.14`).
  - Các loại lỗi DMS thuộc phạm vi TODO-3 & TODO-4 đều đạt recall **1/1**: `ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`.
- **Bằng chứng chạy trên lô chính (`lo/CAB-B01`)**:
  - Tổng cộng **55 cờ**, trong đó phần DMS có **16 cờ** (10 cờ từ TODO-3 & TODO-4):
    - `su_kien_vs_frame` (3 cờ): `cab_1001` (`286-348`), `cab_1004` (`92-109`), `cab_1007` (`189-194`).
    - `frame_thieu_su_kien` (2 cờ): `cab_1001` (`226-288`), `cab_1003` (`230-277`).
    - `gia_tri_khong_hop_le` (1 cờ): `cab_1004` (`300-304`, `gaze ngoài tập giá trị`).
    - `chong_lan` (1 cờ): `cab_1007` (`156-185`, `dòng 9 và 10 chồng nhau`).
    - `ear_vs_nhan` (3 cờ): `cab_1003` (`154-171`, `mattrai` < `0.09`, 18 frame), `cab_1004` (`92-109`, `mattrai` < `0.13` và `matphai` < `0.14`, 18 frame).

## Điều rút ra

- **Cờ cần kiểm tay (`ear_vs_nhan`)**: Ở `cab_1003` (`154-171`), chỉ riêng `mattrai` có EAR < 45% mức mở (`0.09`) trong 18 frame dù nhãn là `eye=open`. Cờ này chưa kết luận ngay được lỗi thuộc về người gán nhãn `eye` hay do điểm landmark Bài 3 bị lệch (ví dụ lóa kính hoặc che khuất một bên mắt), nên cần mở video tại đoạn frame `154-171` để kiểm tra trực quan rồi mới phân loại cho đội gán nhãn sửa. Nhóm đã mở frame 162: mắt trái vẫn mở, có vệt lóa trên kính và 8 điểm `mattrai` bị dẹt lại, nên đây là lỗi điểm Bài 3 chứ không phải nhãn `eye` → giữ `eye=open`, đặt lại điểm `mattrai` (I-032 trong `issue_list.csv`).
- **Hiện tượng cờ trùng và lỗi có thể bỏ lọt**:
  - Do TODO-4 kiểm tra độc lập từng mắt (`mattrai` và `matphai`), khi cả hai mắt cùng xuống dưới 45% mức mở (như `cab_1004` `92-109` hoặc `cab_9004` `142-159`), script sinh ra 2 cờ trên cùng đoạn frame (và trong `cab_1004` `92-109` còn trùng với `su_kien_vs_frame`). Khi tổng hợp `issue_list.csv` cần gom các cờ cùng đoạn để tránh đếm trùng.
  - TODO-3 và TODO-4 chưa kiểm tra cấu trúc landmark Bài 3 (như đảo trái/phải, trùng `point_id`, vừa `occluded=1` vừa `outside=1` — thuộc TODO-5) và chưa đối chiếu `MAR` hoặc số sự kiện kỳ vọng theo `kich_ban.csv` (phần tùy chọn), nên các lỗi này hiện vẫn lọt nếu chưa ghép phần code của các thành viên khác.
