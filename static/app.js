/* global fetch, hljs */

const THEME_KEY = "sstiLabTheme";
const NOTES_KEY = "sstiLabNotes_v1";
const ENGINE_KEY = "sstiLabEngine";

const $ = (id) => document.getElementById(id);

let levels = [];
let mode = "practice";
let engine = "jinja";
let previewTimer = null;
let notesTimer = null;

function getThemePreference() {
  return localStorage.getItem(THEME_KEY) || "system";
}

function effectiveUiTheme() {
  const p = getThemePreference();
  if (p === "light") return "light";
  if (p === "dark") return "dark";
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function applyHljsStylesheet() {
  const link = document.getElementById("hljsTheme");
  if (!link) return;
  const eff = effectiveUiTheme();
  const base = "https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.9.0/build/styles/";
  const url = base + (eff === "dark" ? "github-dark.min.css" : "github.min.css");
  if (link.getAttribute("href") !== url) {
    link.setAttribute("href", url);
  }
}

function hljsTry(el) {
  if (!el || typeof hljs === "undefined") return;
  const raw = el.textContent;
  if (!raw || !String(raw).trim()) return;
  el.removeAttribute("data-highlighted");
  try {
    hljs.highlightElement(el);
  } catch {
    /* ignore */
  }
}

function setMode(next) {
  mode = next === "god" ? "god" : "practice";
  const btn = $("btnMode");
  btn.textContent = mode === "god" ? "切换为练习模式" : "切换为上帝模式";
  $("godPanel").classList.toggle("hidden", mode !== "god");
  $("sourcePanel").classList.toggle("hidden", mode !== "god");
  if (mode === "god") {
    void loadSource();
  }
}

function setEchoHeight(px) {
  document.documentElement.style.setProperty("--echo-max-height", `${px}px`);
  const lab = $("echoHeightVal");
  if (lab) lab.textContent = `${px}px`;
  try {
    localStorage.setItem("sstiLabEchoHeight", String(px));
  } catch {
    /* ignore */
  }
}

function loadEchoHeightFromStorage() {
  const raw = localStorage.getItem("sstiLabEchoHeight");
  const n = raw ? parseInt(raw, 10) : NaN;
  const range = $("echoHeight");
  if (!range) return;
  if (!Number.isFinite(n) || n < 120 || n > 900) return;
  range.value = String(n);
  setEchoHeight(n);
}

function currentLevelId() {
  return $("levelSelect").value || "0";
}

function currentTemplate() {
  return $("tplInput").value;
}

async function loadEngines() {
  const res = await fetch("/api/engines");
  const data = await res.json();
  const sel = $("engineSelect");
  sel.innerHTML = "";
  for (const e of data.engines || [{ id: "jinja", title: "Jinja2" }]) {
    const opt = document.createElement("option");
    opt.value = e.id;
    opt.textContent = e.title || e.id;
    sel.appendChild(opt);
  }
  const saved = localStorage.getItem(ENGINE_KEY);
  if (saved && [...sel.options].some((o) => o.value === saved)) {
    sel.value = saved;
  }
  engine = sel.value || "jinja";
}

async function loadLevels() {
  const res = await fetch(`/api/levels?engine=${encodeURIComponent(engine)}`);
  const data = await res.json();
  levels = data.levels || [];
  const sel = $("levelSelect");
  sel.innerHTML = "";
  for (const lv of levels) {
    const opt = document.createElement("option");
    opt.value = lv.id;
    opt.textContent = lv.title;
    sel.appendChild(opt);
  }
  if (!sel.value && levels[0]) sel.value = levels[0].id;
  paintLevelMeta();
}

function paintLevelMeta() {
  const id = currentLevelId();
  const lv = levels.find((x) => x.id === id);
  $("levelMeta").textContent = lv ? lv.description || "" : "";
}

async function fetchPreview() {
  const params = new URLSearchParams({
    engine,
    level: currentLevelId(),
    mode,
    template: currentTemplate(),
  });
  const res = await fetch(`/api/template-preview?${params.toString()}`);
  const data = await res.json();
  if (mode === "god" && data.template_after_waf != null) {
    $("godTpl").textContent = data.template_after_waf;
  }
}

function schedulePreview() {
  if (previewTimer) window.clearTimeout(previewTimer);
  previewTimer = window.setTimeout(() => {
    void fetchPreview().catch(() => {});
  }, 350);
}

async function loadSource() {
  const params = new URLSearchParams({ engine, level: currentLevelId() });
  const res = await fetch(`/api/god/source?${params.toString()}`);
  const data = await res.json();
  const el = $("sourceCode");
  if (!data.ok) {
    el.textContent = data.error || "无法加载源码";
    el.className = "language-plaintext";
    hljsTry(el);
    return;
  }
  el.textContent = data.source || "";
  el.className = "language-python";
  hljsTry(el);
}

async function doRender() {
  $("statusLine").textContent = "请求中…";
  const body = {
    engine,
    level: currentLevelId(),
    mode,
    template: currentTemplate(),
  };
  try {
    const res = await fetch("/api/render", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    $("echoOut").textContent = data.output ?? "";
    if (mode === "god") {
      $("godTpl").textContent = data.template_after_waf ?? "";
      const errEl = $("godErr");
      if (data.error) {
        errEl.textContent = `${data.exception_type || "Error"}: ${data.error}`;
      } else {
        errEl.textContent = data.exception_type ? String(data.exception_type) : "（无异常）";
      }
      const blind = $("blindBlock");
      const blindPre = $("godBlind");
      if (data.blind_would_output != null && String(data.blind_would_output).length) {
        blind.classList.remove("hidden");
        blindPre.textContent = String(data.blind_would_output);
      } else {
        blind.classList.add("hidden");
        blindPre.textContent = "";
      }
    }
    $("statusLine").textContent = data.ok ? "完成" : "渲染失败或盲关未通过";
    $("statusLine").className = data.ok ? "muted ok" : "muted bad";
  } catch (e) {
    $("statusLine").textContent = String(e);
    $("statusLine").className = "muted bad";
  }
}

function bindNotes() {
  const ta = $("notesPad");
  try {
    ta.value = localStorage.getItem(NOTES_KEY) || "";
  } catch {
    ta.value = "";
  }
  ta.addEventListener("input", () => {
    if (notesTimer) window.clearTimeout(notesTimer);
    notesTimer = window.setTimeout(() => {
      try {
        localStorage.setItem(NOTES_KEY, ta.value);
      } catch {
        /* ignore */
      }
    }, 400);
  });
}

function bindDrawer() {
  const backdrop = $("drawerBackdrop");
  const drawer = $("payloadDrawer");
  const open = () => {
    backdrop.classList.add("open");
    drawer.classList.add("open");
    drawer.setAttribute("aria-hidden", "false");
    backdrop.setAttribute("aria-hidden", "false");
  };
  const close = () => {
    backdrop.classList.remove("open");
    drawer.classList.remove("open");
    drawer.setAttribute("aria-hidden", "true");
    backdrop.setAttribute("aria-hidden", "true");
  };
  $("fabBtn").addEventListener("click", open);
  $("drawerClose").addEventListener("click", close);
  backdrop.addEventListener("click", close);
  window.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") close();
  });
}

function drawerTitleForEngine(eng) {
  if (eng === "mako") return "Mako 常用片段";
  if (eng === "jinja") return "Jinja2 常用片段";
  if (eng === "tornado") return "Tornado 常用片段";
  return `${eng} 常用片段`;
}

async function loadSnippets(eng) {
  const list = $("snippetList");
  const titleEl = $("drawerTitle");
  if (titleEl) titleEl.textContent = drawerTitleForEngine(eng);
  list.innerHTML = "<p class='muted'>加载中…</p>";
  try {
    const res = await fetch(`/static/snippets/${eng}-payloads.json`);
    const items = await res.json();
    list.innerHTML = "";
    for (const it of items) {
      const wrap = document.createElement("div");
      wrap.className = "snippet";
      const h = document.createElement("h4");
      h.textContent = it.title || "片段";
      const pre = document.createElement("pre");
      pre.textContent = it.text || "";
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn";
      btn.textContent = "复制";
      btn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(it.text || "");
          btn.textContent = "已复制";
          window.setTimeout(() => {
            btn.textContent = "复制";
          }, 1200);
        } catch {
          btn.textContent = "失败";
        }
      });
      wrap.appendChild(h);
      wrap.appendChild(pre);
      wrap.appendChild(btn);
      list.appendChild(wrap);
    }
  } catch {
    list.innerHTML = `<p class='muted'>未能加载 static/snippets/${eng}-payloads.json。可在该路径放置同名 JSON。</p>`;
  }
}

function bindNav() {
  $("btnPrev").addEventListener("click", () => {
    const sel = $("levelSelect");
    const i = sel.selectedIndex;
    if (i > 0) {
      sel.selectedIndex = i - 1;
      paintLevelMeta();
      schedulePreview();
      if (mode === "god") void loadSource();
    }
  });
  $("btnNext").addEventListener("click", () => {
    const sel = $("levelSelect");
    const i = sel.selectedIndex;
    if (i < sel.options.length - 1) {
      sel.selectedIndex = i + 1;
      paintLevelMeta();
      schedulePreview();
      if (mode === "god") void loadSource();
    }
  });
}

async function boot() {
  $("themeSelect").value = getThemePreference();
  applyHljsStylesheet();
  document.documentElement.setAttribute("data-theme", getThemePreference());

  await loadEngines();
  $("engineSelect").value = engine;
  await loadLevels();

  bindNotes();
  bindDrawer();
  bindNav();

  $("themeSelect").addEventListener("change", () => {
    const v = $("themeSelect").value;
    localStorage.setItem(THEME_KEY, v);
    document.documentElement.setAttribute("data-theme", v);
    applyHljsStylesheet();
    const src = $("sourceCode");
    if (src && src.textContent) hljsTry(src);
  });
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if (getThemePreference() === "system") applyHljsStylesheet();
  });

  $("engineSelect").addEventListener("change", async () => {
    engine = $("engineSelect").value;
    localStorage.setItem(ENGINE_KEY, engine);
    await loadLevels();
    void loadSnippets(engine);
    schedulePreview();
    if (mode === "god") void loadSource();
  });

  $("levelSelect").addEventListener("change", () => {
    paintLevelMeta();
    schedulePreview();
    if (mode === "god") void loadSource();
  });

  $("tplInput").addEventListener("input", () => {
    schedulePreview();
  });

  $("btnMode").addEventListener("click", () => {
    setMode(mode === "god" ? "practice" : "god");
    schedulePreview();
    if (mode === "god") {
      void loadSource();
      void fetchPreview().catch(() => {});
    }
  });

  $("btnRender").addEventListener("click", () => void doRender());

  $("echoHeight").addEventListener("input", (ev) => {
    const v = parseInt(ev.target.value, 10);
    setEchoHeight(v);
  });

  loadEchoHeightFromStorage();
  void loadSnippets(engine);
  schedulePreview();
}

document.addEventListener("DOMContentLoaded", () => {
  void boot();
});
