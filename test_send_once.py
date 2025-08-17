import asyncio
import logging

from settings import settings
from scheduler import PostingScheduler


async def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    # Pick the first configured category/group
    selected = None
    for category, group_id in settings.TELEGRAM_GROUPS.items():
        if group_id:
            selected = (category, group_id)
            break

    if not selected:
        print("No Telegram groups configured in settings.TELEGRAM_GROUPS")
        return

    category, group_id = selected
    print(f"Testing send to category='{category}', group_id={group_id}")

    scheduler = PostingScheduler()
    result = await scheduler.post_to_category_group(category, group_id)
    print("Result:", result)


if __name__ == "__main__":
    asyncio.run(main())


