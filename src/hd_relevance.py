"""One rule for "is this an HD paper?", shared by every scout and every reader.

A paper counts only when its title or abstract names Huntington's disease or
huntingtin. Bare acronyms are not enough: HTT is also "Hierarchical Temporal
Transformer", and CAG repeats occur in ATXN2, SCA and other diseases.
"""
import re

_HD = re.compile(r"huntington|huntingtin", re.IGNORECASE)


def is_hd_paper(title, abstract=""):
    return bool(_HD.search(f"{title or ''} {abstract or ''}"))
