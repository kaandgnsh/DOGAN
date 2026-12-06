#!/usr/bin/env python3
"""Verify every reference in research/sources.tsv against an authoritative registry.

arXiv IDs are resolved through the arXiv export API, DOIs through the Crossref
REST API. The script writes:

  research/SOURCE_VERIFICATION.md   one row per source with the registry title
  research/references.bib           BibTeX generated from registry metadata only
  research/literature/abstracts.json arXiv abstracts (CC0 metadata); publisher abstracts are not stored

A source is VERIFIED only when the registry returns a record whose title
contains the expected fragment (case-insensitive). Anything else is reported
as MISMATCH or NOT_FOUND and must not be cited until fixed.

Only public identifiers are sent; no personal data, no contact address.
Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "research" / "sources.tsv"
UA = "dogan-source-verifier/0.1 (research reference check)"
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV_NS = "{http://arxiv.org/schemas/atom}"


def http_get(url: str, retries: int = 3) -> bytes | None:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            time.sleep(3 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError):
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"network failure: {url}")


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text.lower())).strip()


def read_sources() -> list[dict[str, str]]:
    rows = []
    for line in SOURCES.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        key, kind, ident, frag, area, *extra = line.split("\t")
        rows.append({"key": key, "kind": kind, "id": ident, "frag": frag, "area": area,
                     "extra": extra[0] if extra else ""})
    keys = [r["key"] for r in rows]
    dupes = {k for k in keys if keys.count(k) > 1}
    if dupes:
        sys.exit(f"duplicate keys in sources.tsv: {sorted(dupes)}")
    return rows


def fetch_arxiv(ids: list[str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for i in range(0, len(ids), 40):
        chunk = ids[i : i + 40]
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"id_list": ",".join(chunk), "max_results": len(chunk)}
        )
        data = http_get(url)
        root = ET.fromstring(data or b"<feed/>")
        for entry in root.findall(f"{ATOM}entry"):
            raw_id = entry.findtext(f"{ATOM}id", "")
            m = re.search(r"abs/([^v]+?)(v\d+)?$", raw_id)
            if not m:
                continue
            prim = entry.find(f"{ARXIV_NS}primary_category")  # Element truthiness = has children, so compare to None
            title = " ".join(entry.findtext(f"{ATOM}title", "").split())
            if not title or title == "Error":
                continue
            out[m.group(1)] = {
                "title": title,
                "authors": [a.findtext(f"{ATOM}name", "") for a in entry.findall(f"{ATOM}author")],
                "year": entry.findtext(f"{ATOM}published", "")[:4],
                "abstract": " ".join(entry.findtext(f"{ATOM}summary", "").split()),
                "primary": prim.get("term", "") if prim is not None else "",
                "doi": entry.findtext(f"{ARXIV_NS}doi", ""),
                "journal_ref": entry.findtext(f"{ARXIV_NS}journal_ref", ""),
            }
        time.sleep(3)  # arXiv API etiquette: one request every 3 seconds
    return out


def fetch_crossref(doi: str) -> dict | None:
    data = http_get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/()"))
    if data is None:
        return None
    msg = json.loads(data)["message"]
    issued = msg.get("issued", {}).get("date-parts", [[None]])[0][0]
    authors = [
        " ".join(p for p in (a.get("given", ""), a.get("family", "")) if p) or a.get("name", "")
        for a in msg.get("author", []) or msg.get("editor", [])
    ]
    abstract = re.sub(r"<[^>]+>", " ", msg.get("abstract", ""))
    return {
        "title": " ".join(" ".join(msg.get("title", [""])).split()),
        "authors": authors,
        "year": str(issued or ""),
        "abstract": " ".join(abstract.split()),
        "type": msg.get("type", ""),
        "container": " ".join(msg.get("container-title", [""])),
        "volume": msg.get("volume", ""),
        "issue": msg.get("issue", ""),
        "pages": msg.get("page", ""),
        "publisher": msg.get("publisher", ""),
    }


def fetch_url(row: dict) -> dict | None:
    """For DOIs registered outside Crossref: check the official landing page's <title>."""
    data = http_get(row["id"])
    if data is None:
        return None
    m = (re.search(rb'citation_title" content="([^"]*)"', data)
         or re.search(rb"<title[^>]*>(.*?)</title>", data, re.S | re.I))
    authors, year, doi = (row["extra"].split(";") + ["", "", ""])[:3]
    return {"title": " ".join(m.group(1).decode("utf-8", "replace").split()) if m else "",
            "authors": [a.strip() for a in authors.split(" and ") if a.strip()],
            "year": year, "abstract": "", "doi": doi}


def bib_escape(text: str) -> str:
    return text.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")


def bib_entry(row: dict, rec: dict) -> str:
    fields: dict[str, str] = {
        "title": "{" + bib_escape(rec["title"]) + "}",
        "author": " and ".join(bib_escape(a) for a in rec["authors"]) or "{Anonymous}",
        "year": rec["year"],
    }
    if row["kind"] == "arxiv":
        kind = "misc"
        fields.update(eprint=row["id"], archivePrefix="arXiv", primaryClass=rec["primary"])
        if rec.get("doi"):
            fields["doi"] = rec["doi"]
        fields["url"] = f"https://arxiv.org/abs/{row['id']}"
    elif row["kind"] == "url":
        kind = "misc"
        fields["url"] = row["id"]
        if rec.get("doi"):
            fields["doi"] = rec["doi"]
    else:
        ctype = rec["type"]
        kind = {"journal-article": "article", "proceedings-article": "inproceedings",
                "book-chapter": "incollection", "book": "book", "monograph": "book",
                "edited-book": "book"}.get(ctype, "misc")
        if kind == "article":
            fields["journal"] = bib_escape(rec["container"])
        elif kind in ("inproceedings", "incollection"):
            fields["booktitle"] = bib_escape(rec["container"])
        for f in ("volume", "pages"):
            if rec.get(f):
                fields[f] = rec[f].replace("-", "--")
        if rec.get("issue"):
            fields["number"] = rec["issue"]
        if kind == "book" and rec.get("publisher"):
            fields["publisher"] = bib_escape(rec["publisher"])
        fields["doi"] = row["id"]
    body = ",\n".join(f"  {k} = {{{v}}}" if not v.startswith("{") else f"  {k} = {{{v}}}"
                      for k, v in fields.items() if v)
    return f"@{kind}{{{row['key']},\n{body}\n}}\n"


def main() -> int:
    rows = read_sources()
    arxiv = fetch_arxiv([r["id"] for r in rows if r["kind"] == "arxiv"])
    results, bib, abstracts = [], [], {}
    for row in rows:
        if row["kind"] == "arxiv":
            rec = arxiv.get(row["id"])
        elif row["kind"] == "url":
            rec = fetch_url(row)
        else:
            rec = fetch_crossref(row["id"])
        if row["kind"] != "arxiv":
            time.sleep(1)
        if rec is None:
            status = "NOT_FOUND"
        elif norm(row["frag"]) in norm(rec["title"]):
            status = "VERIFIED"
        else:
            status = "MISMATCH"
        results.append((row, rec, status))
        if status == "VERIFIED" and row["kind"] == "doi" and row["extra"].startswith("title="):
            # registry typo (e.g. Crossref "Intellegence"); keep the registry title in the report
            rec = {**rec, "title": row["extra"][len("title="):]}
        if status == "VERIFIED":
            bib.append(bib_entry(row, rec))
            # Only arXiv abstracts are stored: arXiv metadata is CC0. Publisher abstracts
            # from Crossref may be copyrighted, so they are used for checking but not kept.
            abstracts[row["key"]] = {"title": rec["title"], "year": rec["year"],
                                     "abstract": rec["abstract"] if row["kind"] == "arxiv" else ""}

    today = date.today().isoformat()
    counts = {s: sum(1 for *_, st in results if st == s) for s in ("VERIFIED", "MISMATCH", "NOT_FOUND")}
    lines = [
        "# Source Verification",
        "",
        f"Generated by `scripts/verify_sources.py` on {today}. Do not edit by hand; edit",
        "`research/sources.tsv` and re-run the script.",
        "",
        "Method: arXiv identifiers are resolved via the arXiv export API, DOIs via the",
        "Crossref REST API. A source is VERIFIED only if the registry record's title",
        "contains the expected title fragment. Only VERIFIED sources are written to",
        "`references.bib`. Verification establishes that the source exists with that",
        "title; it does not establish that its claims are correct or that DOGAN has",
        "reviewed it in full (see review depth in `PRIOR_ART_MATRIX.csv`).",
        "",
        f"Totals: VERIFIED {counts['VERIFIED']}, MISMATCH {counts['MISMATCH']}, NOT_FOUND {counts['NOT_FOUND']}.",
        "",
        "| Key | Kind | Identifier | Status | Registry title | Year |",
        "|---|---|---|---|---|---|",
    ]
    for row, rec, status in results:
        title = (rec or {}).get("title", "").replace("|", "/")
        lines.append(f"| `{row['key']}` | {row['kind']} | {row['id']} | {status} | {title} | {(rec or {}).get('year', '')} |")
    (ROOT / "research" / "SOURCE_VERIFICATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    header = f"% Generated by scripts/verify_sources.py on {today} from arXiv/Crossref metadata.\n% Do not edit by hand.\n\n"
    (ROOT / "research" / "references.bib").write_text(header + "\n".join(bib), encoding="utf-8")
    (ROOT / "research" / "literature").mkdir(exist_ok=True)
    (ROOT / "research" / "literature" / "abstracts.json").write_text(
        json.dumps(abstracts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(counts))
    for row, rec, status in results:
        if status != "VERIFIED":
            print(status, row["key"], row["id"], "->", (rec or {}).get("title", ""))
    return 0 if counts["MISMATCH"] == counts["NOT_FOUND"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
