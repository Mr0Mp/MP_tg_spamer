# Telegram Message Sender

A command-line Telegram message sender built with [Telethon](https://github.com/LonamiWebs/Telethon). It can send a specified number of messages to a Telegram user, group, or channel that the authenticated account is allowed to message.

> [!IMPORTANT]
> Use this tool only for testing or for communication with recipients who have explicitly agreed to receive the messages. Do not use it for unsolicited bulk messaging, harassment, or to evade Telegram's spam controls. You are responsible for complying with Telegram's Terms of Service and applicable laws. Telegram may apply rate limits or restrict accounts that send unwanted messages.

## Features

- Resolve a target by numeric Telegram ID or `@username`.
- Replace `{name}` in the message with the target's display name.
- Configure the number of messages and the delay range between sends.
- Send plain text, Markdown, Markdown2, or HTML-formatted messages.
- Optionally append a random alphanumeric suffix to each message.
- Optionally reply to the previously sent message.
- Handle Telegram flood-wait responses and targets where the account lacks write permission.

## Requirements

- Python 3.10 or later
- A Telegram account
- Telegram API credentials (`api_id` and `api_hash`) from [my.telegram.org](https://my.telegram.org)

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/Mr0Mp/MP_tg_spamer.git
cd REPOSITORY_NAME
```

Create and activate a virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependency:

```bash
python -m pip install --upgrade pip
python -m pip install telethon
```

Save the script as `MR0MP_tg_spamer.py` (or use its existing filename).

## Telegram API credentials

1. Sign in at [my.telegram.org](https://my.telegram.org).
2. Open **API development tools**.
3. Create an application and copy its `api_id` and `api_hash`.

Keep these credentials private. Never publish your API hash, phone number, login code, or Telethon session file in a public repository.

## Usage

```bash
python message_sender.py \
  --api-id YOUR_API_ID \
  --api-hash YOUR_API_HASH \
  --phone +1234567890 \
  --target @username \
  --message "Hello {name}!" \
  --count 3 \
  --min-delay 2 \
  --max-delay 6
```

A numeric ID can also be supplied as the target:

```bash
python message_sender.py \
  --api-id YOUR_API_ID \
  --api-hash YOUR_API_HASH \
  --phone +1234567890 \
  --target 123456789 \
  -m "Hello!" \
  -c 1
```

On the first run, Telethon may ask for the login code sent to your Telegram account and, if enabled, your two-step verification password. The authenticated session is saved locally and can be reused on later runs.

## Arguments

| Argument | Default | Description |
|---|---:|---|
| `--api-id` | Required | Telegram API ID from `my.telegram.org`. |
| `--api-hash` | Required | Telegram API hash from `my.telegram.org`. |
| `--phone` | Required | Phone number of the Telegram account, preferably in international format (for example, `+1234567890`). |
| `--target` | Required | Numeric Telegram ID or `@username` of the destination. |
| `-m`, `--message` | Required | Message text. `{name}` is replaced with the target's display name. |
| `-c`, `--count` | `10` | Number of messages to send. |
| `--min-delay` | `2.0` | Minimum delay, in seconds, between successful sends. |
| `--max-delay` | `6.0` | Maximum delay, in seconds, between successful sends. |
| `--parse-mode` | `text` | Formatting mode: `text`, `markdown`, `markdown2`, or `html`. |
| `--suffix-length` | `3` | Number of random alphanumeric characters appended to each message. Use `0` to disable the suffix. This should not be used to circumvent duplicate-message or anti-spam protections. |
| `--reply-to-last` | Disabled | Reply to the previously sent message, creating a reply chain where supported. |
| `--pause-chance` | `0.05` | Probability (from `0` to `1`) of an additional pause after a message. |
| `--pause-min` | `15.0` | Minimum duration, in seconds, of an additional pause. |
| `--pause-max` | `45.0` | Maximum duration, in seconds, of an additional pause. |
| `--session` | `spammer` | Telethon session filename/path prefix. The corresponding `.session` file contains authentication data. |

## Target access and permissions

A numeric ID alone does not guarantee that Telegram will let the account resolve or message a user. For private users, the account generally needs an existing relationship that makes the peer accessible—for example, the user has contacted the account or is already available in its contacts/dialogs. Telethon may also need the peer's `access_hash`, which it obtains from Telegram when the account has encountered that peer.

For groups and channels, the account must be a member and have permission to post. A username is often easier to resolve when one is available. If a target cannot be resolved, check that the ID or username is correct and that the account has access to that peer.

## Runtime behavior

- The script prints the Telegram account identity after connecting.
- It reports each successful send and the returned message ID.
- When Telegram returns a flood-wait response, the script waits for the specified interval (with a minimum wait of 10 seconds) before retrying.
- If the account does not have permission to write to the destination, the script stops sending.
- The script limits repeated failed attempts to three times the requested message count.

These behaviors do not guarantee delivery. Telegram can reject requests for reasons not handled by the script.

## Security

A Telethon `.session` file can provide access to the logged-in Telegram account. Treat it like a password:

- Do not commit `*.session` or `*.session-journal` files.
- Do not share session files, API credentials, login codes, or two-step verification passwords.
- Store credentials outside source code; consider environment variables or a local, untracked configuration file for personal use.
- Revoke active sessions from Telegram settings if a session file is exposed.

A minimal `.gitignore` for this project:

```gitignore
.venv/
__pycache__/
*.py[cod]
*.session
*.session-journal
.env
```

## Troubleshooting

**`ValueError: Cannot find any entity corresponding to ...`**  
The current account/session may not have enough information to resolve that peer. Confirm the target value and ensure the account has access to the user, group, or channel. For private users, an ID by itself may not be sufficient.

**`ChatWriteForbiddenError` or “No write permission”**  
The account cannot post in that destination. Check membership, channel permissions, and any restrictions imposed by administrators.

**`FloodWaitError`**  
Telegram has asked the account to wait before making more requests. The script waits for the indicated duration, but repeated rate limits are a signal to stop and review the sending pattern rather than trying to work around the restriction.

**The login warning says the session is already authorized**  
This is normally informational: Telethon is reusing the account authenticated in the existing session file. The `--phone` value does not switch an already-authorized session to another account. Use a separate session filename when you intentionally need a different account.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE) for the full text.
