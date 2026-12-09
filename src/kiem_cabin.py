"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    ticks = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue                                      # synthetic: không có người thật, không cần phiếu
        f, cid = r["file"], r["consent_id"]
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", "clip thật không có consent_id")
        elif cid not in L["phieu"]:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"{cid} không có trong phieu_dong_y.csv")
        else:
            p = L["phieu"][cid]
            if p["person_id"] != r["person_id"]:
                flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                     f"{cid} của {p['person_id']} nhưng clip của {r['person_id']}")
            lydo = [t for t in ticks if p[t] != "1"]
            if p["nguoi_tick"] != "nguoi_tham_gia": lydo.append("nguoi_tick=" + p["nguoi_tick"])
            if p["trang_thai"] == "da_rut": lydo.append("da_rut")
            if lydo:
                flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}: " + ", ".join(lydo))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    # a) chia tập: synthetic không ở test; một người không có clip ở cả train và test
    nguon = {r["file"]: r["source"] for r in L["manifest"]}
    nguoi_cua = {r["file"]: r["person_id"] for r in L["manifest"]}
    theo_nguoi = defaultdict(set)
    for f, sp in L["chia_tap"].items():
        if nguon.get(f) != "real" and sp == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "ảnh synthetic nằm trong tập kiểm")
        if nguon.get(f) == "real":
            theo_nguoi[nguoi_cua[f]].add(sp)
    for pid, tap in theo_nguoi.items():
        if {"train", "test"} <= tap:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{pid} có clip ở cả train và test")
    # b) ma trận phủ: đếm clip THẬT theo (phụ kiện của người, light)
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] == "real" and r["person_id"] in L["nguoi"]:
            dem[(L["nguoi"][r["person_id"]]["phu_kien"], r["light"])] += 1
    mt = L["muc_tieu"]
    for pk in mt["hang"]:
        for ls in mt["cot"]:
            if dem[(pk, ls)] < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{ls}", "o_thieu", "cao", "Ô 1",
                     f"ô {pk} × {ls}: {dem[(pk, ls)]} clip thật < mục tiêu {mt['muc_tieu_moi_o']}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    S = lambda r: int(r["start"]); E = lambda r: int(r["end"])
    cot = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, fr in L["frames"].items():
        nhan = {int(r["frame"]): r for r in fr}
        # a) mỗi sự kiện đối chiếu với nhãn frame
        for e in L["events"].get(clip, []):
            s, t = S(e), E(e)
            if t < s or e["event"] not in cot or t - s + 1 < SO_FRAME_TOI_THIEU[e["event"]]:
                continue                                  # đảo/quá ngắn: checker cơ bản đã bắt
            k, v = cot[e["event"]]
            fs = [f for f in range(s, t + 1) if f in nhan]
            if e["event"] == "eyes_closed":
                for a, b in gop_frame([f for f in fs if nhan[f]["eye"] == "open"]):
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed nhưng eye=open")
            elif sum(nhan[f][k] == v for f in fs) * 2 < len(fs):
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                     f"dòng {e['row']}: {e['event']} mà <50% frame {k}={v}")
        # b) đoạn nhãn dài mà không có sự kiện phủ >= một nửa
        for ten, (k, v) in cot.items():
            nguong = SO_FRAME_TOI_THIEU[ten]
            day = [nhan[f][k] == v for f in sorted(nhan)]
            for a, b in runs(day):
                if b - a + 1 < nguong:
                    continue
                phu = 0
                for e in L["events"].get(clip, []):
                    if e["event"] == ten:                 # sự kiện đảo start/end vẫn tính là có phủ
                        lo_, hi_ = sorted((S(e), E(e)))
                        phu += max(0, min(b, hi_) - max(a, lo_) + 1)
                if phu * 2 < b - a + 1:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{k}={v} liên tục {b-a+1} frame nhưng thiếu sự kiện {ten}")
        # nhãn ngoài tập giá trị
        for k, ok in GIA_TRI.items():
            sai = [f for f, r in nhan.items() if r[k] not in ok]
            for a, b in gop_frame(sai):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS", f"{k} ngoài tập giá trị")
        # hai sự kiện cùng loại chồng nhau
        evs = [e for e in L["events"].get(clip, []) if S(e) <= E(e)]
        for i, x in enumerate(evs):
            for y in evs[i + 1:]:
                if x["event"] == y["event"] and max(S(x), S(y)) <= min(E(x), E(y)):
                    a, b = max(S(x), S(y)), min(E(x), E(y))
                    flag("dms", clip, f"{a}-{b}", "chong_lan", "cao", "DMS",
                         f"dòng {x['row']} và {y['row']} chồng nhau")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, fr in L["frames"].items():
        ear = {}                                          # (frame, mắt) -> EAR
        for r in fr:
            f = int(r["frame"]); d = diem_dung_duoc(L, clip, f)
            for m in ("mattrai", "matphai"):
                ear[(f, m)] = ear_mat(d, m)
        for m in ("mattrai", "matphai"):
            mo = [ear[(int(r["frame"]), m)] for r in fr
                  if r["eye"] == "open" and ear[(int(r["frame"]), m)] is not None]
            if not mo:
                continue
            ngay = 0.45 * statistics.median(mo)           # ngưỡng RIÊNG của clip và của mắt này
            thap = {int(r["frame"]): r["eye"] == "open" and ear[(int(r["frame"]), m)] is not None
                    and ear[(int(r["frame"]), m)] < ngay for r in fr}
            for a, b in runs([thap[f] for f in sorted(thap)]):
                a, b = sorted(thap)[a], sorted(thap)[b]
                if b - a + 1 >= 5:
                    flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                         f"{m}: eye=open nhưng EAR < 45% mức mở ({ngay:.2f}), {b-a+1} frame")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    for clip, fr in L["frames"].items():
        loi = defaultdict(list)                           # quy_tac -> [frame]
        for r in fr:
            f = int(r["frame"]); rows = L["diem"].get((clip, f), [])
            if not rows:
                continue
            dem = Counter(int(x["point_id"]) for x in rows)
            if any(n > 1 for n in dem.values()):
                loi["trung_point_id"].append(f)
            co = {int(x["point_id"]) for x in rows}
            if any(not (set(ps) & co) for ps in SKELETON.values()):
                loi["thieu_skeleton"].append(f)
            if any(x["occluded"] == "1" and x["outside"] == "1" for x in rows):
                loi["occ_va_out"].append(f)
            tb = lambda ids: statistics.mean(float(x["x"]) for x in rows
                                             if x["x"] != "" and int(x["point_id"]) in ids) \
                if any(x["x"] != "" and int(x["point_id"]) in ids for x in rows) else None
            for trai, phai in ((range(14, 22), range(22, 30)), (range(0, 5), range(5, 10))):
                a, b = tb(set(trai)), tb(set(phai))
                if a is not None and b is not None and a >= b:   # trái/phải THEO ẢNH
                    loi["dao_trai_phai"].append(f); break
        chu = {"trung_point_id": "Point ID lặp trong group", "thieu_skeleton": "thiếu hẳn một skeleton",
               "occ_va_out": "điểm vừa occluded vừa outside", "dao_trai_phai": "trái/phải bị đảo theo ảnh"}
        for qt, fs in loi.items():
            for a, b in gop_frame(fs):
                flag("dms", clip, f"{a}-{b}", qt, "cao", "Bài 3", chu[qt])

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    from PIL import Image, ImageDraw
    import numpy as np
    kt = {i["id"]: (i["width"], i["height"]) for i in L["coco"]["images"]}
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        w, h = kt[img]
        mat_na = []                                       # (ann, seat, part, ma trận bool)
        for a in anns:
            if ten[a["category_id"]] == "seatbelt" and a.get("segmentation"):
                im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
                for poly in a["segmentation"]:
                    d.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=1)
                at = a.get("attributes", {})
                mat_na.append((a["id"], at.get("seat"), at.get("part"), np.array(im, dtype=bool)))
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            cheo = [m for m in mat_na if m[1] == at.get("seat") and m[2] == "diagonal"]
            if at.get("belt") == "fastened" and not cheo:
                flag("oms", img, f"ann={a['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{at.get('seat')} belt=fastened nhưng thiếu mặt nạ diagonal")
            for p in (10, 11):                            # cổ tay Visible nằm trong mặt nạ dây chéo
                r = L["pose"].get(a["id"], {}).get(p)
                if r and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0":
                    x, y = int(float(r["x"])), int(float(r["y"]))
                    for m in cheo:
                        if 0 <= y < h and 0 <= x < w and m[3][y, x]:
                            flag("oms", img, f"ann={m[0]};{a['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                                 f"cổ tay (điểm {p}) nằm trong mặt nạ dây chéo")
        for i, x in enumerate(mat_na):                    # hai mặt nạ trùng > 30% mặt nạ nhỏ hơn
            for y in mat_na[i + 1:]:
                nho = min(x[3].sum(), y[3].sum())
                if nho and (x[3] & y[3]).sum() / nho > 0.30:
                    flag("oms", img, f"ann={x[0]};{y[0]}", "mat_na_trung", "cao", "Bài 2", "hai mặt nạ trùng > 30%")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pts = L["pose"].get(a["id"])
            if not pts:
                flag("oms", img, f"ann={a['id']}", "thieu_pose", "cao", "Bài 4", "person không có skeleton")
                continue
            tt = lambda p: (p["x"] != "" and p["occluded"] == "0" and p["outside"] == "0")
            if any(p["occluded"] == "1" and p["outside"] == "1" for p in pts.values()):
                flag("oms", img, f"ann={a['id']}", "pose_occ_out", "cao", "Bài 4", "điểm vừa occluded vừa outside")
            ro = [k for k, p in pts.items() if tt(p)]
            scope = next((p["scope"] for p in pts.values() if p["scope"]), "")
            if len(ro) < NGUONG_POSE_VISIBLE and any(k in MOC_DAU for k in ro) and scope != "UNCERTAIN_SCOPE":
                flag("oms", img, f"ann={a['id']}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(ro)}/17 điểm Visible, scope='{scope}'")
            x = lambda k: float(pts[k]["x"]) if k in pts and tt(pts[k]) else None
            for trai, phai in ((7, 6), (13, 12)):          # L (lẻ) phải nằm bên trái ảnh; KHÔNG kiểm cổ tay
                if x(trai) is not None and x(phai) is not None and x(trai) >= x(phai):
                    flag("oms", img, f"ann={a['id']}", "pose_dao_lr", "cao", "Bài 4",
                         f"x({trai}) >= x({phai}): L/R đảo")
                    break

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()