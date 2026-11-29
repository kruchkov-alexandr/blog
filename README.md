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
