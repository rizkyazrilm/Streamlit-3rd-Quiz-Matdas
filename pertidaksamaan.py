"""
Solver Pertidaksamaan Linear & Harga Mutlak (Kasus B)
Output: himpunan penyelesaian (HP), langkah, grafik, dan garis bilangan.

Pakai:
  python pertidaksamaan.py                 # mode interaktif
  python pertidaksamaan.py "|2x+1| >= 5"   # satu input
  python pertidaksamaan.py "3x-2>=4" --save hasil.png
  python pertidaksamaan.py --test          # jalankan kasus uji
"""
import re
import sys
from fractions import Fraction

INF = float("inf")
FLIP = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}
SHOW = {"<": "<", "<=": "≤", ">": ">", ">=": "≥"}


# ---------- format ----------
def fnum(q):
    q = Fraction(q)
    s = str(q.numerator) if q.denominator == 1 else f"{q.numerator}/{q.denominator}"
    return s.replace("-", "−")


def flin(a, b):
    a, b = Fraction(a), Fraction(b)
    if a == 0:
        return fnum(b)
    s = "x" if a == 1 else "−x" if a == -1 else f"{fnum(a)}x"
    if b > 0:
        s += f" + {fnum(b)}"
    elif b < 0:
        s += f" − {fnum(-b)}"
    return s


def fend(v):
    if v == INF:
        return "∞"
    if v == -INF:
        return "−∞"
    return fnum(v)


def fset(S):
    if not S:
        return "∅"
    if S == [(-INF, INF, False, False)]:
        return "(−∞, ∞)"
    parts = []
    for lo, hi, lc, hc in S:
        if lo == hi:
            parts.append("{" + fnum(lo) + "}")
        else:
            parts.append(f"{'[' if lc else '('}{fend(lo)}, {fend(hi)}{']' if hc else ')'}")
    return " ∪ ".join(parts)


# ---------- aljabar himpunan interval: (lo, hi, lo_tutup, hi_tutup) ----------
def intersect(A, B):
    out = []
    for a in A:
        for b in B:
            if a[0] > b[0]:
                lo, lc = a[0], a[2]
            elif a[0] < b[0]:
                lo, lc = b[0], b[2]
            else:
                lo, lc = a[0], a[2] and b[2]
            if a[1] < b[1]:
                hi, hc = a[1], a[3]
            elif a[1] > b[1]:
                hi, hc = b[1], b[3]
            else:
                hi, hc = a[1], a[3] and b[3]
            if lo < hi or (lo == hi and lc and hc):
                out.append((lo, hi, lc, hc))
    return union(out)


def union(*sets):
    items = sorted((iv for S in sets for iv in S) if sets and isinstance(sets[0], list)
                   else sets, key=lambda t: (t[0], not t[2]))
    out = []
    for iv in items:
        if out:
            lo, hi, lc, hc = out[-1]
            if iv[0] < hi or (iv[0] == hi and (hc or iv[2])):
                if iv[1] > hi:
                    hi, hc = iv[1], iv[3]
                elif iv[1] == hi:
                    hc = hc or iv[3]
                out[-1] = (lo, hi, lc, hc)
                continue
        out.append(iv)
    return out


REAL = [(-INF, INF, False, False)]


# ---------- penyelesai ----------
def solve_linear(a, b, op, c):
    """Selesaikan ax+b (op) c. Kembalikan (himpunan, daftar langkah)."""
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    steps = [f"{flin(a, b)} {SHOW[op]} {fnum(c)}"]
    if a == 0:
        ok = {"<": b < c, "<=": b <= c, ">": b > c, ">=": b >= c}[op]
        steps.append(f"{fnum(b)} {SHOW[op]} {fnum(c)} bernilai {'benar' if ok else 'salah'}")
        return (REAL if ok else []), steps
    rhs = c - b
    if b != 0:
        steps.append(f"{flin(a, 0)} {SHOW[op]} {fnum(rhs)}")
    k = rhs / a
    new = FLIP[op] if a < 0 else op
    if a not in (1,):
        note = " (tanda berbalik karena dibagi bilangan negatif)" if a < 0 else ""
        steps.append(f"x {SHOW[new]} {fnum(k)}{note}")
    if new == "<":
        S = [(-INF, k, False, False)]
    elif new == "<=":
        S = [(-INF, k, False, True)]
    elif new == ">":
        S = [(k, INF, False, False)]
    else:
        S = [(k, INF, True, False)]
    return S, steps


def solve(a, b, op, c, is_abs):
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    info = {"steps": [], "title": ""}
    if not is_abs:
        S, st = solve_linear(a, b, op, c)
        info["steps"] = st
        info["title"] = f"{flin(a, b)} {SHOW[op]} {fnum(c)}"
        return S, info

    info["title"] = f"|{flin(a, b)}| {SHOW[op]} {fnum(c)}"
    L = info["steps"]
    if c < 0:
        L.append("Catatan: harga mutlak tidak pernah negatif, jadi |…| ≥ 0 > c.")
    if a == 0:
        ok = {"<": abs(b) < c, "<=": abs(b) <= c, ">": abs(b) > c, ">=": abs(b) >= c}[op]
        L.append(f"|{fnum(b)}| {SHOW[op]} {fnum(c)} bernilai {'benar' if ok else 'salah'}")
        return (REAL if ok else []), info

    # Kasus 1: ax+b >= 0
    cond1, _ = solve_linear(a, b, ">=", 0)
    s1, st1 = solve_linear(a, b, op, c)
    L.append(f"Kasus 1: {flin(a, b)} ≥ 0  →  syarat x ∈ {fset(cond1)}")
    L += ["    " + s for s in st1]
    r1 = intersect(cond1, s1)
    L.append(f"    irisan dengan syarat: {fset(r1)}")

    # Kasus 2: ax+b < 0, maka |ax+b| = -(ax+b)
    cond2, _ = solve_linear(a, b, "<", 0)
    s2, st2 = solve_linear(-a, -b, op, c)
    L.append(f"Kasus 2: {flin(a, b)} < 0  →  syarat x ∈ {fset(cond2)}")
    L.append(f"    −({flin(a, b)}) {SHOW[op]} {fnum(c)}")
    L += ["    " + s for s in st2[1:]]
    r2 = intersect(cond2, s2)
    L.append(f"    irisan dengan syarat: {fset(r2)}")

    S = union(r1 + r2)
    how = "gabungan" if op in (">", ">=") else "gabungan; hasilnya setara irisan"
    L.append(f"HP = Kasus 1 ∪ Kasus 2 ({how}) = {fset(S)}")
    return S, info


# ---------- parser ----------
def parse_linear(s):
    a = b = Fraction(0)
    for tok in re.findall(r"[+-]?[^+-]+", s):
        if tok.endswith("x"):
            co = tok[:-1]
            a += Fraction(-1 if co == "-" else 1 if co in ("", "+") else co)
        else:
            b += Fraction(tok)
    return a, b


def parse(text):
    t = (text.replace("≥", ">=").replace("≤", "<=").replace("−", "-")
         .replace("=>", ">=").replace("=<", "<=").replace(" ", "").replace("*", "").lower())
    m = re.search(r"(<=|>=|<|>)", t)
    if not m:
        raise ValueError("Tanda pertidaksamaan (<, <=, >, >=) tidak ditemukan.")
    op = m.group(1)
    left, right = t[:m.start()], t[m.end():]
    if "x" in right:
        raise ValueError("Variabel x harus di ruas kiri.")
    is_abs = left.startswith("|") and left.endswith("|") and len(left) > 2
    if is_abs:
        left = left[1:-1]
    a, b = parse_linear(left)
    return a, b, op, Fraction(right), is_abs


# ---------- grafik & garis bilangan ----------
def draw(a, b, op, c, is_abs, S, info, save=None):
    import matplotlib
    if save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    a, b, c = float(a), float(b), float(c)
    pts = [float(v) for iv in S for v in iv[:2] if abs(v) != INF]
    if a != 0:
        pts += [-b / a, (c - b) / a, (-c - b) / a]
    pts = pts or [0.0]
    lo, hi = min(pts), max(pts)
    pad = max(2.0, (hi - lo) * 0.4)
    xmin, xmax = lo - pad, hi + pad
    f = (lambda x: abs(a * x + b)) if is_abs else (lambda x: a * x + b)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8), gridspec_kw={"height_ratios": [3, 1]})
    fig.suptitle(f"Pertidaksamaan: {info['title']}     HP = {fset(S)}", fontsize=12)

    # grafik
    xs = np.linspace(xmin, xmax, 600)
    ax1.plot(xs, [f(x) for x in xs], label=("y = |" + flin(Fraction(a).limit_denominator(1000), Fraction(b).limit_denominator(1000)) + "|") if is_abs
             else "y = " + flin(Fraction(a).limit_denominator(1000), Fraction(b).limit_denominator(1000)))
    ax1.axhline(c, color="tab:orange", ls="--", label=f"y = {fnum(Fraction(c).limit_denominator(1000))}")
    ax1.axhline(0, color="black", lw=0.8)
    ax1.axvline(0, color="gray", lw=0.5)
    for l, h, lc, hc in S:
        ax1.plot([max(l, xmin), min(h, xmax)], [0, 0], color="red", lw=6, alpha=0.6, solid_capstyle="butt")
        for v, closed in ((l, lc), (h, hc)):
            if abs(v) != INF:
                ax1.scatter([v], [0], s=70, zorder=5, edgecolor="red",
                            facecolor="red" if closed else "white")
                ax1.scatter([v], [f(float(v))], s=50, zorder=5, edgecolor="tab:blue",
                            facecolor="tab:blue" if closed else "white")
    ax1.set_xlim(xmin, xmax)
    ax1.set_xlabel("x"); ax1.set_ylabel("y"); ax1.grid(alpha=0.3); ax1.legend()
    ax1.set_title("Grafik (bagian merah di sumbu x = daerah penyelesaian)", fontsize=10)

    # garis bilangan
    ax2.axhline(0, color="black", lw=1)
    for l, h, lc, hc in S:
        ax2.plot([max(l, xmin), min(h, xmax)], [0, 0], color="red", lw=6, alpha=0.6, solid_capstyle="butt")
        if l == -INF:
            ax2.scatter([xmin], [0], marker="<", color="red", s=60)
        if h == INF:
            ax2.scatter([xmax], [0], marker=">", color="red", s=60)
        for v, closed in ((l, lc), (h, hc)):
            if abs(v) != INF:
                ax2.scatter([v], [0], s=110, zorder=5, edgecolor="red",
                            facecolor="red" if closed else "white", linewidth=2)
                ax2.annotate(fnum(Fraction(v).limit_denominator(1000)), (v, 0), textcoords="offset points",
                             xytext=(0, -18), ha="center")
    ax2.set_xlim(xmin, xmax); ax2.set_ylim(-1, 1); ax2.set_yticks([])
    ax2.set_title("Garis bilangan (bulatan penuh: ≤ ≥ | bulatan kosong: < >)", fontsize=10)
    plt.tight_layout()
    if save:
        plt.savefig(save, dpi=150)
        print(f"Gambar disimpan ke {save}")
    else:
        plt.show()
    plt.close(fig)


def run(text, save=None, plot=True):
    a, b, op, c, is_abs = parse(text)
    S, info = solve(a, b, op, c, is_abs)
    print(f"\nInput : {info['title']}")
    print("Langkah:")
    for s in info["steps"]:
        print("  " + s)
    print(f"HP    : {fset(S)}")
    if plot:
        draw(a, b, op, c, is_abs, S, info, save)
    return fset(S)


# ---------- uji ----------
TESTS = [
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


def run_tests():
    bad = 0
    for t, want in TESTS:
        got = run(t, plot=False)
        ok = got == want
        bad += not ok
        print(f"  [{'OK' if ok else 'GAGAL'}] {t} -> {got} (harapan {want})")
    print("\nSemua lulus." if not bad else f"\n{bad} gagal.")
    return bad


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--test" in args:
        sys.exit(run_tests())
    save = None
    if "--save" in args:
        i = args.index("--save")
        save = args[i + 1]
        del args[i:i + 2]
    try:
        if args:
            run(" ".join(args), save)
        else:
            print("Contoh: 3x-2>=4 | |x-2|<3 | |2x+1|>=5 | |x+1|<-2   (ketik 'q' untuk keluar)")
            while True:
                s = input("\nMasukkan pertidaksamaan: ").strip()
                if s.lower() in ("q", "quit", "exit", ""):
                    break
                try:
                    run(s)
                except ValueError as e:
                    print("Input tidak valid:", e)
    except ValueError as e:
        print("Input tidak valid:", e)
