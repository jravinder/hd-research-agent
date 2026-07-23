"""One-page collaboration brief (PDF) for Experiment #11 chorea stability footwear.

A hand-outable research-collaboration invitation, grounded in the published work.
NOT a product sheet: it invites experts to test/build a falsifiable concept.
Output: media/experiment-11/collaboration-brief-chorea-footwear.pdf

Run: python3 src/design/collaboration_brief.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "media" / "experiment-11" / "collaboration-brief-chorea-footwear.pdf"
FIG6 = ROOT / "media" / "experiment-11" / "fig6_collab_pipeline.png"

BG = "#fdf9e9"; INK = "#1c1c13"; AMBER = "#f59e0b"; AMBER_D = "#92400e"
STONE = "#57534e"; CORAL = "#e11d48"; CREAM = "#f1ead2"


def build():
    fig = plt.figure(figsize=(8.5, 11)); fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)

    def T(x, y, s, size=10, color=INK, weight="normal", style="normal", ha="left", wrap=False):
        ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, style=style,
                ha=ha, va="top", wrap=wrap, family="DejaVu Sans")

    # Header band
    ax.add_patch(plt.Rectangle((0, 0.93), 1, 0.07, color=AMBER_D, transform=ax.transAxes))
    T(0.06, 0.975, "HD Research Hub", 15, "#fff", "bold")
    T(0.06, 0.952, "Collaboration invitation — Experiment #11", 10.5, "#fde68a")
    T(0.94, 0.972, "hd-research-agent.vercel.app/experiment-11.html", 8, "#fde68a", ha="right")

    # Title
    T(0.06, 0.905, "A footwear concept for chorea-related instability in", 16, INK, "bold")
    T(0.06, 0.878, "Huntington's disease — help turn a hypothesis into a test", 16, INK, "bold")
    T(0.06, 0.850, "A research-collaboration invitation. Not a product, not a device, not for wear.",
      9.5, CORAL, style="italic")

    # The problem
    y = 0.815
    T(0.06, y, "THE PROBLEM", 10, AMBER_D, "bold")
    T(0.06, y-0.022,
      "Falls dominate quality of life in HD and strongly predict nursing-home placement; ~60% of\n"
      "people with HD are recurrent fallers [PMID 30482318]. Chorea (sudden involuntary movement)\n"
      "demands reactive balance. Off-the-shelf stability shoes target general elderly balance; none\n"
      "target the chorea-specific problem. People with HD already widen their stance to compensate\n"
      "[PMID 28851209] — so a shoe that safely extends the base works with that strategy.", 9.3, STONE)

    # The falsifiable claim (highlight)
    y = 0.700
    ax.add_patch(plt.Rectangle((0.05, y-0.085), 0.90, 0.085, facecolor=CREAM, edgecolor=AMBER, lw=1.2))
    T(0.07, y-0.010, "THE FALSIFIABLE CLAIM (computed, not asserted)", 10, AMBER_D, "bold")
    T(0.07, y-0.032,
      "Hof's margin-of-stability model [PMID 15519333]: a flared outsole raises the max recoverable\n"
      "lateral perturbation velocity ~15 -> 27 cm/s (+83%, upper bound). A trip-risk trade-off gives\n"
      "a PATIENT-SPECIFIC optimal flare that shrinks as gait variability rises (~31mm -> ~17mm).", 9.3, INK)

    # The ask
    y = 0.598
    T(0.06, y, "WHAT WE'RE ASKING", 10, AMBER_D, "bold")
    asks = [
        ("Biomechanics / gait labs", "run the perturbation test; try to break the +83%"),
        ("Footwear R&D / 3D-print", "the zoned parametric midsole is buildable today"),
        ("HD researchers / clinicians", "worth a pilot? Enroll-HD/CHDI already measure HD gait"),
        ("People with lived experience", "tell us what helps or hinders balance day to day"),
    ]
    yy = y - 0.026
    for who, what in asks:
        T(0.07, yy, "•  " + who, 9.4, INK, "bold")
        T(0.45, yy, what, 9.1, STONE)
        yy -= 0.026

    # Pipeline figure inset
    if FIG6.exists():
        img = mpimg.imread(str(FIG6))
        iax = fig.add_axes([0.06, 0.235, 0.88, 0.20]); iax.axis("off")
        iax.imshow(img)
    T(0.06, 0.470, "HOW IT COULD BE BUILT — every capability already exists (examples, not endorsements)",
      10, AMBER_D, "bold")

    # Reach out
    y = 0.205
    T(0.06, y, "REACH OUT", 10, AMBER_D, "bold")
    T(0.07, y-0.022, "•  GitHub Discussions:  github.com/jravinder/hd-research-agent/discussions", 9.4, INK)
    T(0.07, y-0.044, "•  LinkedIn:  linkedin.com/in/jravinder", 9.4, INK)

    # Footer disclaimer
    ax.add_patch(plt.Rectangle((0, 0), 1, 0.075, facecolor=CREAM, edgecolor="none"))
    T(0.06, 0.062,
      "This is an AI-assisted design study for education and expert critique, and a research-collaboration\n"
      "invitation — NOT a medical device, product, partnership, or solicitation to buy or wear anything. The\n"
      "concept is unbuilt and untested; no claim holds until a pre-registered validation trial runs. We are data\n"
      "scientists, not doctors. For HD care, contact HDSA (hdsa.org) or your clinician.", 7.6, STONE, style="italic")

    fig.savefig(OUT, facecolor=BG); plt.close(fig)
    print("Wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    build()
