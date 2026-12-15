"""Ordinary maintainer checks for the exact G1 foundation; no dependencies."""
import json
import os
import posixpath
import re
import subprocess
from pathlib import Path

BASE = "9199779453e6c7cd5685c383fea92f89fa4ceea4"
FOUNDATION = {
    "CATALOG.md": "003859191bfef124dc3bc261a6ba397a7d987e21",
    "CONSTITUTION.md": "af5c93045e1bb5c1d4ea951124431534bd07cf41",
    "LICENSE.md": "ab91f6ddb5fceb3a51a4b5a6a03a89510b7ea096",
    "NOTICE.md": "423449e3873f4e4998d314bd0474ade3b82dc46f",
    "README.md": "02117eb732377f41298f7a19502aacf3d028c1a4",
    "RIGHTS-POLICY.md": "e490540748b22849bafde4bb2d663803f4ff4b05",
    "standards/CLASSIFICATION.md": "ed27cd7b690df49aa0f216d10f8cc2c4dc6633e1",
    "standards/COMPOSITION.md": "4492f1c6853f7b9126d7c00e1ef281f0a4661935",
    "standards/CONTRIBUTION-MAINTENANCE.md": "eb49031b6f5d20606a71856e4e7135845f3fdd2e",
    "standards/DISCOVERY.md": "8a2267ce7ac71ce1974a042e158d31af9b3bdb1d",
    "standards/INDIVIDUAL-PROMPT.md": "91b6e401f9815b504387a13a59a15e0eda6cca89",
    "standards/QUALITY-EVIDENCE.md": "82973e46c88f713216b48a2e6576c36242719017",
    "standards/VERSIONING-LIFECYCLE.md": "e168fb2b938742a89af64de6eb56f21838083e47",
}
MAINTAINER = {".github/scripts/verify_foundation.py",
              ".github/workflows/g1-documentation.yml"}
PILOT = set("A01 A02 A05 B01 B02 B04 B06 C02 C04".split())
CONDITIONAL = {"B03", "B09", "C01", "F10"}
CONSOLIDATED = {"C07": "C02", "D04": "D02", "E02": "A03"}
DEFERRED = {"A06", "C05"}
COMBINATIONS = {
    "COM-01": "A01 A05",
    "COM-02": "A02 B06 C02 A05",
    "COM-03": "A02 B02 B04 B06 C04",
    "COM-04": "A03 A04 B08 B03 C08",
    "COM-05": "B02 B09 B07 C02",
    "COM-06": "D02 D03 D08",
    "COM-07": "D01 D05 D06 D07",
    "COM-08": "C03 C06 C02 C04",
    "COM-09": "E03 E04 E05 E08",
    "COM-10": "F01 F02 F03 F08",
}


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def rows(document, pattern):
    return [list(map(str.strip, line.split("|")[1:-1]))
            for line in document.splitlines() if re.match(pattern, line)]


def main():
    head = git("rev-parse", "HEAD")
    event = os.environ.get("GITHUB_EVENT_NAME", "local")
    print(f"event={event} checkout={head} tree={git('rev-parse', 'HEAD^{tree}')}")
    if os.environ.get("GITHUB_SHA"):
        require(head == os.environ["GITHUB_SHA"], "wrong event checkout")
    require(git("merge-base", BASE, head) == BASE, "original main ancestry lost")
    if event == "pull_request":
        payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        base = payload["pull_request"]["base"]["sha"]
        candidate = payload["pull_request"]["head"]["sha"]
        print(f"preview base={base} candidate={candidate}")
        require(base == BASE, "G1 integration base moved; re-review required")
        require(git("rev-list", "--parents", "-n", "1", head).split()[1:]
                == [base, candidate], "preview parents do not match event")
        require(git("rev-parse", "HEAD^{tree}") ==
                git("rev-parse", candidate + "^{tree}"), "preview changes candidate tree")
    elif event == "push":
        print(f"push ref={os.environ.get('GITHUB_REF')}")

    entries = {}
    for line in git("ls-tree", "-r", "HEAD").splitlines():
        meta, path = line.split("\t", 1)
        mode, kind, sha = meta.split()
        require(mode == "100644" and kind == "blob", "unexpected file mode: " + path)
        entries[path] = sha
    require(set(entries) == set(FOUNDATION) | MAINTAINER, "unexpected or missing G1 paths")
    require(all(entries[p] == h for p, h in FOUNDATION.items()),
            "approved foundation bytes changed")
    print("PASS: 13 approved document blobs preserved; only two maintainer paths")

    docs = {path: Path(path).read_text(encoding="utf-8") for path in FOUNDATION}
    link_count = 0
    for path, doc in docs.items():
        for target in re.findall(r"\]\(([^)\s]+)\)", doc):
            require(not re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I),
                    "unexpected external link in pinned G1: " + path)
            require("#" not in target and "?" not in target and not target.startswith("/"),
                    "unsupported G1 link form: " + target)
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
            require(resolved in docs, f"broken link: {path} -> {target}")
            link_count += 1
    require(link_count == 37, "unexpected G1 link count")
    require(all("../CONSTITUTION.md" in docs[p] for p in docs if p.startswith("standards/")),
            "standard lacks constitution reference")
    print(f"PASS: {link_count} relative Markdown links; seven standards")

    catalog = docs["CATALOG.md"]
    candidates = rows(catalog, r"^\| [A-F]\d{2} \|")
    expected = {f"{g}{i:02d}" for g, n in zip("ABCDEF", [6, 9, 8, 8, 8, 10])
                for i in range(1, n + 1)}
    ids = [row[0] for row in candidates]
    require(len(ids) == len(set(ids)) == 49 and set(ids) == expected,
            "missing or duplicate original candidate")
    active = {row[0]: row for row in candidates if len(row) == 5}
    excluded = {row[0]: row for row in candidates if len(row) == 3}
    require(len(active) == 44 and len(excluded) == 5, "wrong candidate partition")
    require({k for k, row in active.items() if row[3] == "Retained"} ==
            expected - CONDITIONAL - set(CONSOLIDATED) - DEFERRED, "retained disposition")
    require({k for k, row in active.items() if row[3].startswith("Conditional")} ==
            CONDITIONAL, "conditional disposition")
    require(set(excluded) == set(CONSOLIDATED) | DEFERRED, "excluded identities")
    for old, new in CONSOLIDATED.items():
        require(excluded[old][2].startswith("Consolidated into " + new),
                "lost consolidation: " + old)
    require(all(excluded[k][2].startswith("Deferred") for k in DEFERRED), "lost deferral")
    require({k for k, row in active.items() if row[4] == "Yes"} == PILOT,
            "first-batch membership changed")
    require(all(row[4] in {"Yes", "No"} for row in active.values()), "invalid batch flag")
    categories = {row[2] for row in active.values()}
    require(len(categories) == 18, "category count")
    crosswalk = catalog.split("## Original category concepts — preservation crosswalk", 1)[1]
    crosswalk = crosswalk.split("## Provisional families", 1)[0]
    mapped = [row for row in rows(crosswalk, r"^\| [^|-].* \|")
              if len(row) == 2 and row[0] != "Initial category candidate"]
    require({row[0] for row in mapped} == categories and len(mapped) == 18,
            "category crosswalk")
    concepts = [name for row in mapped for name in row[1].split(", ")]
    future = re.search(r"Nine preserved future or cross-category opportunities: (.*?)\.",
                       crosswalk).group(1).split(", ")
    require(len(concepts) == 31 and len(future) == 9 and
            len(set(concepts + future)) == 40, "original category concept preservation")
    print("PASS: 49 original IDs (40 retained, 4 conditional, 3 consolidated, 2 deferred); "
          "18 categories, 40 original concepts, nine pilot candidates")

    combinations = rows(catalog, r"^\| COM-\d{2} \|")
    require(len(combinations) == 10 and {row[0] for row in combinations} ==
            set(COMBINATIONS), "combination identities")
    for ident, _, sequence, _ in combinations:
        # Semicolon suffixes in this pinned catalog explain history or safeguards.
        # D04 in COM-06 is explicitly preserved inside D02, not a component.
        steps = re.findall(r"\b[A-F]\d{2}\b", sequence.split(";", 1)[0])
        require(steps == COMBINATIONS[ident].split(), "component order: " + ident)
        require(set(steps) <= set(active), "missing or excluded component: " + ident)
        if ident in {"COM-01", "COM-03"}:
            require(set(steps) <= PILOT, "pilot dependency outside first batch")
    require("D04 preserved inside D02" in catalog, "consolidation context lost")
    print("PASS: ten combination candidates; component identities/order and two pilots")

    constitution = docs["CONSTITUTION.md"]
    require(re.findall(r"^\| MPL-LAW-(\d{2}) ", constitution, re.M) ==
            [f"{i:02d}" for i in range(1, 11)], "law IDs")
    require(len(rows(constitution, r"^\| (I|II|III|IV|V)\. ")) == 5, "pillar count")
    license_text = docs["LICENSE.md"]
    require(re.findall(r"^## (\d+)\.", license_text, re.M) ==
            [str(i) for i in range(1, 10)], "license sections")
    require("Meta-Prompt-Library Content Use License 1.0" in license_text
            and "eleven foundation Markdown documents" in docs["NOTICE.md"]
            and "does not relicense" in docs["NOTICE.md"]
            and "not a license" in docs["RIGHTS-POLICY.md"],
            "license scope or preservation notice")
    print("PASS: five pillars, ten laws, nine license sections and bounded rights notice")
    print("PASS: G1 ordinary documentation checks; not legal or behavioral qualification")


if __name__ == "__main__":
    main()
