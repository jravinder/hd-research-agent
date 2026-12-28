#!/usr/bin/env python3
"""Accuracy audit: draw a random sample of the site's statements and score the checks.

The method, in the order it runs:

  frame     read every public page at one fixed commit and list its statements
  sample    shuffle each type with a published seed and take statements in that order
  verify    re-download every source and confirm the quoted evidence is really there
  report    print the percentages from the saved verdicts

The verdicts are a reader's judgement and live in data/accuracy_audit_NNN.json.
Everything around them is mechanical, so anyone can redraw the same sample, read
the same sources and disagree. Only the standard library is needed.

  python3 scripts/accuracy_audit.py frame  --rev <commit>
  python3 scripts/accuracy_audit.py sample --rev <commit> --seed <seed> --per-type 50
  python3 scripts/accuracy_audit.py verify --run 1
  python3 scripts/accuracy_audit.py report --run 1
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import random
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

# ---------------------------------------------------------------- the frame

TYPES = ("registry", "literature", "records", "synthesis")

# Pages with no research statements on them: legal text, redirects, error page.
# chat.html is a live model, so it needs its own kind of test.
# accuracy.html reports on the audit and would otherwise audit itself.
SKIP_PAGES = {"404.html", "privacy.html", "terms.html", "studio.html", "workspace.html",
              "chat.html", "accuracy.html"}

VOID = {"br", "img", "input", "meta", "link", "hr", "source", "col", "area", "base", "wbr", "embed"}
DROP_TAGS = {"script", "style", "nav", "footer", "noscript", "head", "svg", "button", "select",
             "option", "label", "pre", "form"}
DROP_CLASSES = {"material-symbols-outlined", "ext", "rung", "newdot", "sr-only"}
BLOCK = {"p", "li", "td", "th", "div", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article",
         "main", "header", "body", "html", "ul", "ol", "table", "tr", "tbody", "thead", "details",
         "summary", "blockquote", "figure", "figcaption", "dl", "dt", "dd", "aside", "document"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5"}
CARD = {"article", "section", "tr"}
MIN_WORDS = 6


class Node:
    __slots__ = ("tag", "attrs", "kids", "parent")

    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.kids, self.parent = tag, attrs, [], parent

    @property
    def classes(self):
        return set((self.attrs.get("class") or "").split())


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("document", {}, None)

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.cur)
        self.cur.kids.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, dict(attrs), self.cur))

    def handle_endtag(self, tag):
        node = self.cur
        while node and node.tag != tag:
            node = node.parent
        if node and node.parent:
            self.cur = node.parent

    def handle_data(self, data):
        self.cur.kids.append(data)


def _dropped(node):
    return node.tag in DROP_TAGS or bool(node.classes & DROP_CLASSES)


def _inline(node, links):
    """Text belonging to this block itself, without nested blocks."""
    out = []
    for kid in node.kids:
        if isinstance(kid, str):
            out.append(kid)
        elif kid.tag == "br":
            out.append(" ")
        elif kid.tag in BLOCK or _dropped(kid):
            continue
        else:
            text = _inline(kid, links)
            # Labels set as separate spans read as separate phrases on the page.
            if kid.classes & {"rg-k", "rg-v", "t-head", "note-h", "route-h"}:
                text = f" {text.strip()}: "
            elif kid.tag in {"time", "span", "strong", "b", "i", "small"}:
                text = f" {text} "
            if "src" in kid.classes and kid.tag == "a" and not re.fullmatch(r"\s*(?:\d+|NCT\d+)\s*", text):
                text = ""  # the visible name of a source, not part of the statement
            if kid.tag == "a" and str(kid.attrs.get("href", "")).startswith("http"):
                links.append(kid.attrs["href"])
            out.append(text)
    return "".join(out)


def _all_links(node, found):
    for kid in node.kids:
        if isinstance(kid, Node):
            if kid.tag in {"nav", "footer"}:
                continue
            if kid.tag == "a" and kid.attrs.get("href"):
                found.append(kid.attrs["href"])
            _all_links(kid, found)
    return found


ABBREV = re.compile(r"\b(?:vs|e\.g|i\.e|et al|Dr|Prof|St|No|approx|Fig|Inc|Ltd)\.$")


def sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s+([.,;:)])", r"\1", re.sub(r"\(\s+", "(", text))
    parts, start = [], 0
    for match in re.finditer(r"[.!?][\"')\]]?\s+(?=[A-Z0-9\"'(\[])", text):
        chunk = text[start:match.end()].strip()
        if ABBREV.search(chunk):
            continue
        parts.append(chunk)
        start = match.end()
    parts.append(text[start:].strip())
    return [p for p in parts if p]


def is_source(url):
    return url.startswith("http") and not re.search(
        r"hdresearch\.xyz|github\.com/jravinder|linkedin|translate\.google|twitter|x\.com/", url)


# Text the site quotes from someone else: paper and trial titles, abstracts, news
# headlines, social posts. Copying a title correctly is not a claim of ours, and
# counting hundreds of them would only flatter the result.
QUOTED_IDS = {"index.html": {"news", "papers", "trials", "live-activity"}}
QUOTED_CLASSES = {"programmes.html": {"social"}}


def is_quoted(page, node):
    if node.attrs.get("id") in QUOTED_IDS.get(page, set()):
        return True
    if node.classes & QUOTED_CLASSES.get(page, set()):
        return True
    if node.tag != "li":
        return False
    if page == "hypotheses.html":  # rows listing registry trial titles
        return any(isinstance(k, Node) and "muted" in k.classes for k in node.kids)
    if page == "claims.html":  # paper and trial titles in the claim tree
        return any(re.search(r"pubmed|clinicaltrials\.gov", u) for u in _all_links(node, []))
    return False

R_REGISTRY = re.compile(
    r"\bNCT\d{8}\b|\bphase\s*(?:[1-4]|I{1,3}|IV)|\brecruit|\benrol|\bFDA\b|\bEMA\b|\bMHRA\b|\bapproved\b|"
    r"\bapproval\b|\bIND\b|\bBLA\b|\bfast track\b|\borphan drug\b|\bregist(?:ry|ered)|clinical trials?\b|"
    r"\bacquired\b|\bfirst patients?\b|\bdosed\b|\bdiscontinued\b", re.I)
R_LITERATURE = re.compile(r"\bPMID\b|\bPMC\d|\bdoi\b|pubmed\.ncbi", re.I)
R_RECORDS = re.compile(
    r"\b(?:\d[\d,]*|all|one|two|three|four|five|six|seven|eight|nine|ten|twelve)\s+(?:of\s+\d+\s+)?"
    r"(?:\w+\s+){0,3}(?:papers|abstracts|records|passages|experiments|hypotheses|chunks|characters|analyses|"
    r"searches|catalog rows|agents|ideas|candidates|tools)\b|\bJSON\b|\bOllama\b|\bGemma\b|\bLlama\b|\bQwen\b|"
    r"\b(?:the|this) (?:script|corpus|run|probe|saved)\b|\bAPI\b|\bPubMed\b|\brefresh", re.I)


def classify(page, node_classes, in_support, text, links):
    """One fixed rule per type, applied in this order. The reader never moves a statement."""
    if "badges" in node_classes:
        return "registry"
    if page in {"programmes.html", "claims.html"}:
        return "registry"
    if "note" in node_classes and page == "hypotheses.html":
        return "synthesis"  # the model's written verdict on counter-evidence
    if "route-line" in node_classes:
        return "synthesis"  # labelled on the page as our own reading
    if R_LITERATURE.search(text) or any("pubmed" in u or "pmc.ncbi" in u or "doi.org" in u for u in links):
        return "literature"
    if R_REGISTRY.search(text):
        return "registry"
    if R_RECORDS.search(text):
        return "records"
    if in_support:
        return "literature"  # offered on the page as evidence for or against an idea
    return "synthesis"


def page_statements(page, source):
    tree = Tree()
    tree.feed(source)
    rows, heads = [], {}

    def walk(node, card, support):
        if _dropped(node) or is_quoted(page, node):
            return
        if node.tag in CARD:
            card = node
        if "ev-list" in node.classes:
            support = True
        if node.tag in BLOCK:
            links = []
            text = _inline(node, links)
            if node.tag in HEADINGS:
                level = int(node.tag[1])
                heads[level] = re.sub(r"\s+", " ", text).strip()
                for deeper in [k for k in heads if k > level]:
                    del heads[deeper]
            context = " / ".join(v for _, v in sorted(heads.items()) if v)
            near = [u for u in dict.fromkeys(links) if is_source(u)]
            around = [u for u in dict.fromkeys(_all_links(card, [])) if is_source(u)] if card else []
            pieces = sentences(text)
            if "badges" in node.classes:
                # A drug idea's trial badge is a registry claim about that drug.
                badge = [re.sub(r"\s+", " ", _inline(k, [])) for k in node.kids
                         if isinstance(k, Node) and "trial" in _inline(k, []).lower()]
                pieces = [f"{heads.get(3, '')}: {b.strip()}" for b in badge]
            if node.tag in HEADINGS:
                pieces = []  # titles name a thing; the sentences under them make the claims
            for piece in pieces:
                if "badges" not in node.classes and len(re.findall(r"[A-Za-z]{2,}", piece)) < MIN_WORDS:
                    continue
                rows.append({
                    "page": page, "context": context, "text": piece,
                    "type": classify(page, node.classes, support, piece, links),
                    "card": (card.attrs.get("id") or "") if card else "",
                    "links_beside": near, "links_in_card": [u for u in around if u not in near][:12],
                })
        for kid in node.kids:
            if isinstance(kid, Node):
                walk(kid, card, support)

    walk(tree.root, None, False)
    return rows


def git_show(rev, path):
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout


def build_frame(rev):
    listing = subprocess.run(["git", "ls-tree", "--name-only", rev], cwd=ROOT, check=True,
                             capture_output=True, text=True).stdout.split()
    pages = sorted(p for p in listing if p.endswith(".html") and p not in SKIP_PAGES)
    seen, frame = set(), []
    for page in pages:
        for row in page_statements(page, git_show(rev, page)):
            key = re.sub(r"\W+", " ", row["text"].lower()).strip()
            if key in seen:
                continue
            seen.add(key)
            row["id"] = hashlib.sha256(f"{page}|{key}".encode()).hexdigest()[:10]
            frame.append(row)
    return frame


def draw_order(frame, seed):
    """Every statement, shuffled within its type. The reader works down each list."""
    order = {}
    for kind in TYPES:
        rows = sorted((r for r in frame if r["type"] == kind), key=lambda r: r["id"])
        random.Random(f"{seed}:{kind}").shuffle(rows)
        order[kind] = rows
    return order


# ---------------------------------------------------------------- the results

SKIPS = ("not_a_claim", "judgement", "repeat")
CITED = ("supported", "partly", "not_supported", "no_source")
TRUTH = ("accurate", "partly", "inaccurate", "undetermined")


def run_path(run):
    return ROOT / "data" / f"accuracy_audit_{int(run):03d}.json"


def load_run(run):
    return json.loads(run_path(run).read_text())


def wilson(hits, total, z=1.96):
    """95 percent range for a proportion. Holds up for small samples and near 0 or 100."""
    if not total:
        return 0.0, 0.0
    p = hits / total
    mid = p + z * z / (2 * total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    base = 1 + z * z / total
    return max(0.0, (mid - half) / base), min(1.0, (mid + half) / base)


def tally(audit):
    """Counts per type, and a whole-site figure weighted by how common each type is."""
    out = {}
    for kind in TYPES:
        rows = [r for r in audit["statements"] if r["type"] == kind]
        kept = [r for r in rows if not r.get("skip")]
        share = len(kept) / len(rows) if rows else 0
        out[kind] = {
            "frame": audit["frame"]["by_type"][kind], "read": len(rows), "checked": len(kept),
            "skipped": Counter(r["skip"] for r in rows if r.get("skip")),
            # skipped lines are not claims, so the frame shrinks by the same share
            "claims_estimated": audit["frame"]["by_type"][kind] * share,
            "cited": Counter(r["cited"] for r in kept), "truth": Counter(r["truth"] for r in kept),
        }
    return out


def overall(tallies, question, answer):
    weight = sum(t["claims_estimated"] for t in tallies.values())
    share, var = 0.0, 0.0
    for t in tallies.values():
        if not t["checked"]:
            continue
        w, p = t["claims_estimated"] / weight, t[question][answer] / t["checked"]
        share += w * p
        var += w * w * p * (1 - p) / t["checked"]
    half = 1.96 * math.sqrt(var)
    return share, max(0.0, share - half), min(1.0, share + half)


def problems(audit):
    """Everything that would make the saved run untrustworthy."""
    found = []
    frame = build_frame(audit["revision"])
    order = draw_order(frame, audit["seed"])
    if len(frame) != audit["frame"]["total"]:
        found.append(f"frame has {len(frame)} statements, the run recorded {audit['frame']['total']}")
    for kind in TYPES:
        rows = [r for r in audit["statements"] if r["type"] == kind]
        expected = [r["id"] for r in order[kind][:len(rows)]]
        if [r["id"] for r in rows] != expected:
            found.append(f"{kind}: statements are not the first {len(rows)} of the seeded order")
        if sum(1 for r in rows if not r.get("skip")) != audit["per_type"]:
            found.append(f"{kind}: checked count is not {audit['per_type']}")
        texts = {r["id"]: r["text"] for r in order[kind]}
        found += [f"{r['id']}: text differs from the page" for r in rows if texts.get(r["id"]) != r["text"]]
    for r in audit["statements"]:
        if r.get("skip"):
            if r["skip"] not in SKIPS:
                found.append(f"{r['id']}: unknown skip reason {r['skip']}")
            continue
        if r.get("cited") not in CITED or r.get("truth") not in TRUTH:
            found.append(f"{r['id']}: verdict missing or not one of the allowed words")
        if not r.get("note"):
            found.append(f"{r['id']}: no reason given")
        # A verdict on a cited source has to name the source that was read. Only the two
        # verdicts that say the source carries the statement need a quote out of it: you
        # cannot quote the absence of something, and a statement with no citation at all
        # was judged on published knowledge, which the note has to carry instead.
        if r.get("cited") != "no_source" and not r.get("evidence"):
            found.append(f"{r['id']}: a source was read but none is named")
        if r.get("cited") in ("supported", "partly") and not any(
                item.get("quote") for item in r.get("evidence", [])):
            found.append(f"{r['id']}: passed without a quote")
    return found


# ---------------------------------------------------------------- the sources

AGENT = "accuracy-audit/1.0 (research page checker)"


def fetch(url, tries=4, raw=False):
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(request, timeout=40) as reply:
                body = reply.read()
                return body if raw else body.decode("utf-8", "replace")
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def pdf_text(url):
    """A PDF source, read through pdftotext (poppler). Several sources here are letters as PDFs."""
    with tempfile.TemporaryDirectory() as folder:
        name = Path(folder) / "source.pdf"
        name.write_bytes(fetch(url, raw=True))
        done = subprocess.run(["pdftotext", str(name), "-"], capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(f"pdftotext failed: {done.stderr.strip()[:120]}")
        return done.stdout


def source_text(url, rev):
    """Plain text of a source: a repository file, a PubMed or PMC record, a trial, or a page."""
    if url.lower().endswith(".pdf"):
        return pdf_text(url)
    if url.startswith("repo:"):
        return git_show(rev, url[5:])
    pubmed = re.search(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)", url)
    if pubmed:
        return fetch("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed"
                     f"&id={pubmed[1]}&rettype=abstract&retmode=text")
    pmc = re.search(r"/PMC(\d+)", url)
    if pmc:
        body = fetch("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc"
                     f"&id={pmc[1]}&rettype=xml")
        return html.unescape(re.sub(r"<[^>]+>", " ", body))
    trial = re.search(r"clinicaltrials\.gov/study/(NCT\d{8})", url)
    if trial:
        return fetch(f"https://clinicaltrials.gov/api/v2/studies/{trial[1]}?format=json")
    body = fetch(url)
    body = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", body)
    return html.unescape(re.sub(r"<[^>]+>", " ", body))


def squash(text):
    return re.sub(r"[\W_]+", " ", text.lower()).strip()


def verify(audit):
    cache, missing, unreachable = {}, [], []
    for row in audit["statements"]:
        for item in row.get("evidence", []):
            url = item["url"]
            if url not in cache:
                try:
                    cache[url] = squash(source_text(url, audit["revision"]))
                except Exception as error:
                    cache[url] = None
                    unreachable.append((url, str(error)))
                time.sleep(0.4 if "ncbi" in url else 0.05)
            if cache[url] is None:
                continue
            # "..." in a quote marks words left out
            if not all(squash(part) in cache[url] for part in item["quote"].split("...") if squash(part)):
                missing.append((row["id"], url, item["quote"]))
    return cache, missing, unreachable


# ---------------------------------------------------------------- command line

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("frame", "sample"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--rev", required=True)
        if name == "sample":
            cmd.add_argument("--seed", help="defaults to the audited commit's full hash")
            cmd.add_argument("--per-type", type=int, default=50)
            cmd.add_argument("--out", type=Path)
    for name in ("verify", "report"):
        sub.add_parser(name).add_argument("--run", type=int, required=True)
    args = parser.parse_args(argv)

    if args.command in ("frame", "sample"):
        rev = subprocess.run(["git", "rev-parse", args.rev], cwd=ROOT, check=True,
                             capture_output=True, text=True).stdout.strip()
        frame = build_frame(rev)
        counts = Counter(r["type"] for r in frame)
        print(f"{len(frame)} statements at {rev[:7]}: " + ", ".join(f"{k} {counts[k]}" for k in TYPES))
        if args.command == "sample":
            seed = args.seed or rev
            order = draw_order(frame, seed)
            # Extra lines are drawn because some will turn out not to be claims.
            rows = [r for kind in TYPES for r in order[kind][:args.per_type * 3]]
            audit = {"revision": rev, "seed": seed, "per_type": args.per_type,
                     "frame": {"total": len(frame), "by_type": {k: counts[k] for k in TYPES}},
                     "statements": rows}
            text = json.dumps(audit, indent=1, ensure_ascii=False) + "\n"
            args.out.write_text(text) if args.out else print(text)
        return 0

    audit = load_run(args.run)
    if args.command == "verify":
        bad = problems(audit)
        cache, missing, unreachable = verify(audit)
        for line in bad:
            print("PROBLEM", line)
        for row, url, quote in missing:
            print(f"QUOTE NOT FOUND {row} {url}\n   {quote}")
        for url, error in unreachable:
            print(f"UNREACHABLE {url} ({error})")
        print(f"{sum(v is not None for v in cache.values())} sources re-read, {len(missing)} quotes "
              f"missing, {len(unreachable)} sources unreachable, {len(bad)} problems")
        return 1 if bad or missing else 0

    tallies = tally(audit)
    for question, best in (("cited", "supported"), ("truth", "accurate")):
        print(f"\n{question}: share {best}")
        for kind, t in tallies.items():
            low, high = wilson(t[question][best], t["checked"])
            print(f"  {kind:11} {t[question][best]:3}/{t['checked']}  {t[question][best] / t['checked']:.0%}"
                  f"  (range {low:.0%} to {high:.0%})  {dict(t[question])}")
        share, low, high = overall(tallies, question, best)
        print(f"  whole site, weighted  {share:.0%}  (range {low:.0%} to {high:.0%})")
    print("\ncited: share supported, counting only statements that cite a source")
    for kind, t in tallies.items():
        sourced = t["checked"] - t["cited"]["no_source"]
        low, high = wilson(t["cited"]["supported"], sourced)
        print(f"  {kind:11} {t['cited']['supported']:3}/{sourced}  "
              f"{(t['cited']['supported'] / sourced if sourced else 0):.0%}"
              f"  (range {low:.0%} to {high:.0%})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
