# telegram-blog

Personal blog mirrored from the Telegram channel. Posts live in `content/posts/` as Markdown
(one Hugo page bundle per post, media next to `index.md`); the site is built with Hugo.

## Import the channel history (one-off)

1. Telegram Desktop → open the channel → ⋮ → Export chat history.
   Format: **JSON**; include photos, videos, files; size limit as high as needed.
2. Run:

   ```
   python3 tools/import_telegram.py --export ~/Downloads/Telegram\ Desktop/ChatExport_YYYY-MM-DD --channel makebreakreflect
   ```

   Re-running skips posts that already exist (pass `--force` to overwrite), so edits made in the repo are safe.

## Local preview

```
hugo server
```

## Deploy (GitHub Pages)

`.github/workflows/pages.yml` builds the site with Hugo and deploys it to GitHub Pages on every push to `main`.
`baseURL` is taken from the Pages settings at build time (custom domain included).

## New posts: Telegram bot

`.github/workflows/telegram-sync.yml` runs every 15 minutes: it reads new and edited channel posts
through the Bot API (`tools/telegram_bot_sync.py`), renders them with the same importer, commits,
and triggers the Pages deploy.

Setup: create a bot with @BotFather, add it to the channel as an admin, and store its token as the
`TELEGRAM_BOT_TOKEN` repository secret (never commit it). Deleted posts are not reported by the
Bot API — remove their folder from `content/posts/` by hand.

## License

Posts (text) are licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/):
reuse them for anything, including datasets and model training, as long as you credit the author
(Alexandr Kruchkov, https://t.me/makebreakreflect) and link to the original post.
Third-party images, screenshots and memes inside posts belong to their owners and are not covered.
