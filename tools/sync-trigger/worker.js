// Cloudflare Worker: starts the Telegram sync workflow on a reliable schedule.
// GitHub's own cron skips many runs, and Telegram keeps bot updates for 24h only.
// GH_TOKEN is a Worker secret (fine-grained PAT: repo "blog", Actions read/write).
const URL_DISPATCH =
  "https://api.github.com/repos/kruchkov-alexandr/blog/actions/workflows/telegram-sync.yml/dispatches";

async function dispatch(env) {
  const res = await fetch(URL_DISPATCH, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GH_TOKEN}`,
      Accept: "application/vnd.github+json",
      "User-Agent": "blog-sync-trigger",
      "X-GitHub-Api-Version": "2022-11-28",
    },
    body: JSON.stringify({ ref: "main" }),
  });
  if (res.status !== 204) {
    throw new Error(`dispatch failed: ${res.status} ${await res.text()}`);
  }
}

export default {
  async scheduled(_event, env, ctx) {
    ctx.waitUntil(dispatch(env));
  },
};
