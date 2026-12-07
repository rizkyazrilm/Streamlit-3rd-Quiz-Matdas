"""
Solver Pertidaksamaan Linear & Harga Mutlak
Output: himpunan penyelesaian (HP), langkah, grafik, dan garis bilangan.

Bentuk yang didukung:  a·x + b  (tanda)  c   atau   |a·x + b|  (tanda)  c

Pakai:
  python pertidaksamaan.py                 # mode interaktif
  python pertidaksamaan.py "|2x+1| >= 5"   # satu input
  python pertidaksamaan.py "3x-2>=4" --save hasil.png
  python pertidaksamaan.py --test          # jalankan kasus uji

Representasi himpunan: daftar interval, setiap interval berupa tuple
    (bawah, atas, bawah_tutup, atas_tutup)
contoh [2, ∞)  ->  (2, TAK_HINGGA, True, False)
"""
import re
import sys
from fractions import Fraction

TAK_HINGGA = float("inf")

# Tanda yang berbalik ketika kedua ruas dikali/dibagi bilangan negatif
BALIK_TANDA = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}
# Simbol yang ditampilkan ke pengguna
SIMBOL_TANDA = {"<": "<", "<=": "≤", ">": ">", ">=": "≥"}

# Himpunan semua bilangan real: (−∞, ∞)
SEMUA_REAL = [(-TAK_HINGGA, TAK_HINGGA, False, False)]


# ---------- format tampilan ----------
def format_angka(nilai):
    """Ubah bilangan (int/Fraction) menjadi teks; pecahan ditulis 'p/q' dan minus memakai '−'."""
    nilai = Fraction(nilai)
    teks = str(nilai.numerator) if nilai.denominator == 1 else f"{nilai.numerator}/{nilai.denominator}"
    return teks.replace("-", "−")


def format_linear(koefisien_x, konstanta):
    """Tulis bentuk linear a·x + b sebagai teks rapi, mis. 'x − 3', '−2x + 4', atau '5'."""
    koefisien_x, konstanta = Fraction(koefisien_x), Fraction(konstanta)
    if koefisien_x == 0:
        return format_angka(konstanta)
    if koefisien_x == 1:
        teks = "x"
    elif koefisien_x == -1:
        teks = "−x"
    else:
        teks = f"{format_angka(koefisien_x)}x"
    if konstanta > 0:
        teks += f" + {format_angka(konstanta)}"
    elif konstanta < 0:
        teks += f" − {format_angka(-konstanta)}"
    return teks


def format_ujung(nilai):
    """Tulis ujung interval; ±tak hingga ditampilkan sebagai '∞' / '−∞'."""
    if nilai == TAK_HINGGA:
        return "∞"
    if nilai == -TAK_HINGGA:
        return "−∞"
    return format_angka(nilai)


def format_himpunan(himpunan):
    """Tulis himpunan interval dalam notasi selang, mis. '(−∞, −3] ∪ [2, ∞)', '{2}', atau '∅'."""
    if not himpunan:
        return "∅"
    if himpunan == SEMUA_REAL:
        return "(−∞, ∞)"
    bagian = []
    for bawah, atas, bawah_tutup, atas_tutup in himpunan:
        if bawah == atas:  # interval satu titik
            bagian.append("{" + format_angka(bawah) + "}")
        else:
            kurung_kiri = "[" if bawah_tutup else "("
            kurung_kanan = "]" if atas_tutup else ")"
            bagian.append(f"{kurung_kiri}{format_ujung(bawah)}, {format_ujung(atas)}{kurung_kanan}")
    return " ∪ ".join(bagian)


# ---------- aljabar himpunan interval ----------
def irisan(himpunan_a, himpunan_b):
    """Irisan (∩) dua himpunan interval. Ujung yang sama hanya tertutup jika kedua-duanya tertutup."""
    hasil = []
    for a in himpunan_a:
        for b in himpunan_b:
            # batas bawah irisan = batas bawah yang lebih besar
            if a[0] > b[0]:
                bawah, bawah_tutup = a[0], a[2]
            elif a[0] < b[0]:
                bawah, bawah_tutup = b[0], b[2]
            else:
                bawah, bawah_tutup = a[0], a[2] and b[2]
            # batas atas irisan = batas atas yang lebih kecil
            if a[1] < b[1]:
                atas, atas_tutup = a[1], a[3]
            elif a[1] > b[1]:
                atas, atas_tutup = b[1], b[3]
            else:
                atas, atas_tutup = a[1], a[3] and b[3]
            # simpan hanya jika tidak kosong
            if bawah < atas or (bawah == atas and bawah_tutup and atas_tutup):
                hasil.append((bawah, atas, bawah_tutup, atas_tutup))
    return gabungan(hasil)


def gabungan(daftar_interval):
    """Gabungan (∪) sebuah daftar interval: urutkan, lalu satukan interval yang bersinggungan/tumpang tindih."""
    terurut = sorted(daftar_interval, key=lambda iv: (iv[0], not iv[2]))
    hasil = []
    for interval in terurut:
        if hasil:
            bawah, atas, bawah_tutup, atas_tutup = hasil[-1]
            # bersinggungan jika mulai sebelum 'atas', atau tepat di 'atas' dengan salah satu ujung tertutup
            if interval[0] < atas or (interval[0] == atas and (atas_tutup or interval[2])):
                if interval[1] > atas:
                    atas, atas_tutup = interval[1], interval[3]
                elif interval[1] == atas:
                    atas_tutup = atas_tutup or interval[3]
                hasil[-1] = (bawah, atas, bawah_tutup, atas_tutup)
                continue
        hasil.append(interval)
    return hasil


# ---------- penyelesai ----------
def selesaikan_linear(koefisien_x, konstanta, tanda, batas_kanan):
    """
    Selesaikan a·x + b (tanda) c.
    Kembalikan (himpunan_penyelesaian, daftar_langkah).
    Jika a = 0 pertidaksamaan hanya berupa pernyataan benar/salah.
    Jika a < 0, tanda dibalik saat membagi dengan a.
    """
    a, b, c = Fraction(koefisien_x), Fraction(konstanta), Fraction(batas_kanan)
    langkah = [f"{format_linear(a, b)} {SIMBOL_TANDA[tanda]} {format_angka(c)}"]

    if a == 0:
        perbandingan = {"<": b < c, "<=": b <= c, ">": b > c, ">=": b >= c}
        pernyataan_benar = perbandingan[tanda]
        langkah.append(f"{format_angka(b)} {SIMBOL_TANDA[tanda]} {format_angka(c)} "
                       f"bernilai {'benar' if pernyataan_benar else 'salah'}")
        return (SEMUA_REAL if pernyataan_benar else []), langkah

    ruas_kanan = c - b  # pindahkan konstanta ke kanan
    if b != 0:
        langkah.append(f"{format_linear(a, 0)} {SIMBOL_TANDA[tanda]} {format_angka(ruas_kanan)}")

    batas = ruas_kanan / a  # bagi kedua ruas dengan a
    tanda_baru = BALIK_TANDA[tanda] if a < 0 else tanda
    if a != 1:
        catatan = " (tanda berbalik karena dibagi bilangan negatif)" if a < 0 else ""
        langkah.append(f"x {SIMBOL_TANDA[tanda_baru]} {format_angka(batas)}{catatan}")

    if tanda_baru == "<":
        himpunan = [(-TAK_HINGGA, batas, False, False)]
    elif tanda_baru == "<=":
        himpunan = [(-TAK_HINGGA, batas, False, True)]
    elif tanda_baru == ">":
        himpunan = [(batas, TAK_HINGGA, False, False)]
    else:
        himpunan = [(batas, TAK_HINGGA, True, False)]
    return himpunan, langkah


def selesaikan(koefisien_x, konstanta, tanda, batas_kanan, is_mutlak):
    """
    Selesaikan pertidaksamaan linear biasa atau harga mutlak.
    Kembalikan (himpunan_penyelesaian, info) dengan info = {"title": ..., "steps": [...]}.

    Harga mutlak diselesaikan dengan membagi menjadi dua kondisi:
      Kondisi 1: a·x + b ≥ 0  ->  |a·x + b| = a·x + b
      Kondisi 2: a·x + b < 0  ->  |a·x + b| = −(a·x + b)
    Setiap kondisi diiriskan dengan syaratnya, lalu keduanya digabung (∪).
    """
    a, b, c = Fraction(koefisien_x), Fraction(konstanta), Fraction(batas_kanan)
    info = {"steps": [], "title": ""}

    if not is_mutlak:
        himpunan, langkah = selesaikan_linear(a, b, tanda, c)
        info["steps"] = langkah
        info["title"] = f"{format_linear(a, b)} {SIMBOL_TANDA[tanda]} {format_angka(c)}"
        return himpunan, info

    info["title"] = f"|{format_linear(a, b)}| {SIMBOL_TANDA[tanda]} {format_angka(c)}"
    langkah = info["steps"]
    if c < 0:
        langkah.append("Catatan: harga mutlak tidak pernah negatif, jadi |…| ≥ 0 > c.")

    if a == 0:  # |b| adalah konstanta
        perbandingan = {"<": abs(b) < c, "<=": abs(b) <= c, ">": abs(b) > c, ">=": abs(b) >= c}
        pernyataan_benar = perbandingan[tanda]
        langkah.append(f"|{format_angka(b)}| {SIMBOL_TANDA[tanda]} {format_angka(c)} "
                       f"bernilai {'benar' if pernyataan_benar else 'salah'}")
        return (SEMUA_REAL if pernyataan_benar else []), info

    # Kondisi 1: a·x + b ≥ 0, maka |a·x + b| = a·x + b
    syarat_1, _ = selesaikan_linear(a, b, ">=", 0)
    solusi_1, langkah_1 = selesaikan_linear(a, b, tanda, c)
    langkah.append(f"Kondisi 1: {format_linear(a, b)} ≥ 0  →  syarat x ∈ {format_himpunan(syarat_1)}")
    langkah += ["    " + s for s in langkah_1]
    hasil_1 = irisan(syarat_1, solusi_1)
    langkah.append(f"    irisan dengan syarat: {format_himpunan(hasil_1)}")

    # Kondisi 2: a·x + b < 0, maka |a·x + b| = −(a·x + b)
    syarat_2, _ = selesaikan_linear(a, b, "<", 0)
    solusi_2, langkah_2 = selesaikan_linear(-a, -b, tanda, c)
    langkah.append(f"Kondisi 2: {format_linear(a, b)} < 0  →  syarat x ∈ {format_himpunan(syarat_2)}")
    langkah.append(f"    −({format_linear(a, b)}) {SIMBOL_TANDA[tanda]} {format_angka(c)}")
    langkah += ["    " + s for s in langkah_2[1:]]
    hasil_2 = irisan(syarat_2, solusi_2)
    langkah.append(f"    irisan dengan syarat: {format_himpunan(hasil_2)}")

    himpunan = gabungan(hasil_1 + hasil_2)
    keterangan = "gabungan" if tanda in (">", ">=") else "gabungan; hasilnya setara irisan"
    langkah.append(f"HP = Kondisi 1 ∪ Kondisi 2 ({keterangan}) = {format_himpunan(himpunan)}")
    return himpunan, info


# ---------- parser ----------
def baca_linear(teks):
    """
    Baca teks bentuk linear (mis. '2x+1', '-x-3', 'x/2' tidak didukung) dan
    kembalikan (koefisien_x, konstanta) sebagai Fraction.
    """
    koefisien_x = konstanta = Fraction(0)
    for suku in re.findall(r"[+-]?[^+-]+", teks):
        if suku.endswith("x"):
            koefisien = suku[:-1]
            koefisien_x += Fraction(-1 if koefisien == "-" else 1 if koefisien in ("", "+") else koefisien)
        else:
            konstanta += Fraction(suku)
    return koefisien_x, konstanta


def baca_input(teks):
    """
    Baca satu pertidaksamaan dari teks bebas.
    Kembalikan (koefisien_x, konstanta, tanda, batas_kanan, is_mutlak).
    Menerima '≥', '≤', '−', spasi, dan '*'. Variabel x harus ada di ruas kiri.
    """
    bersih = (teks.replace("≥", ">=").replace("≤", "<=").replace("−", "-")
              .replace("=>", ">=").replace("=<", "<=").replace(" ", "").replace("*", "").lower())
    cocok = re.search(r"(<=|>=|<|>)", bersih)
    if not cocok:
        raise ValueError("Tanda pertidaksamaan (<, <=, >, >=) tidak ditemukan.")
    tanda = cocok.group(1)
    ruas_kiri, ruas_kanan = bersih[:cocok.start()], bersih[cocok.end():]
    if "x" in ruas_kanan:
        raise ValueError("Variabel x harus di ruas kiri.")
    is_mutlak = ruas_kiri.startswith("|") and ruas_kiri.endswith("|") and len(ruas_kiri) > 2
    if is_mutlak:
        ruas_kiri = ruas_kiri[1:-1]
    koefisien_x, konstanta = baca_linear(ruas_kiri)
    return koefisien_x, konstanta, tanda, Fraction(ruas_kanan), is_mutlak


# ---------- grafik & garis bilangan ----------
def gambar(koefisien_x, konstanta, tanda, batas_kanan, is_mutlak, himpunan, info, simpan_ke=None):
    """
    Gambar dua panel: (1) grafik fungsi y = ax+b (atau |ax+b|) dengan garis y = c,
    (2) garis bilangan daerah penyelesaian. Jika simpan_ke diisi, simpan ke file PNG;
    jika tidak, tampilkan jendela matplotlib.
    """
    import matplotlib
    if simpan_ke:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    a, b, c = float(koefisien_x), float(konstanta), float(batas_kanan)

    # tentukan rentang sumbu x dari titik-titik penting
    titik_penting = [float(v) for iv in himpunan for v in iv[:2] if abs(v) != TAK_HINGGA]
    if a != 0:
        titik_penting += [-b / a, (c - b) / a, (-c - b) / a]
    titik_penting = titik_penting or [0.0]
    x_min_data, x_maks_data = min(titik_penting), max(titik_penting)
    margin = max(2.0, (x_maks_data - x_min_data) * 0.4)
    x_min, x_maks = x_min_data - margin, x_maks_data + margin

    def fungsi(x):
        return abs(a * x + b) if is_mutlak else a * x + b

    teks_linear = format_linear(Fraction(a).limit_denominator(1000), Fraction(b).limit_denominator(1000))
    label_fungsi = f"y = |{teks_linear}|" if is_mutlak else f"y = {teks_linear}"

    gambar_utama, (sumbu_grafik, sumbu_garis) = plt.subplots(
        2, 1, figsize=(8, 8), gridspec_kw={"height_ratios": [3, 1]})
    gambar_utama.suptitle(f"Pertidaksamaan: {info['title']}     HP = {format_himpunan(himpunan)}", fontsize=12)

    # --- panel 1: grafik ---
    nilai_x = np.linspace(x_min, x_maks, 600)
    sumbu_grafik.plot(nilai_x, [fungsi(x) for x in nilai_x], label=label_fungsi)
    sumbu_grafik.axhline(c, color="tab:orange", ls="--",
                         label=f"y = {format_angka(Fraction(c).limit_denominator(1000))}")
    sumbu_grafik.axhline(0, color="black", lw=0.8)
    sumbu_grafik.axvline(0, color="gray", lw=0.5)
    for bawah, atas, bawah_tutup, atas_tutup in himpunan:
        sumbu_grafik.plot([max(bawah, x_min), min(atas, x_maks)], [0, 0],
                          color="red", lw=6, alpha=0.6, solid_capstyle="butt")
        for nilai, tutup in ((bawah, bawah_tutup), (atas, atas_tutup)):
            if abs(nilai) != TAK_HINGGA:
                sumbu_grafik.scatter([nilai], [0], s=70, zorder=5, edgecolor="red",
                                     facecolor="red" if tutup else "white")
                sumbu_grafik.scatter([nilai], [fungsi(float(nilai))], s=50, zorder=5,
                                     edgecolor="tab:blue", facecolor="tab:blue" if tutup else "white")
    sumbu_grafik.set_xlim(x_min, x_maks)
    sumbu_grafik.set_xlabel("x"); sumbu_grafik.set_ylabel("y")
    sumbu_grafik.grid(alpha=0.3); sumbu_grafik.legend()
    sumbu_grafik.set_title("Grafik (bagian merah di sumbu x = daerah penyelesaian)", fontsize=10)

    # --- panel 2: garis bilangan ---
    sumbu_garis.axhline(0, color="black", lw=1)
    for bawah, atas, bawah_tutup, atas_tutup in himpunan:
        sumbu_garis.plot([max(bawah, x_min), min(atas, x_maks)], [0, 0],
                         color="red", lw=6, alpha=0.6, solid_capstyle="butt")
        if bawah == -TAK_HINGGA:
            sumbu_garis.scatter([x_min], [0], marker="<", color="red", s=60)
        if atas == TAK_HINGGA:
            sumbu_garis.scatter([x_maks], [0], marker=">", color="red", s=60)
        for nilai, tutup in ((bawah, bawah_tutup), (atas, atas_tutup)):
            if abs(nilai) != TAK_HINGGA:
                sumbu_garis.scatter([nilai], [0], s=110, zorder=5, edgecolor="red",
                                    facecolor="red" if tutup else "white", linewidth=2)
                sumbu_garis.annotate(format_angka(Fraction(nilai).limit_denominator(1000)), (nilai, 0),
                                     textcoords="offset points", xytext=(0, -18), ha="center")
    sumbu_garis.set_xlim(x_min, x_maks); sumbu_garis.set_ylim(-1, 1); sumbu_garis.set_yticks([])
    sumbu_garis.set_title("Garis bilangan (bulatan penuh: ≤ ≥ | bulatan kosong: < >)", fontsize=10)

    plt.tight_layout()
    if simpan_ke:
        plt.savefig(simpan_ke, dpi=150)
        print(f"Gambar disimpan ke {simpan_ke}")
    else:
        plt.show()
    plt.close(gambar_utama)


def jalankan(teks, simpan_ke=None, tampilkan_grafik=True):
    """Alur lengkap: baca input -> selesaikan -> cetak langkah & HP -> (opsional) gambar. Kembalikan HP sebagai teks."""
    koefisien_x, konstanta, tanda, batas_kanan, is_mutlak = baca_input(teks)
    himpunan, info = selesaikan(koefisien_x, konstanta, tanda, batas_kanan, is_mutlak)
    print(f"\nInput : {info['title']}")
    print("Langkah:")
    for baris in info["steps"]:
        print("  " + baris)
    print(f"HP    : {format_himpunan(himpunan)}")
    if tampilkan_grafik:
        gambar(koefisien_x, konstanta, tanda, batas_kanan, is_mutlak, himpunan, info, simpan_ke)
    return format_himpunan(himpunan)


# ---------- uji ----------
DAFTAR_UJI = [
    ("3x-2>=4", "[2, ∞)"),
    ("|x-2|<3", "(−1, 5)"),
    ("|2x+1|>=5", "(−∞, −3] ∪ [2, ∞)"),
    ("|x+1|<-2", "∅"),
    ("|x+1|>=-2", "(−∞, ∞)"),
    ("-2x+4>0", "(−∞, 2)"),
    ("|x-2|<=0", "{2}"),
    ("|x-2|>0", "(−∞, 2) ∪ (2, ∞)"),
    ("0x+1>2", "∅"),
]


def jalankan_uji():
    """Jalankan semua DAFTAR_UJI, cetak OK/GAGAL, dan kembalikan jumlah yang gagal (0 = semua lulus)."""
    jumlah_gagal = 0
    for soal, harapan in DAFTAR_UJI:
        hasil = jalankan(soal, tampilkan_grafik=False)
        lulus = hasil == harapan
        jumlah_gagal += not lulus
        print(f"  [{'OK' if lulus else 'GAGAL'}] {soal} -> {hasil} (harapan {harapan})")
    print("\nSemua lulus." if not jumlah_gagal else f"\n{jumlah_gagal} gagal.")
    return jumlah_gagal


if __name__ == "__main__":
    argumen = sys.argv[1:]
    if "--test" in argumen:
        sys.exit(jalankan_uji())
    simpan_ke = None
    if "--save" in argumen:
        posisi = argumen.index("--save")
        simpan_ke = argumen[posisi + 1]
        del argumen[posisi:posisi + 2]
    try:
        if argumen:
            jalankan(" ".join(argumen), simpan_ke)
        else:
            print("Contoh: 3x-2>=4 | |x-2|<3 | |2x+1|>=5 | |x+1|<-2   (ketik 'q' untuk keluar)")
            while True:
                masukan = input("\nMasukkan pertidaksamaan: ").strip()
                if masukan.lower() in ("q", "quit", "exit", ""):
                    break
                try:
                    jalankan(masukan)
                except ValueError as galat:
                    print("Input tidak valid:", galat)
    except ValueError as galat:
        print("Input tidak valid:", galat)
