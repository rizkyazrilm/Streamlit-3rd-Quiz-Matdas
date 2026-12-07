"""
Aplikasi Streamlit: Pertidaksamaan Linear & Harga Mutlak (gaya Wolfram|Alpha)
Jalankan:  streamlit run streamlit_app.py
Butuh file pertidaksamaan.py di folder yang sama (berisi parser dan penyelesai).
"""
from fractions import Fraction

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from pertidaksamaan import INF, SHOW, flin, fnum, fset, parse, solve

ORANGE, RED, BLUE = "#F96932", "#D62D20", "#2563C9"
EX = ["3x-2≥4", "|x-2|<3", "|2x+1|≥5", "|x+1|<-2", "|x+1|≥-2", "-2x+4>0", "|x-2|≤0", "|x-2|>0"]

st.set_page_config(page_title="Solver Pertidaksamaan", page_icon="🧮", layout="centered")
st.markdown(f"""
<style>
.brand {{font-size:1.7rem;font-weight:700;margin-bottom:.4rem}} .brand span {{color:{ORANGE}}}
div[data-testid="stTextInput"] input {{font-size:1.25rem;border:2px solid {ORANGE};border-radius:8px}}
.hl {{display:inline-block;font-size:1.5rem;font-weight:600;padding:.35rem .9rem;
     border-left:4px solid {ORANGE};background:rgba(249,105,50,.14);border-radius:4px}}
.pod {{font-size:.8rem;font-weight:700;color:#888;text-transform:uppercase;letter-spacing:.04em}}
</style>
""", unsafe_allow_html=True)


# ---------- format tambahan ----------
def fineq(S):
    """Bentuk pertidaksamaan dari himpunan interval."""
    if not S:
        return "tidak ada solusi (∅)"
    if S == [(-INF, INF, False, False)]:
        return "x ∈ ℝ (semua bilangan real)"
    if len(S) == 2 and S[0][0] == -INF and S[1][1] == INF and S[0][1] == S[1][0] \
            and not S[0][3] and not S[1][2]:
        return f"x ≠ {fnum(S[0][1])}"
    out = []
    for lo, hi, lc, hc in S:
        if lo == hi:
            out.append(f"x = {fnum(lo)}")
        elif lo == -INF:
            out.append(f"x {'≤' if hc else '<'} {fnum(hi)}")
        elif hi == INF:
            out.append(f"x {'≥' if lc else '>'} {fnum(lo)}")
        else:
            out.append(f"{fnum(lo)} {'≤' if lc else '<'} x {'≤' if hc else '<'} {fnum(hi)}")
    return "  atau  ".join(out)


def fbuild(S):
    if not S:
        return "∅"
    if S == [(-INF, INF, False, False)]:
        return "ℝ"
    return "{x ∈ ℝ | " + fineq(S) + "}"


# ---------- gambar ----------
def view_range(a, b, c, S):
    pts = [float(v) for iv in S for v in iv[:2] if abs(v) != INF]
    if a != 0:
        pts += [-b / a, (c - b) / a, (-c - b) / a]
    pts = pts or [0.0]
    lo, hi = min(pts), max(pts)
    pad = max(2.0, (hi - lo) * 0.4)
    return lo - pad, hi + pad


def make_plot(a, b, c, is_abs, S):
    a, b, c = float(a), float(b), float(c)
    x0, x1 = view_range(a, b, c, S)
    f = (lambda x: abs(a * x + b)) if is_abs else (lambda x: a * x + b)
    xs = np.linspace(x0, x1, 500)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    la = flin(Fraction(a).limit_denominator(1000), Fraction(b).limit_denominator(1000))
    ax.plot(xs, [f(x) for x in xs], color=BLUE, lw=2.2, label=f"y = |{la}|" if is_abs else f"y = {la}")
    ax.axhline(c, color=ORANGE, ls="--", label=f"y = {fnum(Fraction(c).limit_denominator(1000))}")
    ax.axhline(0, color="black", lw=0.8)
    for lo, hi, lc, hc in S:
        ax.plot([max(lo, x0), min(hi, x1)], [0, 0], color=RED, lw=6, alpha=0.7, solid_capstyle="butt")
        for v, closed in ((lo, lc), (hi, hc)):
            if abs(v) != INF:
                v = float(v)
                ax.scatter([v], [0], s=70, zorder=5, edgecolor=RED, facecolor=RED if closed else "white")
                ax.scatter([v], [f(v)], s=50, zorder=5, edgecolor=BLUE, facecolor=BLUE if closed else "white")
    ax.set_xlim(x0, x1)
    ax.set_xlabel("x"); ax.set_ylabel("y"); ax.grid(alpha=0.3); ax.legend(loc="best")
    fig.tight_layout()
    return fig


def make_line(a, b, c, S):
    x0, x1 = view_range(float(a), float(b), float(c), S)
    fig, ax = plt.subplots(figsize=(7, 1.5))
    ax.axhline(0, color="black", lw=1.2)
    for lo, hi, lc, hc in S:
        ax.plot([max(lo, x0), min(hi, x1)], [0, 0], color=RED, lw=6, alpha=0.7, solid_capstyle="butt")
        if lo == -INF:
            ax.scatter([x0], [0], marker="<", color=RED, s=60)
        if hi == INF:
            ax.scatter([x1], [0], marker=">", color=RED, s=60)
        for v, closed in ((lo, lc), (hi, hc)):
            if abs(v) != INF:
                ax.scatter([float(v)], [0], s=110, zorder=5, edgecolor=RED, linewidth=2,
                           facecolor=RED if closed else "white")
                ax.annotate(fnum(v), (float(v), 0), textcoords="offset points", xytext=(0, -18), ha="center")
    ax.set_xlim(x0, x1); ax.set_ylim(-1, 1); ax.set_yticks([])
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig


# ---------- UI ----------
if "q" not in st.session_state:
    st.session_state.q = "|2x+1| >= 5"


def pick(i):
    st.session_state.q = EX[i]


st.markdown('<div class="brand">Pertidaksamaan<span>|Solver</span></div>', unsafe_allow_html=True)
text = st.text_input("Masukkan pertidaksamaan", key="q", label_visibility="collapsed",
                     placeholder="contoh: |2x+1| >= 5")

st.caption("Contoh (pilih nomor): " + "  ·  ".join(f"**{i + 1}** `{e}`" for i, e in enumerate(EX)))
cols = st.columns(len(EX))
for i, col in enumerate(cols):
    col.button(str(i + 1), key=f"ex{i}", on_click=pick, args=(i,), help=EX[i], use_container_width=True)

try:
    a, b, op, c, is_abs = parse(text)
    S, info = solve(a, b, op, c, is_abs)
except (ValueError, ZeroDivisionError) as e:
    st.error(f"Input tidak valid: {e}")
    st.stop()

jenis = "Pertidaksamaan harga mutlak" if is_abs else "Pertidaksamaan linear"
with st.container(border=True):
    st.markdown('<div class="pod">Interpretasi input</div>', unsafe_allow_html=True)
    st.subheader(info["title"])
    st.caption(f"{jenis}, variabel x ∈ ℝ")

with st.container(border=True):
    st.markdown('<div class="pod">Himpunan penyelesaian (HP)</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hl">{fineq(S)}</div>', unsafe_allow_html=True)
    if is_abs and c < 0:
        st.caption("Harga mutlak tidak pernah negatif.")
    c1, c2 = st.columns(2)
    c1.markdown("**Selang (interval)**"); c1.code(fset(S), language=None)
    c2.markdown("**Notasi himpunan**"); c2.code(fbuild(S), language=None)
    with st.expander("Langkah-langkah"):
        st.code("\n".join(info["steps"]), language=None)

with st.container(border=True):
    st.markdown('<div class="pod">Grafik</div>', unsafe_allow_html=True)
    fig = make_plot(a, b, c, is_abs, S)
    st.pyplot(fig); plt.close(fig)
    st.caption("Bagian merah pada sumbu x = daerah penyelesaian. Bulatan kosong untuk < dan >.")

with st.container(border=True):
    st.markdown('<div class="pod">Garis bilangan</div>', unsafe_allow_html=True)
    fig = make_line(a, b, c, S)
    st.pyplot(fig); plt.close(fig)
