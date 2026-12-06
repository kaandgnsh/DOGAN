"""The paper may cite only verified sources and only claims marked supported."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_paper_cites_only_verified_sources_and_supported_claims():
    tex = (ROOT / "paper" / "main.tex").read_text()
    bib = (ROOT / "research" / "references.bib").read_text()
    keys = {k.strip() for g in re.findall(r"\\citep?\{([^}]*)\}", tex) for k in g.split(",")}
    assert keys and all("{" + k + "," in bib for k in keys), sorted(
        k for k in keys if "{" + k + "," not in bib)
    claims_md = (ROOT / "paper" / "CLAIMS.md").read_text()
    claims = {m[1]: (m[2].strip(), m[3].strip()) for m in re.finditer(
        r"^\| (CL-\d+) \| [^|]+\| ([^|]+)\|([^|]+)\|", claims_md, re.M,
    )}
    used = set(re.findall(r"\\claim\{(CL-\d+)\}", tex))
    assert used, "no claim markers found"
    bad = sorted(c for c in used if c not in claims or claims[c][0] not in ("supported", "partial"))
    assert not bad, f"paper uses unsupported claims: {bad}"
    registry = (ROOT / "EXPERIMENT_REGISTRY.md").read_text()
    pattern = r"EXP-\d+[a-z]*(?:/[a-z]+)?|SIM-\d+"
    registered = set(re.findall(rf"^\| ({pattern}) \|", registry, re.M))
    unlinked = sorted(c for c in used if not set(re.findall(pattern, claims[c][1])) & registered)
    assert not unlinked, f"paper claims without a registered experiment: {unlinked}"


def test_readme_pilot_findings_link_to_registered_experiments():
    registry = (ROOT / "EXPERIMENT_REGISTRY.md").read_text()
    registered = set(re.findall(r"^\| (EXP-\d+[a-z]*) \|", registry, re.M))
    for filename, heading in (("README.md", "Pilot findings"), ("README.tr.md", "Pilot bulguları")):
        readme = (ROOT / filename).read_text()
        findings = readme.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]
        for finding in findings.strip().split("\n- "):
            links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", finding)
            assert links, f"{filename}: missing evidence link in {finding}"
            for label, path in links:
                ids = re.findall(r"\bEXP-\d+[a-z]*\b", label)
                assert ids and set(ids) <= registered, f"{filename}: unknown experiment {label}"
                assert (ROOT / path).is_file(), f"{filename}: missing evidence file {path}"


def test_paper_has_no_placeholders():
    tex = (ROOT / "paper" / "main.tex").read_text()
    body = tex.split(r"\begin{document}", 1)[1]
    assert r"\PLACEHOLDER{" not in body, "paper still contains placeholders"
