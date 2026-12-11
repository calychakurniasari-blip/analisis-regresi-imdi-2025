"""Regresi linier berganda: Pemberdayaan Digital IMDI 2025 kabupaten/kota.

Masukan : data_analisis.csv  (kolom: kode, nama, Y, X1, X2, X3, PPK)
Keluaran: folder hasil/ (CSV tabel, JSON ringkasan, gambar PNG 300 dpi)
Jalankan: python analisis_regresi.py [data_analisis.csv]
          python analisis_regresi.py --selftest
"""
import json, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, acorr_breusch_godfrey
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import durbin_watson, jarque_bera

ALPHA = 0.05          # Metode 3.4: taraf signifikansi
VIF_MAX = 10          # Metode 3.4: batas multikolinearitas (panduan UAS)
XS = ["X1", "X2", "X3", "X4"]
LABEL = {"Y": "Pemberdayaan", "X1": "Infrastruktur dan Ekosistem", "X2": "Literasi Digital",
         "X3": "Rata-rata Lama Sekolah", "X4": "ln Pengeluaran per Kapita"}
WILAYAH = {"Sumatera": ("ACEH", "SUMATERA", "RIAU", "JAMBI", "BENGKULU", "LAMPUNG", "KEPULAUAN"),
           "Jawa-Bali": ("DKI", "JAWA", "DI ", "BANTEN", "BALI"),
           "Kalimantan": ("KALIMANTAN",), "Sulawesi": ("SULAWESI", "GORONTALO"),
           "NT, Maluku, Papua": ("NUSA", "MALUKU", "PAPUA")}
WARNA = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]   # palet kategorikal tervalidasi CVD
PENANDA = ["o", "s", "^", "D", "v"]                                # pengode kedua untuk cetak hitam-putih


def wilayah(prov):
    for w, awal in WILAYAH.items():
        if prov.startswith(awal):
            return w
    raise ValueError(prov)


KOMA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))


def analisis(df, out):
    out.mkdir(exist_ok=True)
    n_awal = len(df)
    df = df.dropna(subset=["Y", "X1", "X2", "X3", "PPK"]).copy()   # Metode 3.2: listwise
    assert (df["PPK"] > 0).all(), "PPK harus positif sebelum ln"
    df["X4"] = np.log(df["PPK"])                                   # Metode 3.3: X4 = ln PPK
    df = df.sort_values("kode").reset_index(drop=True)              # Metode 3.4: urut kode wilayah untuk DW/BG
    n = len(df)

    desk = df[["Y"] + XS + ["PPK"]].describe().T[["count", "mean", "std", "min", "max"]]
    desk["skew"] = df[["Y"] + XS + ["PPK"]].skew()
    desk.to_csv(out / "tabel_deskriptif.csv")

    X = sm.add_constant(df[XS])
    ols = sm.OLS(df["Y"], X).fit()
    resid = ols.resid

    jb_stat, jb_p, _, _ = jarque_bera(resid)
    vif = {x: variance_inflation_factor(X.values, i) for i, x in enumerate(X.columns) if x != "const"}
    bp_stat, bp_p, _, _ = het_breuschpagan(resid, X)
    dw = durbin_watson(resid)
    bg_stat, bg_p, _, _ = acorr_breusch_godfrey(ols, nlags=1, result_object=False)
    hc3 = sm.OLS(df["Y"], X).fit(cov_type="HC3")
    if bg_p < ALPHA and "prov" in df:                               # Metode 3.4: klaster provinsi jika BG signifikan
        cov = "cluster"
        fit = sm.OLS(df["Y"], X).fit(cov_type="cluster", cov_kwds={"groups": df["prov"].astype("category").cat.codes}, use_t=True)
    elif bp_p < ALPHA:                                              # Metode 3.4: HC3 jika hanya BP signifikan
        cov, fit = "HC3", hc3
    else:
        cov, fit = "nonrobust", ols

    z = (df[["Y"] + XS] - df[["Y"] + XS].mean()) / df[["Y"] + XS].std()
    beta_std = sm.OLS(z["Y"], z[XS]).fit().params

    koef = pd.DataFrame({"B": fit.params, "SE": fit.bse, "t": fit.tvalues, "p": fit.pvalues})
    koef["beta_std"] = beta_std
    koef["VIF"] = pd.Series(vif)
    koef.to_csv(out / "tabel_koefisien.csv")
    pd.DataFrame({"B": hc3.params, "SE": hc3.bse, "t": hc3.tvalues, "p": hc3.pvalues}).to_csv(out / "tabel_koefisien_hc3.csv")

    cook = ols.get_influence().cooks_distance[0]
    ringkas = {
        "n_awal": n_awal, "n_analisis": n, "n_hilang": n_awal - n,
        "R2": ols.rsquared, "R2_adj": ols.rsquared_adj, "f2": ols.rsquared / (1 - ols.rsquared),
        "F": float(np.squeeze(fit.fvalue)), "F_p": float(fit.f_pvalue), "df_model": ols.df_model,
        "df_F2": float(fit.df_resid_inference) if cov == "cluster" else ols.df_resid,
        "n_klaster": int(df["prov"].nunique()) if "prov" in df else None,
        "F_hc3": float(np.squeeze(hc3.fvalue)), "F_hc3_p": float(hc3.f_pvalue), "df_resid": ols.df_resid,
        "cov_type": cov, "JB": jb_stat, "JB_p": jb_p, "BP": bp_stat, "BP_p": bp_p,
        "DW": dw, "BG": bg_stat, "BG_p": bg_p, "VIF_max": max(vif.values()), "VIF_lolos": max(vif.values()) < VIF_MAX,
        "resid_skew": float(resid.skew()), "resid_exkurt": float(resid.kurt()),
        "cook_gt_4n": int((cook > 4 / n).sum()), "kode_cook_gt_4n": df.loc[cook > 4 / n, "kode"].astype(str).tolist(),
    }
    if "prov" in df:
        ringkas["cook_per_prov"] = df.loc[cook > 4 / n, "prov"].value_counts().to_dict()
    df[["Y"] + XS].corr().to_csv(out / "korelasi.csv")
    (out / "ringkasan.json").write_text(json.dumps(ringkas, indent=2, default=float))

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7})
    df["wil"] = df["prov"].map(wilayah) if "prov" in df else "Semua"
    grup = [(w, c, m) for (w, c, m) in zip(WILAYAH, WARNA, PENANDA) if (df["wil"] == w).any()] or [("Semua", WARNA[0], "o")]

    def sebar(ax, x, y):
        for w, c, m in grup:
            d = df["wil"] == w
            ax.scatter(x[d], y[d], s=7, c=c, marker=m, lw=0.25, edgecolors="white", label=w, alpha=0.9)

    fig, axs = plt.subplots(2, 2, figsize=(2.7, 3.1), sharey=True)
    for ax, x, tag in zip(axs.flat, XS, "abcd"):
        sebar(ax, df[x], df["Y"])
        ax.set_xlabel(f"({tag}) {x}", fontsize=6.5)
        ax.tick_params(labelsize=5.5)
        ax.xaxis.set_major_formatter(KOMA); ax.yaxis.set_major_formatter(KOMA)
    for ax in axs[:, 0]:
        ax.set_ylabel("Y", fontsize=6.5)
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=6.2, frameon=False, handletextpad=0.1, columnspacing=0.6, markerscale=1.4)
    fig.tight_layout(pad=0.3, rect=(0, 0.11, 1, 1))
    fig.savefig(out / "gambar2_sebaran.png", dpi=300)
    plt.close(fig)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(2.7, 1.85))
    sm.qqplot(resid, line="s", ax=a1, marker=".", markersize=2.5, markerfacecolor=WARNA[0], markeredgecolor=WARNA[0])
    a1.get_lines()[1].set(color="k", lw=0.6)
    a1.set_xlabel("(a) Kuantil teoretis", fontsize=6); a1.set_ylabel("Kuantil residual", fontsize=6)
    sebar(a2, ols.fittedvalues, resid)
    a2.axhline(0, c="k", lw=0.6)
    a2.set_xlabel("(b) Nilai prediksi", fontsize=6); a2.set_ylabel("Residual", fontsize=6)
    for a in (a1, a2):
        a.tick_params(labelsize=5)
        a.xaxis.set_major_formatter(KOMA); a.yaxis.set_major_formatter(KOMA)
    h, l = a2.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=6.2, frameon=False, handletextpad=0.1, columnspacing=0.6, markerscale=1.4)
    fig.tight_layout(pad=0.3, rect=(0, 0.21, 1, 1))
    fig.savefig(out / "gambar3_residual.png", dpi=300)
    plt.close(fig)
    return ringkas, koef


def selftest():
    rng = np.random.default_rng(0)
    n = 514
    d = pd.DataFrame({"kode": range(n), "nama": "x", "prov": rng.choice(["ACEH", "JAWA BARAT", "BALI", "PAPUA", "SULAWESI UTARA", "KALIMANTAN BARAT"] * 6, n), "X1": rng.normal(50, 8, n), "X2": rng.normal(50, 6, n),
                      "X3": rng.normal(9, 1.5, n), "PPK": np.exp(rng.normal(9.3, 0.25, n))})
    d["Y"] = 5 + 0.3 * d.X1 + 0.2 * d.X2 + 1.0 * d.X3 + 4 * np.log(d.PPK) + rng.normal(0, 3, n)
    d.loc[3, "Y"] = np.nan
    r, k = analisis(d, Path("hasil_selftest"))
    assert r["n_analisis"] == n - 1
    for x, b in zip(XS, [0.3, 0.2, 1.0, 4.0]):
        assert abs(k.loc[x, "B"] - b) < 4 * k.loc[x, "SE"], (x, k.loc[x, "B"])
    assert r["VIF_lolos"] and 1.7 < r["DW"] < 2.3
    assert wilayah("DI YOGYAKARTA") == "Jawa-Bali" and wilayah("KEPULAUAN RIAU") == "Sumatera" and wilayah("NUSA TENGGARA BARAT").startswith("NT")
    print("selftest OK", json.dumps({k_: r[k_] for k_ in ["R2", "F_p", "cov_type", "DW"]}, default=float))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        r, k = analisis(pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data_analisis.csv"), Path("hasil"))
        print(json.dumps(r, indent=2, default=float)); print(k.round(4))
