#!/usr/bin/env python3
"""
Telegram spam sender (Telethon).
Requires: pip install telethon

Usage:
  python spam.py --api-id 12345 --api-hash 0123456789abcdef0123456789abcdef \
      --phone +1234567890 --target 1099699199223 \
      -m "Hi {name}!" -c 25 --min-delay 2 --max-delay 6

Notes:
  * API_ID / API_HASH: https://my.telegram.org
  * --target accepts a numeric ID (or @username).
  * For private users, they must have messaged your account (or have your
    contact saved) or Telegram will reject the DM.
  * For groups/channels, the account must be a member with write permission.
"""

import argparse
import asyncio
import random
import secrets
import string

from telethon import TelegramClient
from telethon.errors import ChatWriteForbiddenError, FloodWaitError, PeerIdInvalidError

ALPHANUM = string.ascii_lowercase + string.digits


def random_suffix(n: int) -> str:
    """Random alnum string appended per message to dodge duplicate filters."""
    return "".join(secrets.choice(ALPHANUM) for _ in range(n))


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Send spam messages to a Telegram group/user via API_ID/API_HASH."
    )
    p.add_argument("--api-id", type=int, required=True,
                   help="API_ID from https://my.telegram.org")
    p.add_argument("--api-hash", required=True,
                   help="API_HASH from https://my.telegram.org")
    p.add_argument("--phone", required=True,
                   help="Phone number of the sending account, e.g. +1234567890")
    p.add_argument("--target", required=True,
                   help="Numeric ID (or @username) of the group/channel/user to spam")
    p.add_argument("-m", "--message", required=True,
                   help='Message text; "{name}" is replaced with the target name')
    p.add_argument("-c", "--count", type=int, default=10,
                   help="Number of messages to send (default: 10)")
    p.add_argument("--min-delay", type=float, default=2.0,
                   help="Min seconds between sends (default: 2)")
    p.add_argument("--max-delay", type=float, default=6.0,
                   help="Max seconds between sends (default: 6)")
    p.add_argument("--parse-mode", default="text",
                   choices=["text", "markdown", "markdown2", "html"],
                   help="Parse mode for the message text (default: text)")
    p.add_argument("--suffix-length", type=int, default=3,
                   help="Random chars appended to each message, 0 disables (default: 3)")
    p.add_argument("--reply-to-last", action="store_true",
                   help="Reply to the previously sent message (chains into one thread)")
    p.add_argument("--pause-chance", type=float, default=0.05,
                   help="Per-message chance (0..1) of an extra long pause (default: 0.05)")
    p.add_argument("--pause-min", type=float, default=15.0,
                   help="Extra pause lower bound in seconds (default: 15)")
    p.add_argument("--pause-max", type=float, default=45.0,
                   help="Extra pause upper bound in seconds (default: 45)")
    p.add_argument("--session", default="spammer",
                   help="Telethon session file name (default: spammer)")
    return p.parse_args()


async def run() -> None:
    args = parse_args()
    if args.min_delay > args.max_delay:
        raise SystemExit("--min-delay must be <= --max-delay")
    if not 0.0 <= args.pause_chance <= 1.0:
        raise SystemExit("--pause-chance must be between 0 and 1")
    if args.pause_min > args.pause_max:
        args.pause_min, args.pause_max = args.pause_max, args.pause_min

    client = TelegramClient(args.session, args.api_id, args.api_hash)
    await client.start(phone=args.phone)

    me = await client.get_me()
    print(f"Logged in as: {me.first_name} | ID: {me.id}")

    raw_target = args.target.strip()


    try:
        raw_target = args.target.strip()

        if raw_target.isdecimal():
            target = await client.get_entity(int(raw_target))
        else:
            target = await client.get_entity(raw_target)
    except PeerIdInvalidError:
        raise SystemExit(f"Invalid target: {args.target!r}")

    name = getattr(target, "first_name", None) or getattr(target, "title", "there")
    base_message = args.message.replace("{name}", name)
    parse_mode = None if args.parse_mode == "text" else args.parse_mode

    sent = attempts = 0
    last_id = None
    max_attempts = args.count * 3  # hard stop on repeated failures

    while sent < args.count and attempts < max_attempts:
        attempts += 1
        text = base_message
        if args.suffix_length > 0:
            text += f" ({random_suffix(args.suffix_length)})"

        try:
            msg = await client.send_message(
                target,
                text,
                parse_mode=parse_mode,
                reply_to=last_id if args.reply_to_last else None,
            )
        except FloodWaitError as e:
            wait = max(e.seconds, 10)
            print(f"[!] FloodWait: pausing {wait}s")
            await asyncio.sleep(wait)
            continue
        except ChatWriteForbiddenError:
            print("[!] No write permission for this target; stopping.")
            break
        except Exception as e:  # transient errors: retry
            print(f"[!] Send failed: {e!r}")
            await asyncio.sleep(5)
            continue

        sent += 1
        last_id = msg.id
        print(f"[{sent}/{args.count}] -> {name} (msg id {msg.id})")

        if sent < args.count:
            await asyncio.sleep(random.uniform(args.min_delay, args.max_delay))
            if random.random() < args.pause_chance:
                extra = random.uniform(args.pause_min, args.pause_max)
                print(f"[*] extra pause {extra:.1f}s")
                await asyncio.sleep(extra)

    print(f"Done: {sent}/{args.count} messages sent.")
    await client.disconnect()


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\nInterrupted.")

