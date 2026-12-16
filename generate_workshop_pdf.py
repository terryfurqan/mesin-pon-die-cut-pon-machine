#!/usr/bin/env python3
"""
Generator PDF Panduan Fabrikasi, Ilustrasi Multi-Sudut & Daftar Belanja Tukang
Mesin Pon / Manual Die Cut Press Machine (500 x 400 mm)
"""

import os
import subprocess
from pathlib import Path
from PIL import Image, ImageChops
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "renders" / "pdf_assets"
HTML_PATH = BASE_DIR / "workshop_guide.html"
PDF_PATH = BASE_DIR / "Panduan_Fabrikasi_dan_Daftar_Belanja_Mesin_Pon_50x40cm.pdf"


# ==============================================================================
# 1. NORMALISASI & AUTO-CROP RENDER 3D LATAR PUTIH
# ==============================================================================
def normalize_and_crop(src_name: str, dst_name: str, pad_frac: float = 0.045) -> tuple:
    src = ASSETS_DIR / src_name
    dst = ASSETS_DIR / dst_name
    im = Image.open(src).convert("RGB")
    arr = np.array(im)

    # Ganti latar belakang Tomorrow (#f8f8f8 = ~248,248,248) menjadi putih murni (#ffffff)
    bg_mask = (arr[:, :, 0] >= 242) & (arr[:, :, 1] >= 242) & (arr[:, :, 2] >= 242)
    arr[bg_mask] = [255, 255, 255]

    non_white = ~((arr[:, :, 0] >= 250) & (arr[:, :, 1] >= 250) & (arr[:, :, 2] >= 250))
    ys, xs = np.where(non_white)
    h, w = arr.shape[:2]
    if len(xs) == 0 or len(ys) == 0:
        Image.fromarray(arr).save(dst)
        return (w, h)

    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    bw, bh = x1 - x0, y1 - y0
    pad_x = int(max(12, bw * pad_frac))
    pad_y = int(max(12, bh * pad_frac))

    x0 = max(0, x0 - pad_x)
    x1 = min(w, x1 + pad_x)
    y0 = max(0, y0 - pad_y)
    y1 = min(h, y1 + pad_y)

    cropped = Image.fromarray(arr[y0:y1, x0:x1])
    cropped.save(dst, optimize=True)
    return cropped.size


def prepare_all_3d_assets():
    mapping = [
        ("iso_open_raw.png", "iso_open.png", 0.04),
        ("iso_pressed_raw.png", "iso_pressed.png", 0.04),
        ("iso_exploded_raw.png", "iso_exploded.png", 0.04),
        ("iso_rear_raw.png", "iso_rear.png", 0.04),
        ("front_raw.png", "front.png", 0.05),
        ("side_raw.png", "side.png", 0.05),
        ("top_raw.png", "top.png", 0.06),
        ("detail_cam_raw.png", "detail_cam.png", 0.015),
    ]
    sizes = {}
    for src, dst, pad in mapping:
        sizes[dst] = normalize_and_crop(src, dst, pad)
    return sizes


# ==============================================================================
# 2. ANOTASI CALLOUT PADA RENDER 3D (HERO & EXPLODED VIEW)
# ==============================================================================
def add_callout_image(src_name: str, dst_name: str, callouts: list, title_text: str = ""):
    """
    callouts: list of (label_code, text_xy_frac, target_xy_frac, ha)
    Koordinat menggunakan fraksi gambar (0..1, 0=kiri/atas, 1=kanan/bawah).
    """
    im = Image.open(ASSETS_DIR / src_name)
    w, h = im.size
    fig_w = 8.4
    fig_h = fig_w * (h / w)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=220)
    ax.imshow(im, extent=[0, 1, 1, 0])
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(1.02, -0.02)
    ax.axis("off")

    for code, (tx, ty), (px, py), ha in callouts:
        ax.annotate(
            code,
            xy=(px, py),
            xytext=(tx, ty),
            ha=ha,
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color="#FFFFFF",
            bbox=dict(boxstyle="round,pad=0.28", facecolor="#B91C1C", edgecolor="#7F1D1D", lw=1.0),
            arrowprops=dict(
                arrowstyle="-|>",
                color="#1E293B",
                lw=1.3,
                shrinkA=2,
                shrinkB=2,
                connectionstyle="arc3,rad=0.0",
            ),
            zorder=10,
        )
        # Titik target kecil agar posisi panah sangat jelas
        ax.plot(px, py, marker="o", markersize=3.8, color="#FACC15", markeredgecolor="#1E293B", markeredgewidth=0.9, zorder=11)

    if title_text:
        ax.text(0.01, 0.02, title_text, fontsize=8.5, fontweight="bold", color="#334155", va="top")

    plt.tight_layout(pad=0.05)
    fig.savefig(ASSETS_DIR / dst_name, dpi=220, facecolor="white", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


# ==============================================================================
# 3. GAMBAR KERJA 2D TEKNIK PRESISI (BLUEPRINT)
# ==============================================================================
def draw_dim_h(ax, x1, x2, y, label, text_offset=9, color="#0F172A", fs=7.5):
    """Dimensi horizontal dengan panah teknik dan garis bantu."""
    ax.annotate(
        "", xy=(x1, y), xytext=(x2, y),
        arrowprops=dict(arrowstyle="<->", color=color, lw=0.95, shrinkA=0, shrinkB=0),
        zorder=8,
    )
    ax.text(
        (x1 + x2) / 2, y + text_offset, label,
        ha="center", va="center", fontsize=fs, fontweight="bold", color=color,
        bbox=dict(boxstyle="square,pad=0.12", facecolor="white", edgecolor="none", alpha=0.88),
        zorder=9,
    )


def draw_dim_v(ax, y1, y2, x, label, text_offset=-12, color="#0F172A", fs=7.5, rot=90):
    """Dimensi vertikal dengan panah teknik."""
    ax.annotate(
        "", xy=(x, y1), xytext=(x, y2),
        arrowprops=dict(arrowstyle="<->", color=color, lw=0.95, shrinkA=0, shrinkB=0),
        zorder=8,
    )
    ax.text(
        x + text_offset, (y1 + y2) / 2, label,
        ha="center", va="center", rotation=rot, fontsize=fs, fontweight="bold", color=color,
        bbox=dict(boxstyle="square,pad=0.12", facecolor="white", edgecolor="none", alpha=0.88),
        zorder=9,
    )


def draw_ext_line(ax, x1, y1, x2, y2, color="#64748B"):
    ax.plot([x1, x2], [y1, y2], color=color, lw=0.65, ls="-", zorder=2)


def draw_rounded_plate_2d(ax, w, d, r, edge="#B91C1C", face="#FEF2F2", lw=1.6):
    patch = FancyBboxPatch(
        (-w / 2 + r, -d / 2 + r), w - 2 * r, d - 2 * r,
        boxstyle=f"round,pad={r},rounding_size={r}",
        edgecolor=edge, facecolor=face, linewidth=lw, zorder=3,
    )
    ax.add_patch(patch)


def generate_blueprint_plates_top():
    fig = plt.figure(figsize=(11.2, 10.4), dpi=260, facecolor="white")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.38, 0.85], width_ratios=[1.18, 0.96], hspace=0.22, wspace=0.12)

    # --- PLAT A: ALAS BAWAH 500 x 400 x 20 mm ---
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_aspect("equal")
    draw_rounded_plate_2d(ax1, 500, 400, 12)
    ax1.axhline(0, color="#94A3B8", ls="-.", lw=0.7, zorder=2)
    ax1.axvline(0, color="#94A3B8", ls="-.", lw=0.7, zorder=2)

    # Lubang kaki (4x)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 215, sy * 165
            ax1.add_patch(Circle((x, y), 9.5, fc="white", ec="#1E293B", lw=0.9, ls="--", zorder=5))
            ax1.add_patch(Circle((x, y), 5.5, fc="#CBD5E1", ec="#0F172A", lw=1.1, zorder=6))

    # Lubang tiang M20 (4x)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 226, sy * 28
            ax1.add_patch(Circle((x, y), 10.5, fc="#FEE2E2", ec="#B91C1C", lw=1.2, zorder=6))
            ax1.plot([x - 14, x + 14], [y, y], color="#64748B", lw=0.5)
            ax1.plot([x, x], [y - 14, y + 14], color="#64748B", lw=0.5)

    # Lubang baut meja (4x)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 165, sy * 165
            ax1.add_patch(Circle((x, y), 4.5, fc="#E2E8F0", ec="#334155", lw=1.0, zorder=6))

    # Dimensi luar Plat A
    draw_ext_line(ax1, -250, 200, -250, 248)
    draw_ext_line(ax1, 250, 200, 250, 248)
    draw_dim_h(ax1, -250, 250, 238, "500 mm (Lebar Muka X)", text_offset=14, fs=8)

    draw_ext_line(ax1, -215, 165, -215, 218)
    draw_ext_line(ax1, 215, 165, 215, 218)
    draw_dim_h(ax1, -215, 215, 212, "430 (Kaki)", text_offset=-12, fs=7, color="#1D4ED8")

    draw_ext_line(ax1, -165, -165, -165, -225)
    draw_ext_line(ax1, 165, -165, 165, -225)
    draw_dim_h(ax1, -165, 165, -218, "330 (Baut Meja)", text_offset=-13, fs=7, color="#475569")

    draw_ext_line(ax1, -226, -28, -226, -252)
    draw_ext_line(ax1, 226, -28, 226, -252)
    draw_dim_h(ax1, -226, 226, -245, "452 (As Tiang M20)", text_offset=-13, fs=7.2, color="#B91C1C")

    draw_ext_line(ax1, 250, -200, 305, -200)
    draw_ext_line(ax1, 250, 200, 305, 200)
    draw_dim_v(ax1, -200, 200, 295, "400 mm (Kedalaman Y)", text_offset=16, fs=8)

    draw_ext_line(ax1, 215, -165, 275, -165)
    draw_ext_line(ax1, 215, 165, 275, 165)
    draw_dim_v(ax1, -165, 165, 268, "330 (Kaki)", text_offset=13, fs=7, color="#1D4ED8")

    draw_ext_line(ax1, -226, -28, -282, -28)
    draw_ext_line(ax1, -226, 28, -282, 28)
    draw_dim_v(ax1, -28, 28, -274, "56", text_offset=-13, fs=7.2, color="#B91C1C")

    # Callout lubang
    ax1.annotate("4x Ø11 + CB Ø19×8\n(Baut Kaki M10)", xy=(-215, 165), xytext=(-140, 122),
                 fontsize=6.7, fontweight="bold", color="#1E293B",
                 arrowprops=dict(arrowstyle="->", color="#1D4ED8", lw=0.9))
    ax1.annotate("4x Ø9 Tembus\n(Baut Meja M8)", xy=(165, 165), xytext=(65, 122),
                 fontsize=6.7, color="#334155",
                 arrowprops=dict(arrowstyle="->", color="#475569", lw=0.9))
    ax1.annotate("4x Ø21 Tembus\n(Tiang M20)", xy=(226, 28), xytext=(110, 62),
                 fontsize=6.8, fontweight="bold", color="#B91C1C",
                 arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=0.9))

    ax1.set_xlim(-310, 330)
    ax1.set_ylim(-275, 270)
    ax1.axis("off")
    ax1.set_title("PLAT A — Alas Bawah (500 × 400 × 20 mm)", fontsize=10, fontweight="bold", color="#0F172A", pad=6)

    # --- PLAT B: PENEKAN TENGAH 400 x 300 x 18 mm ---
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_aspect("equal")
    draw_rounded_plate_2d(ax2, 400, 300, 10)
    ax2.axhline(0, color="#94A3B8", ls="-.", lw=0.7, zorder=2)
    ax2.axvline(0, color="#94A3B8", ls="-.", lw=0.7, zorder=2)

    for sx in (-1, 1):
        cx = sx * 85
        # Lubang poros guide Ø25
        ax2.add_patch(Circle((cx, 0), 12.5, fc="#E2E8F0", ec="#0F172A", lw=1.2, zorder=6))
        # PCD flange LMF25UU (4x M6 pada sudut 45 deg, PCD ~45 mm)
        ax2.add_patch(Circle((cx, 0), 22.5, fc="none", ec="#64748B", lw=0.7, ls=":", zorder=4))
        for ang in (45, 135, 225, 315):
            bx = cx + 22.5 * np.cos(np.deg2rad(ang))
            by = 22.5 * np.sin(np.deg2rad(ang))
            ax2.add_patch(Circle((bx, by), 3.0, fc="#DBEAFE", ec="#1D4ED8", lw=0.9, zorder=7))

    draw_ext_line(ax2, -200, 150, -200, 196)
    draw_ext_line(ax2, 200, 150, 200, 196)
    draw_dim_h(ax2, -200, 200, 186, "400 mm (Lebar Muka X)", text_offset=14, fs=8)

    draw_ext_line(ax2, -85, 0, -85, -188)
    draw_ext_line(ax2, 85, 0, 85, -188)
    draw_dim_h(ax2, -85, 85, -178, "170 mm (Antar Poros Guide)", text_offset=-14, fs=7.5, color="#B91C1C")

    draw_ext_line(ax2, 200, -150, 250, -150)
    draw_ext_line(ax2, 200, 150, 250, 150)
    draw_dim_v(ax2, -150, 150, 240, "300 mm (Kedalaman Y)", text_offset=16, fs=8)

    ax2.annotate("2x Lubang Poros Ø25.5\n(Kedalaman 14 mm / tembus)\n+ 4x Tap M6 (PCD Ø45)\nuntuk Flange LMF25UU",
                 xy=(-85, 12.5), xytext=(-178, 86),
                 fontsize=6.9, fontweight="bold", color="#1E293B",
                 arrowprops=dict(arrowstyle="->", color="#1D4ED8", lw=0.9))
    ax2.text(0, -110, "CATATAN: Cek jarak baut flange LMF25UU\nyang dibeli sebelum mengebor 4x tap M6.",
             ha="center", va="center", fontsize=6.8, color="#991B1B",
             bbox=dict(boxstyle="round,pad=0.35", fc="#FEF3C7", ec="#D97706", lw=0.8))

    ax2.set_xlim(-245, 275)
    ax2.set_ylim(-215, 225)
    ax2.axis("off")
    ax2.set_title("PLAT B — Penekan Tengah (400 × 300 × 18 mm)", fontsize=10, fontweight="bold", color="#0F172A", pad=6)

    # --- PLAT C: PENAHAN ATAS 500 x 100 x 28 mm ---
    ax3 = fig.add_subplot(gs[1, :])
    ax3.set_aspect("equal")
    draw_rounded_plate_2d(ax3, 500, 100, 6)
    ax3.axhline(0, color="#94A3B8", ls="-.", lw=0.7, zorder=2)
    ax3.axvline(0, color="#94A3B8", ls="-.", lw=0.7, zorder=2)

    # 4x Tiang M20
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 226, sy * 28
            ax3.add_patch(Circle((x, y), 10.75, fc="#FEE2E2", ec="#B91C1C", lw=1.2, zorder=6))
    # 2x Rod-End POS20
    for sx in (-1, 1):
        x = sx * 135
        ax3.add_patch(Circle((x, 0), 10.5, fc="#DBEAFE", ec="#1D4ED8", lw=1.2, zorder=6))
    # 2x Bushing Guide
    for sx in (-1, 1):
        x = sx * 85
        ax3.add_patch(Circle((x, 0), 20.0, fc="#E2E8F0", ec="#0F172A", lw=1.2, zorder=6))
        ax3.add_patch(Circle((x, 0), 12.5, fc="white", ec="#475569", lw=0.8, ls="--", zorder=7))

    # Dimensi Plat C
    draw_ext_line(ax3, -250, 50, -250, 102)
    draw_ext_line(ax3, 250, 50, 250, 102)
    draw_dim_h(ax3, -250, 250, 95, "500 mm (Lebar Penuh)", text_offset=11, fs=8)

    draw_ext_line(ax3, -226, 28, -226, 76)
    draw_ext_line(ax3, 226, 28, 226, 76)
    draw_dim_h(ax3, -226, 226, 70, "452 mm (Tiang M20)", text_offset=9, fs=7.3, color="#B91C1C")

    draw_ext_line(ax3, -135, 0, -135, -75)
    draw_ext_line(ax3, 135, 0, 135, -75)
    draw_dim_h(ax3, -135, 135, -68, "270 mm (Rod-End POS20)", text_offset=-10, fs=7.3, color="#1D4ED8")

    draw_ext_line(ax3, -85, 0, -85, -103)
    draw_ext_line(ax3, 85, 0, 85, -103)
    draw_dim_h(ax3, -85, 85, -96, "170 mm (Poros Guide)", text_offset=-10, fs=7.3, color="#0F172A")

    draw_ext_line(ax3, 250, -50, 295, -50)
    draw_ext_line(ax3, 250, 50, 295, 50)
    draw_dim_v(ax3, -50, 50, 284, "100 mm", text_offset=15, fs=8)

    draw_ext_line(ax3, -226, -28, -282, -28)
    draw_ext_line(ax3, -226, 28, -282, 28)
    draw_dim_v(ax3, -28, 28, -274, "56", text_offset=-12, fs=7.2, color="#B91C1C")

    ax3.annotate("2x Ø40 H7 (untuk LM25UU)\natau Ø33 H7 (bushing kuningan)",
                 xy=(85, 18), xytext=(0, 32), ha="center",
                 fontsize=6.8, fontweight="bold", color="#0F172A",
                 arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.9))
    ax3.annotate("2x Ø21 Tembus\n(M20 POS20)", xy=(-135, -10), xytext=(-148, -37), ha="center",
                 fontsize=6.7, fontweight="bold", color="#1D4ED8",
                 arrowprops=dict(arrowstyle="->", color="#1D4ED8", lw=0.9))

    ax3.set_xlim(-305, 315)
    ax3.set_ylim(-120, 118)
    ax3.axis("off")
    ax3.set_title("PLAT C — Penahan Atas / Top Reaction Beam (500 × 100 × 28 mm)", fontsize=10, fontweight="bold", color="#0F172A", pad=6)

    fig.savefig(ASSETS_DIR / "blueprint_plates_top.png", dpi=260, facecolor="white", bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def generate_blueprint_elevations():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 5.6), dpi=260, facecolor="white",
                                   gridspec_kw={"width_ratios": [1.18, 0.92], "wspace": 0.14})

    # === PANEL 1: TAMPAK DEPAN ELEVASI Z ===
    ax1.set_aspect("equal")
    # Garis lantai Z=0
    ax1.plot([-290, 290], [0, 0], color="#475569", lw=1.4)

    # 2 Kaki depan (X = ±215)
    for sx in (-1, 1):
        ax1.add_patch(patches.Rectangle((sx * 215 - 27, 0), 54, 10, fc="#1E293B", ec="#0F172A", lw=0.9))
        ax1.add_patch(patches.Rectangle((sx * 215 - 24, 10), 48, 22, fc="#CBD5E1", ec="#334155", lw=0.9))

    # Plat Alas (Z = 32..52)
    ax1.add_patch(patches.Rectangle((-250, 32), 500, 20, fc="#FEE2E2", ec="#B91C1C", lw=1.4))
    # Plat Penekan terbuka (Z = 97..115)
    ax1.add_patch(patches.Rectangle((-200, 97), 400, 18, fc="#FEE2E2", ec="#B91C1C", lw=1.4))
    # Garis putus posisi menekan penuh (Z = 82.75..100.75)
    ax1.add_patch(patches.Rectangle((-200, 82.75), 400, 18, fc="none", ec="#D97706", lw=1.0, ls="--"))

    # Plat Penahan Atas (Z = 175..203)
    ax1.add_patch(patches.Rectangle((-250, 175), 500, 28, fc="#FEE2E2", ec="#B91C1C", lw=1.4))

    # 2 Tiang M20 (X = ±226)
    for sx in (-1, 1):
        cx = sx * 226
        ax1.add_patch(patches.Rectangle((cx - 10, 14), 20, 282, fc="#334155", ec="#0F172A", lw=0.9))
        # Mur bawah/atas alas & atas/bawah top beam
        for ny in (13, 55.5, 155.5, 206.5):
            ax1.add_patch(patches.Rectangle((cx - 15, ny), 30, 16, fc="#E2E8F0", ec="#334155", lw=0.8))
        # Tutup karet
        ax1.add_patch(patches.Rectangle((cx - 12, 278), 24, 30, fc="#0F172A", ec="#0F172A", lw=0.8))

    # 2 Poros Guide, Rumah Flange & Pegas (X = ±85)
    for sx in (-1, 1):
        cx = sx * 85
        ax1.add_patch(patches.Rectangle((cx - 28, 115), 56, 9, fc="#1E293B", ec="#0F172A", lw=0.8))
        ax1.add_patch(patches.Rectangle((cx - 19, 124), 38, 29, fc="#1E293B", ec="#0F172A", lw=0.8))
        ax1.add_patch(patches.Rectangle((cx - 12.5, 101), 25, 170, fc="#E2E8F0", ec="#475569", lw=0.9))
        # Pegas (Z=203..271)
        ax1.add_patch(patches.Rectangle((cx - 20, 203), 40, 68, fc="none", ec="#64748B", lw=1.0, hatch="///"))
        # Saddle (Z=271..281)
        ax1.add_patch(patches.Rectangle((cx - 24, 271), 48, 10, fc="#CBD5E1", ec="#334155", lw=1.0))
        # Cam Bearing 6209-2RS (pusat Z = 323.5 saat terbuka)
        ax1.add_patch(Circle((cx, 323.5), 42.5, fc="#E2E8F0", ec="#0F172A", lw=1.2))
        ax1.add_patch(Circle((cx, 323.5), 22.5, fc="#94A3B8", ec="#0F172A", lw=1.0))

    # 2 Rod-End POS20 (X = ±135, pusat Z = 318.75)
    for sx in (-1, 1):
        cx = sx * 135
        ax1.add_patch(patches.Rectangle((cx - 10, 184), 20, 115, fc="#475569", ec="#0F172A", lw=0.9))
        ax1.add_patch(Circle((cx, 318.75), 25, fc="#CBD5E1", ec="#0F172A", lw=1.1))
        ax1.add_patch(Circle((cx, 318.75), 10, fc="#64748B", ec="#0F172A", lw=0.9))

    # Poros Pivot (Z = 318.75)
    ax1.add_patch(patches.Rectangle((-158, 308.75), 316, 20, fc="#E2E8F0", ec="#334155", lw=1.0, alpha=0.8))

    # Dimensi Vertikal (kiri & kanan)
    draw_dim_v(ax1, 0, 32, -278, "32", text_offset=-14, fs=7)
    draw_dim_v(ax1, 32, 52, -278, "20", text_offset=-14, fs=7)
    draw_dim_v(ax1, 52, 97, -238, "45\n(Kerja)", text_offset=-20, fs=6.8, color="#1D4ED8", rot=0)
    draw_dim_v(ax1, 97, 115, -278, "18", text_offset=-14, fs=7)
    draw_dim_v(ax1, 175, 203, -278, "28", text_offset=-14, fs=7)
    draw_dim_v(ax1, 203, 271, 275, "68\n(Pegas)", text_offset=22, fs=6.8, color="#475569", rot=0)
    draw_dim_v(ax1, 0, 175, 312, "175 (Bawah Top Beam)", text_offset=14, fs=7)
    draw_dim_v(ax1, 0, 318.75, 345, "318.8 (Pusat Pivot)", text_offset=14, fs=7, color="#B91C1C")

    ax1.text(0, 68, "Celah Kerja 45 mm -> 30.8 mm\n(Stroke Tekan = 14.25 mm)",
             ha="center", va="center", fontsize=7.0, fontweight="bold", color="#1D4ED8",
             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#93C5FD", lw=0.8))

    ax1.set_xlim(-318, 380)
    ax1.set_ylim(-15, 385)
    ax1.axis("off")
    ax1.set_title("TAMPAK DEPAN — Elevasi Vertikal Z (mm)", fontsize=9.8, fontweight="bold", color="#0F172A")

    # === PANEL 2: TAMPAK SAMPING & KINEMATIKA TUAS ===
    ax2.set_aspect("equal")
    ax2.plot([-395, 240], [0, 0], color="#475569", lw=1.4)

    # Kaki samping (Y = ±165)
    for sy in (-1, 1):
        ax2.add_patch(patches.Rectangle((sy * 165 - 27, 0), 54, 10, fc="#1E293B", ec="#0F172A", lw=0.9))
        ax2.add_patch(patches.Rectangle((sy * 165 - 24, 10), 48, 22, fc="#CBD5E1", ec="#334155", lw=0.9))

    # Plat Alas (Y = -200..+200)
    ax2.add_patch(patches.Rectangle((-200, 32), 400, 20, fc="#FEE2E2", ec="#B91C1C", lw=1.4))
    # Plat Penekan (Y = -150..+150)
    ax2.add_patch(patches.Rectangle((-150, 97), 300, 18, fc="#FEE2E2", ec="#B91C1C", lw=1.4))
    # Plat Atas (Y = -50..+50)
    ax2.add_patch(patches.Rectangle((-50, 175), 100, 28, fc="#FEE2E2", ec="#B91C1C", lw=1.4))

    # Bearing & Pivot
    ax2.add_patch(patches.Rectangle((-20, 203), 40, 68, fc="none", ec="#64748B", lw=1.0, hatch="///"))
    ax2.add_patch(patches.Rectangle((-33, 271), 56, 10, fc="#CBD5E1", ec="#334155", lw=1.0))
    ax2.add_patch(Circle((0, 318.75), 42.5, fc="#E2E8F0", ec="#0F172A", lw=1.1))
    ax2.add_patch(Circle((0, 318.75), 10, fc="#475569", ec="#0F172A", lw=1.0))

    # Tuas posisi terbuka (+85 deg -> Y negatif)
    a_open = np.deg2rad(85)
    y_open = -440 * np.cos(a_open)
    z_open = 318.75 + 440 * np.sin(a_open)
    ax2.plot([0, y_open], [318.75, z_open], color="#94A3B8", lw=4.5, ls="--", zorder=6)
    ax2.text(y_open - 12, z_open - 15, "Terbuka (+85°)", ha="right", fontsize=7, color="#475569", fontweight="bold")

    # Tuas posisi menekan penuh (-35 deg -> Y negatif)
    a_cls = np.deg2rad(-35)
    y_cls = -440 * np.cos(a_cls)
    z_cls = 318.75 + 440 * np.sin(a_cls)
    ax2.plot([0, y_cls], [318.75, z_cls], color="#0F172A", lw=5.5, zorder=7)
    ax2.plot([y_cls * 0.68, y_cls], [318.75 + (z_cls - 318.75) * 0.68, z_cls], color="#B91C1C", lw=8.5, solid_capstyle="round", zorder=8)
    ax2.annotate("Menekan Penuh (-35°)\nZ ujung ≈ 66,4 mm (Aman)",
                 xy=(y_cls, z_cls), xytext=(-280, 235), ha="center",
                 fontsize=6.9, color="#B91C1C", fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=0.95))

    # Busur ayunan tuas
    arc = patches.Arc((0, 318.75), 320, 320, angle=0, theta1=180 - 85, theta2=180 + 35, color="#1D4ED8", lw=1.1, ls=":")
    ax2.add_patch(arc)
    ax2.text(-195, 360, "Ayunan 120°", fontsize=7.2, color="#1D4ED8", fontweight="bold")

    # Dimensi lebar Y
    draw_dim_h(ax2, -200, 200, -28, "400 mm (Alas)", text_offset=-14, fs=7.5)
    draw_dim_h(ax2, -150, 150, 74, "300 mm (Penekan)", text_offset=-13, fs=6.9, color="#B91C1C")
    draw_dim_h(ax2, -50, 50, 154, "100 mm (Atas)", text_offset=-13, fs=6.9, color="#1D4ED8")

    ax2.set_xlim(-405, 245)
    ax2.set_ylim(-55, 780)
    ax2.axis("off")
    ax2.set_title("TAMPAK SAMPING — Kedalaman & Ayunan Tuas 440 mm", fontsize=9.8, fontweight="bold", color="#0F172A")

    fig.savefig(ASSETS_DIR / "blueprint_elevations.png", dpi=260, facecolor="white", bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def generate_blueprint_cam_shaft():
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(11.2, 4.4), dpi=260, facecolor="white",
                                        gridspec_kw={"width_ratios": [1.85, 0.95, 0.95], "wspace": 0.16})

    # === PANEL 1: POROS CAM MEMANJANG ===
    ax1.set_aspect("equal")
    ax1.axhline(0, color="#64748B", ls="-.", lw=0.8)  # Sumbu pivot konsentris
    ax1.axhline(-9.5, color="#B91C1C", ls=":", lw=0.9)  # Sumbu eksentrik cam

    # Poros utama Ø20 (X = -158 .. +158)
    ax1.add_patch(patches.Rectangle((-158, -10), 316, 20, fc="#E2E8F0", ec="#0F172A", lw=1.1))
    # Drum tengah Ø46 (X = -75.5 .. +75.5) - berpusat di -9.5 atau 0? Di SCAD drum tengah Ø46 pada sumbu pivot!
    ax1.add_patch(patches.Rectangle((-75.5, -23), 151, 46, fc="#CBD5E1", ec="#334155", lw=1.1))
    # 2 Jurnal Bearing 6209-2RS Ø45 x 19 mm (center X = ±85, Z_offset = -9.5 -> Y: -32..+13)
    for sx in (-1, 1):
        jx = sx * 85 - 9.5
        ax1.add_patch(patches.Rectangle((jx, -32), 19, 45, fc="#FEF3C7", ec="#B45309", lw=1.3))
        # Outer bearing outline (Ø85)
        ax1.add_patch(patches.Rectangle((jx, -52), 19, 85, fc="none", ec="#1D4ED8", lw=1.0, ls="--"))
        # Spacer ke POS20 (Ø30)
        sp_x = 94.5 if sx == 1 else -124
        ax1.add_patch(patches.Rectangle((sp_x, -15), 29.5, 30, fc="#F1F5F9", ec="#475569", lw=0.9))
        # Rod-end POS20 posisi garis (X = ±135)
        ax1.add_patch(patches.Rectangle((sx * 135 - 11, -25), 22, 50, fc="none", ec="#0F172A", lw=1.1, ls=":"))

    # Bos tuas di X=0
    ax1.add_patch(patches.Rectangle((-17, 15), 34, 24, fc="#CBD5E1", ec="#0F172A", lw=1.0))
    ax1.text(0, 48, "Bos Tuas Ø34\n(Las ke Drum)", ha="center", va="bottom", fontsize=6.8, fontweight="bold")

    draw_dim_h(ax1, -135, 135, 76, "270 mm (Antar Pusat POS20)", text_offset=11, fs=7.5, color="#1D4ED8")
    draw_dim_h(ax1, -85, 85, -72, "170 mm (Antar Pusat 6209-2RS)", text_offset=-11, fs=7.5, color="#B45309")
    ax1.text(-156, 40, "As Ø20 (L ≈ 320 mm)", fontsize=6.8, color="#0F172A", fontweight="bold")
    ax1.text(0, -104, "OPSI BENGKEL: (1) Bubut utuh dari as S45C Ø50, ATAU (2) As Ø20 + 2 Bos Ø45×22 digeser 9.5 mm lalu dilas kuat.",
             ha="center", va="center", fontsize=6.8, color="#7F1D1D",
             bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec="#FCA5A5", lw=0.8))

    ax1.set_xlim(-175, 175)
    ax1.set_ylim(-122, 102)
    ax1.axis("off")
    ax1.set_title("SKEMA POROS CAM EKSENTRIK (Tampak Depan)", fontsize=9.2, fontweight="bold", color="#0F172A")

    # === PANEL 2: POTONGAN EKSENTRIK ===
    ax2.set_aspect("equal")
    ax2.axhline(0, color="#64748B", ls="-.", lw=0.7)
    ax2.axvline(0, color="#64748B", ls="-.", lw=0.7)
    ax2.axhline(-9.5, color="#B45309", ls=":", lw=0.8)

    # Outer 6209-2RS (Ø85) berpusat di (0, -9.5)
    ax2.add_patch(Circle((0, -9.5), 42.5, fc="#EFF6FF", ec="#1D4ED8", lw=1.1, ls="--"))
    # Jurnal Ø45 berpusat di (0, -9.5)
    ax2.add_patch(Circle((0, -9.5), 22.5, fc="#FEF3C7", ec="#B45309", lw=1.4))
    # Lubang poros pivot Ø20 berpusat di (0, 0)
    ax2.add_patch(Circle((0, 0), 10.0, fc="white", ec="#0F172A", lw=1.4))

    ax2.annotate("", xy=(26, -9.5), xytext=(26, 0),
                 arrowprops=dict(arrowstyle="<->", color="#B91C1C", lw=1.1))
    ax2.text(30, -4.75, "e = 9.5 mm", fontsize=7.3, fontweight="bold", color="#B91C1C", va="center")
    ax2.text(0, 44, "Sisa dinding min.\n= 3.0 mm (Aman)", ha="center", fontsize=6.7, color="#0F172A", fontweight="bold")
    ax2.text(0, -64, "Outer 6209-2RS Ø85\nInner Jurnal Ø45 h6", ha="center", fontsize=6.8, color="#1D4ED8", fontweight="bold")

    ax2.set_xlim(-56, 76)
    ax2.set_ylim(-78, 56)
    ax2.axis("off")
    ax2.set_title("DETAIL EKSENTRIK (A-A)", fontsize=9.2, fontweight="bold", color="#0F172A")

    # === PANEL 3: BLOK SADDLE ===
    ax3.set_aspect("equal")
    # Tampak atas saddle 48 x 56 mm
    ax3.add_patch(FancyBboxPatch((-24 + 4, -28 + 4), 40, 48, boxstyle="round,pad=4,rounding_size=4",
                                 fc="#F1F5F9", ec="#0F172A", lw=1.2))
    ax3.axhline(0, color="#94A3B8", ls="-.", lw=0.7)
    ax3.axvline(0, color="#94A3B8", ls="-.", lw=0.7)
    # Lubang poros guide di Y = +5 relatif terhadap pusat saddle (karena saddle offset -5 mm)
    ax3.add_patch(Circle((0, 5), 12.5, fc="none", ec="#64748B", lw=0.9, ls="--"))
    ax3.add_patch(Circle((0, 5), 5.5, fc="#CBD5E1", ec="#0F172A", lw=1.1))

    draw_dim_h(ax3, -24, 24, 38, "48 mm", text_offset=9, fs=7.5)
    draw_dim_v(ax3, -28, 28, -34, "56 mm", text_offset=-12, fs=7.5)
    ax3.text(0, -45, "Tebal = 10 mm (2 pcs)\nTap/Baut M10 di Y=+5\n(Offset -5 mm ke depan)",
             ha="center", va="center", fontsize=6.8, color="#1E293B", fontweight="bold")

    ax3.set_xlim(-55, 45)
    ax3.set_ylim(-60, 56)
    ax3.axis("off")
    ax3.set_title("BLOK PENEKAN SADDLE", fontsize=9.2, fontweight="bold", color="#0F172A")

    fig.savefig(ASSETS_DIR / "blueprint_cam_shaft.png", dpi=260, facecolor="white", bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


# ==============================================================================
# 4. GENERATE ANNOTATED 3D HERO & EXPLODED IMAGES
# ==============================================================================
def generate_annotated_3d():
    # Koordinat fraksi (0..1) terukur terhadap grid gambar iso_open.png
    hero_callouts = [
        ("1. Tuas & Grip Karet\n(Ø24 × 440 mm)", (0.12, 0.19), (0.26, 0.13), "center"),
        ("2. Drum & Bearing Cam\n(2× 6209-2RS Ø85)", (0.58, 0.15), (0.59, 0.36), "left"),
        ("3. Rod-End Bearing\n(2× POS20 M20×1.5)", (0.85, 0.25), (0.69, 0.40), "center"),
        ("4. Pegas Tekan Balik\n(2× OD40 × L68 mm)", (0.86, 0.37), (0.60, 0.48), "center"),
        ("5. Plat Penahan Atas\n(500 × 100 × 28 mm)", (0.13, 0.48), (0.25, 0.45), "center"),
        ("6. 4 Tiang Ulir M20\n(+ Tutup Karet)", (0.87, 0.57), (0.76, 0.52), "center"),
        ("7. Rumah Bearing Flange\n(2× LMF25UU + As Ø25)", (0.13, 0.62), (0.40, 0.55), "center"),
        ("8. Plat Penekan Tengah\n(400 × 300 × 18 mm)", (0.13, 0.79), (0.30, 0.68), "center"),
        ("9. Plat Alas Bawah\n(500 × 400 × 20 mm)", (0.84, 0.87), (0.68, 0.84), "center"),
        ("10. 4 Kaki Anti-Getar\n(Ø54 × H32 mm)", (0.45, 0.96), (0.60, 0.94), "center"),
    ]
    add_callout_image("iso_open.png", "hero_annotated.png", hero_callouts)

    # Koordinat fraksi (0..1) terukur terhadap grid gambar iso_exploded.png
    exploded_callouts = [
        ("A. Rakitan Cam, Poros Ø20 &\nBearing 6209-2RS + Tuas", (0.78, 0.24), (0.60, 0.46), "center"),
        ("B. 2× Rod-End POS20\n(Masuk ke Plat Atas)", (0.19, 0.30), (0.34, 0.43), "center"),
        ("C. 2× Saddle & Pegas Balik\n(Di Atas Plat Penahan)", (0.82, 0.39), (0.61, 0.54), "center"),
        ("D. Plat Penahan Atas\n(500 × 100 × 28 mm)", (0.15, 0.48), (0.27, 0.58), "center"),
        ("E. 4× Tiang Ulir M20\n(Penyetel Tinggi & Kunci)", (0.86, 0.57), (0.77, 0.61), "center"),
        ("F. 2× LMF25UU + As Ø25\n(Terpasang di Plat Tengah)", (0.14, 0.66), (0.41, 0.68), "center"),
        ("G. Plat Penekan Tengah\n(400 × 300 × 18 mm)", (0.15, 0.80), (0.30, 0.74), "center"),
        ("H. Plat Alas Bawah + 4 Kaki\n(500 × 400 × 20 mm)", (0.83, 0.88), (0.67, 0.86), "center"),
    ]
    add_callout_image("iso_exploded.png", "exploded_annotated.png", exploded_callouts)


# ==============================================================================
# 5. HTML WORKSHOP GUIDE (7 HALAMAN A4) + KONVERSI CHROME PDF
# ==============================================================================
def build_html():
    p = lambda name: (ASSETS_DIR / name).as_uri()
    html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Panduan Fabrikasi & Daftar Belanja Mesin Pon 50x40 cm</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 9mm 11mm 11mm 11mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
    font-size: 9pt;
    line-height: 1.38;
    color: #0F172A;
    background: #FFFFFF;
  }}
  .page {{
    page-break-after: always;
    position: relative;
    height: 274mm;
    padding-bottom: 6mm;
  }}
  .page:last-child {{
    page-break-after: auto;
  }}
  .header-bar {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2.5px solid #B91C1C;
    padding-bottom: 5px;
    margin-bottom: 8px;
  }}
  .header-title {{
    font-size: 14.5pt;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.3px;
  }}
  .header-sub {{
    font-size: 8.5pt;
    color: #475569;
    margin-top: 1px;
  }}
  .badge {{
    background: #B91C1C;
    color: #FFFFFF;
    font-size: 8pt;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 3px;
    text-transform: uppercase;
    white-space: nowrap;
  }}
  h2 {{
    font-size: 10.5pt;
    font-weight: 800;
    color: #991B1B;
    border-left: 4px solid #B91C1C;
    padding-left: 7px;
    margin: 8px 0 5px 0;
  }}
  h3 {{
    font-size: 9.2pt;
    font-weight: 700;
    color: #1E293B;
    margin: 6px 0 3px 0;
  }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}
  .grid-hero {{
    display: grid;
    grid-template-columns: 1.48fr 1fr;
    gap: 8px;
    align-items: stretch;
  }}
  .card {{
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    padding: 6px;
    background: #FFFFFF;
  }}
  .card-muted {{
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    padding: 7px 9px;
    background: #F8FAFC;
  }}
  .img-box {{
    text-align: center;
  }}
  .img-box img {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }}
  .caption {{
    font-size: 7.8pt;
    font-weight: 700;
    color: #334155;
    text-align: center;
    margin-top: 3px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 4px 0 6px 0;
    font-size: 8.1pt;
  }}
  th {{
    background: #1E293B;
    color: #FFFFFF;
    font-weight: 700;
    text-align: left;
    padding: 4px 5px;
    border: 1px solid #1E293B;
  }}
  td {{
    padding: 3.5px 5px;
    border: 1px solid #CBD5E1;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #F8FAFC;
  }}
  .chk {{
    display: inline-block;
    width: 11px;
    height: 11px;
    border: 1.4px solid #334155;
    border-radius: 2px;
    margin-top: 1px;
  }}
  .warn-box {{
    background: #FEF3C7;
    border: 1.2px solid #D97706;
    border-left: 5px solid #D97706;
    border-radius: 4px;
    padding: 6px 8px;
    font-size: 8.1pt;
    color: #451A03;
    margin: 5px 0;
  }}
  .info-box {{
    background: #EFF6FF;
    border: 1px solid #93C5FD;
    border-left: 5px solid #1D4ED8;
    border-radius: 4px;
    padding: 6px 8px;
    font-size: 8.1pt;
    color: #1E3A8A;
    margin: 5px 0;
  }}
  ol, ul {{
    margin-left: 16px;
    font-size: 8.2pt;
  }}
  li {{
    margin-bottom: 2.5px;
  }}
  .footer {{
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    border-top: 1px solid #CBD5E1;
    padding-top: 3px;
    display: flex;
    justify-content: space-between;
    font-size: 7.4pt;
    color: #64748B;
  }}
  .mono {{ font-family: "DejaVu Sans Mono", monospace; font-size: 7.8pt; }}
  .num {{ text-align: center; font-weight: 700; }}
</style>
</head>
<body>

<!-- ======================== HALAMAN 1 ======================== -->
<div class="page">
  <div class="header-bar">
    <div>
      <div class="header-title">PANDUAN FABRIKASI & DAFTAR BELANJA TUKANG</div>
      <div class="header-sub">Mesin Pon / Manual Die Cut Press — Ukuran Alas 50 × 40 cm | Plat Penekan 40 × 30 cm | Plat Penahan Atas 50 × 10 cm</div>
    </div>
    <div class="badge">Hal. 1 / 7</div>
  </div>

  <div class="grid-hero">
    <div class="card img-box">
      <img src="{p('hero_annotated.png')}" style="max-height: 128mm;">
      <div class="caption">Gambar 1.1 — Konstruksi Lengkap Mesin Pon 50×40 cm dengan Penomoran Komponen Utama</div>
    </div>
    <div style="display:flex; flex-direction:column; gap:7px;">
      <div class="card img-box">
        <img src="{p('iso_pressed.png')}" style="max-height: 67mm;">
        <div class="caption">Gambar 1.2 — Posisi Menekan Penuh (Stroke 14,25 mm)</div>
      </div>
      <div class="card-muted">
        <h3 style="margin-top:0; color:#991B1B;">Prinsip Kerja Mekanik</h3>
        <p style="font-size:8pt;">
          Tuas ditarik ke bawah memutar <b>poros cam eksentrik</b> (geseran sumbu <b>9,5 mm</b>) yang ditumpu dua <i>rod-end bearing</i> <b>POS20</b>.
          Dua bearing besar <b>6209-2RS</b> menekan blok <i>saddle</i> di atas pegas, mendorong dua poros guide Ø25 mm dan plat penekan tengah turun sejajar hingga <b>14,25 mm</b>.
        </p>
      </div>
    </div>
  </div>

  <h2>Ringkasan Spesifikasi Utama (Semua Ukuran dalam Milimeter / mm)</h2>
  <table>
    <thead>
      <tr>
        <th style="width:28%;">Komponen Utama</th>
        <th style="width:24%;">Dimensi (P × L × Tebal)</th>
        <th style="width:14%;">Est. Berat</th>
        <th>Fungsi & Catatan Pengerjaan</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>Plat Alas Bawah (Plat A)</b></td>
        <td class="mono">500 × 400 × 20 mm</td>
        <td class="num">31,4 kg</td>
        <td>Baja S45C / mild steel, wajib rata (<i>surface grinding</i> / skrap halus) & 4 kaki anti-getar.</td>
      </tr>
      <tr>
        <td><b>Plat Penekan Tengah (Plat B)</b></td>
        <td class="mono">400 × 300 × 18 mm</td>
        <td class="num">17,0 kg</td>
        <td>Baja S45C, margin simetris 50 mm keliling dari alas; permukaan bawah rata untuk menekan pisau pon.</td>
      </tr>
      <tr>
        <td><b>Plat Penahan Atas (Plat C)</b></td>
        <td class="mono">500 × 100 × 28 mm</td>
        <td class="num">11,0 kg</td>
        <td>Balok pendek (10 cm) & ekstra tebal (28 mm) agar tidak melengkung saat menahan gaya tekan cam.</td>
      </tr>
      <tr>
        <td><b>4 Tiang Ulir + Mur + Bearing</b></td>
        <td class="mono">M20 × 285 mm | 6209-2RS</td>
        <td class="num">~14,4 kg</td>
        <td>4 tiang M20×2.5, 2 poros guide Ø25, 2 pegas OD40, 2 POS20, 2 bearing 6209-2RS, total mesin <b>~73,8 kg</b>.</td>
      </tr>
    </tbody>
  </table>

  <div class="warn-box">
    <b>PENTING UNTUK TUKANG (BACA SEBELUM BELI & BOR):</b>
    (1) Gunakan <b>mata bor center & mesin bor duduk/frais</b> agar lubang ke-4 tiang dan ke-2 poros guide segaris lurus 90° antara Plat A, B, dan C — jika miring, plat penekan akan seret.
    (2) Bearing cam memakai seri standar <b>6209-2RS (ID 45 / OD 85 / Tebal 19 mm)</b> dan Rod-End memakai <b>POS20 (ulir M20×1.5 halus)</b> — <u>ulirnya berbeda dengan as drat M20×2.5 kasar</u>!
  </div>

  <div class="footer">
    <span>Mesin Pon / Manual Die Cut Press (50 × 40 cm) — Panduan Fabrikasi Tukang</span>
    <span>Semua ukuran dalam mm | Halaman 1</span>
  </div>
</div>

<!-- ======================== HALAMAN 2 ======================== -->
<div class="page">
  <div class="header-bar">
    <div>
      <div class="header-title">ILUSTRASI KONSTRUKSI MULTI-SUDUT (TAMPAK 3D)</div>
      <div class="header-sub">Visualisasi Depan, Samping, Atas, dan Belakang untuk Memahami Proporsi & Jarak Bebas Komponen</div>
    </div>
    <div class="badge">Hal. 2 / 7</div>
  </div>

  <div class="grid-2" style="margin-bottom:8px;">
    <div class="card">
      <div class="img-box"><img src="{p('front.png')}" style="max-height:92mm;"></div>
      <div class="caption">Gambar 2.1 — Tampak Depan (Lebar Muka 500 mm vs Platen 400 mm)</div>
      <p style="font-size:7.8pt; color:#334155; margin-top:3px;">
        Ke-4 tiang M20 terletak pada <b>X = ±226 mm</b> (di dalam margin 50 mm sisi kiri & kanan). Jarak bebas washer ke plat penekan = <b>8 mm</b>; ke tepi luar alas = <b>6 mm</b>.
      </p>
    </div>
    <div class="card">
      <div class="img-box"><img src="{p('side.png')}" style="max-height:92mm;"></div>
      <div class="caption">Gambar 2.2 — Tampak Samping (Kedalaman 400 / 300 / 100 mm)</div>
      <p style="font-size:7.8pt; color:#334155; margin-top:3px;">
        Terlihat perbedaan kedalaman: Alas <b>400 mm</b>, Plat Penekan <b>300 mm</b>, dan Plat Atas <b>100 mm</b>. Tuas 440 mm mengarah ke depan dengan ayunan bebas di atas meja.
      </p>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <div class="img-box"><img src="{p('top.png')}" style="max-height:90mm;"></div>
      <div class="caption">Gambar 2.3 — Tampak Atas (Tata Letak Tiang, Cam & Lubang Baut)</div>
      <p style="font-size:7.8pt; color:#334155; margin-top:3px;">
        Dari atas terlihat kesimetrisan 3 lapis plat: 4 baut sudut kaki di <b>(±215, ±165)</b>, 4 lubang baut meja di <b>(±165, ±165)</b>, serta posisi sejajar poros cam di sumbu tengah <b>Y = 0</b>.
      </p>
    </div>
    <div class="card">
      <div class="img-box"><img src="{p('iso_rear.png')}" style="max-height:90mm;"></div>
      <div class="caption">Gambar 2.4 — Tampak Belakang-Kanan (Pemasangan Mur & Tutup Karet)</div>
      <p style="font-size:7.8pt; color:#334155; margin-top:3px;">
        Setiap tiang M20 memiliki <b>4 mur + 4 ring</b>: di bawah alas (pengikat), di atas alas, di bawah plat atas (penyetel ketinggian celah kerja), dan di atas plat atas (pengunci akhir).
      </p>
    </div>
  </div>

  <div class="info-box" style="margin-top:8px;">
    <b>Tips Memahami Orientasi:</b> Sisi <b>500 mm (50 cm)</b> adalah <b>lebar muka</b> (menghadap operator yang memegang tuas). Sisi <b>400 mm (40 cm)</b> adalah kedalaman depan-belakang. Area bebas kerja di antara plat alas dan plat penekan berjarak <b>45 mm</b> saat terbuka penuh (cukup untuk pisau pon tinggi 23,8 mm + tatakan plastik/karet 10–15 mm + karton/kulit).
  </div>

  <div class="footer">
    <span>Mesin Pon / Manual Die Cut Press (50 × 40 cm) — Ilustrasi Multi-Sudut</span>
    <span>Halaman 2</span>
  </div>
</div>

<!-- ======================== HALAMAN 3 ======================== -->
<div class="page">
  <div class="header-bar">
    <div>
      <div class="header-title">TAMPAK TERURAI (EXPLODED VIEW) & URUTAN PERAKITAN</div>
      <div class="header-sub">Panduan Visual Susunan Komponen dari Bawah ke Atas serta Langkah Kalibrasi Kerataan</div>
    </div>
    <div class="badge">Hal. 3 / 7</div>
  </div>

  <div class="card img-box" style="margin-bottom:7px;">
    <img src="{p('exploded_annotated.png')}" style="max-height:132mm;">
    <div class="caption">Gambar 3.1 — Tampak Terurai (Exploded View) Urutan Pemasangan Komponen A sampai H</div>
  </div>

  <h2>Urutan Perakitan Step-by-Step untuk Tukang</h2>
  <div class="grid-2">
    <div class="card-muted">
      <ol>
        <li><b>Pasang Kaki & Tiang pada Alas (H & E):</b> Pasang 4 kaki anti-getar dengan baut M10 dari atas plat alas. Masukkan 4 as drat M20 melalui lubang <b>(±226, ±28)</b>; kunci ketat bagian bawah dan atas plat alas dengan ring + mur M20.</li>
        <li><b>Rakit Unit Plat Penekan Tengah (G & F):</b> Pasang 2 rumah linear bearing berflensa <b>LMF25UU</b> menggunakan 4 baut M6 per unit di atas plat penekan. Pasang kedua poros guide chrome Ø25 mm tegak lurus pada lubang tengahnya.</li>
        <li><b>Pasang Plat Penahan Atas (D):</b> Masukkan 2 bushing <b>LM25UU</b> (atau bushing kuningan Ø33/25) ke lubang Plat C. Pasang mur + ring penyetel pada 4 tiang M20 di ketinggian <b>Z = 175 mm</b> (ukur dengan balok ukur dari permukaan alas = <b>123 mm</b>), lalu turunkan Plat C melewati tiang & poros guide sekaligus.</li>
        <li><b>Pasang Rod-End POS20 (B):</b> Masukkan kedua <i>rod-end bearing</i> <b>POS20</b> ke lubang <b>(±135, 0)</b> di Plat C dengan ring + mur halus <b>M20×1.5</b> di sisi bawah dan atas plat.</li>
      </ol>
    </div>
    <div class="card-muted">
      <ol start="5">
        <li><b>Pasang Pegas & Blok Saddle (C):</b> Selipkan kedua pegas tekan OD40 mm di atas Plat C melingkari poros guide Ø25 mm. Pasang blok penekan <i>saddle</i> 48×56×10 mm di ujung atas poros guide dengan baut M10 (bagian rata memanjang 5 mm ke arah depan <code>-Y</code>).</li>
        <li><b>Rakit Poros Cam Eksentrik & Tuas (A):</b> Masukkan bearing <b>6209-2RS</b> ke kedua jurnal eksentrik, selipkan spacer Ø30, lalu masukkan poros utama Ø20 mm melewati kedua mata bearing <b>POS20</b> dan pasang collar pengunci di ujung luar.</li>
        <li><b>Penyetelan Akhir & Kalibrasi Kerataan:</b> Letakkan plat rata / dial gauge (atau 4 blok ukur sama tinggi) di 4 sudut antara Alas & Plat Penekan. Setel tinggi mur penyangga di bawah Plat C agar keempat sudut Plat Penekan rata sejajar (paralel ±0,1 mm), lalu kunci keras mur atas tiang M20.</li>
        <li><b>Finishing:</b> Pasang tutup karet hitam di 4 ujung atas tiang, pasang grip karet pada tuas, lumasi poros guide & bearing dengan gemuk lithium/oli mesin.</li>
      </ol>
    </div>
  </div>

  <div class="footer">
    <span>Mesin Pon / Manual Die Cut Press (50 × 40 cm) — Exploded View & Perakitan</span>
    <span>Halaman 3</span>
  </div>
</div>

<!-- ======================== HALAMAN 4 ======================== -->
<div class="page">
  <div class="header-bar">
    <div>
      <div class="header-title">GAMBAR KERJA 2D — TAMPAK ATAS & POLA LUBANG BOR PLAT</div>
      <div class="header-sub">Acuan Pemotongan & Pengeboran Plat A (Alas), Plat B (Penekan), dan Plat C (Penahan Atas) — Skala Proporsional</div>
    </div>
    <div class="badge">Hal. 4 / 7</div>
  </div>

  <div class="card img-box" style="margin-bottom:4px; padding:4px;">
    <img src="{p('blueprint_plates_top.png')}" style="max-height:152mm;">
    <div class="caption">Gambar 4.1 — Gambar Teknik Pola Lubang Bor Tampak Atas (Semua Koordinat Simetris Terhadap Garis Tengah X=0 & Y=0)</div>
  </div>

  <h3 style="margin:3px 0 2px 0;">Tabel Koordinat & Spesifikasi Lubang Bor (Titik Pusat 0,0 = Tengah Plat)</h3>
  <table style="font-size:7.4pt; margin:2px 0;">
    <thead>
      <tr>
        <th>Plat</th>
        <th>Kode Lubang</th>
        <th>Jumlah</th>
        <th>Koordinat (X, Y) mm</th>
        <th>Ukuran Bor / Tap</th>
        <th>Keterangan Tukang</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><b>Plat A (Alas)</b></td>
        <td>Kaki Anti-Getar</td>
        <td class="num">4</td>
        <td class="mono">(±215, ±165)</td>
        <td class="mono">Ø11 + CB Ø19×8 mm</td>
        <td>Baut socket M10 masuk rata (tenggelam) di permukaan atas alas.</td>
      </tr>
      <tr>
        <td><b>Plat A (Alas)</b></td>
        <td>Tiang Utama M20</td>
        <td class="num">4</td>
        <td class="mono">(±226, ±28)</td>
        <td class="mono">Ø21 mm tembus</td>
        <td>Wajib segaris 100% dengan lubang tiang pada Plat C!</td>
      </tr>
      <tr>
        <td><b>Plat A (Alas)</b></td>
        <td>Baut Meja Kerja</td>
        <td class="num">4</td>
        <td class="mono">(±165, ±165)</td>
        <td class="mono">Ø9 mm tembus</td>
        <td>Opsional untuk membaut mesin ke meja kerja kayu/besi.</td>
      </tr>
      <tr>
        <td><b>Plat B (Penekan)</b></td>
        <td>Poros Guide + Flange</td>
        <td class="num">2 + 8</td>
        <td class="mono">(±85, 0) + PCD</td>
        <td class="mono">Ø25 H7 + 8× Tap M6</td>
        <td>Kedalaman lubang Ø25 = 14 mm (atau tembus rata bawah). Tap M6 ikuti unit LMF25UU.</td>
      </tr>
      <tr>
        <td><b>Plat C (Atas)</b></td>
        <td>Tiang / Rod-End / Guide</td>
        <td class="num">4 / 2 / 2</td>
        <td class="mono">(±226,±28) / (±135,0) / (±85,0)</td>
        <td class="mono">Ø21.5 / Ø21 / Ø40 H7</td>
        <td>Ø40 H7 untuk LM25UU (atau Ø33 H7 jika memakai bushing perunggu/kuningan).</td>
      </tr>
    </tbody>
  </table>

  <div class="footer">
    <span>Mesin Pon / Manual Die Cut Press (50 × 40 cm) — Gambar Kerja 2D Tampak Atas</span>
    <span>Halaman 4</span>
  </div>
</div>

<!-- ======================== HALAMAN 5 ======================== -->
<div class="page">
  <div class="header-bar">
    <div>
      <div class="header-title">GAMBAR KERJA 2D — ELEVASI Z & DETAIL BUBUT POROS CAM</div>
      <div class="header-sub">Acuan Ketinggian Perakitan, Jarak Langkah Tekan, Close-Up Cam, dan Gambar Bubut Poros Eksentrik</div>
    </div>
    <div class="badge">Hal. 5 / 7</div>
  </div>

  <div class="card img-box" style="margin-bottom:6px;">
    <img src="{p('blueprint_elevations.png')}" style="max-height:92mm;">
    <div class="caption">Gambar 5.1 — Tampak Depan (Elevasi Z) dan Tampak Samping (Ayunan Tuas +85° s.d. -35°)</div>
  </div>

  <div class="grid-2" style="grid-template-columns: 0.72fr 1.28fr; margin-bottom:5px; align-items:center;">
    <div class="card img-box">
      <img src="{p('detail_cam.png')}" style="max-height:54mm;">
      <div class="caption">Gambar 5.2 — Close-Up Cam, POS20, Saddle & Pegas</div>
    </div>
    <div class="card-muted" style="font-size:8pt;">
      <h3 style="margin-top:0; color:#991B1B;">Kunci Perakitan Mekanisme Cam</h3>
      <ul>
        <li><b>Pusat Bearing 6209-2RS (Ø85)</b> bergeser <b>e = 9,5 mm</b> dari sumbu poros pivot (Ø20). Saat tuas ditarik penuh ke bawah (-35°), eksentrik menunjuk lurus ke bawah sehingga menghasilkan tekanan maksimal & langkah total <b>14,25 mm</b>.</li>
        <li><b>Permukaan Atas Saddle (48×56×10 mm)</b> wajib dikeraskan/rata karena menjadi landasan gelinding langsung outer race 6209-2RS.</li>
        <li><b>Penyetelan Tinggi POS20:</b> Putar batang ulir M20×1.5 pada kedua <i>rod-end</i> secara sama persis agar saat tuas terbuka (+85°), pegas sedikit tertekan awal (<i>pre-load</i> ~2 mm) sehingga tuas tidak bergetar/oblak.</li>
      </ul>
    </div>
  </div>

  <div class="card img-box">
    <img src="{p('blueprint_cam_shaft.png')}" style="max-height:85mm;">
    <div class="caption">Gambar 5.3 — Gambar Kerja Pembubutan Poros Cam Eksentrik (Opsi Bubut Utuh atau As + Bos Las) & Blok Saddle</div>
  </div>

  <div class="footer">
    <span>Mesin Pon / Manual Die Cut Press (50 × 40 cm) — Elevasi & Detail Cam</span>
    <span>Halaman 5</span>
  </div>
</div>

<!-- ======================== HALAMAN 6 ======================== -->
<div class="page">
  <div class="header-bar">
    <div>
      <div class="header-title">DAFTAR BELANJA TUKANG — BAGIAN 1 (BAJA & KOMPONEN MEKANIK)</div>
      <div class="header-sub">Checklist Pembelian Material Utama untuk Toko Besi/Plat Baja & Toko Teknik/Bearing</div>
    </div>
    <div class="badge">Hal. 6 / 7</div>
  </div>

  <h2>Kelompok A — Plat Baja & Bahan As/Pipa (Toko Besi / Supplier Plat)</h2>
  <table>
    <thead>
      <tr>
        <th style="width:4%;">Cek</th>
        <th style="width:24%;">Nama Material</th>
        <th style="width:26%;">Ukuran & Spesifikasi</th>
        <th style="width:7%;">Qty</th>
        <th>Catatan Pembelian & Pengerjaan</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Plat Alas Bawah</b></td>
        <td class="mono">500 × 400 × 20 mm (S45C / MS)</td>
        <td class="num">1 lbr</td>
        <td>Minta potong laser/plasma rapi + sekrap/surface grinding satu sisi agar rata total.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Plat Penekan Tengah</b></td>
        <td class="mono">400 × 300 × 18 mm (S45C / MS)</td>
        <td class="num">1 lbr</td>
        <td>Alternatif tebal 16–20 mm boleh. Wajib rata sisi bawah (bidang tekan pisau pon).</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Plat Penahan Atas</b></td>
        <td class="mono">500 × 100 × 28 mm (S45C)</td>
        <td class="num">1 lbr</td>
        <td>Minimal tebal 25–30 mm! Jangan diturunkan ke 15 mm agar tidak melengkung.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Blok Saddle Penekan</b></td>
        <td class="mono">48 × 56 × 10 mm (S45C)</td>
        <td class="num">2 pcs</td>
        <td>Potong plat strip 50×10 atau plat 10–12 mm, ratakan sisi atas tempat bearing bertumpu.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Bahan Poros Cam (Pilih 1)</b></td>
        <td class="mono">Opsi 1: As S45C Ø50 × 340 mm<br>Opsi 2: As Ø20×340 + As Ø50×60</td>
        <td class="num">1 set</td>
        <td>Opsi 1 paling kuat (bubut CNC/eksentrik utuh). Opsi 2 jauh lebih hemat (bubut bos Ø45 lalu las ke as Ø20).</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Pipa/Drum Tengah + Spacer</b></td>
        <td class="mono">Pipa tebal OD 48×155 mm + OD 32×70 mm</td>
        <td class="num">1 set</td>
        <td>Drum Ø46 menahan sisi dalam 6209-2RS; spacer Ø30 menahan jarak antara 6209-2RS & POS20.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Batang Tuas Penekan</b></td>
        <td class="mono">As / Pipa Tebal Ø24 × 450 mm</td>
        <td class="num">1 btg</td>
        <td>Bisa pakai as pejal Ø22–24 mm atau pipa Sch80 Ø24 mm + bos pangkal Ø34×36 mm.</td>
      </tr>
    </tbody>
  </table>

  <h2>Kelompok B — Bearing, Poros Chrome & Pegas (Toko Teknik / Bearing)</h2>
  <table>
    <thead>
      <tr>
        <th style="width:4%;">Cek</th>
        <th style="width:24%;">Komponen</th>
        <th style="width:26%;">Kode Katalog & Ukuran</th>
        <th style="width:7%;">Qty</th>
        <th>Catatan Anti-Salah-Beli</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Bearing Cam Eksentrik</b></td>
        <td class="mono"><b>6209-2RS</b> (ID 45 × OD 85 × B 19 mm)</td>
        <td class="num">2 pcs</td>
        <td>Pilih merek bagus (SKF / NSK / NTN / KOYO) bertutup karet <code>2RS</code> karena menanggung beban tekan utama.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Rod-End Bearing (Heim)</b></td>
        <td class="mono"><b>POS20</b> (Male M20×1.5, Bore Ø20)</td>
        <td class="num">2 pcs</td>
        <td>Tipe ulir luar (Male) kanan. Pastikan diameter lubang bola = <b>20 mm</b> dan panjang ulir cukup.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Poros Guide Linear</b></td>
        <td class="mono"><b>Hardened Chrome Shaft Ø25 × 200 mm</b></td>
        <td class="num">2 btg</td>
        <td>As chrome keras (<i>linear shaft</i> h6), bukan as besi biasa agar tidak cepat baret di bearing.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Rumah Linear Bearing Flange</b></td>
        <td class="mono"><b>LMF25UU</b> (Round Flange ID 25 mm)</td>
        <td class="num">2 pcs</td>
        <td>Dipasang di permukaan atas Plat Penekan Tengah. Boleh juga tipe <b>LMK25UU</b> (flange kotak).</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Bushing Plat Atas</b></td>
        <td class="mono"><b>LM25UU</b> (ID 25 × OD 40 × L 59) atau<br>Bushing Kuningan/Bronze ID25×OD33×32</td>
        <td class="num">2 pcs</td>
        <td>Untuk masuk ke lubang Plat Atas 28 mm. Bushing bronze lebih tahan beban kejut & lubang bor lebih kecil (Ø33).</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Pegas Tekan Balik</b></td>
        <td class="mono">Die Spring / Baja Per:<br>OD 40 × Kawat 4,5 × L 68–70 mm</td>
        <td class="num">2 pcs</td>
        <td><b>WAJIB CEK ID DALAM PEGAS ≥ 28 mm</b> agar longgar melewati poros Ø25 mm! Langkah tekan butuh min. 18 mm.</td>
      </tr>
    </tbody>
  </table>

  <div class="warn-box">
    <b>JANGAN TERTUKAR PITCH ULIR M20!</b> Rod-End Bearing <b>POS20</b> memakai ulir halus <b>M20 × 1.5</b>, sedangkan As Drat Tiang standar toko baut memakai ulir kasar <b>M20 × 2.5</b>. Beli mur & ring pengunci secara terpisah sesuai pitch masing-masing!
  </div>

  <div class="footer">
    <span>Mesin Pon / Manual Die Cut Press (50 × 40 cm) — Daftar Belanja Bagian 1</span>
    <span>Halaman 6</span>
  </div>
</div>

<!-- ======================== HALAMAN 7 ======================== -->
<div class="page">
  <div class="header-bar">
    <div>
      <div class="header-title">DAFTAR BELANJA TUKANG — BAGIAN 2 (BAUT, AKSESORI & JOB ORDER)</div>
      <div class="header-sub">Checklist Toko Baut, Aksesoris Karet/Cat, serta Daftar Pekerjaan untuk Bengkel Bubut & Las</div>
    </div>
    <div class="badge">Hal. 7 / 7</div>
  </div>

  <h2>Kelompok C — Mur, Baut, Kaki Mesin & Finishing (Toko Baut / Teknik)</h2>
  <table>
    <thead>
      <tr>
        <th style="width:4%;">Cek</th>
        <th style="width:24%;">Nama Barang</th>
        <th style="width:26%;">Ukuran & Grade</th>
        <th style="width:7%;">Qty</th>
        <th>Keterangan Pemakaian</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>As Drat Tiang (Threaded Rod)</b></td>
        <td class="mono"><b>M20 × 2.5</b> (Grade 8.8 Black) × 300 mm</td>
        <td class="num">4 btg</td>
        <td>Beli 1 batang 1 meter lalu potong 4 × 285–300 mm (atau beli 2 btg jika sisanya dipakai cadangan).</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Mur & Ring Tiang (Kasar)</b></td>
        <td class="mono">Mur Hex <b>M20 × 2.5</b> + Ring Plat M20</td>
        <td class="num">16 set</td>
        <td>4 set per tiang (bawah alas, atas alas, bawah plat atas, atas plat atas). Siapkan +2 cadangan.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Mur & Ring POS20 (Halus)</b></td>
        <td class="mono">Mur Hex <b>M20 × 1.5</b> + Ring Plat M20</td>
        <td class="num">6 set</td>
        <td>3 set per rod-end (bawah plat atas, atas plat atas, & jam nut di leher mata bearing).</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Baut Socket & Pengikat Lain</b></td>
        <td class="mono">M10×35 (4), M10×25 (2), M6×20 (8)</td>
        <td class="num">1 pak</td>
        <td>M10×35 untuk 4 kaki; M10×25 untuk 2 saddle; M6×20 untuk flange LMF25UU (baut L / socket cap).</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Kaki Mesin Karet Anti-Getar</b></td>
        <td class="mono">Ø50–55 mm × H 30–35 mm (Lubang M10)</td>
        <td class="num">4 pcs</td>
        <td>Kaki mesin karet heavy-duty (<i>rubber mounting foot</i>) berlubang drat M10 di tengahnya.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Collar Pengunci Poros Pivot</b></td>
        <td class="mono">Shaft Collar ID 20 mm (Set Screw)</td>
        <td class="num">2 pcs</td>
        <td>Menahan poros pivot Ø20 di sisi luar kedua rod-end POS20 agar tidak bergeser ke samping.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Grip Karet Tuas & Tutup Tiang</b></td>
        <td class="mono">Grip ID 24×140 mm + Cap Karet M20</td>
        <td class="num">1 + 4</td>
        <td>Handgrip stang motor/sepeda Ø24 + 4 dop karet pipa/baut 20 mm untuk menutup ujung tiang.</td>
      </tr>
      <tr>
        <td class="num"><span class="chk"></span></td>
        <td><b>Cat Besi + Tatakan Potong (Opsional)</b></td>
        <td class="mono">Cat Epoxy Merah + Tatakan PP 400×300×10</td>
        <td class="num">1 set</td>
        <td>Cat primer epoxy + topcoat merah; papan potong PP (<i>cutting pad</i>) melindungi mata pisau pon.</td>
      </tr>
    </tbody>
  </table>

  <h2>Kelompok D — Daftar Kerja (Job Order) untuk Bengkel Bubut & Las</h2>
  <div class="card-muted" style="margin-bottom:6px;">
    <table>
      <thead>
        <tr>
          <th style="width:4%;">Cek</th>
          <th style="width:27%;">Pekerjaan Bengkel</th>
          <th>Detail Pengerjaan untuk Operator Bubut / Las</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="num"><span class="chk"></span></td>
          <td><b>1. Perataan & Bor 3 Plat Baja</b></td>
          <td>Ratakan permukaan kerja Plat A & B. Tumpuk/klem sejajar lalu bor bareng lubang tiang 4× M20 pada Plat A & C agar posisi 100% presisi. Lihat ukuran di <b>Hal. 4</b>.</td>
        </tr>
        <tr>
          <td class="num"><span class="chk"></span></td>
          <td><b>2. Bubut Poros Cam Eksentrik</b></td>
          <td>Buat 2 jurnal bearing <b>Ø45 h6 × 19 mm</b> (fit pas ke 6209-2RS) dengan sumbu digeser <b>9,5 mm</b> dari sumbu as Ø20 mm. Las kuat ke drum tengah Ø46 & bos tuas Ø34 (lihat <b>Hal. 5</b>).</td>
        </tr>
        <tr>
          <td class="num"><span class="chk"></span></td>
          <td><b>3. Bubut Drat Ujung Poros Guide</b></td>
          <td>Pada kedua poros chrome Ø25 mm: ujung atas di-bor & tap <b>M10</b> untuk baut saddle; ujung bawah dibubut pas press-fit / tap ke Plat Penekan Tengah.</td>
        </tr>
        <tr>
          <td class="num"><span class="chk"></span></td>
          <td><b>4. Las & Bubut Tuas Penekan</b></td>
          <td>Las batang tuas Ø24 mm ke bos pangkal pada drum cam dengan sudut kuat (<i>full penetration weld</i>) agar tidak patah saat ditarik bertenaga.</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="info-box">
    <b>Estimasi Anggaran Kasar (Pasar Indonesia — sebagai acuan belanja):</b>
    Plat baja S45C potong + jasa sekrap/bor (~Rp 1,4–2,2 jt) • Bearing 6209-2RS, POS20, LMF25UU, as chrome & pegas (~Rp 0,9–1,5 jt) • Jasa bubut eksentrik & las (~Rp 0,5–0,9 jt) • Baut M20, kaki karet, cat & tatakan PP (~Rp 0,3–0,5 jt). <b>Total estimasi kisaran: ±Rp 3,1 – 5,1 juta</b> (tergantung harga baja lokal & jasa bubut).
  </div>

  <div class="footer">
    <span>Mesin Pon / Manual Die Cut Press (50 × 40 cm) — Daftar Belanja Bagian 2 & Job Order</span>
    <span>Halaman 7</span>
  </div>
</div>

</body>
</html>
"""
    HTML_PATH.write_text(html, encoding="utf-8")


def render_pdf_with_chrome():
    cmd = [
        "google-chrome",
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        HTML_PATH.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not PDF_PATH.exists():
        raise RuntimeError(f"Chrome PDF gagal: rc={res.returncode}\nSTDOUT:{res.stdout}\nSTDERR:{res.stderr}")


def main():
    print("[1/4] Normalisasi & auto-crop gambar 3D latar putih...")
    sizes = prepare_all_3d_assets()
    for k, v in sizes.items():
        print(f"      - {k}: {v[0]}x{v[1]} px")

    print("[2/4] Membuat gambar kerja 2D teknik presisi (matplotlib)...")
    generate_blueprint_plates_top()
    generate_blueprint_elevations()
    generate_blueprint_cam_shaft()

    print("[3/4] Menambahkan callout anotasi pada Hero & Exploded View...")
    generate_annotated_3d()

    print("[4/4] Membangun HTML & konversi PDF via Google Chrome...")
    build_html()
    render_pdf_with_chrome()
    size_kb = PDF_PATH.stat().st_size / 1024
    print(f"SUKSES! PDF dibuat: {PDF_PATH} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
