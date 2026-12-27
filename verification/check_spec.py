"""Check M0 traceability without external packages or cloud access."""
import csv
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
expected = {f"A{i:02}" for i in range(1, 10)}
errors = []
for directory in ("docs", "designs", "."):
    files = (root / directory).glob("*.md" if directory == "." else "**/*.md")
    for path in files:
        body = path.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", body):
            if not link.startswith("https://") and not (path.parent / link).is_file():
                errors.append(f"{path.name} missing {link}")
        if path.name in {"01-design-objectives.md", "05-verification-plan.md"}:
            ids = re.findall(r"^\| (A\d+) \|", body, re.M)
            if set(ids) != expected or len(ids) != len(expected):
                errors.append(f"{path.name} has missing, duplicated or unexpected IDs")
for name in ("01-design-objectives.md", "05-verification-plan.md"):
    if not (root / "docs" / name).is_file():
        errors.append(f"Missing {name}")
with (root / "verification/acceptance.csv").open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
if {row["id"] for row in rows} != expected or len(rows) != len(expected):
    errors.append("Register must cover each requirement once")
for row in rows:
    if row["status"] not in {"pending", "pass", "fail", "inconclusive"}:
        errors.append(f"Invalid status for {row['id']}")
    if row["status"] != "pending" and not row["evidence"].strip():
        errors.append(f"Missing evidence for {row['id']}")
section = root / "docs/10-perceptual-transparency.md"
if not section.is_file():
    errors.append(f"Missing {section.name}")
else:
    body = section.read_text(encoding="utf-8")
    for group in ("Temporal", "Spatial", "Integration", "Perceptual"):
        if len(re.findall(rf"^## {group}\b", body, re.M)) != 1:
            errors.append(f"Missing or duplicated benchmark group: {group}")
    outputs = re.findall(r"^\| ([^|]+?) \|", body, re.M)
    for output in ("Direct sound", "Early reflections", "Sound power",
                   "Directivity indices", "Predicted in-room response"):
        if output not in outputs:
            errors.append(f"Missing spatial report row: {output}")
if errors:
    raise SystemExit("\n".join(errors))
print("Local links and all nine requirement, protocol and register IDs checked. Section 10 groups and spatial report rows checked.")
