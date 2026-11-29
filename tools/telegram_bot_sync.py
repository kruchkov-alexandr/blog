#!/usr/bin/env python3
"""Pull new and edited channel posts from the Telegram Bot API into Hugo bundles.

The bot must be an admin of the channel. Its token is read from the
TELEGRAM_BOT_TOKEN environment variable and is never printed or written.

Bot API messages are converted into the Telegram Desktop export format and
rendered by import_telegram.py, so new posts look exactly like imported ones.

Usage (CI):
    python3 tools/telegram_bot_sync.py --channel-id -1002391828146 --channel makebreakreflect \
        --state-file "$RUNNER_TEMP/last_update_id"
    # ...commit and push...
    python3 tools/telegram_bot_sync.py --ack "$(cat "$RUNNER_TEMP/last_update_id")"

Offline test (no token, no downloads):
    python3 tools/telegram_bot_sync.py --channel-id -100123 --updates-file updates.json --out /tmp/x
"""
import argparse
import json
import mimetypes
import os
import shutil
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_telegram as it  # noqa: E402

API = "https://api.telegram.org"
ALLOWED_UPDATES = ["channel_post", "edited_channel_post"]
# Telegram Desktop exported local (Central European) time; keep new posts consistent.
TZ = ZoneInfo("Europe/Berlin")  # CET/CEST, same rules as the export

# When entities overlap, the segment takes the most specific one.
PRIORITY = [
    "pre", "code", "custom_emoji", "text_link", "url", "email", "mention", "hashtag",
    "cashtag", "spoiler", "blockquote", "expandable_blockquote",
    "bold", "italic", "underline", "strikethrough",
]
TYPE_MAP = {
    "url": "link",
    "expandable_blockquote": "blockquote",
    "phone_number": "phone",
    "text_mention": "plain",
}


class Bot:
    def __init__(self, token: str):
        self._token = token

    def call(self, method: str, **params):
        data = urllib.parse.urlencode(
            {k: json.dumps(v) if isinstance(v, (list, dict)) else v for k, v in params.items()}
        ).encode()
        req = urllib.request.Request(f"{API}/bot{self._token}/{method}", data=data)
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                body = json.load(r)
        except urllib.error.HTTPError as e:  # Telegram returns a JSON error body
            body = json.load(e)
        if not body.get("ok"):
            raise RuntimeError(f"{method}: {body.get('description', 'unknown error')}")
        return body["result"]

    def download(self, file_id: str, dst: Path) -> bool:
        """Download a file; False if Telegram refuses it (bots are limited to 20 MB)."""
        try:
            info = self.call("getFile", file_id=file_id)
        except RuntimeError as e:
            print(f"warning: cannot download a file ({e})", file=sys.stderr)
            return False
        dst.parent.mkdir(parents=True, exist_ok=True)
        url = f"{API}/file/bot{self._token}/{info['file_path']}"
        with urllib.request.urlopen(url, timeout=300) as r, open(dst, "wb") as out:
            shutil.copyfileobj(r, out)
        return True


def iso(ts: int) -> str:
    return datetime.fromtimestamp(ts, tz=TZ).isoformat()


def to_entities(text: str, entities: list) -> list:
    """Bot API entities (UTF-16 offsets, may nest) -> flat export-style text_entities."""
    if not text:
        return []
    u16 = text.encode("utf-16-le")
    n = len(u16) // 2
    cuts = {0, n}
    for e in entities:
        cuts |= {e["offset"], e["offset"] + e["length"]}
    cuts = sorted(c for c in cuts if 0 <= c <= n)

    out, owners = [], []
    for a, b in zip(cuts, cuts[1:]):
        seg = u16[a * 2 : b * 2].decode("utf-16-le")
        cover = [e for e in entities if e["offset"] <= a and e["offset"] + e["length"] >= b]
        ent = min(cover, key=lambda e: PRIORITY.index(e["type"]) if e["type"] in PRIORITY else 99, default=None)
        if out and owners[-1] is not None and owners[-1] is ent:
            out[-1]["text"] += seg  # same entity split by an inner one: keep it whole
            continue
        item = {"type": "plain", "text": seg}
        if ent is not None:
            item["type"] = TYPE_MAP.get(ent["type"], ent["type"])
            if ent["type"] == "text_link":
                item["href"] = ent["url"]
            elif ent["type"] == "pre":
                item["language"] = ent.get("language", "")
            elif ent["type"] == "custom_emoji":
                item["custom_emoji_id"] = ent["custom_emoji_id"]
        out.append(item)
        owners.append(ent)
    return out


def guess_ext(obj: dict, default: str) -> str:
    name = obj.get("file_name") or ""
    if "." in name:
        return Path(name).suffix
    return mimetypes.guess_extension(obj.get("mime_type") or "") or default


def to_export(msg: dict, bot, tmp: Path) -> dict:
    """One Bot API channel message -> one export-format message (media into tmp)."""
    mid = msg["message_id"]
    text = msg.get("text") or msg.get("caption") or ""
    ents = msg.get("entities") or msg.get("caption_entities") or []
    m = {
        "id": mid,
        "type": "message",
        "date": iso(msg["date"]),
        "date_unixtime": str(msg["date"]),
        "text_entities": to_entities(text, ents),
    }
    if msg.get("edit_date"):
        m["edited"] = iso(msg["edit_date"])
    origin = msg.get("forward_origin")
    if origin:
        m["forwarded_from"] = (
            (origin.get("chat") or {}).get("title")
            or (origin.get("sender_chat") or {}).get("title")
            or (origin.get("sender_user") or {}).get("first_name")
            or origin.get("sender_user_name")
            or "?"
        )
    if bot is None:
        return m  # offline test: no media

    if msg.get("photo"):
        best = msg["photo"][-1]
        rel = f"photos/{mid}_{best['file_unique_id']}.jpg"
        if bot.download(best["file_id"], tmp / rel):
            m["photo"] = rel
    for key, media_type in (("video", "video_file"), ("animation", "animation"),
                            ("voice", "voice_message"), ("audio", "audio_file"), ("document", None)):
        obj = msg.get(key)
        if not obj:
            continue
        rel = f"files/{mid}_{obj['file_unique_id']}{guess_ext(obj, '.bin')}"
        if bot.download(obj["file_id"], tmp / rel):
            m["file"] = rel
            m["mime_type"] = obj.get("mime_type", "")
            if media_type:
                m["media_type"] = media_type
            thumb = obj.get("thumbnail")
            if thumb:
                trel = f"files/{mid}_{thumb['file_unique_id']}_thumb.jpg"
                if bot.download(thumb["file_id"], tmp / trel):
                    m["thumbnail"] = trel
        break
    return m


def fetch_custom_emoji(messages: list, bot, tmp: Path) -> None:
    """Download custom emoji and point entities at the files (document_id)."""
    ids = sorted({e["custom_emoji_id"] for m in messages for e in m["text_entities"] if e.get("custom_emoji_id")})
    if not ids or bot is None:
        return
    files = {}
    for i in range(0, len(ids), 200):
        for st in bot.call("getCustomEmojiStickers", custom_emoji_ids=ids[i : i + 200]):
            ext = ".tgs" if st.get("is_animated") else ".webm" if st.get("is_video") else ".webp"
            rel = f"emoji/{st['custom_emoji_id']}{ext}"
            if bot.download(st["file_id"], tmp / rel):
                files[st["custom_emoji_id"]] = rel
    for m in messages:
        for e in m["text_entities"]:
            if e.get("custom_emoji_id") in files:
                e["document_id"] = files[e["custom_emoji_id"]]


def find_bundle(out: Path, msg_id: int):
    """Existing bundle that contains message msg_id (as main post or album item)."""
    for src in out.glob("*/*/source.json"):
        try:
            if any(m.get("id") == msg_id for m in json.loads(src.read_text(encoding="utf-8"))):
                return src.parent
        except (OSError, ValueError):
            continue
    return None


def restore_stored(bundle: Path, tmp: Path) -> list:
    """Stored source messages of a bundle, with their media copied back into tmp."""
    msgs = json.loads((bundle / "source.json").read_text(encoding="utf-8"))
    for m in msgs:
        for key in ("photo", "file", "thumbnail"):
            rel = m.get(key)
            if rel and (bundle / Path(rel).name).is_file():
                (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(bundle / Path(rel).name, tmp / rel)
    return msgs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--channel-id", type=int, help="only accept posts from this chat id")
    ap.add_argument("--channel", default="", help="public channel username, for t.me links")
    ap.add_argument("--out", default="content/posts", type=Path)
    ap.add_argument("--static", default="static", type=Path)
    ap.add_argument("--state-file", type=Path, help="where to write the last processed update_id")
    ap.add_argument("--updates-file", type=Path, help="offline test: read updates from a JSON file")
    ap.add_argument("--ack", type=int, help="confirm updates up to this update_id and exit")
    args = ap.parse_args()

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    bot = Bot(token) if token else None

    if args.ack is not None:
        if bot is None:
            print("error: TELEGRAM_BOT_TOKEN is not set", file=sys.stderr)
            return 1
        bot.call("getUpdates", offset=args.ack + 1, limit=1, timeout=0)
        print(f"acknowledged updates up to {args.ack}")
        return 0

    if args.updates_file:
        updates = json.loads(args.updates_file.read_text(encoding="utf-8"))
        bot = None
    elif bot is None:
        print("error: TELEGRAM_BOT_TOKEN is not set", file=sys.stderr)
        return 1
    else:
        updates = bot.call("getUpdates", timeout=0, allowed_updates=ALLOWED_UPDATES)

    if not updates:
        print("no updates")
        return 0
    last_id = max(u["update_id"] for u in updates)

    new_msgs, edits = [], []
    for u in updates:
        msg = u.get("channel_post") or u.get("edited_channel_post")
        if not msg:
            continue
        if args.channel_id is not None and msg["chat"]["id"] != args.channel_id:
            print(f"skip: post from another chat ({msg['chat'].get('title', '?')})")
            continue
        (edits if "edited_channel_post" in u else new_msgs).append(msg)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        it.EMOJI["export"], it.EMOJI["static"] = tmp, args.static
        stats = {"written": 0, "skipped": 0, "empty": 0, "missing_media": 0}

        # New posts (albums are grouped the same way as in the export importer).
        converted = [to_export(m, bot, tmp) for m in new_msgs]
        fetch_custom_emoji(converted, bot, tmp)
        for post in it.group_albums(converted):
            result = it.write_post(post, tmp, args.out, args.channel, stats, force=False)
            stats[result] += 1
            print(f"new post #{it.main_msg_of(post)['id']}: {result}")

        # Edits: merge into the stored source messages of that post and re-render it.
        for msg in edits:
            edited = to_export(msg, bot, tmp)
            fetch_custom_emoji([edited], bot, tmp)
            bundle = find_bundle(args.out, edited["id"])
            stored = restore_stored(bundle, tmp) if bundle else []
            if bundle and "photo" not in edited and "file" not in edited:
                old = next((m for m in stored if m["id"] == edited["id"]), {})
                for key in ("photo", "file", "thumbnail", "mime_type", "media_type"):
                    if key in old:  # media not re-sent with a caption edit
                        edited[key] = old[key]
            msgs = [edited if m["id"] == edited["id"] else m for m in stored] or [edited]
            if bundle:
                shutil.rmtree(bundle)  # date/id do not change on edit; rebuild cleanly
            result = it.write_post({"ts": 0, "msgs": msgs}, tmp, args.out, args.channel, stats, force=True)
            print(f"edited post #{edited['id']}: {result}")

    if args.state_file:
        args.state_file.write_text(str(last_id))
    print(f"processed {len(updates)} update(s), last update_id {last_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
