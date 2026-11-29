#!/usr/bin/env python3
"""Convert a Telegram Desktop channel export (JSON) into Hugo page bundles.

Usage:
    python3 tools/import_telegram.py --export ~/Downloads/ChatExport_2026-11-29 \
        --channel kruchkov_alexandr [--out content/posts] [--force]

Each post becomes content/posts/YYYY/MM-DD-<id>/index.md with its media copied
next to it. Existing posts are skipped unless --force is given, so manual edits
in the repo are not overwritten by a re-import.
"""
import argparse
import gzip
import hashlib
import html
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

ALBUM_WINDOW_SEC = 2  # album items share (almost) the same timestamp
TITLE_MAX = 80
VIDEO_TYPES = {"video_file", "animation", "video_message"}
AUDIO_TYPES = {"voice_message", "audio_file"}

# Custom (Premium) emoji: files are copied once into static/emoji/<hash>.<ext>
# and referenced from posts; the standard emoji stays as the fallback text.
EMOJI = {"export": None, "static": None}


def custom_emoji(fallback: str, document_id: str) -> str:
    src = EMOJI["export"] / document_id if EMOJI["export"] and document_id else None
    if not src or not src.is_file():
        return escape_md(fallback)
    data = src.read_bytes()
    ext = src.suffix.lower()
    if ext == ".tgs":  # gzipped Lottie JSON; store it unpacked for lottie-web
        data, ext = gzip.decompress(data), ".json"
    name = hashlib.sha1(data).hexdigest()[:12] + ext
    dst = EMOJI["static"] / "emoji" / name
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
    return f'<span class="ce" data-ce="{name}">{html.escape(fallback)}</span>'


MD_SPECIAL = re.compile(r"([\\`*_\[\]<>])")


def escape_md(text: str) -> str:
    text = MD_SPECIAL.sub(r"\\\1", text)
    # A hashtag at the start of a line would otherwise become a heading.
    return re.sub(r"(?m)^(\s*)#", r"\1\\#", text)


HTML_TAGS = {"**": "strong", "*": "em", "~~": "del"}


def wrap(inner: str, mark: str) -> str:
    """Wrap inline markup, keeping surrounding whitespace outside the markers.

    Markdown emphasis does not open/close next to punctuation inside a word
    (e.g. `word**:**`), so fall back to HTML tags unless the text starts and
    ends with a letter or digit.
    """
    m = re.match(r"^(\s*)(.*?)(\s*)$", inner, re.S)
    lead, core, trail = m.groups()
    if not core:
        return inner
    if re.match(r"\w", core) and re.search(r"\w$", core):
        return f"{lead}{mark}{core}{mark}{trail}"
    tag = HTML_TAGS[mark]
    return f"{lead}<{tag}>{core}</{tag}>{trail}"


def tag_link(raw: str) -> str:
    """Hashtag as a link to its tag page, relative to posts/YYYY/MM-DD-id/."""
    tag = raw.lstrip("#").lower()
    return f"[\\#{raw.lstrip('#')}](../../../tags/{quote(tag)}/)"


def entity_to_md(ent: dict) -> str:
    etype = ent.get("type", "plain")
    raw = ent.get("text", "")
    if etype == "pre":
        lang = ent.get("language", "")
        return f"\n```{lang}\n{raw.strip(chr(10))}\n```\n"
    if etype == "code":
        tick = "``" if "`" in raw else "`"
        return f"{tick}{raw}{tick}"
    if etype == "text_link":
        return f"[{escape_md(raw)}]({ent.get('href', '')})"
    if etype in ("link", "url"):
        return f"<{raw}>" if raw.startswith(("http://", "https://")) else raw
    if etype == "email":
        return f"<{raw}>"
    if etype == "mention":
        return f"[{raw}](https://t.me/{raw.lstrip('@')})"
    if etype == "blockquote":
        body = entities_to_md([{"type": "plain", "text": raw}])
        return "\n" + "\n".join("> " + line for line in body.split("\n")) + "\n"

    if etype == "hashtag":
        return tag_link(raw)
    if etype == "custom_emoji":
        return custom_emoji(raw, ent.get("document_id", ""))
    text = escape_md(raw)
    if etype == "bold":
        return wrap(text, "**")
    if etype == "italic":
        return wrap(text, "*")
    if etype == "strikethrough":
        return wrap(text, "~~")
    if etype == "underline":
        return f"<u>{text}</u>" if text.strip() else text
    if etype == "spoiler":
        return f'<span class="spoiler">{text}</span>' if text.strip() else text
    # plain, hashtag, cashtag, custom_emoji, phone, bot_command, mention_name...
    return text


def entities_to_md(entities: list) -> str:
    return "".join(entity_to_md(e) for e in entities)


def plain_text(msg: dict) -> str:
    if msg.get("rich_message"):
        return "\n".join(rich_plain(b) for b in msg["rich_message"].get("blocks", []))
    if msg.get("text_entities") is not None:
        return "".join(e.get("text", "") for e in msg["text_entities"])
    text = msg.get("text", "")
    if isinstance(text, str):
        return text
    return "".join(p if isinstance(p, str) else p.get("text", "") for p in text)


# --- "rich_message" posts (newer Telegram format: a tree of blocks) ---------

def rich_plain(node) -> str:
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return "".join(rich_plain(n) for n in node)
    if isinstance(node, dict):
        return rich_plain(node.get("text", ""))
    return ""


def rich_inline(node) -> str:
    if isinstance(node, list):
        return "".join(rich_inline(n) for n in node)
    if not isinstance(node, dict):
        return escape_md(node or "")
    t = node.get("type")
    inner = node.get("text", "")
    if t == "plain":
        return escape_md(inner if isinstance(inner, str) else rich_plain(inner))
    if t == "empty":
        return ""
    if t == "concat":
        return rich_inline(inner)
    if t == "code":
        raw = rich_plain(inner)
        tick = "``" if "`" in raw else "`"
        return f"{tick}{raw}{tick}"
    if t in ("link", "url"):
        label = rich_plain(inner)
        url = node.get("url") or label
        return f"<{url}>" if label == url else f"[{rich_inline(inner)}]({url})"
    marks = {"bold": "**", "italic": "*", "strikethrough": "~~"}
    if t in marks:
        return wrap(rich_inline(inner), marks[t])
    if t == "underline":
        return f"<u>{rich_inline(inner)}</u>"
    if t == "spoiler":
        return f'<span class="spoiler">{rich_inline(inner)}</span>'
    if t == "hashtag":
        return tag_link(rich_plain(inner))
    if t == "custom_emoji":
        return custom_emoji(rich_plain(inner), node.get("document_id", ""))
    # custom_emoji, mention, ... -> just the text
    return escape_md(inner) if isinstance(inner, str) else rich_inline(inner)


def rich_blocks_md(blocks: list, media: list) -> str:
    out = []
    for b in blocks:
        t = b.get("type")
        if t == "paragraph":
            out.append(rich_inline(b.get("text")).strip("\n"))
        elif t == "code":
            out.append(f"```{b.get('language', '')}\n{rich_plain(b.get('text')).strip(chr(10))}\n```")
        elif t == "list":
            ordered = b.get("kind") == "ordered"
            items = []
            for i, it in enumerate(b.get("items", []), 1):
                body = rich_inline(it.get("text")).strip("\n")
                if it.get("blocks"):
                    body = rich_blocks_md(it["blocks"], media)
                marker = f"{i}." if ordered else "-"
                pad = " " * (len(marker) + 1)
                lines = body.split("\n")
                items.append(marker + " " + "\n".join([lines[0]] + [pad + l if l else "" for l in lines[1:]]))
            out.append("\n\n".join(items))
        elif t == "photo" and b.get("photo"):
            media.append((b["photo"], "image"))
            md = media_md(Path(b["photo"]).name, "image")
            cap = rich_inline(b.get("caption", {}).get("text"))
            out.append(md + (f"\n*{cap.strip()}*" if cap.strip() else ""))
        elif t == "blockquote":
            body = rich_blocks_md(b["blocks"], media) if b.get("blocks") else rich_inline(b.get("text"))
            out.append("\n".join("> " + l for l in body.split("\n")))
        else:
            txt = rich_inline(b.get("text"))
            if txt.strip():
                out.append(txt)
    return "\n\n".join(x for x in out if x.strip())


def rich_nodes(node, ntype: str):
    if isinstance(node, list):
        for n in node:
            yield from rich_nodes(n, ntype)
    elif isinstance(node, dict):
        if node.get("type") == ntype:
            yield node
        for v in node.values():
            yield from rich_nodes(v, ntype)


def message_md(msg: dict) -> tuple:
    """Return (markdown, inline_media) for a message."""
    if msg.get("rich_message"):
        media = []
        return rich_blocks_md(msg["rich_message"].get("blocks", []), media).strip(), media
    entities = msg.get("text_entities")
    if entities is None:  # very old exports have only "text"
        text = msg.get("text", "")
        entities = (
            [{"type": "plain", "text": text}]
            if isinstance(text, str)
            else [p if isinstance(p, dict) else {"type": "plain", "text": p} for p in text]
        )
    return entities_to_md(entities).strip(), []


def hashtags(msg: dict) -> list:
    if msg.get("rich_message"):
        raw = [rich_plain(n) for n in rich_nodes(msg["rich_message"], "hashtag")]
    else:
        raw = [e["text"] for e in msg.get("text_entities", []) if e.get("type") == "hashtag"]
    return list(dict.fromkeys(t.lstrip("#").lower() for t in raw))


def make_title(msg: dict) -> str:
    for line in plain_text(msg).splitlines():
        line = re.sub(r"#[\w\d_]+", "", line).strip(" .,:;-—")
        line = re.sub(r"\s{2,}", " ", line)
        if line:
            if len(line) <= TITLE_MAX:
                return line
            cut = line[:TITLE_MAX].rsplit(" ", 1)[0].rstrip(" ,.:;-—")
            return cut + "…"
    return f"Пост #{msg['id']}"


def media_of(msg: dict) -> list:
    """Return [(relative_path_in_export, kind)] for a message."""
    out = []
    if msg.get("photo"):
        out.append((msg["photo"], "image"))
    f = msg.get("file")
    if f:
        mtype = msg.get("media_type", "")
        if mtype == "sticker":
            pass  # stickers add little on the web
        elif mtype in VIDEO_TYPES:
            out.append((f, "video"))
        elif mtype in AUDIO_TYPES:
            out.append((f, "audio"))
        elif (msg.get("mime_type") or "").startswith("image/"):
            out.append((f, "image"))
        else:
            out.append((f, "file"))
    return out


def group_albums(messages: list) -> list:
    """Merge album items (media-only messages sent together) into one post."""
    posts = []
    for msg in messages:
        ts = int(msg.get("date_unixtime", 0))
        has_text = bool(plain_text(msg).strip())
        prev = posts[-1] if posts else None
        if (
            prev
            and media_of(msg)
            and abs(ts - prev["ts"]) <= ALBUM_WINDOW_SEC
            and any(media_of(m) for m in prev["msgs"])
            and not (has_text and any(plain_text(m).strip() for m in prev["msgs"]))
        ):
            prev["msgs"].append(msg)
            continue
        posts.append({"ts": ts, "msgs": [msg]})
    return posts


def media_md(name: str, kind: str) -> str:
    name = quote(name)
    if kind == "image":
        return f"![]({name})"
    if kind == "video":
        return f'<video controls preload="metadata" src="{name}"></video>'
    if kind == "audio":
        return f'<audio controls src="{name}"></audio>'
    return f"[📎 {name}]({name})"


def yaml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


TAG_LINK = re.compile(r"\[\\#[^\]]+\]\([^)]*\)")


def norm(text: str) -> str:
    text = re.sub(r"<[^>]+>|\\|\*\*|~~|(?<!\w)\*|\*(?!\w)", "", text)
    return re.sub(r"\s+", " ", text).strip(" .,:;-—!?")


def drop_title_line(md: str, title: str) -> str:
    """Remove the first text line when it just repeats the post title."""
    if title.endswith("…"):
        return md
    lines = md.split("\n")
    for i, line in enumerate(lines):
        tags = TAG_LINK.findall(line)
        rest = TAG_LINK.sub("", line)
        if not rest.strip():
            continue  # empty line or hashtags only
        if line.lstrip().startswith(("```", "- ", "> ", "![", "<video", "<audio")):
            return md
        if norm(rest) != norm(title):
            return md
        lines[i] = " ".join(tags)
        out = "\n".join(lines)
        return re.sub(r"\n{3,}", "\n\n", out).strip()
    return md


def main_msg_of(post: dict) -> dict:
    """The message that carries the caption; it defines the post id and date."""
    return next((m for m in post["msgs"] if plain_text(m).strip()), post["msgs"][0])


def render_post(post: dict, export_dir: Path, bundle: Path, channel: str, stats: dict) -> str:
    msgs = post["msgs"]
    main = main_msg_of(post)
    date = datetime.fromisoformat(main["date"])

    media_lines = []
    for m in msgs:
        for rel, kind in media_of(m):
            src = export_dir / rel
            if not src.is_file():
                stats["missing_media"] += 1
                continue
            dst = bundle / src.name
            shutil.copy2(src, dst)
            media_lines.append(media_md(src.name, kind))

    body_parts = []
    if main.get("forwarded_from"):
        body_parts.append(f"*Переслано из: {escape_md(main['forwarded_from'])}*")
    text_md, inline_media = message_md(main)
    for rel, _ in inline_media:
        src = export_dir / rel
        if src.is_file():
            shutil.copy2(src, bundle / src.name)
        else:
            stats["missing_media"] += 1
    title = make_title(main)
    text_md = drop_title_line(text_md, title)
    # Telegram shows attached media above the caption.
    if media_lines:
        body_parts.append("\n\n".join(media_lines))
    if text_md:
        body_parts.append(text_md)

    fm = [
        "---",
        f"title: {yaml_str(title)}",
        f"date: {date.isoformat()}",
    ]
    if main.get("edited"):
        fm.append(f"lastmod: {datetime.fromisoformat(main['edited']).isoformat()}")
    tags = hashtags(main)
    if tags:
        fm.append("tags: [" + ", ".join(yaml_str(t) for t in tags) + "]")
    fm.append(f"telegram_id: {main['id']}")
    if channel:
        url = f"https://t.me/{channel}/{main['id']}"
        fm.append(f"telegram_url: {yaml_str(url)}")
    fm.append("---")
    return "\n".join(fm) + "\n\n" + "\n\n".join(body_parts) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export", required=True, type=Path, help="Telegram export dir (contains result.json)")
    ap.add_argument("--channel", default="", help="public channel username, for t.me links")
    ap.add_argument("--out", default="content/posts", type=Path)
    ap.add_argument("--static", default="static", type=Path, help="Hugo static dir (custom emoji go to <static>/emoji)")
    ap.add_argument("--force", action="store_true", help="overwrite posts that already exist")
    args = ap.parse_args()

    result = args.export.expanduser() / "result.json"
    if not result.is_file():
        print(f"error: {result} not found", file=sys.stderr)
        return 1
    data = json.loads(result.read_text(encoding="utf-8"))
    EMOJI["export"], EMOJI["static"] = args.export.expanduser(), args.static
    messages = [m for m in data.get("messages", []) if m.get("type") == "message"]

    stats = {"written": 0, "skipped": 0, "empty": 0, "missing_media": 0}
    for post in group_albums(messages):
        main_msg = main_msg_of(post)
        if not any(plain_text(m).strip() or media_of(m) or m.get("rich_message") for m in post["msgs"]):
            stats["empty"] += 1  # polls, stickers-only, etc.
            continue
        date = datetime.fromisoformat(main_msg["date"])
        bundle = args.out / f"{date:%Y}" / f"{date:%m-%d}-{main_msg['id']}"
        index = bundle / "index.md"
        if index.exists() and not args.force:
            stats["skipped"] += 1
            continue
        bundle.mkdir(parents=True, exist_ok=True)
        index.write_text(
            render_post(post, args.export.expanduser(), bundle, args.channel, stats),
            encoding="utf-8",
        )
        stats["written"] += 1

    print(
        f"channel: {data.get('name', '?')} | written {stats['written']}, "
        f"skipped (exist) {stats['skipped']}, empty {stats['empty']}, "
        f"missing media {stats['missing_media']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
