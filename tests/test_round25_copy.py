"""Public disclosure and paper-list claim regressions for Round 25."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_image_screening_disclosed_by_upload_and_policy():
    chat = (ROOT / "chat.html").read_text()
    privacy = (ROOT / "privacy.html").read_text()
    assert 'aria-describedby="image-privacy-note"' in chat
    assert "Images go to Google's hosted model for screening before analysis" in chat
    # Own list item, clear of the line #416 rewrites.
    assert "Every uploaded image is sent to Google's Gemini API for screening" in privacy


def test_paper_heading_does_not_claim_relevance_order_is_latest():
    generated = (ROOT / "src/build_site.py").read_text()
    published = (ROOT / "index.html").read_text()
    for page in (generated, published):
        assert "Selected Research Papers" in page
        assert "From PubMed" in page
        assert "Latest Research Papers" not in page
        assert "Fresh from PubMed" not in page


if __name__ == "__main__":
    test_image_screening_disclosed_by_upload_and_policy()
    test_paper_heading_does_not_claim_relevance_order_is_latest()
    print("All round25 copy tests passed.")
