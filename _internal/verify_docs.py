import os, sys, re, json
from pathlib import Path

out_dir = Path(r"C:\Users\HP\Downloads\HKI_2026-2027\LTXLDL\test\New folder\docs_van_dap")
src_root = Path(r"C:\Users\HP\Downloads\HKI_2026-2027\LTXLDL\test\New folder\final_ver")

manifest_path = out_dir / "_internal" / "_manifest.json"
with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)

errors = []
warnings = []

print("--- CHECK 1: File existence and README.md links ---")
readme_path = out_dir / "README.md"
if not readme_path.exists():
    errors.append("OUT_DIR/README.md does not exist")
else:
    with open(readme_path, "r", encoding="utf-8") as f:
        readme_content = f.read()
    
    # Check all md files in 01_* .. 09_*
    for mod_dir in sorted(out_dir.glob("0*_*")):
        for md_file in sorted(mod_dir.glob("*.md")):
            rel = md_file.relative_to(out_dir).as_posix()
            if rel not in readme_content:
                errors.append(f"File {rel} not linked in README.md")

print(f"Check 1 done. Errors so far: {len(errors)}")

print("--- CHECK 2: Line coverage and functions check ---")
tag_pattern = re.compile(r"<!--\s*covers:\s*([^>]+)\s*-->")
coverages = {}

for mod_dir in sorted(out_dir.glob("0*_*")):
    for md_file in sorted(mod_dir.glob("*.md")):
        with open(md_file, "r", encoding="utf-8") as f:
            first_line = f.readline().strip()
        m = tag_pattern.match(first_line)
        if not m:
            errors.append(f"{md_file.name} missing covers tag at line 1. Found: {first_line[:50]}")
            continue
        tag_val = m.group(1).strip()
        if tag_val == "overview-only":
            continue
        # Can have multiple covers separated by ;
        for part in tag_val.split(";"):
            part = part.strip()
            # check if part is file.py Lxx-Lyy or notebook cell N
            range_match = re.search(r"([A-Za-z0-9_\-\./]+)\s+(?:L(\d+)-L(\d+)|cell\s+(\d+))", part)
            if range_match:
                fname = range_match.group(1)
                if range_match.group(2) and range_match.group(3):
                    l1, l2 = int(range_match.group(2)), int(range_match.group(3))
                    coverages.setdefault(fname, []).append((l1, l2, md_file.name))
                elif range_match.group(4):
                    c = int(range_match.group(4))
                    coverages.setdefault(fname, []).append((c, c, md_file.name))
            else:
                warnings.append(f"Unrecognized cover tag format: {part} in {md_file.name}")

for src_name, intervals in coverages.items():
    intervals.sort()
    print(f"Checking coverage for {src_name}: {len(intervals)} slices")
    # find key in manifest
    mf_key = None
    for k in manifest:
        if k.endswith(src_name) or src_name in k:
            mf_key = k
            break
    if mf_key:
        total_l = manifest[mf_key].get("total_lines") or manifest[mf_key].get("total_code_cells")
        # check start
        if intervals[0][0] != 1:
            errors.append(f"{src_name} coverage does not start at 1 (starts at {intervals[0][0]})")
        # check continuity
        curr = intervals[0][1]
        for l1, l2, doc in intervals[1:]:
            if l1 > curr + 1:
                errors.append(f"{src_name} gap between {curr} and {l1} in {doc}")
            elif l1 <= curr:
                errors.append(f"{src_name} overlap between {curr} and {l1} in {doc}")
            curr = max(curr, l2)
        if curr < total_l:
            errors.append(f"{src_name} coverage ends at {curr}, expected {total_l}")

print(f"Check 2 done. Errors so far: {len(errors)}")

print("--- CHECK 3: 12 Figures in 08_viz ---")
viz_readme = out_dir / "08_viz" / "README.md"
with open(viz_readme, "r", encoding="utf-8") as f:
    viz_text = f.read()

expected_figs = [
    "fig01_1", "fig01_2", "fig02_1", "fig02_2",
    "fig03_1", "fig03_2", "fig04", "fig05",
    "fig06", "fig07", "fig08", "fig09"
]
for fig in expected_figs:
    if fig not in viz_text:
        errors.append(f"Figure {fig} not mentioned in 08_viz/README.md")

print(f"Check 3 done. Errors so far: {len(errors)}")

print("--- CHECK 4: Khung A, Khung B, Dry-run ---")
for mod_dir in sorted(out_dir.glob("0*_*")):
    rm = mod_dir / "README.md"
    if rm.exists():
        with open(rm, "r", encoding="utf-8") as f:
            t = f.read()
        if "Khung A" not in t and "KHUNG A" not in t:
            errors.append(f"{mod_dir.name}/README.md missing Khung A")
        if "Khung B" not in t and "KHUNG B" not in t:
            errors.append(f"{mod_dir.name}/README.md missing Khung B")

dry_run_mods = ["03_qa", "04_baseline", "05_llm", "06_evaluate", "07_kpi", "08_viz"]
for mod in dry_run_mods:
    mod_dir = out_dir / mod
    found_dry = False
    for md in mod_dir.glob("*.md"):
        with open(md, "r", encoding="utf-8") as f:
            content = f.read().lower()
        if "giả định" in content or "gia dinh" in content or "dry-run" in content or "dry run" in content:
            found_dry = True
            break
    if not found_dry:
        errors.append(f"Module {mod} has no Dry-run marked with (gia dinh)")

print(f"Check 4 done. Errors so far: {len(errors)}")

print("--- CHECK 5: Ellipsis check ---")
for md in out_dir.glob("**/*.md"):
    with open(md, "r", encoding="utf-8") as f:
        lines = f.readlines()
    for idx, l in enumerate(lines, 1):
        if "..." in l or "…" in l:
            stripped = l.strip()
            no_code = re.sub(r"`[^`]+`", "", stripped)
            if "..." in no_code or "…" in no_code:
                if not no_code.startswith("```") and not no_code.startswith("|"):
                    warnings.append(f"{md.relative_to(out_dir)}:L{idx} has ellipsis: {stripped[:60]}")

print(f"Check 5 done. Warnings: {len(warnings)}")

print("--- CHECK 6: Relative links verification ---")
link_pattern = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
for md in [out_dir / "README.md", out_dir / "00_MASTER_OVERVIEW.md", out_dir / "00_PHAN_VAI_VAN_DAP.md"] + list(out_dir.glob("0*_*/*.md")):
    with open(md, "r", encoding="utf-8") as f:
        text = f.read()
    for m in link_pattern.finditer(text):
        target = m.group(2).split("#")[0].strip()
        if not target or target.startswith("http") or target.startswith("mailto") or target.startswith("sidecar"):
            continue
        if ":" in target or target.startswith("/") or target.startswith("\\"):
            errors.append(f"Absolute or invalid link in {md.name}: {target}")
            continue
        target_path = (md.parent / target).resolve()
        if not target_path.exists():
            errors.append(f"Broken link in {md.relative_to(out_dir)}: {target} (points to {target_path})")

print(f"Check 6 done. Errors so far: {len(errors)}")

print("--- CHECK 7: SRC_ROOT unmodified check ---")
for k, v in manifest.items():
    p = Path(v["path"])
    if p.exists():
        cur_stat = p.stat()
        if cur_stat.st_size != v["size"]:
            errors.append(f"SRC_ROOT file {k} size changed! {v['size']} -> {cur_stat.st_size}")
        if cur_stat.st_mtime != v["mtime"]:
            errors.append(f"SRC_ROOT file {k} mtime changed! {v['mtime']} -> {cur_stat.st_mtime}")
    else:
        errors.append(f"SRC_ROOT file {k} missing!")

print(f"Check 7 done. Errors so far: {len(errors)}")

print("--- CHECK 8: Strictly 0 em-dash / en-dash ---")
for md in out_dir.glob("**/*.md"):
    with open(md, "r", encoding="utf-8") as f:
        t = f.read()
    if "\u2014" in t:
        errors.append(f"{md.relative_to(out_dir)} contains em-dash (\\u2014)")
    if "\u2013" in t:
        errors.append(f"{md.relative_to(out_dir)} contains en-dash (\\u2013)")

print(f"Check 8 done. Errors so far: {len(errors)}")

print("========================================")
print("TOTAL ERRORS:", len(errors))
print("TOTAL WARNINGS:", len(warnings))
if errors:
    print("ERRORS LIST:")
    for e in errors:
        print("  [ERROR]", e)
    sys.exit(1)
else:
    print("ALL AUTOMATED CHECKS PASSED 100%!")
    sys.exit(0)
