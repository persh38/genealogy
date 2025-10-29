
# rename_genealogy.py
# Usage:
#   python3 rename_genealogy.py
#
# Reads rows with: old_path,date_token,location,short_desc,people_or_event,source,target_folder
# Produces filename: DATE_Location_ShortDesc__PeopleOrEvent__Source.ext
# Moves the file into target_folder (relative to the root).

import sys, csv, shutil
from pathlib import Path
import shutil

def uniquify(target_dir: Path, filename: str) -> Path:
    """Return a Path under target_dir that doesn't overwrite existing files."""
    dest = target_dir / filename
    if not dest.exists():
        return dest
    base, ext = dest.stem, dest.suffix
    n = 2
    while (target_dir / f"{base}_{n}{ext}").exists():
        n += 1
    return target_dir / f"{base}_{n}{ext}"

def sanitize(s):
    bad = '<>:"/\\|?*'
    for ch in bad:
        s = s.replace(ch, '_')
    return s.strip()

def main():

    # root_str = "/Users/persh/Pictures/GenealogyMedia"
    root_str = "/Users/persh/Documents/My Family tree/GenealogyMedia"
    root = Path(root_str).expanduser().resolve()
    # plan_str = "/Users/persh/Pictures/GenealogyMedia/rename_plan_old_photos_per.csv"
    plan_str = "/Users/persh/Documents/My Family tree/GenealogyMedia/rename_plan_old_photos_per.csv"
    plan = Path(plan_str).expanduser().resolve()

    if not root.exists():
        print(f"Root not found: {root}")
        sys.exit(1)
    if not plan.exists():
        print(f"CSV not found: {plan}")
        sys.exit(1)

    with plan.open(newline='', encoding='utf-8') as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            old_rel = row['old_path'].strip()
            date_token = row['date_token'].strip()
            location = sanitize(row['location'])
            short_desc = sanitize(row['short_desc'])
            poe = sanitize(row['people_or_event'])
            source = sanitize(row['source'])
            target_rel = row['target_folder'].strip()

            old_path = (root / old_rel).resolve()
            if not old_path.exists():
                print(f"SKIP (missing): {old_rel}")
                continue

            ext = old_path.suffix or ""
            parts = [date_token]
            if location: parts.append(location)
            if short_desc: parts.append(short_desc)
            name_main = "_".join([p for p in parts if p])
            right = "__".join([p for p in [poe, source] if p])
            if right:
                # new_name = f\"{name_main}__{right}{ext}\"
                new_name = f"{name_main}__{right}{ext}"
            else:
                # new_name = f\"{name_main}{ext}\"
                new_name = f"{name_main}{ext}"

            target_dir = (root / target_rel) if target_rel else root
            target_dir = target_dir.resolve()
            target_dir.mkdir(parents=True, exist_ok=True)

            dest = uniquify(target_dir, new_name)  # <— safe destination every time
            shutil.move(str(old_path), str(dest))


    print("Done. Review results in your media folders, then link in MFT.")

if __name__ == "__main__":
    main()
