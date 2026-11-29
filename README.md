# telegram-blog

Personal blog mirrored from the Telegram channel. Posts live in `content/posts/` as Markdown
(one Hugo page bundle per post, media next to `index.md`); the site is built with Hugo.

## Import the channel history (one-off)

1. Telegram Desktop → open the channel → ⋮ → Export chat history.
   Format: **JSON**; include photos, videos, files; size limit as high as needed.
2. Run:

   ```
   python3 tools/import_telegram.py --export ~/Downloads/Telegram\ Desktop/ChatExport_YYYY-MM-DD --channel kruchkov_alexandr
   ```

   Re-running skips posts that already exist (pass `--force` to overwrite), so edits made in the repo are safe.

## Local preview

```
hugo server
```

## Deploy (Cloudflare Pages)

Connect this repo in Cloudflare Pages: framework preset Hugo, build command `hugo --minify`,
output dir `public`, env var `HUGO_VERSION=0.170.1`. Every push to `main` redeploys.
Set `baseURL` in `hugo.toml` to the final domain.
