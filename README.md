# Lampiran: Ketersediaan Data dan Kode

Artikel: *Dari Akses ke Manfaat: Peran Literasi dan Infrastruktur Digital terhadap Pemberdayaan Digital Kabupaten/Kota dengan Regresi Linier Berganda*

Calycha Irmalia Kurniasari (26051905016) dan Adisaputra Zidha Noorizki (26051905014), Magister Informatika, Universitas Negeri Surabaya, Kelas B.

## Isi folder

| Berkas | Isi |
|---|---|
| `data_mentah/Data_IMDI_Kab_Kota_2025.xlsx` | Data IMDI 2025 tingkat kabupaten/kota (514 baris) dari Komdigi |
| `data_mentah/bps_rls_2025.txt` | Tabel BPS [Metode Baru] Rata-rata Lama Sekolah 2025 per kabupaten/kota |
| `data_mentah/bps_ppk_2025.txt` | Tabel BPS [Metode Baru] Pengeluaran per Kapita Disesuaikan 2025 per kabupaten/kota |
| `data_analisis.csv` | Dataset gabungan siap analisis (514 kabupaten/kota) |
| `prep_data.py` | Menggabungkan ketiga sumber menjadi `data_analisis.csv` |
| `analisis_regresi.py` | Analisis lengkap: deskriptif, uji asumsi, regresi, tabel, dan gambar |
| `gambar1_alur.py`, `gambar1_alur.png` | Gambar 1 (alur penelitian) |
| `hasil/` | Keluaran analisis yang dikutip di naskah (tabel CSV, ringkasan JSON, Gambar 2 dan 3) |
| `requirements.txt` | Versi paket Python |
| `referensi.ris` | Daftar rujukan untuk diimpor ke Mendeley atau Zotero |

## Sumber data

| Sumber | Tautan | Tahun data | Diakses |
|---|---|---|---|
| Kementerian Komunikasi dan Digital, Data IMDI 2025 tingkat kabupaten/kota | https://imdi.sdmdigital.id/unduh-data | 2025 | 5 Desember 2026 |
| BPS, [Metode Baru] Rata-rata Lama Sekolah | https://www.bps.go.id/id/statistics-table/2/NDE1IzI=/-metode-baru--rata-rata-lama-sekolah.html | 2025 | 5 Desember 2026 |
| BPS, [Metode Baru] Pengeluaran per Kapita Disesuaikan | https://www.bps.go.id/id/statistics-table/2/NDE2IzI=/-metode-baru-pengeluaran-per-kapita-disesuaikan.html | 2025 | 5 Desember 2026 |

Catatan:
- Unduhan IMDI mensyaratkan pengisian email dan persetujuan pelindungan data pribadi. Tautan berkas dikirim lewat email.
- Tabel BPS dipilih untuk tahun 2025 (bukan 2026) agar periodenya sama dengan survei IMDI. Teks tabel disalin dari laman BPS dan diverifikasi dengan hash SHA-256 yang identik dengan teks di laman.
- Kode wilayah di berkas IMDI tidak konsisten dengan kode BPS, sehingga penggabungan memakai provinsi, jenis wilayah (kabupaten/kota), dan nama wilayah. Tiga perbedaan ejaan dicocokkan manual (lihat `ALIAS` di `prep_data.py`). Seluruh 514 unit cocok.

## Variabel

| Kode | Variabel | Sumber kolom |
|---|---|---|
| Y | Pilar Pemberdayaan IMDI | IMDI |
| X1 | Pilar Infrastruktur dan Ekosistem | IMDI |
| X2 | Pilar Literasi Digital (di berkas kab/kota bernama Keterampilan Digital) | IMDI |
| X3 | Rata-rata Lama Sekolah (tahun) | BPS |
| X4 | ln Pengeluaran per Kapita Disesuaikan (ribu Rp/orang/tahun) | BPS |

## Cara menjalankan

```
pip install -r requirements.txt
python prep_data.py data_mentah          # membuat data_analisis.csv
python analisis_regresi.py data_analisis.csv   # membuat folder hasil/
python gambar1_alur.py                   # membuat Gambar 1
python analisis_regresi.py --selftest    # uji kode dengan data tiruan
```

Analisis bersifat deterministik, jadi hasilnya selalu sama dan tidak memerlukan *random seed*.
