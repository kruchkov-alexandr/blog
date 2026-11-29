// Swap standard emoji fallbacks for Telegram custom emoji (webp / webm / Lottie json).
(() => {
  const els = document.querySelectorAll(".ce[data-ce]");
  if (!els.length) return;
  const base = document.documentElement.dataset.emojiBase || "/emoji/";
  // Safari cannot render transparent VP9 webm; keep the fallback emoji there.
  const isSafari = /^((?!chrome|chromium|android|crios|fxios|edg).)*safari/i.test(navigator.userAgent);
  let lottie;
  const loadLottie = () =>
    (lottie ||= new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = "https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie_light.min.js";
      s.onload = () => resolve(window.lottie);
      s.onerror = reject;
      document.head.appendChild(s);
    }));

  const swap = (el, node) => {
    el.setAttribute("aria-label", el.textContent);
    el.textContent = "";
    el.append(node);
    el.classList.add("ce-on");
  };

  const render = (el) => {
    const name = el.dataset.ce;
    const url = base + name;
    const ext = name.split(".").pop();
    if (ext === "webp") {
      const img = new Image();
      img.alt = el.textContent;
      img.onload = () => swap(el, img);
      img.src = url;
    } else if (ext === "webm" && !isSafari) {
      const v = document.createElement("video");
      Object.assign(v, { muted: true, loop: true, autoplay: true, playsInline: true, src: url });
      v.addEventListener("loadeddata", () => { swap(el, v); v.play().catch(() => {}); }, { once: true });
      el._player = v;
    } else if (ext === "json") {
      loadLottie().then((l) => {
        const box = document.createElement("span");
        swap(el, box);
        el._player = l.loadAnimation({ container: box, renderer: "svg", loop: true, autoplay: true, path: url });
      }).catch(() => {});
    }
  };

  const io = new IntersectionObserver((entries) => {
    for (const { target: el, isIntersecting } of entries) {
      if (isIntersecting && !el._rendered) { el._rendered = true; render(el); continue; }
      const p = el._player;
      if (p) isIntersecting ? p.play()?.catch?.(() => {}) : p.pause();
    }
  }, { rootMargin: "200px" });
  els.forEach((el) => io.observe(el));
})();
