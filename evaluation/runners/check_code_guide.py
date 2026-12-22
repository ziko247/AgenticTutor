"""Vérifie les liens relatifs et les définitions citées dans GUIDE_DU_CODE.md."""

import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
guide = (root / "GUIDE_DU_CODE.md").read_text(encoding="utf-8")
links = re.findall(r'\[([^\]]+)\]\(([^ )#]+)(?:#L(\d+))?(?: "([^"]+)")?\)', guide)
errors = []
count = locations = 0
for label, path, number, title in links:
    if "://" in path:
        continue
    count += 1
    file = root / path
    if not file.exists() or (number and not file.is_file()):
        errors.append(f"Fichier absent : {path}")
        continue
    if not number:
        continue
    locations += 1
    lines = file.read_text(encoding="utf-8").splitlines()
    line = lines[int(number) - 1] if 0 < int(number) <= len(lines) else ""
    name, _, marker = label.partition(" · L")
    symbol = name.strip("`").split(".")[-1]
    if not line.strip() or (marker and marker != number):
        errors.append(f"Référence invalide : {path}#L{number} ({label})")
    elif title:
        if title not in line or not line.startswith("test("):
            errors.append(f"Test déplacé : {path}#L{number} ({title})")
    elif marker and not re.search(r"\b" + re.escape(symbol) + r"\b", line.split("(")[0]):
        errors.append(f"Définition déplacée : {path}#L{number} ({symbol})")

if errors:
    raise SystemExit("\n".join(errors))
if not locations:
    raise SystemExit("Aucune ligne référencée dans le guide.")
print(f"{count} liens locaux vérifiés, dont {locations} avec numéro de ligne.")
