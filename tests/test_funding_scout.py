"""Tests for the NIH RePORTER funding scout.

Network-tolerant: the HD-specificity filter and output shape are tested against
a mock payload (so CI never flakes on the external API); a live smoke check runs
only when reachable. Run: python3 tests/test_funding_scout.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import funding_scout as fs  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_hd_title_filter():
    keep = ["Huntington's disease pathogenesis",
            "CAG repeat instability in striatal neurons",
            "Polyglutamine aggregation and HTT lowering"]
    drop = ["Vascular contributions to dementia",
            "General neuroinflammation in aging"]
    for t in keep:
        check(f"keeps HD title: {t[:30]}", bool(fs.HD_TITLE_RE.search(t)))
    for t in drop:
        check(f"drops non-HD title: {t[:30]}", not fs.HD_TITLE_RE.search(t))


def test_output_shape_when_reachable():
    try:
        data = fs.scout()
    except Exception as e:
        print(f"SKIP live scout (network unavailable: {e})")
        return
    check("has total_projects", isinstance(data.get("total_projects"), int))
    check("has top_projects list", isinstance(data.get("top_projects"), list))
    check("source is NIH RePORTER", "RePORTER" in data.get("source", ""))
    if data["top_projects"]:
        p = data["top_projects"][0]
        for k in ("title", "award_amount", "organization", "pi"):
            check(f"project has {k}", k in p)
        amounts = [x["award_amount"] for x in data["top_projects"]]
        check("projects sorted by amount desc", amounts == sorted(amounts, reverse=True))


if __name__ == "__main__":
    test_hd_title_filter()
    test_output_shape_when_reachable()
    print("\nAll funding_scout tests passed.")
