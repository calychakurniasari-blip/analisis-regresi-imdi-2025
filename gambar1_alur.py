import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
langkah = ["Unduh IMDI 2025 kab/kota (Komdigi)\ndan RLS, PPK 2025 (BPS)",
           "Gabung per kabupaten/kota,\nhapus data tidak lengkap, X4 = ln PPK",
           "Statistik deskriptif dan plot sebaran",
           "Uji asumsi: Jarque-Bera, VIF,\nBreusch-Pagan, Durbin-Watson/BG",
           "Estimasi OLS dengan galat baku HC3\natau klaster provinsi sesuai uji asumsi",
           "Uji F simultan, uji t parsial,\nR², R² terkoreksi, f², beta terstandar"]
W, H, GAP = 2.5, 0.40, 0.20   # GAP ~0,5*H: batang panah terlihat tanpa memboroskan ruang
fig, ax = plt.subplots(figsize=(2.7, len(langkah)*(H+GAP)+0.05))
tot = len(langkah)*(H+GAP)-GAP
for i, t in enumerate(langkah):
    y = tot - i*(H+GAP) - H
    ax.add_patch(FancyBboxPatch((0.1, y), W, H, boxstyle="round,pad=0,rounding_size=0.05", fc="white", ec="black", lw=1))
    ax.text(0.1+W/2, y+H/2, t, ha="center", va="center", fontsize=6.3, family="DejaVu Sans")
    if i:
        ax.add_patch(FancyArrowPatch((0.1+W/2, y+H+GAP), (0.1+W/2, y+H), arrowstyle="-|>", mutation_scale=12, lw=1.3, color="black", shrinkA=0, shrinkB=0))
ax.set_xlim(0, 2.7); ax.set_ylim(-0.02, tot+0.02); ax.axis("off")
fig.savefig("gambar1_alur.png", dpi=300, bbox_inches="tight", pad_inches=0.02)
