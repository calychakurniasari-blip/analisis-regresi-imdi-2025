"""Gabung IMDI 2025 kab/kota (Komdigi) + RLS & PPK 2025 (BPS) -> data_analisis.csv
Kunci: provinsi + jenis (KAB/KOTA) + nama dinormalisasi. Kode wilayah IMDI tidak dipakai
karena tidak konsisten (mis. Aceh dan Lampung sama-sama kode 11)."""
import re, sys
from pathlib import Path
import pandas as pd

D = Path(sys.argv[1] if len(sys.argv) > 1 else "../data_in")
IMDI = next(D.glob("*Kab_Kota_2025.xlsx"))

# ejaan BPS -> ejaan IMDI, diisi dari daftar yang tidak cocok (lihat pencocokan_manual.csv)
ALIAS = {"Kota Makasar": "Kota Makassar", "Kota Padangsidimpuan": "Kota Padang Sidempuan",
         "Siau Tagulandang Biaro": "Kepulauan Siau Tagulandang Biaro"}


def norm(s):
    s = s.upper().replace("KEP.", "KEPULAUAN").replace("D I ", "DI ")
    return re.sub(r"[^A-Z]", "", s)


def key(prov, nama):
    nama = nama.strip()
    kota = nama.upper().startswith("KOTA ")
    nama = re.sub(r"^(KOTA|KABUPATEN|KAB\.?)\s+", "", nama, flags=re.I)
    return norm(prov), "KOTA" if kota else "KAB", norm(nama)


def bps(path, col):
    rows, prov = [], None
    for line in Path(path).read_text(encoding="utf-8").splitlines()[3:]:
        nama, val = line.rsplit("|", 1)
        if nama == "INDONESIA":
            continue
        if nama == nama.upper():                 # baris provinsi
            prov = nama; continue
        if val == "-":                           # baris provinsi Papua sebelum pemekaran
            continue
        v = float(val.replace(".", "").replace(",", "."))
        for alt in nama.split(" / "):            # mis. "Toba Samosir / Toba"
            alt = ALIAS.get(alt, alt)
            if nama.startswith("Kota ") and not alt.startswith("Kota "):
                alt = "Kota " + alt
            rows.append((*key(prov, alt), v, nama))
    return pd.DataFrame(rows, columns=["kp", "kj", "kn", col, f"nama_bps_{col}"])


imdi = pd.read_excel(IMDI, header=None, skiprows=2).iloc[:, :10]
imdi.columns = ["tahun", "kode_prov", "prov", "kode_kab", "nama", "IMDI", "X1", "X2", "Y", "pekerjaan"]
imdi[["kp", "kj", "kn"]] = [key(p, n) for p, n in zip(imdi.prov, imdi.nama)]

rls, ppk = bps(D / "bps_rls_2025.txt", "X3"), bps(D / "bps_ppk_2025.txt", "PPK")
m = imdi.merge(rls, on=["kp", "kj", "kn"], how="left").merge(ppk, on=["kp", "kj", "kn"], how="left")

tidak = m[m.X3.isna() | m.PPK.isna()][["prov", "nama"]]
print("IMDI:", len(imdi), "| cocok RLS:", m.X3.notna().sum(), "| cocok PPK:", m.PPK.notna().sum())
if len(tidak):
    print(tidak.to_string())
assert len(m) == len(imdi), "penggabungan menggandakan baris"

m = m.sort_values(["kp", "kj", "kn"]).reset_index(drop=True)
m["kode"] = range(1, len(m) + 1)   # urutan provinsi lalu wilayah, dipakai untuk DW/BG
m[["kode", "prov", "nama", "Y", "X1", "X2", "X3", "PPK", "nama_bps_X3"]].to_csv("data_analisis.csv", index=False)
print("tersimpan data_analisis.csv")
