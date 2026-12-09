# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Huỳnh Nhật Quang (nhóm T045)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Report: `ket-qua/report_CAB-B01.csv`, chạy lại bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`. Bản chạy lại khớp từng dòng với file trong repo (55 cờ). `tests/test_qc.py` pass 8/8. Trên lô luyện CAB-L01 script đạt recall bắt buộc 100% (26/26) và precision bắt buộc 89,7%.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 thật, 54 synthetic) · 56 phiếu · 354 dòng chia tập · 15 ô ma trận | 27 | 27 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame · 11 sự kiện · 143.695 dòng điểm Bài 3 | 16 | 16 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (person, child_seat, item, seatbelt) · 1.632 dòng pose | 12 | 12 |
| **Tổng** | | **55** | **55** |

Chi tiết theo quy tắc: hồ sơ gồm `phieu_khong_hop_le` 14, `danh_tinh` 3, `synth_trong_test` 3, `o_thieu` 3, `thieu_phieu` 2, `phieu_sai_nguoi` 1, `ro_ri_nguoi` 1. DMS gồm `su_kien_vs_frame` 3, `ear_vs_nhan` 3, `frame_thieu_su_kien` 2 và 1 cờ cho mỗi quy tắc còn lại. OMS gồm `thieu_mat_na` 3 và 1 cờ cho mỗi quy tắc còn lại.

## 2. Người xem gì
- **Đã mở: 55/55 cờ** (100%). Gồm toàn bộ 12 cờ OMS mức cao (mở ảnh bằng `xem.py oms`), 16 cờ DMS (dùng `frames.csv`/`events.csv`/`face_points.csv`, mở `xem.py ear` cho cab_1003, cab_1004, cab_1008 và `xem.py dms` cho frame 30/162 của cab_1003, frame 100 của cab_1004), và 27 cờ hồ sơ (soát theo khóa dòng trong manifest, phiếu, chia tập, muc_tieu.json). Kết quả ghi ở `ket-qua/issue_list.csv` (I-001 đến I-038).
- **Kết quả: 54 cờ đúng, 1 cờ nhầm** → precision ước lượng ≈ **98%**.
  - Cờ nhầm: I-015 `cab_2019.mp4` có ghi chú "GPS tắt khi thu" nhưng không có tọa độ.
  - Cờ trùng (cùng một lỗi): cab_1001 có 2 cờ cho sự kiện yawn đặt lệch 60 frame (I-026), cab_1004 92-109 có 3 cờ (I-028), cab_1007 có 2 cờ cho sự kiện chồng (I-029). 54 cờ đúng ứng với 50 lỗi riêng biệt.
  - **Cờ đúng chỗ nhưng sửa khác** (3 ca): I-007 (ngực S5 bị che nên phải sửa thành `belt=unknown`, không vẽ thêm mặt nạ); I-008 (hông người #246 nằm ở S3 nên sửa seat của người về S3, mặt nạ S3 vẫn đúng); I-032 (cab_1003 154-171: mắt trái mở và có vệt lóa trên kính, nên sửa điểm mattrai chứ không sửa nhãn eye).
- **Mẫu kiểm tay ngoài cờ:**
  - OMS: mở 10 ảnh không bị cờ mức cao. Gồm 4 ảnh chọn ngẫu nhiên (5, 14, 25, 30) và 6 ảnh có ghế trẻ em "trống" (10, 15, 18, 36, 37, 39). Thấy **2 lỗi**: L-007 (trẻ trong ghế trẻ em S4 bị gán S5) và L-008 (trẻ trong ghế trẻ em S3 không có nhãn person). 4 ghế trẻ em còn lại trống thật, khớp kịch bản OMS-02.
  - DMS: chạy quét phụ MAR, điểm ngoài hộp và nhảy điểm trên cả 8 clip, rồi mở biểu đồ hoặc frame. Thấy **3 lỗi**: L-004 (cab_1008 ngáp thật 124-175 nhưng gán talk và thiếu sự kiện), L-005, L-006.
  - Hồ sơ: đọc toàn bộ cột `file` và `ghi_chu` của 354 dòng. Thấy **3 lỗi danh tính**: L-001 (tên thật viết thường), L-002 (tọa độ không có chữ GPS), L-003 (biển số).
  - → Tổng **8 lỗi lọt / 58 lỗi đã biết**, tức script bắt khoảng 86% số lỗi đã tìm thấy. Đây là cận trên vì phần không mở mẫu vẫn có thể còn lỗi.

## 3. Rủi ro đã biết (phần còn lọt)
- **Loại lỗi script không thấy được:**
  - danh tính không theo mẫu `Ho_Ten`/`GPS` (tên viết thường có dấu chấm, tọa độ trần, biển số);
  - nhãn thiếu hẳn (trẻ trong ghế trẻ em không có box person) và seat lệch giữa trẻ với ghế trẻ em;
  - nhãn `mouth` sai nhưng không có sự kiện nào để đối chiếu (TODO-3 chỉ so nhãn frame với sự kiện, chưa dùng MAR);
  - điểm Bài 3 văng hoặc nhảy trong 1–2 frame;
  - box lỏng hoặc lệch, mặt nạ thiếu một phần (script chỉ so có/không và độ trùng).
- **Quy tắc còn báo nhầm hoặc báo trùng:**
  - `danh_tinh` cơ bản cờ mọi chữ "GPS", kể cả "GPS tắt" → nên đổi sang bắt tọa độ thật.
  - `ear_vs_nhan` xét riêng từng mắt và `su_kien_vs_frame` cùng trỏ vào một đoạn, nên một lỗi sinh 2–3 cờ → khi đọc report cần gom theo (clip, đoạn).
  - `thieu_mat_na` không phân biệt được "thiếu mặt nạ" với "belt nên là unknown" hay "seat của người sai". Trên lô luyện 2/3 cờ loại này là nhầm, trên lô chấm 2/3 cờ phải sửa chỗ khác → luôn mở ảnh trước khi sửa.
- Các quy tắc tùy chọn (danh tính nâng cao, MAR/kịch bản, OMS nâng cao, vị trí Bài 3) chưa đưa vào `kiem_cabin.py`. Quét phụ ở mục 2 cho thấy chúng bắt được đúng các lỗi lọt trên.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định: HOLD.** Không gửi lô. Song song, mở phiếu Rework cho phần nhãn DMS/OMS.
- **Lý do (dẫn mã issue):**
  1. *Đồng ý (chặn pháp lý, nhóm gán nhãn không tự sửa được):* 5 clip của C021 đã rút đồng ý (I-019) phải xóa. 9 clip có phiếu không hợp lệ: C026 thiếu ô `rut_lai` (I-020), C045 do nhân viên tick (I-021). 2 clip không có phiếu (I-016, I-017). 1 clip gắn phiếu của người khác (I-018).
  2. *Danh tính:* 5 file lộ tên, tọa độ hoặc biển số (I-013, I-014, L-001, L-002, L-003).
  3. *Chia tập và độ phủ:* 3 ảnh synthetic nằm trong test (I-022). P002 rò rỉ giữa train và test (I-023). 3 ô ma trận chưa đạt mục tiêu, trong đó ô khẩu trang × nắng gắt có 0 clip (I-024, I-037, I-038) → phải thu thêm, không sửa nhãn được.
  4. *Nhãn:* 8/8 clip DMS có lỗi nhãn, sự kiện hoặc điểm (I-025 đến I-036, L-004 đến L-006). 14/40 ảnh OMS có lỗi (I-001 đến I-012, L-007, L-008). Tỷ lệ này quá cao để Release.
- **Việc phải xong trước khi gửi khách:**
  1. Xóa 5 clip C021 cùng nhãn và ghi log. Tạm rút 12 clip có phiếu không hợp lệ hoặc thiếu phiếu cho đến khi có phiếu đúng. Sửa consent_id của cab_2094.
  2. Đổi tên hoặc xóa metadata của 5 file lộ danh tính.
  3. Chuyển syn_0001, syn_0002, syn_0003 về train. Đưa mọi clip của P002 về cùng một tập. Lên kế hoạch thu thêm cho 3 ô thiếu (tối thiểu 15 clip thật có khẩu trang).
  4. Rework nhãn theo `viec_can_lam` trong issue list (DMS: QA-DMS, OMS: QA-OMS), sau đó **chạy lại `kiem_cabin.py`** và mở mẫu lại. Chỉ Release khi report không còn cờ mức cao chưa xử lý và mọi dòng L-xxx đã đóng.
  5. Bổ sung các quy tắc tùy chọn vào script để lần sau không lọt các loại lỗi ở mục 3.
