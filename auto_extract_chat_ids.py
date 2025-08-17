#!/usr/bin/env python3
"""
Auto-extract NEW CHAT IDs from logs and generate update files
Usage:
  1) Put your logs in logs/latest.log (or pass a path via --file PATH)
  2) Run: python auto_extract_chat_ids.py [--file PATH]
  3) Check outputs: new_chatid_auto.txt and updated_env_with_migrations_auto.txt
"""

import argparse
import os
import re
from datetime import datetime
from typing import Dict, List, Tuple

CANDIDATE_PATTERNS = [
    r"(?P<category>[a-z_]+)\s*:\s*[^\n]*?Group migrated to supergroup\.?\s*(?:New chat id:|chat id:|chat_id)\s*(-?\d+)",
    r"Group migrated to supergroup\.?\s*(?:New chat id:|chat id:|chat_id)\s*(-?\d+)\b.*?\((?P<category>[a-z_]+)\)",
]

# Fallback patterns when category appears earlier in the line (e.g., '❌ {category}: ...')
CATEGORY_HINT = re.compile(r"\b(?P<category>[a-z_]{3,})\b\s*:\s*.*?Group migrated to supergroup", re.I)
ID_ONLY = re.compile(r"Group migrated to supergroup\.?\s*(?:New chat id:|chat id:|chat_id)\s*(-?\d+)", re.I)

# Files to scan by default
DEFAULT_GLOBS = (
    ".",  # workspace root walk
)

KNOWN_CATEGORIES = {
    "smarthome", "phone_accessories", "tactical", "pets", "fitness", "gifts",
    "outdoor_gear", "study", "toys", "modesty_beauty", "gaming", "tools",
    "makeup", "office_home", "mens_clothing", "deals_heb", "deals_en",
    "secret_deals", "fishing_gear",
}

def read_file_safely(path: str) -> List[str]:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.readlines()
    except Exception:
        return []

def discover_candidate_files(root: str) -> List[str]:
    candidates: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        # skip node_modules and venvs for speed
        lower = dirpath.lower()
        if any(skip in lower for skip in ("node_modules", ".venv", "venv", "__pycache__", "health-dashboard/node_modules")):
            continue
        for name in filenames:
            if name.lower().endswith((".log", ".txt")):
                candidates.append(os.path.join(dirpath, name))
    # Prefer logs/latest.log first if exists
    latest = os.path.join("logs", "latest.log")
    if os.path.exists(latest):
        candidates.insert(0, latest)
    return candidates

def extract_from_lines(lines: List[str]) -> Dict[str, str]:
    found: Dict[str, str] = {}
    last_category_hint: str = ""

    for line in lines:
        raw = line.strip()
        if not raw:
            continue
        # Track last category hint on this line (e.g., '❌ pets: ...')
        m_hint = CATEGORY_HINT.search(raw)
        if m_hint:
            cat = m_hint.group("category").lower()
            if cat in KNOWN_CATEGORIES:
                last_category_hint = cat
        # Try combined patterns first
        for pat in CANDIDATE_PATTERNS:
            m = re.search(pat, raw, re.I)
            if m:
                cat = (m.groupdict().get("category") or last_category_hint or "").lower()
                new_id = m.group(m.lastindex) if m.lastindex else None
                if new_id and (not cat or cat not in KNOWN_CATEGORIES):
                    # If category not embedded, rely on last hint
                    cat = last_category_hint
                # Validate
                if new_id and new_id.startswith("-100") and cat in KNOWN_CATEGORIES:
                    found[cat] = new_id
                break
        else:
            # If only ID present on this line, use last_category_hint
            m_id = ID_ONLY.search(raw)
            if m_id and last_category_hint:
                new_id = m_id.group(1)
                if new_id.startswith("-100") and last_category_hint in KNOWN_CATEGORIES:
                    found[last_category_hint] = new_id
    return found

def write_new_chatid_file(mapping: Dict[str, str], target: str) -> None:
    with open(target, "w", encoding="utf-8") as f:
        f.write("# ========================================\n")
        f.write("# NEW CHAT IDs - עדכון אוטומטי מהלוגים\n")
        f.write("# ========================================\n")
        f.write(f"# נוצר אוטומטית: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
        f.write("# העתק את שורות GROUP_* ל-.env שלך\n\n")
        for category, new_id in sorted(mapping.items()):
            f.write(f"# {category}\n")
            f.write(f"GROUP_{category.upper()}={new_id}\n\n")

def write_updated_env_file(mapping: Dict[str, str], target: str) -> None:
    from settings import settings  # type: ignore
    with open(target, "w", encoding="utf-8") as f:
        f.write("# ========================================\n")
        f.write("# updated .env with migrations (auto-extracted)\n")
        f.write("# ========================================\n\n")
        # Keep existing non-group values best-effort by env
        for var in (
            "TELEGRAM_TOKEN", "ALI_APP_KEY", "ALI_APP_SECRET", "ALI_ACCESS_TOKEN",
            "ALI_TRACKING_ID", "OPENROUTER_API_KEY", "OPENROUTER_MODEL",
            "OPENROUTER_BASE_URL", "DATABASE_URL",
        ):
            val = os.getenv(var, "")
            if val:
                f.write(f"{var}={val}\n")
        f.write("\n# Telegram groups (updated where known)\n")
        for category, old_id in settings.TELEGRAM_GROUPS.items():
            var = f"GROUP_{category.upper()}"
            if category in mapping:
                f.write(f"{var}={mapping[category]}\n")
            elif old_id:
                f.write(f"{var}={old_id}\n")
            else:
                f.write(f"# {var}=NEED_NEW_ID\n")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", dest="file", default=None, help="Path to a specific log file (optional)")
    args = ap.parse_args()

    files_to_scan: List[str] = []
    if args.file and os.path.exists(args.file):
        files_to_scan.append(args.file)
    else:
        for root in DEFAULT_GLOBS:
            files_to_scan.extend(discover_candidate_files(root))

    merged: Dict[str, str] = {}
    for path in files_to_scan:
        lines = read_file_safely(path)
        if not lines:
            continue
        extracted = extract_from_lines(lines)
        if extracted:
            merged.update(extracted)

    if not merged:
        print("⚠️ לא נמצאו NEW CHAT ID בלוגים שנסרקו. ודא/י שהלוגים נשמרו לקובץ (למשל logs/latest.log).")
        return

    write_new_chatid_file(merged, "new_chatid_auto.txt")
    write_updated_env_file(merged, "updated_env_with_migrations_auto.txt")

    print("✅ נמצא/עודכן: ")
    for cat, new_id in sorted(merged.items()):
        print(f"  • {cat}: {new_id}")
    print("\n📄 new_chatid_auto.txt נוצר")
    print("📄 updated_env_with_migrations_auto.txt נוצר")
    print("\n💡 להחלה מהירה:")
    print("   copy updated_env_with_migrations_auto.txt .env")

if __name__ == "__main__":
    main()
