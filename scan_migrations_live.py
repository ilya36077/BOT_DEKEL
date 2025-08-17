#!/usr/bin/env python3
"""
Scan Telegram groups live to detect 'Group migrated to supergroup' and extract NEW CHAT IDs.
- Sends a lightweight test message and deletes it immediately on success
- Captures migration errors and extracts the new chat id
- Writes outputs: new_chatid_auto.txt and updated_env_with_migrations_auto.txt

Usage:
  python scan_migrations_live.py
"""

import asyncio
import os
from datetime import datetime
from typing import Dict

from telegram import Bot
from telegram.error import TelegramError

from settings import settings

OUTPUT_TXT = "new_chatid_auto.txt"
OUTPUT_ENV = "updated_env_with_migrations_auto.txt"

async def detect_migrations(bot: Bot) -> Dict[str, str]:
    mapping: Dict[str, str] = {}

    for category, group_id in settings.TELEGRAM_GROUPS.items():
        if not group_id:
            continue
        try:
            # Try sending a minimal, deletable message
            msg = await bot.send_message(chat_id=group_id, text="🧪")
            # If sent successfully, delete it to avoid noise
            try:
                await bot.delete_message(chat_id=group_id, message_id=msg.message_id)
            except Exception:
                pass
        except TelegramError as e:
            err = str(e)
            low = err.lower()
            if "migrated" in low:
                # Extract new chat id
                import re
                m = re.search(r"(New chat id:|chat_id|chat id)\s*(-?\d+)", err, re.I)
                if m:
                    new_id = m.group(2)
                    if new_id.startswith("-100"):
                        mapping[category] = new_id
            # else: ignore other errors
        # be gentle with API
        await asyncio.sleep(0.3)

    return mapping

def write_new_chatid_file(mapping: Dict[str, str]) -> None:
    with open(OUTPUT_TXT, "w", encoding="utf-8") as f:
        f.write("# ========================================\n")
        f.write("# NEW CHAT IDs - Live scan\n")
        f.write("# ========================================\n")
        f.write(f"# Generated: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
        f.write("# Copy GROUP_* lines into your .env\n\n")
        for category, new_id in sorted(mapping.items()):
            f.write(f"# {category}\n")
            f.write(f"GROUP_{category.upper()}={new_id}\n\n")

def write_updated_env(mapping: Dict[str, str]) -> None:
    with open(OUTPUT_ENV, "w", encoding="utf-8") as f:
        f.write("# ========================================\n")
        f.write("# updated .env with migrations (live scan)\n")
        f.write("# ========================================\n\n")
        # Preserve existing non-group values from env if present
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

async def main():
    bot = Bot(token=settings.TELEGRAM_TOKEN)
    # Ensure proper init and shutdown
    await bot.initialize()
    try:
        mapping = await detect_migrations(bot)
    finally:
        await bot.shutdown()

    if not mapping:
        print("No migrations detected.")
        return

    write_new_chatid_file(mapping)
    write_updated_env(mapping)
    print("✅ Extracted NEW CHAT IDs:")
    for k, v in sorted(mapping.items()):
        print(f"  • {k}: {v}")
    print(f"📄 {OUTPUT_TXT} written")
    print(f"📄 {OUTPUT_ENV} written")

if __name__ == "__main__":
    asyncio.run(main())
