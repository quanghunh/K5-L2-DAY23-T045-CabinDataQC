# Quy tắc nhờ AI viết — danh tính nâng cao (Day 23 · chặng 4)

Người thực hiện: Huỳnh Nhật Quang (2A202603113), nhóm T045.

Chọn quy tắc này vì khi kiểm tay lô CAB-B01, cả 3 lỗi danh tính bị lọt (L-001, L-002, L-003 trong `issue_list.csv`) đều đến từ việc `hoso_danh_tinh_co_ban` chỉ bắt chữ `Ho_Ten` viết hoa và chữ "GPS".

## Prompt (4 phần)

> **1. Dữ liệu vào.** Tệp `hoso/manifest.csv`, đọc bằng `csv.DictReader`, mỗi dòng là dict có các cột `file, person_id, scenario, camera, light, source, consent_id, ghi_chu`. `file` là tên file (vd `cab_2078.mp4`), `ghi_chu` là chuỗi tự do, có thể trống. Ví dụ đã giả danh hoá: `cab_9101.mp4,...,"bãi thử 21.0131, 105.7768"`; `tran.thi.binh_dms03.mp4,...,`.
>
> **2. Quy tắc (chép từ guideline Ô 2, không đoán thêm).** Hồ sơ không được chứa thông tin định danh:
> (a) tên người trong tên file, gồm cả dạng chữ thường nối bằng dấu chấm hoặc gạch dưới, bắt đầu bằng một họ phổ biến (nguyen, tran, le, pham, hoang, huynh, vu, vo, dang, bui, do, ho, ngo, duong, ly) rồi tới ít nhất hai từ;
> (b) toạ độ dạng `vĩ độ, kinh độ` với ≥3 chữ số thập phân, có hay không có chữ "GPS";
> (c) biển số xe Việt Nam dạng `30A-512.34`.
> **Không** cờ "GPS tắt" hay các ghi chú không có toạ độ: không có toạ độ thì không lộ vị trí.
>
> **3. Kết quả ra.** Gọi `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` với `phan="hoso"`, `doi_tuong` = tên file, `vi_tri` = `file` hoặc `ghi_chu`, `quy_tac` lần lượt là `danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so`, `muc="cao"`, `bai="Ô 2"`.
>
> **4. Ràng buộc.** Chỉ dùng thư viện chuẩn (`re`). Dưới 15 dòng. Không đọc ảnh/video. Hàm nhận `(manifest, flag)`.

## Code sau khi sửa (14 dòng)

```python
import re
TEN = re.compile(r"\b(nguyen|tran|le|pham|hoang|huynh|vu|vo|dang|bui|do|ho|ngo|duong|ly)[._]([a-z]+)[._]([a-z]+)", re.I)
KHONG_PHAI_TEN = {"so", "test", "mau", "lieu", "tai"}   # "ho_so", "do_test"... không phải tên
TOA = re.compile(r"-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")
BIEN = re.compile(r"\b\d{2}[A-Z]{1,2}-?\d{3}\.?\d{2}\b")
def danh_tinh_nang_cao(manifest, flag):
    for r in manifest:
        m = TEN.search(r["file"])
        if m and m.group(2).lower() not in KHONG_PHAI_TEN:
            flag("hoso", r["file"], "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2", "tên người trong tên file")
        if TOA.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2", "toạ độ trong ghi chú")
        if BIEN.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2", "biển số trong ghi chú")
```

## Thử trước khi tin

**Bộ 5 ca SAI cố ý** (phải ra đủ 5 cờ):

| # | file | ghi_chu | Cờ ra |
|---|---|---|---|
| 1 | `tran.thi.binh_dms03.mp4` | | `danh_tinh_ten_nang_cao` ✓ |
| 2 | `le_van_cuong_oms01.mp4` | | `danh_tinh_ten_nang_cao` ✓ |
| 3 | `cab_9101.mp4` | bãi thử 21.0131, 105.7768 | `danh_tinh_gps_nang_cao` ✓ |
| 4 | `cab_9102.mp4` | điểm đón 10.7769,106.7009 | `danh_tinh_gps_nang_cao` ✓ |
| 5 | `cab_9103.mp4` | xe 30A-512.34, cửa trái | `danh_tinh_bien_so` ✓ |

→ **5/5 cờ.**

**Bộ 5 ca ĐÚNG** (phải ra 0 cờ):

| # | file | ghi_chu | Cờ ra |
|---|---|---|---|
| 1 | `cab_9201.mp4` | GPS tắt khi thu | không ✓ |
| 2 | `ho_so_cab_9204.mp4` | | không ✓ |
| 3 | `cab_9202.mp4` | thu lúc 10.30, nắng 35.5 độ | không ✓ |
| 4 | `syn_0001.png` | render v2.1, seed 1234 | không ✓ |
| 5 | `do_test_v2.mp4` | | không ✓ |

→ **0/5 cờ.**

**Chỗ phải sửa code AI viết:** bản đầu dùng `\b(<họ>)[._][a-z]+` (chỉ cần họ + một từ). Khi thử, regex này cờ nhầm `ho_so_cab_9204.mp4` và `do_test_v2.mp4` vì "Hồ", "Đỗ" viết không dấu trùng với "hồ sơ", "đo thử". Đã sửa thành bắt buộc **họ + hai từ** và thêm danh sách `KHONG_PHAI_TEN`. Ca số 3 (giờ và nhiệt độ có dấu chấm) giữ lại để chắc regex toạ độ cần ≥3 chữ số thập phân.

**Chạy trên lô thật** (`hoso/manifest.csv`):
- CAB-B01: 5 cờ gồm `cab_2078.mp4` (toạ độ), `tran.thi.binh_dms03.mp4` (tên), `Nguyen_Van_An_ngap.mp4` (tên), `cab_2252.mp4` (toạ độ), `cab_2276.mp4` (biển số). Đúng cả 5. Trong đó 3 cờ là lỗi bản cơ bản bỏ lọt (L-001, L-002, L-003), và rule **không** cờ `cab_2019.mp4` ("GPS tắt khi thu", cờ nhầm I-015 của bản cơ bản).
- CAB-L01: 2 cờ, `cab_2006.mp4` (toạ độ) và `Le_Thi_Hoa_dms02.mp4` (tên), khớp đáp án; không cờ `cab_2019.mp4` (ca hợp lệ CAB-L01-032).

**Giới hạn:** danh sách họ chưa đủ; tên một chữ hoặc tên viết liền (`tranthibinh`) sẽ lọt; danh sách `KHONG_PHAI_TEN` phải bổ sung dần khi gặp cờ nhầm mới. Quy tắc này **chưa** được đưa vào `src/kiem_cabin.py`, nên `report_CAB-B01.csv` nộp bài vẫn là bản 55 cờ.
