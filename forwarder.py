import asyncio
import logging
from telethon import TelegramClient
from telethon.errors import FloodWaitError, MessageIdInvalidError

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)

print("=== SETUP CONFIGURATION ===")
# --- BOT CONFIGURATION ---
API_ID = int(input("Type Your Created API ID (Number): "))  # Must be int
API_HASH = input("Type Your Created API Hash: ") 
BOT_TOKEN = input("Type Your @botfather Token: ")

# Numerical channel IDs with -100 prefix must be integers
SOURCE_CHANNEL = int(input("Your Source Channel ID (e.g. -100123...): "))
TARGET_CHANNEL = int(input("Your Target Channel ID (e.g. -100456...): "))

# Safety Controls
BATCH_SIZE = 50  # Process in smaller chunks
BATCH_PAUSE_SECONDS = 10.0  # Time break between batches
MESSAGE_DELAY = 1.5  # Safe interval per message

# Custom message selecting [start, end]
START_MSG_ID = int(input("First message ID to scan from: ")) 
END_MSG_ID = int(input("Last message ID: ")) 

client = TelegramClient("bot_safe_forwarder", API_ID, API_HASH)

# Main code automation
async def bot_copy_history():
    print("\n" + "=" * 50)
    print("[BOT ENGINE] STARTING BOT MIGRATION...")
    print("=" * 50)

    try:
        source_entity = await client.get_entity(SOURCE_CHANNEL)
        target_entity = await client.get_entity(TARGET_CHANNEL)

        copied_count = 0
        skipped_count = 0
        batch_counter = 0

        print(
            f"[INFO] Scanning message IDs from {START_MSG_ID} to {END_MSG_ID}...\n"
        )

        for msg_id in range(START_MSG_ID, END_MSG_ID + 1):
            success = False

            while not success:
                try:
                    # 1. Fetch source message directly
                    msg = await client.get_messages(source_entity, ids=msg_id)

                    # Skip empty, deleted, or service action messages
                    if not msg or msg.action or (not msg.text and not msg.media):
                        skipped_count += 1
                        success = True
                        continue

                    # 3. Copy forward: Send text/media directly (bypasses forward header)
                    text_content = msg.text or ""
                    await client.send_message(
                        target_entity, text_content, file=msg.media
                    )

                    copied_count += 1
                    batch_counter += 1
                    success = True
                    
                    # missing dates in certain messages
                    date_str = msg.date.strftime('%Y-%m-%d') if msg.date else "Unknown Date"

                    print(
                        f"[DEBUG] Msg ID #{msg_id} ({date_str}) -> Copied Cleanly | "
                        f"Copied: {copied_count} | Batch: [{batch_counter}/{BATCH_SIZE}]"
                    )

                    await asyncio.sleep(MESSAGE_DELAY)

                except FloodWaitError as e:
                    print(
                        f"\n[FLOOD WAIT] Bot rate limit triggered. Pausing for {e.seconds}s...\n"
                    )
                    await asyncio.sleep(e.seconds)

                except MessageIdInvalidError:
                    # Deleted or non-existent message ID, skip safely
                    skipped_count += 1
                    success = True

                except Exception as e:
                    # Skips empty service messages or missing media safely
                    print(f"[WARN] Error on message #{msg_id}: {str(e)}")
                    skipped_count += 1
                    success = True

            # Batch Pause Enforcement
            if batch_counter >= BATCH_SIZE:
                print(
                    f"\n[REST PAUSE] Reached {BATCH_SIZE} operations. "
                    f"Cooling down for {BATCH_PAUSE_SECONDS}s...\n"
                )
                await asyncio.sleep(BATCH_PAUSE_SECONDS)
                batch_counter = 0

        print("\n" + "=" * 50)
        print("[SUMMARY] Bot Migration Complete!")
        print(f"Total Successfully Forwarded : {copied_count}")
        print(f"Total Skipped / Deleted IDs  : {skipped_count}")
        print("=" * 50 + "\n")

    except Exception as e:
        print(f"\n[CRITICAL ERROR] Bot process failed: {str(e)}\n")


async def main():
    print("\nConnecting Bot Client...")
    # Logging in strictly as a BOT using bot_token
    await client.start(bot_token=BOT_TOKEN)
    print("Logged in successfully as Telegram BOT!\n")

    try:
        await bot_copy_history()
    finally:
        print("Disconnecting bot cleanly...")
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
