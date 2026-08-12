import asyncio
import logging
import os
from telethon import TelegramClient
from telethon.errors import FloodWaitError, MessageIdInvalidError
from telethon.tl.functions.messages import ImportChatInviteRequest
# v.1.1
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)

print("=== TELEGRAM COPY FORWARDER v1.1 ===")
print(" \n")
print(f"""This project is licensed under the **Apache License 2.0** - see the "LICENSE" file for details.""")
print(" \n")
print("=== SETUP CONFIGURATION ===")
# --- BOT / USER CONFIGURATION ---
API_ID = int(input("Type Your Created API ID (Number): "))
API_HASH = input("Type Your Created API Hash: ").strip()
BOT_TOKEN = input("Type Your @botfather Token (or press Enter if using Userbot): ").strip()

# Source & Target can be: Username (@channel), Public/Private Link (t.me/...), User ID, or Group/Channel ID
raw_source = input("Source (Public @, t.me/link, or ID): ").strip()
raw_target = input("Target (User ID, Bot @, Group/Channel ID, or Link): ").strip()

# Safety Controls
BATCH_SIZE = 50
BATCH_PAUSE_SECONDS = 10.0  # Time break
MESSAGE_DELAY = 1.5  

# Custom message selecting [start, end]
START_MSG_ID = int(input("First message ID to scan from: "))
END_MSG_ID = int(input("Last message ID: "))

client = TelegramClient("bot_safe_forwarder", API_ID, API_HASH)


async def resolve_peer(client_instance, raw_input: str):
    """
    Resolves Users, Bots, Groups, Channels, Public Links, and Private Invite Links.
    Does not require admin access for public channels or joined private chats.
    """
    raw_input = str(raw_input).strip()

    # 1. Handle Private Invite Links (e.g. https://t.me/+abc... or https://t.me/joinchat/abc...)
    if "t.me/+" in raw_input or "t.me/joinchat/" in raw_input:
        hash_code = raw_input.split("+")[-1] if "t.me/+" in raw_input else raw_input.split("joinchat/")[-1]
        hash_code = hash_code.replace("/", "")
        try:
            # This only works for User sessions, which bypasses the admin requirement
            await client_instance(ImportChatInviteRequest(hash_code))
            print("[INFO] Successfully joined private chat via invite link!")
        except Exception:
            # Ignore if already joined or if a Bot token was mistakenly used
            pass
        return await client_instance.get_entity(raw_input)

    # 2. Clean up public links (e.g., https://t.me/channel_name -> channel_name)
    if "t.me/" in raw_input:
        raw_input = raw_input.split("t.me/")[-1].replace("/", "")

    # 3. Convert to integer ID if numeric
    try:
        if raw_input.startswith("-") or raw_input.isdigit():
            raw_input = int(raw_input)
    except ValueError:
        pass

    # 4. Resolve Entity via Telethon
    return await client_instance.get_entity(raw_input)


# Main code automation
async def bot_copy_history():
    print("\n" + "=" * 50)
    print("[BOT ENGINE] STARTING MIGRATION...")
    print("=" * 50)

    try:
        # Resolve source and target
        source_entity = await resolve_peer(client, raw_source)
        target_entity = await resolve_peer(client, raw_target)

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

                    # 2. Copy forward with Restricted Content Bypass method
                    text_content = msg.text or ""

                    try:
                      
                        await client.send_message(
                            target_entity, text_content, file=msg.media
                        )
                    except Exception:
                        # Fallback for Restricted Channels (download locally then send)
                        if msg.media:
                            file_path = await client.download_media(msg)
                            await client.send_message(
                                target_entity, text_content, file=file_path
                            )
                            if file_path and os.path.exists(file_path):
                                os.remove(file_path)
                        else:
                            await client.send_message(target_entity, text_content)

                    copied_count += 1
                    batch_counter += 1
                    success = True

                    date_str = msg.date.strftime('%Y-%m-%d') if msg.date else "Unknown Date"

                    print(
                        f"[DEBUG] Msg ID #{msg_id} ({date_str}) -> Copied Cleanly | "
                        f"Copied: {copied_count} | Batch: [{batch_counter}/{BATCH_SIZE}]"
                    )

                    await asyncio.sleep(MESSAGE_DELAY)

                except FloodWaitError as e:
                    print(
                        f"\n[FLOOD WAIT] Rate limit triggered. Pausing for {e.seconds}s...\n"
                    )
                    await asyncio.sleep(e.seconds)

                except MessageIdInvalidError:
                    skipped_count += 1
                    success = True

                except Exception as e:
                    print(f"[WARN] Error on message #{msg_id}: {str(e)}")
                    skipped_count += 1
                    success = True

            # Batch Pause Enforcement (stops every 50 messages)
            if batch_counter >= BATCH_SIZE:
                print(
                    f"\n[REST PAUSE] Reached {BATCH_SIZE} operations. "
                    f"Cooling down for {BATCH_PAUSE_SECONDS}s...\n"
                )
                await asyncio.sleep(BATCH_PAUSE_SECONDS)
                batch_counter = 0

        print("\n" + "=" * 50)
        print("[SUMMARY] Migration Complete!")
        print(f"Total Successfully Forwarded : {copied_count}")
        print(f"Total Skipped / Deleted IDs  : {skipped_count}")
        print("=" * 50 + "\n")

    except Exception as e:
        print(f"\n[CRITICAL ERROR] Process failed: {str(e)}\n")


async def main():
    print("\nConnecting Client...")
    if BOT_TOKEN:
        await client.start(bot_token=BOT_TOKEN)
        print("Logged in successfully as Telegram BOT!\n")
    else:
        await client.start()
        print("Logged in successfully as Telegram USER!\n")

    try:
        await bot_copy_history()
    finally:
        print("Disconnecting cleanly...")
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())

# License:
# This project is licensed under the **Apache License 2.0** - see the [LICENSE](LICENSE) file for details.
