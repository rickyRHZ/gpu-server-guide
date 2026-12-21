"use strict";
const byId = id => document.getElementById(id);
const catalog = JSON.parse(byId("catalog").textContent);
const downloads = catalog.examples;
const servers = Object.keys(catalog.guides);
const picker = byId("server"), nav = byId("contents"), main = byId("guide"), search = byId("search");
const side = document.querySelector(".side");
const mobile = byId("mobile");
let sid, lang, sections, labels;
function node(tag, text, cls) {
  const el = document.createElement(tag);
  if (text) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}
function route(id, locale, index = 0) {
  return "#/" + id + "/" + locale + (index ? "/" + index : "");
}
function menu(open) {
  side.classList.toggle("open", open);
  mobile.setAttribute("aria-expanded", String(open));
}
function filter() {
  const term = search.value.toLowerCase().trim();
  let count = 0;
  [...nav.children].forEach((link, i) => {
    link.hidden = !sections[i].textContent.toLowerCase().includes(term);
    if (!link.hidden) count++;
  });
  byId("empty").hidden = !!count;
}
function focusSection(index) {
  [...nav.children].forEach((a, i) => {
    if (i + 1 === index) a.setAttribute("aria-current", "location");
    else a.removeAttribute("aria-current");
  });
  byId("language").href = route(sid, lang === "en" ? "zh" : "en", index);
}
function snippet(pre, local) {
  const box = node("div", "", "snippet");
  const bar = node("div", local ? labels.local : "Bash · " + sid, "toolbar");
  const btn = node("button", labels.copy);
  btn.setAttribute("aria-live", "polite");
  btn.onclick = async () => {
    try {
      await navigator.clipboard.writeText(pre.textContent.trimEnd());
      btn.textContent = labels.copied;
    } catch {
      const range = document.createRange();
      range.selectNodeContents(pre);
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      btn.textContent = labels.manual;
    }
    setTimeout(() => {btn.textContent = labels.copy;}, 1800);
  };
  bar.append(btn);
  pre.replaceWith(box);
  box.append(bar, pre);
}
function draw(id, locale) {
  sid = id;
  lang = locale;
  const zh = lang === "zh";
  labels = zh ? {
    title:"GPU 服务器使用指南", server:"服务器", search:"搜索本页内容", toc:"目录", none:"没有找到匹配的章节。",
    copy:"复制", copied:"已复制", manual:"请手动复制", local:"本地终端", downloads:"脚本下载",
    note:"以下是通用 PyTorch 示例，使用模拟数据。请在已分配的 GPU 作业内运行。服务器专用的提交脚本可通过开户邮件中的 Git 克隆命令获取。"
  } : {
    title:"GPU server guide", server:"Server", search:"Search this guide", toc:"Contents", none:"No matching sections.",
    copy:"Copy", copied:"Copied", manual:"Copy selection", local:"Local terminal", downloads:"Download scripts",
    note:"These PyTorch examples use synthetic data. Run them inside an allocated GPU job. Download the server-specific submission scripts using the Git clone command in your welcome email."
  };
  document.documentElement.lang = zh ? "zh-CN" : "en";
  document.title = labels.title + " · " + sid + " | DKU MP";
  byId("language").textContent = zh ? "English" : "中文";
  byId("server-label").textContent = labels.server;
  byId("empty").textContent = labels.none;
  search.placeholder = byId("search-label").textContent = labels.search;
  search.value = "";
  mobile.textContent = labels.toc + " ☰";
  nav.setAttribute("aria-label", labels.toc);
  picker.value = id;
  const page = catalog.guides[id][lang];
  main.replaceChildren(node("div", labels.server + " " + sid + "  /  Quick start", "eyebrow"),
                       node("h1", labels.title), node("p", page.intro, "lead"));
  nav.replaceChildren();
  const rows = [...page.sections, {name: labels.downloads}];
  sections = rows.map(({name, body}, i) => {
    const link = node("a");
    link.href = route(id, lang, i + 1);
    link.append(node("span", String(i + 1).padStart(2,"0")), name);
    link.onclick = () => {
      menu(false);
      search.value = "";
      filter();
      if (location.hash === link.hash) show();
    };
    nav.append(link);
    const section = node("section");
    section.append(node("h2", name));
    if (body) {
      // Only pre-rendered Markdown with raw HTML disabled, never URL or input text.
      section.insertAdjacentHTML("beforeend", body);
      section.querySelectorAll("pre").forEach(pre => snippet(pre, i === 0));
    } else {
      const files = node("div", "", "files");
      for (const [file, data] of Object.entries(downloads)) {
        const a = node("a", file + " ↓");
        a.download = file;
        a.href = "data:application/octet-stream;base64," + data;
        files.append(a);
      }
      section.append(node("p", labels.note), files);
    }
    main.append(section);
    return section;
  });
  byId("empty").hidden = true;
}
function show() {
  const [,id = servers[0], locale = "en", part] = location.hash.split("/");
  if (!servers.includes(id) || !["en","zh"].includes(locale)) {
    location.replace(route(servers[0],"en"));
    return;
  }
  menu(false);
  if (id !== sid || locale !== lang) draw(id, locale);
  const index = sections[Number(part) - 1] ? Number(part) : 0;
  if (index) sections[index-1].scrollIntoView();
  else window.scrollTo(0,0);
  focusSection(index);
}
servers.forEach(id => picker.add(new Option("GPU " + id, id)));
picker.onchange = () => {location.hash = route(picker.value, lang);};
mobile.onclick = () => menu(!side.classList.contains("open"));
search.oninput = filter;
search.onkeydown = e => {
  if (e.key === "Enter") nav.querySelector("a:not([hidden])")?.click();
  if (e.key === "Escape") {search.value = ""; filter();}
};
window.addEventListener("hashchange",show);
window.addEventListener("scroll",() => {
  if (!sections || side.classList.contains("open")) return;
  const current = sections.filter(s => s.getBoundingClientRect().top <= 98).length;
  const bottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
  focusSection(bottom ? sections.length : current);
},{passive:true});
show();
