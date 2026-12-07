"""
Aplikasi Streamlit: Pertidaksamaan Linear & Harga Mutlak (gaya Wolfram|Alpha)
Jalankan:  streamlit run streamlit_app.py
Butuh file pertidaksamaan.py di folder yang sama (berisi parser dan penyelesai).
"""
from fractions import Fraction

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from pertidaksamaan import (
    TAK_HINGGA, SEMUA_REAL,
    baca_input, selesaikan,
    format_angka, format_linear, format_himpunan,
)

WARNA_ORANGE, WARNA_MERAH, WARNA_BIRU = "#F96932", "#D62D20", "#2563C9"
KOLOM_PER_BARIS = 4

# Preset soal: tombol menampilkan soalnya langsung, keterangan menjelaskan jenis hasilnya.
PRESET = [
    {"soal": "3x-2≥4",
     "keterangan": "Pertidaksamaan linear biasa. Pindahkan konstanta, lalu bagi koefisien x. "
                   "Hasilnya satu selang yang tak terbatas ke kanan."},
    {"soal": "|x-2|<3",
     "keterangan": "Harga mutlak bentuk |f(x)| < c dengan c positif. Setara −c < f(x) < c, "
                   "sehingga hasilnya satu selang terbatas (irisan dua kondisi)."},
    {"soal": "|2x+1|≥5",
     "keterangan": "Harga mutlak bentuk |f(x)| ≥ c. Hasilnya dua selang terpisah "
                   "(gabungan dua kondisi): x ≤ −3 atau x ≥ 2."},
    {"soal": "|x+1|<-2",
     "keterangan": "Harga mutlak lebih kecil dari bilangan negatif. Mustahil karena |…| ≥ 0, "
                   "jadi tidak ada solusi (himpunan kosong)."},
    {"soal": "|x+1|≥-2",
     "keterangan": "Harga mutlak lebih besar dari bilangan negatif. Selalu benar, "
                   "jadi solusinya semua bilangan real."},
    {"soal": "-2x+4>0",
     "keterangan": "Linear dengan koefisien x negatif. Saat dibagi −2, tanda pertidaksamaan berbalik."},
    {"soal": "|x-2|≤0",
     "keterangan": "Kasus batas: harga mutlak hanya bisa sama dengan 0, "
                   "jadi solusinya satu titik saja, yaitu x = 2."},
    {"soal": "|x-2|>0",
     "keterangan": "Kebalikan kasus sebelumnya: semua bilangan real kecuali satu titik (x ≠ 2)."},
]

st.set_page_config(page_title="Solver Pertidaksamaan", page_icon="🧮", layout="centered")
st.markdown(f"""
<style>
.brand {{font-size:1.7rem;font-weight:700;margin-bottom:.4rem}} .brand span {{color:{WARNA_ORANGE}}}
div[data-testid="stTextInput"] input {{font-size:1.25rem;border:2px solid {WARNA_ORANGE};border-radius:8px}}
.hl {{display:inline-block;font-size:1.5rem;font-weight:600;padding:.35rem .9rem;
     border-left:4px solid {WARNA_ORANGE};background:rgba(249,105,50,.14);border-radius:4px}}
.pod {{font-size:.8rem;font-weight:700;color:#888;text-transform:uppercase;letter-spacing:.04em}}
</style>
""", unsafe_allow_html=True)


# ---------- format tambahan ----------
def format_pertidaksamaan(himpunan):
    """Ubah himpunan interval menjadi bentuk pertidaksamaan, mis. 'x ≤ −3  atau  x ≥ 2' atau 'x ≠ 2'."""
    if not himpunan:
        return "tidak ada solusi (∅)"
    if himpunan == SEMUA_REAL:
        return "x ∈ ℝ (semua bilangan real)"
    # dua selang yang hanya melubangi satu titik -> x ≠ titik
    if (len(himpunan) == 2 and himpunan[0][0] == -TAK_HINGGA and himpunan[1][1] == TAK_HINGGA
            and himpunan[0][1] == himpunan[1][0] and not himpunan[0][3] and not himpunan[1][2]):
        return f"x ≠ {format_angka(himpunan[0][1])}"
    bagian = []
    for bawah, atas, bawah_tutup, atas_tutup in himpunan:
        if bawah == atas:
            bagian.append(f"x = {format_angka(bawah)}")
        elif bawah == -TAK_HINGGA:
            bagian.append(f"x {'≤' if atas_tutup else '<'} {format_angka(atas)}")
        elif atas == TAK_HINGGA:
            bagian.append(f"x {'≥' if bawah_tutup else '>'} {format_angka(bawah)}")
        else:
            bagian.append(f"{format_angka(bawah)} {'≤' if bawah_tutup else '<'} x "
                          f"{'≤' if atas_tutup else '<'} {format_angka(atas)}")
    return "  atau  ".join(bagian)


def format_notasi_himpunan(himpunan):
    """Tulis himpunan dalam notasi pembentuk himpunan, mis. '{x ∈ ℝ | x ≥ 2}'."""
    if not himpunan:
        return "∅"
    if himpunan == SEMUA_REAL:
        return "ℝ"
    return "{x ∈ ℝ | " + format_pertidaksamaan(himpunan) + "}"


# ---------- gambar ----------
def hitung_rentang_x(koefisien_x, konstanta, batas_kanan, himpunan):
    """Tentukan batas kiri-kanan sumbu x (x_min, x_maks) dengan margin di sekitar titik-titik penting."""
    titik_penting = [float(v) for iv in himpunan for v in iv[:2] if abs(v) != TAK_HINGGA]
    if koefisien_x != 0:
        titik_penting += [-konstanta / koefisien_x,
                          (batas_kanan - konstanta) / koefisien_x,
                          (-batas_kanan - konstanta) / koefisien_x]
    titik_penting = titik_penting or [0.0]
    terkecil, terbesar = min(titik_penting), max(titik_penting)
    margin = max(2.0, (terbesar - terkecil) * 0.4)
    return terkecil - margin, terbesar + margin


def buat_grafik(koefisien_x, konstanta, batas_kanan, is_mutlak, himpunan):
    """Buat grafik y = ax+b (atau |ax+b|) dan garis y = c; daerah solusi diwarnai merah di sumbu x."""
    a, b, c = float(koefisien_x), float(konstanta), float(batas_kanan)
    x_min, x_maks = hitung_rentang_x(a, b, c, himpunan)

    def fungsi(x):
        return abs(a * x + b) if is_mutlak else a * x + b

    nilai_x = np.linspace(x_min, x_maks, 500)
    gambar, sumbu = plt.subplots(figsize=(7, 3.6))
    teks_linear = format_linear(Fraction(a).limit_denominator(1000), Fraction(b).limit_denominator(1000))
    label_fungsi = f"y = |{teks_linear}|" if is_mutlak else f"y = {teks_linear}"
    sumbu.plot(nilai_x, [fungsi(x) for x in nilai_x], color=WARNA_BIRU, lw=2.2, label=label_fungsi)
    sumbu.axhline(c, color=WARNA_ORANGE, ls="--",
                  label=f"y = {format_angka(Fraction(c).limit_denominator(1000))}")
    sumbu.axhline(0, color="black", lw=0.8)
    for bawah, atas, bawah_tutup, atas_tutup in himpunan:
        sumbu.plot([max(bawah, x_min), min(atas, x_maks)], [0, 0],
                   color=WARNA_MERAH, lw=6, alpha=0.7, solid_capstyle="butt")
        for nilai, tutup in ((bawah, bawah_tutup), (atas, atas_tutup)):
            if abs(nilai) != TAK_HINGGA:
                nilai = float(nilai)
                sumbu.scatter([nilai], [0], s=70, zorder=5, edgecolor=WARNA_MERAH,
                              facecolor=WARNA_MERAH if tutup else "white")
                sumbu.scatter([nilai], [fungsi(nilai)], s=50, zorder=5, edgecolor=WARNA_BIRU,
                              facecolor=WARNA_BIRU if tutup else "white")
    sumbu.set_xlim(x_min, x_maks)
    sumbu.set_xlabel("x"); sumbu.set_ylabel("y"); sumbu.grid(alpha=0.3); sumbu.legend(loc="best")
    gambar.tight_layout()
    return gambar


def buat_garis_bilangan(koefisien_x, konstanta, batas_kanan, himpunan):
    """Buat garis bilangan: bulatan penuh untuk ujung tertutup (≤ ≥), bulatan kosong untuk ujung terbuka (< >)."""
    x_min, x_maks = hitung_rentang_x(float(koefisien_x), float(konstanta), float(batas_kanan), himpunan)
    gambar, sumbu = plt.subplots(figsize=(7, 1.5))
    sumbu.axhline(0, color="black", lw=1.2)
    for bawah, atas, bawah_tutup, atas_tutup in himpunan:
        sumbu.plot([max(bawah, x_min), min(atas, x_maks)], [0, 0],
                   color=WARNA_MERAH, lw=6, alpha=0.7, solid_capstyle="butt")
        if bawah == -TAK_HINGGA:
            sumbu.scatter([x_min], [0], marker="<", color=WARNA_MERAH, s=60)
        if atas == TAK_HINGGA:
            sumbu.scatter([x_maks], [0], marker=">", color=WARNA_MERAH, s=60)
        for nilai, tutup in ((bawah, bawah_tutup), (atas, atas_tutup)):
            if abs(nilai) != TAK_HINGGA:
                sumbu.scatter([float(nilai)], [0], s=110, zorder=5, edgecolor=WARNA_MERAH, linewidth=2,
                              facecolor=WARNA_MERAH if tutup else "white")
                sumbu.annotate(format_angka(nilai), (float(nilai), 0), textcoords="offset points",
                               xytext=(0, -18), ha="center")
    sumbu.set_xlim(x_min, x_maks); sumbu.set_ylim(-1, 1); sumbu.set_yticks([])
    for sisi in ("top", "right", "left", "bottom"):
        sumbu.spines[sisi].set_visible(False)
    gambar.tight_layout()
    return gambar


# ---------- UI ----------
if "teks_input" not in st.session_state:
    st.session_state.teks_input = "|2x+1| >= 5"


def pilih_preset(soal):
    """Callback tombol preset: isi kolom input dengan soal yang dipilih."""
    st.session_state.teks_input = soal


def cari_preset_aktif(teks):
    """Cari preset yang sama dengan isi input saat ini (abaikan spasi dan variasi simbol); None jika tidak ada."""
    def normal(s):
        return s.replace(" ", "").replace(">=", "≥").replace("<=", "≤").replace("−", "-").lower()
    for preset in PRESET:
        if normal(preset["soal"]) == normal(teks):
            return preset
    return None


st.markdown('<div class="brand">Pertidaksamaan<span>|Solver</span></div>', unsafe_allow_html=True)
teks_input = st.text_input("Masukkan pertidaksamaan", key="teks_input", label_visibility="collapsed",
                           placeholder="contoh: |2x+1| >= 5")

# tombol preset: label = soalnya langsung
st.caption("Preset soal (klik untuk mengisi kolom input):")
for awal in range(0, len(PRESET), KOLOM_PER_BARIS):
    kolom_baris = st.columns(KOLOM_PER_BARIS)
    for kolom, preset in zip(kolom_baris, PRESET[awal:awal + KOLOM_PER_BARIS]):
        kolom.button(preset["soal"], key=f"preset_{preset['soal']}", on_click=pilih_preset,
                     args=(preset["soal"],), help=preset["keterangan"], use_container_width=True)

preset_aktif = cari_preset_aktif(teks_input)
if preset_aktif:
    st.info(f"**Preset `{preset_aktif['soal']}`**: {preset_aktif['keterangan']}")

with st.expander("Keterangan semua preset"):
    for preset in PRESET:
        st.markdown(f"- `{preset['soal']}`: {preset['keterangan']}")

try:
    koefisien_x, konstanta, tanda, batas_kanan, is_mutlak = baca_input(teks_input)
    himpunan, info = selesaikan(koefisien_x, konstanta, tanda, batas_kanan, is_mutlak)
except (ValueError, ZeroDivisionError) as galat:
    st.error(f"Input tidak valid: {galat}")
    st.stop()

jenis_soal = "Pertidaksamaan harga mutlak" if is_mutlak else "Pertidaksamaan linear"
with st.container(border=True):
    st.markdown('<div class="pod">Interpretasi input</div>', unsafe_allow_html=True)
    st.subheader(info["title"])
    st.caption(f"{jenis_soal}, variabel x ∈ ℝ")

with st.container(border=True):
    st.markdown('<div class="pod">Himpunan penyelesaian (HP)</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hl">{format_pertidaksamaan(himpunan)}</div>', unsafe_allow_html=True)
    if is_mutlak and batas_kanan < 0:
        st.caption("Harga mutlak tidak pernah negatif.")
    kolom_selang, kolom_notasi = st.columns(2)
    kolom_selang.markdown("**Selang (interval)**"); kolom_selang.code(format_himpunan(himpunan), language=None)
    kolom_notasi.markdown("**Notasi himpunan**"); kolom_notasi.code(format_notasi_himpunan(himpunan), language=None)
    with st.expander("Langkah-langkah"):
        st.code("\n".join(info["steps"]), language=None)
        if is_mutlak:
            st.caption("Kondisi 1 dan Kondisi 2 adalah dua kemungkinan tanda isi harga mutlak "
                       "(≥ 0 atau < 0). Setiap kondisi diiriskan dengan syaratnya, lalu hasilnya digabung.")

with st.container(border=True):
    st.markdown('<div class="pod">Grafik</div>', unsafe_allow_html=True)
    gambar_grafik = buat_grafik(koefisien_x, konstanta, batas_kanan, is_mutlak, himpunan)
    st.pyplot(gambar_grafik); plt.close(gambar_grafik)
    st.caption("Bagian merah pada sumbu x = daerah penyelesaian. Bulatan kosong untuk < dan >.")

with st.container(border=True):
    st.markdown('<div class="pod">Garis bilangan</div>', unsafe_allow_html=True)
    gambar_garis = buat_garis_bilangan(koefisien_x, konstanta, batas_kanan, himpunan)
    st.pyplot(gambar_garis); plt.close(gambar_garis)
