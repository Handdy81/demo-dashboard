# -*- coding: utf-8 -*-
"""Dựng dữ liệu "Bảng thành tích Affina" (thi đua) từ thư mục raw. Chạy: python contest/build_contest.py

Đọc   capdon.xlsx, nhanvien.xlsx, contest/kpi_quanly.json, contest/trang/
Ghi   contest/contest693.json (693.html đọc) và chép các trang kết quả đã chốt vào contest/

CLB Tinh Hoa (Thông báo 693/2026, chu kỳ 04/2026 → 03/2027):
  CVKD        điểm tháng = floor(phí cá nhân / 5tr) + Σ floor(phí từng người mình giới thiệu / 5tr);
              thưởng quý cho top 3 (+10/+5/+3), bằng điểm thì ai nhiều phí hơn xếp trên.
  Trưởng phòng (BDM · SM/RMM · TSA Team Leader)   % KPI = doanh số nhóm quy đổi ÷ 200tr
  Giám đốc     (BDD · SD/RMD · TSA Manager)       % KPI = doanh số nhóm quy đổi ÷ 450tr
              điều kiện: ≥70% trong ≥3 tháng và trung bình ≥50%.
  Core và TSA lấy % KPI từ bonus đã chốt (kpi_quanly.json). Neo chưa có bảng KPI riêng nên tính bằng
  tổng phí của cả nhánh theo cây quản lý hiện tại.
"""
import json, os, re, shutil
from collections import defaultdict
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get("AFFINA_RAW") or os.path.normpath(os.path.join(HERE, "..", "..", "Dashboard_Van_raw"))
NAM = 2026                       # chu kỳ qua năm 2027: cần thêm năm vào khóa tháng trước khi chạy số T1/2027
U = 5_000_000
TARGET = {"tp": 200_000_000, "gd": 450_000_000}
NEO = {"SM": "tp", "RMM": "tp", "SD": "gd", "RMD": "gd"}
# Cấp VCD/CEO có suất riêng, không xếp hạng ở đây (mã = 9 số cuối SĐT)
LOAI = {"909310495", "937431229", "903926873"}
CHUC_QL = {"QLKD", "QLKD CC", "GĐKD CC", "GDKD CC", "GDPTKD", "GDPTKD - HOBD", "HOBD", "BDM", "BDD", "SM", "SD",
           "RMD", "RMM", "MANAGER", "TEAMLEAD", "BDM_DV", "BDD_DV", "HEAD", "CEO"}


def c9(x):
    d = re.sub(r"\D", "", str(x or ""))
    return d[-9:] if len(d) >= 9 else ""


def chu(x):
    return "" if x is None or x != x else str(x).strip()


def la_quan_ly(cd):
    cd = cd.upper()
    return cd in CHUC_QL or any(k in cd for k in ("QLKD", "GĐKD", "GDPTKD", "HOBD"))


def ten_kenh(ch):
    return "TSA" if "TSA" in ch else "Neo" if ch.startswith("Neo") else (ch or "(trống)")


def doc_nhan_vien():
    nv, theo_ten, gioi_thieu, cap_duoi = {}, {}, defaultdict(set), defaultdict(set)
    for r in pd.read_excel(os.path.join(RAW, "nhanvien.xlsx"), dtype=str).to_dict("records"):
        ph = c9(r["Mã code sale"])
        if not ph:
            continue
        nv[ph] = {"ten": chu(r["Họ tên"]), "cd": chu(r["Chức danh"]), "ch": chu(r["Channel"])}
        if nv[ph]["ten"]:
            theo_ten.setdefault(nv[ph]["ten"].upper(), ph)
        if c9(r.get("NGT - Mã code")):   # (18/12) cột này có thể không có trong raw → không tính điểm giới thiệu
            gioi_thieu[c9(r.get("NGT - Mã code"))].add(ph)
        if c9(r["QL - Mã code"]):
            cap_duoi[c9(r["QL - Mã code"])].add(ph)
    return nv, theo_ten, gioi_thieu, cap_duoi


def doc_phi(nv, theo_ten, thang):
    """phi[mã 9 số][tháng] = tổng Số tiền thanh toán theo Ngày thanh toán, bỏ đơn hủy (DB_Trang_thai = -1)."""
    d = pd.read_excel(os.path.join(RAW, "capdon.xlsx"), sheet_name="DS tổng", dtype=str)
    d["ph"] = d["Code sale"].map(c9)
    trong = d["ph"] == ""
    d.loc[trong, "ph"] = d.loc[trong, "Tên sale"].map(lambda t: theo_ten.get(chu(t).upper(), ""))
    d["ngay"] = pd.to_datetime(d["Ngày thanh toán"], errors="coerce")
    d["phi"] = pd.to_numeric(d["Số tiền thanh toán"], errors="coerce").fillna(0)
    huy = pd.to_numeric(d["DB_Trang_thai"], errors="coerce") == -1
    d = d[(d["ngay"].dt.year == NAM) & d["ngay"].dt.month.isin(thang) & (d["ph"] != "") & ~huy]
    phi, info = defaultdict(lambda: defaultdict(float)), {}
    for ph, m, p, ten, ch in zip(d["ph"], d["ngay"].dt.month, d["phi"], d["Tên sale"], d["Channel"]):
        phi[ph][int(m)] += p
        if ph not in info:
            n = nv.get(ph, {})
            info[ph] = {"ten": n.get("ten") or chu(ten), "cd": n.get("cd", ""), "ch": n.get("ch") or chu(ch)}
    return phi, info


def bang_cvkd(phi, info, gioi_thieu, thang, quy):
    rows = []
    for ph, theo_thang in phi.items():
        if la_quan_ly(info[ph]["cd"]) or ph in LOAI:
            continue
        ca_nhan = {m: int(theo_thang.get(m, 0) // U) for m in thang}
        gt = {m: sum(int(phi[y].get(m, 0) // U) for y in gioi_thieu.get(ph, ()) if y in phi) for m in thang}
        r = {"sdt": ph, "ten": info[ph]["ten"], "ch": ten_kenh(info[ph]["ch"]), **{f"t{m}": ca_nhan[m] for m in thang},
             "ds": sum(ca_nhan.values()), "dr": sum(gt.values()), "phi": round(sum(theo_thang.values()))}
        for q, ms in quy.items():
            r[f"q{q}"] = sum(ca_nhan[m] + gt[m] for m in ms); r[f"bq{q}"] = 0
        rows.append(r)
    for q in quy:
        dau = sorted((r for r in rows if r[f"q{q}"] > 0), key=lambda r: (-r[f"q{q}"], -r["phi"]))
        for r, thuong in zip(dau, (10, 5, 3)):
            r[f"bq{q}"] = thuong
    for r in rows:
        r["tong"] = r["ds"] + r["dr"] + sum(r[f"bq{q}"] for q in quy)
    rows.sort(key=lambda r: (-r["tong"], -r["phi"]))
    return rows


def them_dieu_kien(r, thang):
    v = [r[f"t{m}"] for m in thang if (r[f"t{m}"] or 0) > 0]
    r["kpi_tb"] = round(sum(v) / len(v), 1) if v else 0
    r["n_dat70"] = sum(1 for x in v if x >= 70)
    r["dat"] = r["n_dat70"] >= 3 and r["kpi_tb"] >= 50
    r["gate"] = "✓ đạt (≥3th & TB≥50%)" if r["dat"] else "✗ chưa đạt"
    return r


def ca_nhanh(goc, cap_duoi):
    thay, cho = set(), [goc]
    while cho:
        x = cho.pop()
        if x not in thay:
            thay.add(x); cho.extend(cap_duoi.get(x, ()))
    return thay


def bang_quan_ly(kpi, nv, phi, cap_duoi, thang):
    bang = {k: [dict(r) for r in kpi[k]] for k in ("gd", "tp")}
    for ph, n in nv.items():
        nhom = NEO.get(n["cd"].upper())
        if n["ch"] != "Neo" or ph in LOAI or not nhom:
            continue
        nhanh = [a for a in ca_nhanh(ph, cap_duoi) if a in phi]
        r = {"sdt": ph, "ten": n["ten"], "kenh": "Neo"}
        for m in thang:
            ds = sum(phi[a].get(m, 0) for a in nhanh)
            r[f"t{m}"] = round(ds / TARGET[nhom] * 100, 1) if ds > 0 else None
        if any(r[f"t{m}"] is not None for m in thang):
            bang[nhom].append(r)
    for rows in bang.values():
        for r in rows:
            them_dieu_kien(r, thang)
        rows.sort(key=lambda r: (not r["dat"], -r["kpi_tb"]))
    return bang


def chep_trang():
    """Trang kết quả đã chốt (làm tay ở bản đang chạy): chép sang và đổi link tuyệt đối thành tương đối."""
    trang = os.path.join(RAW, "contest", "trang")
    for f in os.listdir(trang):
        if f.endswith(".html"):
            s = open(os.path.join(trang, f), encoding="utf-8").read()
            s = re.sub(r'(href|src)="/"', r'\1="index.html"', s)
            s = re.sub(r'(href|src)="/', r'\1="', s).replace('src="logo.png"', 'src="../logo.png"')
            open(os.path.join(HERE, f), "w", encoding="utf-8").write(s)
    shutil.copytree(os.path.join(trang, "img"), os.path.join(HERE, "img"), dirs_exist_ok=True)


def main():
    kpi = json.load(open(os.path.join(RAW, "contest", "kpi_quanly.json"), encoding="utf-8"))
    thang = kpi["thang"]         # chỉ các tháng đã chốt bonus
    quy = {q: ms for q, ms in {1: (4, 5, 6), 2: (7, 8, 9), 3: (10, 11, 12)}.items() if set(ms) <= set(thang)}
    nv, theo_ten, gioi_thieu, cap_duoi = doc_nhan_vien()
    phi, info = doc_phi(nv, theo_ten, thang)
    bang = {"d693": bang_cvkd(phi, info, gioi_thieu, thang, quy), **bang_quan_ly(kpi, nv, phi, cap_duoi, thang)}
    for rows in bang.values():
        for i, r in enumerate(rows, 1):
            r["hang"] = i
            r["sdt"] = r["sdt"][-4:]      # ra web chỉ còn 4 số cuối
    bang["meta"] = {"capnhat": pd.Timestamp.now().strftime("%d/%m/%Y"), "thang": thang, "quy": list(quy)}
    json.dump(bang, open(os.path.join(HERE, "contest693.json"), "w", encoding="utf-8"), ensure_ascii=False)
    chep_trang()
    print(f"CLB Tinh Hoa T{thang[0]}–T{thang[-1]}: CVKD {len(bang['d693'])} · TP {len(bang['tp'])} · GĐ {len(bang['gd'])}")


if __name__ == "__main__":
    main()
