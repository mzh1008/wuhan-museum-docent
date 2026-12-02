# -*- coding: utf-8 -*-
"""构建 docent-web.html —— 武汉革命博物馆智能讲解员定制网页（方案 B）"""
import json, io, os

D = os.path.dirname(os.path.abspath(__file__))

u = json.load(open(D + r'\dataset.all.ui.json', encoding='utf-8'))
demo = json.load(open(D + r'\demo_script.json', encoding='utf-8'))['items']

SRC = [dict(cite=s['cite'].replace('纪律建设陈列', '纪律建设馆'),
            text=s['text'], part=s['part'],
            hall=s.get('hall', '').replace('纪律建设陈列', '纪律建设馆'),
            no=s.get('no', 0), total=s.get('total', 0))
       for s in u['src']]
DEMO = [dict(hall=d['hall'].replace('纪律建设陈列', '纪律建设馆'),
             q=d['q'], why=d.get('why', '')) for d in demo]

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>武汉革命博物馆 · 智能讲解员</title>
<style>
:root{
  --red-900:#5F0F0F; --red-800:#7A1620; --red-700:#8C1F28; --red-600:#A61B1B; --red-100:#F6E8E6;
  --gold-700:#9A6B24; --gold-600:#B8862E; --gold-400:#C9A063; --gold-200:#E8D5AE; --gold-100:#F5E9D2;
  --paper:#FAF6EE; --paper-2:#F3ECDC; --paper-3:#EDE3CE;
  --ink:#2B2118; --ink-2:#6B5B4A; --ink-3:#9B8B76;
  --line:rgba(140,31,40,.18); --line-gold:rgba(184,134,46,.35);
  --radius:12px;
  --shadow-card:0 1px 2px rgba(95,15,15,.06),0 4px 14px rgba(95,15,15,.08);
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%}
body{
  font-family:-apple-system,"PingFang SC","Microsoft YaHei","Segoe UI",sans-serif;
  background:var(--paper);color:var(--ink);font-size:15px;line-height:1.75;
  display:flex;flex-direction:column;
}
.serif{font-family:"Noto Serif SC","Songti SC","STSong","STZhongsong",serif}

/* ===== 顶部红幅 ===== */
header{
  background:var(--red-800);color:#fff;
  border-bottom:3px solid var(--gold-400);
  padding:0 20px;height:64px;display:flex;align-items:center;gap:14px;
  position:relative;flex-shrink:0;
}
header .emblem{
  width:38px;height:38px;border:2px solid var(--gold-400);border-radius:50%;
  display:flex;align-items:center;justify-content:center;flex-shrink:0;
}
header .emblem svg{width:22px;height:22px;fill:var(--gold-400)}
header .titles{flex:1;min-width:0}
header h1{font-size:18px;font-weight:600;letter-spacing:2px;line-height:1.2}
header .sub{font-size:11px;color:var(--gold-200);letter-spacing:4px;margin-top:2px}
#status{
  display:flex;align-items:center;gap:6px;font-size:12px;color:var(--gold-200);
  padding:4px 12px;border:1px solid rgba(201,160,99,.45);border-radius:999px;
  white-space:nowrap;cursor:default;
}
#status .dot{width:8px;height:8px;border-radius:50%;background:#7dd87d;flex-shrink:0}
#status.off .dot{background:#e06c60}

/* ===== 主体布局 ===== */
main{flex:1;display:flex;min-height:0}
/* 左侧：演示问题 */
aside{
  width:296px;flex-shrink:0;border-right:1px solid var(--line);
  background:var(--paper-2);display:flex;flex-direction:column;min-height:0;
}
aside .aside-head{
  padding:14px 16px 10px;border-bottom:1px solid var(--line-gold);
}
aside .aside-head .t{font-size:14px;font-weight:600;color:var(--red-700);letter-spacing:1px}
aside .aside-head .s{font-size:11px;color:var(--ink-3);margin-top:2px}
.hall-tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:10px 14px;border-bottom:1px solid var(--line)}
.hall-tab{
  font-size:12px;padding:5px 6px;border-radius:999px;cursor:pointer;
  border:1px solid var(--line-gold);color:var(--gold-700);background:transparent;
  transition:all .15s;text-align:center;white-space:nowrap;overflow:hidden;
}
.hall-tab:hover{background:var(--gold-100)}
.hall-tab.on{background:var(--red-700);color:#fff;border-color:var(--red-700)}
#qlist{flex:1;overflow-y:auto;padding:8px 12px 12px}
.qitem{
  padding:9px 11px;margin:6px 0;border-radius:9px;cursor:pointer;
  background:#fff;border:1px solid var(--line);transition:all .15s;
}
.qitem:hover{border-color:var(--red-600);box-shadow:var(--shadow-card);transform:translateX(2px)}
.qitem .q{font-size:13px;color:var(--ink);line-height:1.5}
.qitem .w{font-size:11px;color:var(--ink-3);margin-top:3px;display:none}
.qitem:hover .w{display:block}
.qitem.star .q::before{content:"★";color:var(--gold-600);margin-right:4px}

/* 右侧：聊天区 */
#chatwrap{flex:1;display:flex;flex-direction:column;min-width:0;min-height:0}
#chat{flex:1;overflow-y:auto;padding:22px 26px 10px}
.msg{display:flex;margin:0 auto 18px;max-width:820px}
.msg.user{justify-content:flex-end}
.bubble{max-width:82%;padding:13px 16px;border-radius:var(--radius);position:relative}
.msg.user .bubble{
  background:var(--red-700);color:#fff;border-bottom-right-radius:4px;
  box-shadow:var(--shadow-card);
}
.msg.bot .bubble{
  background:#fff;border:1px solid var(--line);border-left:3px solid var(--red-700);
  border-bottom-left-radius:4px;box-shadow:var(--shadow-card);
}
.bubble .who{
  font-size:11px;color:var(--ink-3);letter-spacing:1px;margin-bottom:5px;
}
.msg.user .who{color:rgba(255,255,255,.65);text-align:right}
.bubble .body{white-space:pre-wrap;word-break:break-word}
.bubble .body.streaming::after{
  content:"";display:inline-block;width:8px;height:15px;margin-left:3px;
  background:var(--gold-600);vertical-align:-2px;
  animation:blink 0.9s steps(1) infinite;
}
@keyframes blink{50%{opacity:0}}

/* 依据展签 */
.evidence{
  margin-top:11px;background:var(--paper-2);
  border:1px solid var(--line-gold);border-radius:9px;overflow:hidden;
}
.evidence .ev-head{
  display:flex;align-items:center;gap:9px;padding:8px 11px;cursor:pointer;
  user-select:none;
}
.evidence .seal{
  flex-shrink:0;width:26px;height:26px;background:var(--red-700);color:#fff;
  border-radius:5px;display:flex;align-items:center;justify-content:center;
  font-size:10px;line-height:1.05;letter-spacing:0;font-weight:600;
  box-shadow:inset 0 0 0 1.5px rgba(201,160,99,.55);
}
.evidence .ev-cite{flex:1;min-width:0;font-size:12.5px;color:var(--red-700);font-weight:600;line-height:1.45}
.evidence .ev-meta{font-size:11px;color:var(--ink-3);flex-shrink:0}
.evidence .ev-toggle{font-size:11px;color:var(--gold-700);flex-shrink:0;transition:transform .2s}
.evidence.open .ev-toggle{transform:rotate(90deg)}
.evidence .ev-body{
  display:none;padding:10px 13px 12px;border-top:1px dashed var(--line-gold);
  font-size:13px;color:var(--ink-2);line-height:1.9;
  max-height:300px;overflow-y:auto;
}
.evidence.open .ev-body{display:block}
.evidence mark{
  background:var(--gold-200);color:var(--red-800);padding:0 2px;border-radius:3px;
}

/* 提示条 */
.notice{
  max-width:820px;margin:0 auto 14px;padding:10px 14px;border-radius:9px;
  background:var(--red-100);border:1px solid rgba(166,27,27,.25);
  color:var(--red-800);font-size:13px;display:none;
}

/* 输入区 */
footer{
  flex-shrink:0;border-top:1px solid var(--line);background:var(--paper);
  padding:14px 20px 16px;
}
#composer{max-width:820px;margin:0 auto;display:flex;gap:10px}
#qinput{
  flex:1;min-height:46px;max-height:140px;padding:11px 14px;
  border:1px solid var(--line-gold);border-radius:var(--radius);
  background:#fff;font:inherit;font-size:14.5px;line-height:1.6;
  color:var(--ink);resize:none;outline:none;transition:all .15s;
}
#qinput:focus{border-color:var(--red-700);box-shadow:0 0 0 3px rgba(140,31,40,.1)}
#qinput::placeholder{color:var(--ink-3)}
#send{
  width:52px;min-height:46px;border:none;border-radius:var(--radius);cursor:pointer;
  background:var(--red-700);color:#fff;font-size:17px;
  display:flex;align-items:center;justify-content:center;
  transition:all .15s;flex-shrink:0;
}
#send:hover:not(:disabled){background:var(--red-600);transform:translateY(-1px);box-shadow:var(--shadow-card)}
#send:disabled{opacity:.45;cursor:not-allowed}
#send:focus-visible,#qinput:focus-visible,.hall-tab:focus-visible,.qitem:focus-visible{
  outline:2px solid var(--gold-600);outline-offset:2px;
}
#hint{max-width:820px;margin:7px auto 0;font-size:11px;color:var(--ink-3);display:flex;justify-content:space-between;gap:10px}
#hint button{background:none;border:none;color:var(--gold-700);cursor:pointer;font-size:11px;text-decoration:underline;padding:2px}
#hint button:hover{color:var(--red-700)}

/* 移动端 */
@media (max-width:900px){
  aside{display:none;position:fixed;left:0;top:64px;bottom:0;z-index:40;width:280px;box-shadow:8px 0 24px rgba(0,0,0,.15)}
  aside.show{display:flex}
  #asidebtn{display:flex}
  .bubble{max-width:92%}
}
#asidebtn{
  display:none;width:38px;height:38px;border:1px solid rgba(201,160,99,.45);
  border-radius:8px;background:transparent;color:var(--gold-200);font-size:16px;
  align-items:center;justify-content:center;cursor:pointer;
}
</style>
</head>
<body>

<header>
  <button id="asidebtn" aria-label="打开问题菜单">☰</button>
  <div class="emblem" aria-hidden="true">
    <svg viewBox="0 0 24 24"><path d="M12 2L2 8l10 6 10-6-10-6zm0 13.5L2 9.5V11l10 6 10-6v-1.5l-10 6zM2 14v1.5l10 6 10-6V14l-10 6-10-6z"/></svg>
  </div>
  <div class="titles">
    <h1 class="serif">武汉革命博物馆 · 智能讲解员</h1>
    <div class="sub serif">纪律建设 · 农讲所 · 毛泽东旧居 · 中共五大会址</div>
  </div>
  <div id="status" role="status"><span class="dot"></span><span id="statustext">连接中…</span></div>
</header>

<main>
  <aside id="aside">
    <div class="aside-head">
      <div class="t serif">演示问题</div>
      <div class="s">点一下即可提问 · ★ 为推荐亮点</div>
    </div>
    <div class="hall-tabs" id="tabs"></div>
    <div id="qlist"></div>
  </aside>

  <div id="chatwrap">
    <div id="chat" aria-live="polite">
      <div class="msg bot">
        <div class="bubble">
          <div class="who">讲解员</div>
          <div class="body">您好，欢迎来到武汉革命博物馆。您可以点击左侧的演示问题，或直接向我提问——展览中的历史故事、文物来历、人物事迹，我都可以为您讲解。</div>
        </div>
      </div>
    </div>
    <div class="notice" id="offline">
      讲解服务未启动。请先双击运行「启动讲解员.bat」，稍候我会自动连接。
    </div>
    <footer>
      <div id="composer">
        <textarea id="qinput" rows="1" placeholder="向讲解员提问…（Enter 发送，Shift+Enter 换行）" aria-label="提问输入框"></textarea>
        <button id="send" aria-label="发送" title="发送">➤</button>
      </div>
      <div id="hint">
        <span>内容由 AI 生成，依据来自展陈讲解词原文</span>
        <button id="clear">清空对话</button>
      </div>
    </footer>
  </div>
</main>

<script>
"use strict";
var API = "http://127.0.0.1:8080/v1/chat/completions";
var HEALTH = "http://127.0.0.1:8080/health";
var THRESH = 0.12;
var MAX_TURNS = 3;

var SRC = __SRC__;
var DEMO = __DEMO__;

/* ---------- 检索层：bigram + IDF 余弦 ---------- */
var PUNCT = /[\s，。！？；：、“”‘’（）《》〈〉·—…,.!?;:"'()\[\]{}<>《》「」\n\r]/g;

function grams(t, n) {
  n = n || 2;
  var s = String(t).replace(PUNCT, "");
  var g = [];
  for (var i = 0; i <= s.length - n; i++) g.push(s.slice(i, i + n));
  return g;
}
var DF = {}, N = SRC.length;
SRC.forEach(function (s) {
  var seen = {};
  grams(s.text).forEach(function (g) { seen[g] = 1; });
  Object.keys(seen).forEach(function (g) { DF[g] = (DF[g] || 0) + 1; });
});
function idf(g) { return Math.log(1 + N / (1 + (DF[g] || 0))); }

function vec(t) {
  var v = {}, g;
  var gs = grams(t);
  for (var i = 0; i < gs.length; i++) {
    g = gs[i];
    v[g] = (v[g] || 0) + idf(g);
  }
  var norm = 0;
  Object.keys(v).forEach(function (k) { norm += v[k] * v[k]; });
  return { v: v, norm: Math.sqrt(norm) || 1 };
}
var SV = SRC.map(function (s) { return vec(s.text); });

function search(query, topk) {
  var qv = vec(query), out = [];
  for (var i = 0; i < SV.length; i++) {
    var dot = 0, keys = Object.keys(qv.v);
    for (var j = 0; j < keys.length; j++) {
      var k = keys[j];
      if (SV[i].v[k]) dot += qv.v[k] * SV[i].v[k];
    }
    out.push([dot / (qv.norm * SV[i].norm), i]);
  }
  out.sort(function (a, b) { return b[0] - a[0]; });
  return out.slice(0, topk || 1);
}

function sentences(t) {
  var out = [], cur = "";
  for (var i = 0; i < t.length; i++) {
    cur += t[i];
    if ("。！？；".indexOf(t[i]) >= 0) { out.push(cur); cur = ""; }
  }
  if (cur) out.push(cur);
  return out;
}
function markSentences(text, query) {
  var parts = sentences(text), probe = grams(query);
  var scores = [], i, j;
  for (i = 0; i < parts.length; i++) {
    var g = grams(parts[i]);
    if (!g.length) { scores.push(0); continue; }
    var uniq = {};
    for (j = 0; j < g.length; j++) uniq[g[j]] = 1;
    var n = Object.keys(uniq).length;
    if (!n) { scores.push(0); continue; }
    var hits = 0;
    for (var k in uniq) if (probe.indexOf(k) >= 0) hits++;
    var coverage = hits / n;
    var confidence = Math.min(1, n / 8);
    scores.push(coverage * confidence);
  }
  var best = Math.max.apply(null, scores.concat([0]));
  var th = Math.max(best * 0.4, 0.3);
  var marked = parts.map(function (p, idx) {
    return best > 0 && scores[idx] >= th;
  });
  var out = [], m = 0;
  while (m < parts.length) {
    if (marked[m]) {
      var seg = [];
      while (m < parts.length && marked[m]) { seg.push(esc(parts[m])); m++; }
      out.push("<mark>" + seg.join("") + "</mark>");
    } else { out.push(esc(parts[m])); m++; }
  }
  return out.join("");
}

/* ---------- 界面工具 ---------- */
var chat = document.getElementById("chat");
var qinput = document.getElementById("qinput");
var sendBtn = document.getElementById("send");
var statEl = document.getElementById("status");
var statusText = document.getElementById("statustext");
var offline = document.getElementById("offline");
var chatHistory = [];
var busy = false;

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function addMsg(role, text) {
  var wrap = document.createElement("div");
  wrap.className = "msg " + role;
  var who = role === "user" ? "您" : "讲解员";
  wrap.innerHTML = '<div class="bubble"><div class="who">' + who +
    '</div><div class="body">' + esc(text) + "</div></div>";
  chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
  return wrap.querySelector(".body");
}
function autoResize() {
  qinput.style.height = "auto";
  qinput.style.height = Math.min(140, qinput.scrollHeight) + "px";
}

/* ---------- 状态轮询 ---------- */
function ping() {
  fetch(HEALTH, { cache: "no-store" })
    .then(function (r) {
      var ok = r.ok;
      statEl.classList.toggle("off", !ok);
      statusText.textContent = ok ? "服务在线" : "服务离线";
      offline.style.display = ok ? "none" : "block";
    })
    .catch(function () {
      statEl.classList.add("off");
      statusText.textContent = "服务离线";
      offline.style.display = "block";
    });
}
ping();
setInterval(ping, 12000);

/* ---------- 依据卡片 ---------- */
function renderEvidence(bodyEl, question, answer) {
  var r = search(question + " " + answer, 1);
  if (!r.length || r[0][0] < THRESH) return;
  var s = SRC[r[0][1]];
  var shown = markSentences(s.text, question + " " + answer);
  var ev = document.createElement("div");
  ev.className = "evidence";
  ev.innerHTML =
    '<div class="ev-head" role="button" tabindex="0" aria-expanded="false">' +
      '<div class="seal">依据</div>' +
      '<div class="ev-cite serif">' + esc(s.cite) + "</div>" +
      '<div class="ev-meta">展陈讲解词</div>' +
      '<div class="ev-toggle">▶</div>' +
    "</div>" +
    '<div class="ev-body">' + shown + "</div>";
  var head = ev.querySelector(".ev-head");
  function tg() {
    ev.classList.toggle("open");
    head.setAttribute("aria-expanded", ev.classList.contains("open") ? "true" : "false");
  }
  head.addEventListener("click", tg);
  head.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); tg(); } });
  bodyEl.appendChild(ev);
}

/* ---------- 提问（流式） ---------- */
function ask(q) {
  if (busy || !q.trim()) return;
  busy = true;
  sendBtn.disabled = true;
  addMsg("user", q);
  chatHistory.push({ role: "user", content: q });
  var bodyEl = addMsg("bot", "");
  bodyEl.classList.add("streaming");
  var full = "";

  var msgs = chatHistory.slice(-MAX_TURNS * 2);
  fetch(API, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages: msgs, stream: true, max_tokens: 640, temperature: 0.7 })
  }).then(function (res) {
    if (!res.ok) throw new Error("HTTP " + res.status);
    var reader = res.body.getReader();
    var dec = new TextDecoder("utf-8");
    var buf = "";
    function pump() {
      return reader.read().then(function (r2) {
        if (r2.done) return;
        buf += dec.decode(r2.value, { stream: true });
        var lines = buf.split("\n");
        buf = lines.pop();
        for (var i = 0; i < lines.length; i++) {
          var ln = lines[i].trim();
          if (!ln.startsWith("data:")) continue;
          var payload = ln.slice(5).trim();
          if (payload === "[DONE]") continue;
          try {
            var j = JSON.parse(payload);
            var d = j.choices && j.choices[0] && j.choices[0].delta && j.choices[0].delta.content;
            if (d) { full += d; bodyEl.textContent = full; chat.scrollTop = chat.scrollHeight; }
          } catch (e) {}
        }
        return pump();
      });
    }
    return pump();
  }).then(function () {
    bodyEl.classList.remove("streaming");
    if (!full) full = "（没有收到回答，请稍后再试）";
    bodyEl.textContent = full;
    chatHistory.push({ role: "assistant", content: full });
    renderEvidence(bodyEl, q, full);
    chat.scrollTop = chat.scrollHeight;
  }).catch(function (e) {
    bodyEl.classList.remove("streaming");
    bodyEl.innerHTML = '<span style="color:#A61B1B">连接讲解服务失败：' + esc(e.message) +
      "。请确认「启动讲解员.bat」正在运行。</span>";
  }).finally(function () {
    busy = false;
    sendBtn.disabled = false;
    qinput.focus();
  });
}

/* ---------- 事件 ---------- */
sendBtn.addEventListener("click", function () { ask(qinput.value); qinput.value = ""; autoResize(); });
qinput.addEventListener("keydown", function (e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    ask(qinput.value); qinput.value = ""; autoResize();
  }
});
qinput.addEventListener("input", autoResize);
document.getElementById("clear").addEventListener("click", function () {
  if (busy) return;
  chatHistory = [];
  chat.innerHTML = "";
  addMsg("bot", "对话已清空。您还想了解哪段历史？");
});

/* ---------- 演示问题侧栏 ---------- */
var HALLS = [];
DEMO.forEach(function (d) { if (HALLS.indexOf(d.hall) < 0) HALLS.push(d.hall); });
var tabs = document.getElementById("tabs");
var qlist = document.getElementById("qlist");
var curHall = HALLS[0];
var HALL_DISPLAY = { "纪律建设馆": "纪律建设馆", "农讲所": "农讲所",
  "武昌毛泽东旧居": "毛泽东旧居", "中共五大会址": "中共五大会址" };
function renderTabs() {
  tabs.innerHTML = "";
  HALLS.forEach(function (h) {
    var b = document.createElement("button");
    b.className = "hall-tab" + (h === curHall ? " on" : "");
    b.textContent = HALL_DISPLAY[h] || h;
    b.title = h;
    b.addEventListener("click", function () { curHall = h; renderTabs(); renderQ(); });
    tabs.appendChild(b);
  });
}
function renderQ() {
  qlist.innerHTML = "";
  DEMO.forEach(function (d, i) {
    if (d.hall !== curHall) return;
    var el = document.createElement("div");
    el.className = "qitem" + (i % 5 === 0 ? " star" : "");
    el.setAttribute("tabindex", "0");
    el.setAttribute("role", "button");
    el.innerHTML = '<div class="q">' + esc(d.q) + '</div><div class="w">' + esc(d.why) + "</div>";
    el.addEventListener("click", function () {
      ask(d.q);
      document.getElementById("aside").classList.remove("show");
    });
    el.addEventListener("keydown", function (e) { if (e.key === "Enter") el.click(); });
    qlist.appendChild(el);
  });
}
renderTabs(); renderQ();
document.getElementById("asidebtn").addEventListener("click", function () {
  document.getElementById("aside").classList.toggle("show");
});
</script>
</body>
</html>
"""

html = HTML.replace('__SRC__', json.dumps(SRC, ensure_ascii=False))
html = html.replace('__DEMO__', json.dumps(DEMO, ensure_ascii=False))

out = D + r'\docent-web.html'
io.open(out, 'w', encoding='utf-8').write(html)
print('已生成:', out)
print('大小: %.1f KB' % (len(html) / 1024))
print('SRC %d 段 / DEMO %d 条' % (len(SRC), len(DEMO)))
