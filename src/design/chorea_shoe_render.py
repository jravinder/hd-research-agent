"""Parametric concept renders for the chorea-stability footwear DESIGN STUDY.

NOT a manufacturing spec and NOT a validated device. These are annotated
concept diagrams that visualize evidence-derived design principles (see
data/experiment_011_chorea_footwear_report.md). All geometry is parametric —
edit PARAMS and re-run. Output: media/experiment-11/*.png

Design principles visualized (each grounded in the report's citations):
  - Widened, beveled/flared base -> larger reactive-balance recovery polygon
  - Firm, thin, low midsole -> lower CoM + plantar proprioception
  - High semi-rigid heel collar -> resist involuntary ankle inversion
  - Secure midfoot strap -> keep foot located during involuntary movement
  - Rockered outsole + rear rollbar -> guide variable/bradykinetic stride
  - (Speculative, flagged) distal mass pocket -> possible movement damping

Run: python3 src/design/chorea_shoe_render.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle, Ellipse, FancyArrowPatch
import numpy as np

OUT = Path(__file__).resolve().parent.parent.parent / "media" / "experiment-11"
OUT.mkdir(parents=True, exist_ok=True)

# ---- Sunrise Hope palette ----
BG = "#fdf9e9"; INK = "#1c1c13"; AMBER = "#f59e0b"; AMBER_D = "#92400e"
STONE = "#78716c"; CORAL = "#fb7185"; CREAM = "#f8f4e4"; GREEN = "#16a34a"

# ---- Parametric dimensions (mm, illustrative) ----
PARAMS = dict(
    shoe_len=270, collar_h=110, midsole_h=18, base_flare=22,
    std_base_w=95, wide_base_w=138, strap_y=70,
)


def _style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])


def fig_side_profile():
    """Annotated side view with the chorea-specific feature callouts."""
    fig, ax = plt.subplots(figsize=(9, 6)); fig.patch.set_facecolor(BG); _style(ax)
    L = PARAMS["shoe_len"]; ms = PARAMS["midsole_h"]; ch = PARAMS["collar_h"]

    # Firm thin midsole with rockered toe + rear bevel (flared for wider base).
    fl = PARAMS["base_flare"]
    sole = Polygon([
        (-fl, 0), (L + fl*0.7, 0),            # flared ground contact (wide base)
        (L, ms), (L*0.62, ms), (L*0.30, ms*1.4),
        (18, ms), (-fl*0.4, ms*0.8),
    ], closed=True, facecolor=AMBER_D, edgecolor=INK, lw=1.5, zorder=2)
    ax.add_patch(sole)
    # thin textured insole line
    ax.plot([10, L*0.9], [ms+2, ms+2], color=CREAM, lw=3, zorder=3)

    # Upper + high semi-rigid heel collar
    upper = Polygon([
        (18, ms), (L*0.30, ms*1.4), (L*0.62, ms), (L*0.9, ms),
        (L*0.9, ms+38), (L*0.5, ms+52), (30, ms+ch*0.55), (18, ms+ch),
        (2, ms+ch*0.9), (6, ms+40),
    ], closed=True, facecolor=AMBER, edgecolor=INK, lw=1.5, alpha=0.92, zorder=1)
    ax.add_patch(upper)
    # heel counter (semi-rigid) highlight
    ax.add_patch(Polygon([(2, ms+ch*0.9),(18, ms+ch),(30, ms+ch*0.55),(24, ms+30),(8,ms+35)],
                 closed=True, facecolor="none", edgecolor=CORAL, lw=2.4, zorder=4))

    # Midfoot strap
    sy = PARAMS["strap_y"]
    ax.add_patch(FancyBboxPatch((L*0.34, ms+sy-6), L*0.22, 13, boxstyle="round,pad=1,rounding_size=6",
                 facecolor=INK, edgecolor="none", zorder=5))

    # Distal mass pocket (speculative) — dashed
    ax.add_patch(Rectangle((L*0.60, 2), 42, ms-5, facecolor="none", edgecolor=STONE, lw=1.6, ls=(0,(4,3)), zorder=6))

    # Callouts
    def call(x, y, tx, ty, txt, color=INK):
        ax.add_patch(FancyArrowPatch((tx, ty), (x, y), arrowstyle='-', color=color, lw=1.2, zorder=8))
        ax.text(tx, ty, txt, fontsize=10.5, color=INK, ha="left" if tx>x else "right",
                va="center", zorder=9, fontweight="medium")
    call(10, ms+ch, -70, ms+ch+6, "High semi-rigid collar\n(resists involuntary\nankle inversion)", CORAL)
    call(L*0.45, ms+sy, L*0.15, ms+ch+18, "Secure midfoot strap\n(keeps foot located)")
    call(L+fl*0.5, 1, L+30, 40, "Flared, beveled base\n(larger recovery polygon\nfor reactive balance)", AMBER_D)
    call(L*0.7, ms+2, L+30, ms+70, "Firm, thin, low midsole\n(lower CoM + plantar\nproprioception)")
    call(L*0.62, 6, L*0.60, -34, "Distal mass pocket — SPECULATIVE,\nunproven (optional, removable)", STONE)
    call(6, 2, -70, 30, "Rockered + rear rollbar\n(guides variable stride)")

    ax.set_xlim(-95, L+95); ax.set_ylim(-55, ms+ch+40)
    ax.set_aspect("equal")
    ax.set_title("Chorea-stability footwear — concept side profile",
                 color=INK, fontsize=14, fontweight="bold", loc="left")
    ax.text(-95, ms+ch+34, "Design concept only. Not a medical device. Not for wear.",
            fontsize=9, color=CORAL, style="italic")
    fig.tight_layout(); fig.savefig(OUT/"fig1_side_profile.png", dpi=150, facecolor=BG); plt.close(fig)


def fig_recovery_base():
    """Top-down: standard footprint vs widened+flared -> larger recovery area."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 5)); fig.patch.set_facecolor(BG)
    L = PARAMS["shoe_len"]
    for ax, w, label, col, flare in [
        (a1, PARAMS["std_base_w"], "Standard stability shoe", STONE, 0),
        (a2, PARAMS["wide_base_w"], "Chorea concept: flared base", AMBER_D, 1),
    ]:
        _style(ax)
        # foot outline
        foot = Ellipse((0, L*0.45), w*0.72, L*0.9, facecolor=AMBER, alpha=0.85, edgecolor=INK, lw=1.4)
        ax.add_patch(foot)
        # ground-contact base (flared adds lateral outrigger)
        base = Polygon([(-w/2 - flare*18, -6),(w/2 + flare*18, -6),
                        (w/2*0.75, L*0.9),(-w/2*0.75, L*0.9)], closed=True,
                       facecolor=col, alpha=0.18, edgecolor=col, lw=1.6, ls=(0,(5,3)))
        ax.add_patch(base)
        # recovery polygon (approx support area) shaded
        rp = Polygon([(-w/2 - flare*18, -6),(w/2 + flare*18, -6),
                      (w/2*0.7, L),(-w/2*0.7, L)], closed=True, facecolor=GREEN, alpha=0.10)
        ax.add_patch(rp)
        area = (w + flare*36)  # illustrative width proxy
        ax.set_title(label, color=INK, fontsize=12, fontweight="bold")
        ax.text(0, -40, f"effective base width ≈ {int(area)} mm", ha="center", color=col, fontsize=10.5)
        ax.set_xlim(-140, 140); ax.set_ylim(-55, L+20); ax.set_aspect("equal")
    fig.suptitle("Larger base of support = more room to recover from a sudden movement",
                 color=INK, fontsize=13, fontweight="bold", y=0.99)
    fig.text(0.5, 0.02, "Illustrative geometry, not measured. Widening a base can also raise trip risk — a real trade-off for lab testing.",
             ha="center", fontsize=8.5, color=CORAL, style="italic")
    fig.tight_layout(rect=[0,0.04,1,0.95]); fig.savefig(OUT/"fig2_recovery_base.png", dpi=150, facecolor=BG); plt.close(fig)


def fig_sole_section():
    """Cross-section: firm thin low sole (concept) vs thick soft sole."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6)); fig.patch.set_facecolor(BG)
    for ax, h, soft, label, note in [
        (a1, 42, True, "Typical cushioned sole", "thick + soft → higher CoM,\nblunts foot feedback"),
        (a2, 18, False, "Concept: firm, thin, low", "low CoM + plantar\nproprioception, flared edge"),
    ]:
        _style(ax)
        col = STONE if soft else AMBER_D
        flare = 0 if soft else 20
        ax.add_patch(Polygon([(-60-flare,0),(60+flare,0),(55,h),(-55,h)], closed=True,
                     facecolor=col, alpha=0.35 if soft else 0.9, edgecolor=INK, lw=1.4))
        # tread
        for x in range(-50, 55, 12):
            ax.add_patch(Rectangle((x, -6), 7, 6, facecolor=INK))
        # textured insole (concept only)
        if not soft:
            ax.plot(np.linspace(-52,52,40), h+2+1.4*np.sin(np.linspace(0,10,40)), color=GREEN, lw=2)
            ax.text(0, h+10, "textured insole", ha="center", color=GREEN, fontsize=9)
        ax.text(0, -22, note, ha="center", color=col, fontsize=9.5)
        ax.set_title(label, color=INK, fontsize=12, fontweight="bold")
        ax.set_xlim(-95,95); ax.set_ylim(-30, 70); ax.set_aspect("equal")
    fig.suptitle("Sole cross-section — firmer & lower favors balance (grounded in footwear-balance evidence)",
                 color=INK, fontsize=12, fontweight="bold")
    fig.tight_layout(); fig.savefig(OUT/"fig3_sole_section.png", dpi=150, facecolor=BG); plt.close(fig)


# ---- Quantitative model: Hof (2005) margin of stability ----
# XcoM = x_CoM + v_CoM/omega0 ; omega0 = sqrt(g/L). A fall (in this first-order
# single-inverted-pendulum sense) begins when XcoM passes the lateral edge of the
# base of support. We compute only the MARGINAL contribution of the outsole flare
# to that lateral edge — not a clinical prediction.
G = 9.81
COM_HEIGHT = 1.00           # m, pendulum length
OMEGA0 = (G / COM_HEIGHT) ** 0.5
STD_HALF = 0.0475           # m, half of a 95 mm standard base
FLARE_HALF = 0.087          # m, half of a 174 mm flared base


def margin_model():
    """Return (dict of key numbers) for the flare's marginal stability gain."""
    v_std = STD_HALF * OMEGA0
    v_flare = FLARE_HALF * OMEGA0
    return {
        "omega0": OMEGA0,
        "v_recoverable_std_cms": v_std * 100,
        "v_recoverable_flare_cms": v_flare * 100,
        "pct_gain": (v_flare / v_std - 1) * 100,
        "extra_offset_mm": (FLARE_HALF - STD_HALF) * 1000,
    }


def fig_margin_of_stability():
    """MoS vs lateral perturbation velocity for standard vs flared base."""
    fig, ax = plt.subplots(figsize=(9, 5.2)); fig.patch.set_facecolor(BG); _style(ax)
    v = np.linspace(0, 40, 200)                 # cm/s lateral CoM velocity
    for half, col, name in [(STD_HALF, STONE, "Standard base (95 mm)"),
                            (FLARE_HALF, AMBER_D, "Flared base (174 mm)")]:
        mos = half * 100 - v / OMEGA0           # cm; MoS = b - v/omega0
        ax.plot(v, mos, color=col, lw=3, label=name)
        vx = half * OMEGA0 * 100                 # zero-crossing (cm/s)
        ax.scatter([vx], [0], color=col, zorder=5)
        ax.annotate(f"{vx:.0f} cm/s", (vx, 0), textcoords="offset points",
                    xytext=(6, 10), color=col, fontsize=10, fontweight="bold")
    ax.axhline(0, color=CORAL, lw=1.4, ls=(0, (5, 3)))
    ax.text(1, 0.6, "MoS = 0  → fall threshold", color=CORAL, fontsize=10, va="bottom")
    ax.fill_between(v, -6, 0, color=CORAL, alpha=0.06)
    ax.set_xlabel("Lateral center-of-mass velocity from a perturbation (cm/s)", fontsize=11, color=INK)
    ax.set_ylabel("Margin of stability (cm)", fontsize=11, color=INK)
    ax.set_xlim(0, 40); ax.set_ylim(-6, 10)
    ax.legend(frameon=False, fontsize=11, loc="upper right")
    ax.set_title("First-order model: the flared base tolerates a larger sudden movement before a fall",
                 color=INK, fontsize=12.5, fontweight="bold", loc="left")
    m = margin_model()
    ax.text(0, -5.0, f"Hof (2005) XcoM model, omega0={m['omega0']:.2f}/s, CoM height 1.0 m.\n"
            f"Illustrative marginal estimate of the outsole flare only — ignores stepping\n"
            f"and ankle strategy. A testable hypothesis, not a clinical claim.",
            fontsize=8.6, color=STONE, style="italic")
    fig.tight_layout(); fig.savefig(OUT/"fig4_margin_of_stability.png", dpi=150, facecolor=BG); plt.close(fig)


def fig_flare_tradeoff():
    """Benefit vs trip-cost of outsole flare -> an optimum that shrinks as gait
    variability rises. CONCEPTUAL trade-off (normalized units), not fitted data.

    Benefit(f) = stability margin gain, ~linear in flare half-width f (MoS model).
    Cost(f)    = trip risk, super-linear: a wider outsole encroaches on the
                 medio-lateral swing path; HD's increased step-width variability
                 [PMID 28851209] makes a catch happen at a smaller flare.
    Net(f) = Benefit - Cost has an interior optimum f* that moves LEFT with
    higher gait variability.
    """
    fig, ax = plt.subplots(figsize=(9, 5.2)); fig.patch.set_facecolor(BG); _style(ax)
    f = np.linspace(0, 60, 200)          # outsole flare per side (mm)
    benefit = 0.10 * f                    # normalized stability gain (linear)
    ax.plot(f, benefit, color=GREEN, lw=2.5, label="Stability benefit (~linear)")
    for var, col, lab in [(1.0, STONE, "typical variability"),
                          (1.9, CORAL, "high HD gait variability")]:
        cost = (var * 0.0016) * f**2       # trip cost, super-linear; steeper if variable
        net = benefit - cost
        ax.plot(f, cost, color=col, lw=1.8, ls=(0, (4, 3)), alpha=0.8)
        ax.plot(f, net, color=col, lw=3, label=f"Net benefit ({lab})")
        fstar = f[np.argmax(net)]
        ax.axvline(fstar, color=col, lw=1, ls=":", alpha=0.6)
        ax.annotate(f"optimum ~ {fstar:.0f} mm", (fstar, np.max(net)),
                    textcoords="offset points", xytext=(6, 6), color=col, fontsize=10, fontweight="bold")
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_xlabel("Outsole flare per side (mm)", fontsize=11, color=INK)
    ax.set_ylabel("Normalized benefit (stability gain - trip cost)", fontsize=11, color=INK)
    ax.set_xlim(0, 60); ax.set_ylim(-1.4, 3.2)
    ax.legend(frameon=True, facecolor=BG, edgecolor="none", fontsize=9.5, loc="upper right")
    ax.set_title("The flare has an optimum, and it shrinks as gait variability rises",
                 color=INK, fontsize=12.5, fontweight="bold", loc="left")
    ax.text(0, -1.28, "Conceptual trade-off, normalized units (not fitted). Predicts a patient-specific\noptimal flare: steadier gait tolerates a wider base; more variable HD gait needs a narrower one.",
            fontsize=8.6, color=STONE, style="italic")
    fig.tight_layout(); fig.savefig(OUT/"fig5_flare_tradeoff.png", dpi=150, facecolor=BG); plt.close(fig)


def fig_collab_pipeline():
    """A grounded moonshot: three stages, each using capabilities that already
    exist commercially/institutionally. The bet is assembling them, not inventing."""
    fig, ax = plt.subplots(figsize=(12, 6.2)); fig.patch.set_facecolor(BG); _style(ax)
    stages = [
        ("1. MEASURE", "Quantify each patient's\ngait variability\n(the fig-5 input)",
         "Enroll-HD wearable\ngait studies in HD\n(funded by CHDI);\nHSG clinical CRO"),
        ("2. TUNE + PRINT", "Set flare to that\npatient's optimum;\n3D-print a zoned\nparametric midsole",
         "Adidas 4D / Carbon DLS\nzoned midsoles;\nNew Balance + 3D Systems;\nMaterialise Phits\n(scan-to-print)"),
        ("3. VALIDATE", "Perturbation-platform\ntest vs a control shoe;\ntrip-risk + fall\noutcomes; IRB",
         "Movement-disorder\ngait lab + Enroll-HD\nHD cohort; pre-\nregistered protocol"),
    ]
    W, H, gap = 3.4, 4.9, 0.55
    x0 = 0.4
    for i, (title, what, who) in enumerate(stages):
        x = x0 + i * (W + gap)
        ax.add_patch(FancyBboxPatch((x, 0.7), W, H, boxstyle="round,pad=0.04,rounding_size=0.18",
                     facecolor="#ffffff", edgecolor=AMBER, lw=1.8))
        ax.text(x + W/2, 5.05, title, ha="center", fontsize=13, fontweight="bold", color=AMBER_D)
        ax.text(x + W/2, 4.15, what, ha="center", va="center", fontsize=9.8, color=INK, linespacing=1.35)
        # partner sub-panel
        ax.add_patch(FancyBboxPatch((x+0.2, 0.95), W-0.4, 2.05, boxstyle="round,pad=0.02,rounding_size=0.1",
                     facecolor=CREAM, edgecolor="none"))
        ax.text(x + W/2, 2.75, "Real partners with this capability", ha="center", fontsize=8,
                color=AMBER_D, fontweight="bold")
        ax.text(x + W/2, 1.85, who, ha="center", va="center", fontsize=8.6, color=STONE, linespacing=1.4)
        if i < 2:
            ax.add_patch(FancyArrowPatch((x+W+0.05, 3.1), (x+W+gap-0.05, 3.1), arrowstyle='-|>',
                         mutation_scale=20, color=AMBER_D, lw=2.2))
    ax.set_xlim(0, x0 + 3*(W+gap)); ax.set_ylim(0, 5.6)
    ax.set_title("A grounded moonshot: every capability already exists — the bet is connecting them",
                 color=INK, fontsize=12.5, fontweight="bold", loc="left", pad=12)
    ax.text(0.4, 0.2, "Illustrative collaboration map — not an endorsement or partnership. Named organizations are examples of existing capability.\nThe shoe is still an untested concept; step 3 must come before any claim.",
            fontsize=8.4, color=CORAL, style="italic", linespacing=1.3)
    fig.tight_layout(); fig.savefig(OUT/"fig6_collab_pipeline.png", dpi=150, facecolor=BG); plt.close(fig)


if __name__ == "__main__":
    fig_side_profile(); fig_recovery_base(); fig_sole_section(); fig_margin_of_stability(); fig_flare_tradeoff(); fig_collab_pipeline()
    m = margin_model()
    print(f"Model: recoverable lateral CoM velocity {m['v_recoverable_std_cms']:.1f} -> "
          f"{m['v_recoverable_flare_cms']:.1f} cm/s (+{m['pct_gain']:.0f}%), "
          f"+{m['extra_offset_mm']:.0f} mm offset/side")
    print("Wrote 3 concept renders to", OUT)
    for p in sorted(OUT.glob("*.png")):
        print("  ", p.name, p.stat().st_size, "bytes")
