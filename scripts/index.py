#!/usr/bin/env python3
"""生成软件源站点。

根目录 index.html         版本列表 + 搜索 + 安装提示
<版本>/index.html        该版本全部包（搜索 + 按类型过滤 + 复制命令）

数据来源：每个版本目录的 index.json（包名→版本）、.apk 文件大小、state.json。
"""
import html
import json
import os
import time
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

CSS = """
:root{--bg:#f5f6f8;--card:#fff;--fg:#101418;--muted:#5f6b78;--line:#e4e7eb;--line-strong:#d3d9e0;
  --accent:#16a34a;--accent-2:#15803d;--soft:#f0fdf4;--warn:#d97706;--down:#dc2626;
  --radius:16px;--radius-sm:10px;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  --shadow:0 1px 2px rgba(16,24,40,.04),0 8px 24px -14px rgba(16,24,40,.18);
  --shadow-hover:0 2px 4px rgba(16,24,40,.05),0 16px 32px -18px rgba(16,24,40,.28)}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0b0f14;--card:#151b23;--fg:#e8eef5;
  --muted:#93a1b0;--line:#222b36;--line-strong:#33404e;--accent:#4ade80;--accent-2:#86efac;--soft:#08240f;
  --warn:#fbbf24;--down:#f87171;
  --shadow:0 1px 2px rgba(0,0,0,.35),0 10px 28px -16px rgba(0,0,0,.7);
  --shadow-hover:0 2px 6px rgba(0,0,0,.4),0 18px 36px -18px rgba(0,0,0,.8)}}
:root[data-theme=dark]{--bg:#0b0f14;--card:#151b23;--fg:#e8eef5;--muted:#93a1b0;--line:#222b36;
  --line-strong:#33404e;--accent:#4ade80;--accent-2:#86efac;--soft:#08240f;--warn:#fbbf24;--down:#f87171;
  --shadow:0 1px 2px rgba(0,0,0,.35),0 10px 28px -16px rgba(0,0,0,.7);
  --shadow-hover:0 2px 6px rgba(0,0,0,.4),0 18px 36px -18px rgba(0,0,0,.8)}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);line-height:1.6;-webkit-font-smoothing:antialiased;
  text-rendering:optimizeLegibility;font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC",
  "Hiragino Sans GB","Microsoft YaHei",sans-serif}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1040px;margin:0 auto;padding:40px 20px 72px}
.hero{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;margin-bottom:22px}
h1{margin:0;font-size:clamp(23px,4vw,31px);letter-spacing:-.025em;line-height:1.2;font-weight:650}
h1 .dot{color:var(--accent)}
.sub{margin:7px 0 0;color:var(--muted);font-size:13.5px}
.sub code{font-family:var(--mono);font-size:12.5px;background:var(--card);border:1px solid var(--line);
  padding:1px 6px;border-radius:6px}
.actions{display:flex;gap:8px;flex:none}
.btn{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);background:var(--card);
  color:var(--muted);border-radius:var(--radius-sm);padding:7px 13px;font-size:13px;cursor:pointer;
  transition:color .16s,border-color .16s,transform .16s}
.btn:hover{color:var(--fg);border-color:var(--line-strong)}
.btn:active{transform:translateY(1px)}

.icon-btn{padding:7px 9px}
.icon-btn svg{width:15px;height:15px;display:block}
.icon-btn .i-sun{display:none}
:root[data-theme=dark] .icon-btn .i-sun{display:block}
:root[data-theme=dark] .icon-btn .i-moon{display:none}
@media (prefers-color-scheme:dark){
  :root:not([data-theme=light]) .icon-btn .i-sun{display:block}
  :root:not([data-theme=light]) .icon-btn .i-moon{display:none}
}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}
.pill{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:5px 12px;
  font-size:13px;color:var(--muted);white-space:nowrap}
.pill b{color:var(--fg);font-variant-numeric:tabular-nums}
.pill.accent{background:var(--soft);border-color:#bbf7d0;color:var(--accent-2)}
:root[data-theme=dark] .pill.accent,:root:not([data-theme=light]) .pill.accent{border-color:#14532d}
.install{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);
  box-shadow:var(--shadow);padding:14px 16px;margin:0 0 18px}
.install .lbl{font-size:12px;color:var(--muted);letter-spacing:.03em;margin-bottom:8px}
.install .cmd{display:flex;align-items:center;justify-content:space-between;gap:12px}
.install pre{margin:0;font-family:var(--mono);font-size:13.5px;overflow-x:auto;line-height:1.7}
.copy{border:1px solid var(--line);background:transparent;color:var(--muted);border-radius:8px;
  padding:4px 10px;font-size:12px;cursor:pointer;flex:none;transition:.16s}
.copy:hover{color:var(--accent);border-color:var(--accent)}
.toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:0 0 14px}
.search{display:flex;align-items:center;gap:9px;flex:1 1 220px;min-width:0;background:var(--card);
  border:1px solid var(--line);border-radius:var(--radius-sm);padding:0 12px;color:var(--muted);
  transition:border-color .16s,box-shadow .16s}
.search:focus-within{border-color:var(--accent);box-shadow:0 0 0 3px rgba(22,163,74,.12)}
.search input{flex:1;min-width:0;border:0;outline:0;background:none;color:var(--fg);font-size:14px;padding:9px 0}
.search input::placeholder{color:var(--muted)}
kbd{font:11px var(--mono);color:var(--muted);border:1px solid var(--line);border-radius:5px;padding:1px 5px}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{border:1px solid var(--line);background:transparent;color:var(--muted);border-radius:999px;
  padding:6px 14px;font-size:13px;cursor:pointer;transition:.16s}
.chip:hover{color:var(--fg);border-color:var(--line-strong)}
.chip.on{background:var(--fg);border-color:var(--fg);color:var(--bg);font-weight:500}
.cards{display:grid;gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px;
  box-shadow:var(--shadow);transition:border-color .18s,transform .18s,box-shadow .18s;
  animation:rise .34s cubic-bezier(.22,.61,.36,1) both}
.card:hover{border-color:var(--line-strong);transform:translateY(-2px);box-shadow:var(--shadow-hover)}
@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.card h2{margin:0 0 10px;font-size:14.5px;font-weight:600;font-family:var(--mono);letter-spacing:-.01em;
  word-break:break-all;line-height:1.45}
.tag{display:inline-block;background:var(--soft);color:var(--accent-2);border:1px solid #bbf7d0;
  border-radius:999px;padding:1px 8px;font-size:11px;vertical-align:2px;margin-left:8px;font-weight:600}
:root[data-theme=dark] .tag,:root:not([data-theme=light]) .tag{border-color:#14532d}
.meta{display:flex;flex-wrap:wrap;gap:6px 16px;color:var(--muted);font-size:12.5px;margin-bottom:13px}
.meta b{color:var(--fg);font-variant-numeric:tabular-nums}
.row{display:flex;flex-wrap:wrap;gap:8px}
.chip-link{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:var(--radius-sm);
  padding:6px 12px;font-size:13px;color:var(--fg);transition:.16s}
.chip-link:hover{border-color:var(--accent);color:var(--accent);text-decoration:none}
.chip-link.primary{background:var(--accent);border-color:var(--accent);color:#fff}
.chip-link.primary:hover{background:var(--accent-2);color:#fff}

.group td{background:var(--bg);color:var(--muted);font-size:11.5px;letter-spacing:.04em;
  padding:8px 14px;border-bottom:1px solid var(--line);font-weight:600;text-transform:uppercase}
.group td em{float:right;font-style:normal;font-weight:400;letter-spacing:0;text-transform:none}
mark{background:rgba(22,163,74,.18);color:inherit;border-radius:3px;padding:0 1px}
.tools{display:flex;gap:6px;margin-left:auto}
.count{color:var(--muted);font-size:12.5px;margin:0 0 10px}
.table-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:var(--radius);
  background:var(--card);box-shadow:var(--shadow)}
table{width:100%;border-collapse:collapse;font-size:14px}
thead th{position:sticky;top:0;background:var(--card);text-align:left;color:var(--muted);font-weight:500;
  font-size:12px;padding:10px 14px;border-bottom:1px solid var(--line);z-index:2;white-space:nowrap}
tbody td{padding:9px 14px;border-bottom:1px solid var(--line);vertical-align:middle}
tbody tr:last-child td{border-bottom:0}
tbody tr:hover{background:var(--soft)}
td.name{font-family:var(--mono);font-size:12.5px;word-break:break-all;font-weight:500}
td.ver,td.size{color:var(--muted);white-space:nowrap;font-variant-numeric:tabular-nums;
  font-family:var(--mono);font-size:12px}
td.op{text-align:right;white-space:nowrap}
td.op a{font-size:12.5px}
.mini{border:1px solid var(--line);background:transparent;color:var(--muted);border-radius:7px;
  padding:2px 8px;font-size:11.5px;cursor:pointer;margin-left:8px;transition:.16s}
.mini:hover{color:var(--accent);border-color:var(--accent)}
.empty{grid-column:1/-1;text-align:center;padding:52px 20px;border:1px dashed var(--line);
  border-radius:var(--radius);color:var(--muted);font-size:14px}
.empty strong{display:block;color:var(--fg);margin-bottom:6px;font-size:15px}
.backlink{display:inline-block;margin:0 0 12px;font-size:13.5px;color:var(--muted)}
.backlink:hover{color:var(--accent)}
.about{margin-top:28px;padding:16px 18px;border:1px solid var(--line);border-radius:var(--radius);
  background:var(--card);color:var(--muted);font-size:12.5px;line-height:1.75}
.about h3{margin:0 0 8px;font-size:13px;color:var(--fg);font-weight:600}
.about ul{margin:6px 0 8px;padding-left:18px}
.about li{margin:3px 0}
.about a{color:var(--accent);text-decoration:none}
.about a:hover{text-decoration:underline}
.about pre{margin:9px 0;padding:9px 12px;background:var(--bg);border:1px solid var(--line);
  border-radius:8px;overflow-x:auto;font-family:var(--mono);font-size:12px;line-height:1.65}
.about code{font-family:var(--mono);font-size:12px;background:var(--bg);border:1px solid var(--line);
  padding:1px 5px;border-radius:5px;word-break:break-all}
.about pre code{background:none;border:0;padding:0;word-break:normal}
.about strong{color:var(--fg);font-weight:600}
.about .note{margin:10px 0 0;padding-top:10px;border-top:1px solid var(--line);font-size:12px}
.foot{margin-top:36px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);
  font-size:12px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px}
.foot code{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:1px 5px;
  font-family:var(--mono);font-size:11.5px;word-break:break-all}
.toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,16px);background:var(--fg);
  color:var(--bg);padding:9px 16px;border-radius:10px;font-size:13px;opacity:0;pointer-events:none;
  transition:.2s;z-index:20}
.toast.show{opacity:1;transform:translate(-50%,0)}
@media (max-width:640px){
  .wrap{padding:26px 14px 52px}
  .hero{flex-direction:column;gap:12px}
  .actions{width:100%;justify-content:flex-end}
  .search{flex-basis:100%}
  .chips{width:100%}
  .chip{flex:1;text-align:center;padding:6px 8px}
  kbd{display:none}
  thead th,tbody td{padding:8px 10px}
  .card{padding:15px 15px 13px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
"""

JS_COMMON = """
function toast(m){var t=document.getElementById('toast');if(!t)return;t.textContent=m;
  t.classList.add('show');clearTimeout(window.__tt);window.__tt=setTimeout(function(){t.classList.remove('show')},1400);}
document.addEventListener('click',function(e){
  var b=e.target.closest('[data-copy]');
  if(b){navigator.clipboard.writeText(b.getAttribute('data-copy')).then(function(){toast('已复制');})
        .catch(function(){toast('复制失败，请手动选择');});}
  var t=e.target.closest('[data-theme-toggle]');
  if(t){var r=document.documentElement;
    var dark=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;
    var next=dark?'light':'dark';r.dataset.theme=next;try{localStorage.setItem('kmod-theme',next)}catch(_){}}
});
document.addEventListener('keydown',function(e){
  if(e.key==='/'&&['INPUT','TEXTAREA'].indexOf(document.activeElement.tagName)<0){
    var q=document.getElementById('q');if(q){e.preventDefault();q.focus();}}
});
(function(){try{var s=localStorage.getItem('kmod-theme');if(s)document.documentElement.dataset.theme=s}catch(_){}})();
"""

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='8' fill='%2316a34a'/%3E"
           "%3Cpath d='M9 21l5-10 4 6 5-8' stroke='white' stroke-width='2.4' fill='none' "
           "stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")


FW_REPO = "https://github.com/239239xyz/ponwrt-airoha"          # 固件仓（Release 里下载固件）
FW_RELEASES = FW_REPO + "/releases"
SRC_REPO = "https://github.com/pbs05/ponwrt"                    # 上游源码仓

GH_ICON = ('<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>')
FW_BTN = ('<a class="btn icon-btn" href="' + FW_REPO + '" target="_blank" rel="noopener noreferrer"'
          ' aria-label="固件仓" title="固件仓（固件与源码构建）">' + GH_ICON + '</a>')


BJ = timezone(timedelta(hours=8))   # 北京时间 UTC+8


def bj_str(s):
    """把 state.json 里的 UTC 时间转成北京时间字符串。"""
    if not s or s == "-":
        return "-"
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc).astimezone(BJ).strftime("%Y-%m-%d %H:%M")
        except ValueError:
            continue
    return s[:16].replace("T", " ")


def bj_date(ts):
    """文件时间戳 → 北京时间日期。"""
    return datetime.fromtimestamp(ts, BJ).strftime("%Y-%m-%d %H:%M")


def human(n):
    if n >= 1048576:
        return f"{n / 1048576:.1f} MiB"
    if n >= 1024:
        return f"{n / 1024:.0f} KiB"
    return f"{n} B"


def page(title, body, extra_body="", desc="PonWrt 内核模块与插件软件源"):
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="{html.escape(desc)}">
<link rel="icon" href="{FAVICON}">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
{body}
<div class="toast" id="toast"></div>
<script>{JS_COMMON}</script>{extra_body}
</body>
</html>
"""


def scan():
    out = []
    for dirpath, dirnames, filenames in os.walk('.'):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith('.') and d != 'scripts')
        if 'packages.adb' in filenames:
            total, n = 0, 0
            for f in filenames:
                if f.endswith('.apk'):
                    n += 1
                    try:
                        total += os.path.getsize(os.path.join(dirpath, f))
                    except OSError:
                        pass
            date = bj_date(os.path.getmtime(os.path.join(dirpath, 'packages.adb')))
            out.append((dirpath[2:], n, total, date))
    return out


def classify(name):
    if name.startswith('kmod-'):
        return 'kmod'
    if 'i18n' in name:
        return 'i18n'
    return 'pkg'


def write_version_page(rel, n, total, date):
    d = os.path.join(ROOT, rel)
    pkgs = {}
    try:
        pkgs = json.load(open(os.path.join(d, 'index.json'))).get('packages', {})
    except (OSError, ValueError):
        pass

    rows = []
    for name, ver in sorted(pkgs.items()):
        try:
            sz = os.path.getsize(os.path.join(d, f"{name}-{ver}.apk"))
        except OSError:
            sz = 0
        rows.append({"n": name, "v": ver, "s": sz, "k": classify(name)})

    ver_name = rel.split('/')[-1]
    kmods = sum(1 for r in rows if r['k'] == 'kmod')
    plugins = sum(1 for r in rows if r['k'] == 'pkg')
    i18n = sum(1 for r in rows if r['k'] == 'i18n')
    depth = rel.count('/') + 1
    back = "../" * depth + "index.html"

    body = f"""<main class="wrap">
<a class="backlink" href="{back}">← 返回版本列表</a>
<header class="hero">
  <div>
    <h1 style="font-size:clamp(17px,3.2vw,23px);font-family:var(--mono)">{html.escape(ver_name)}</h1>
    <p class="sub">{date} 构建 · <code>{html.escape(rel.split('/')[-1])}</code></p>
  </div>
  <div class="actions">{FW_BTN}<button class="btn icon-btn" data-theme-toggle aria-label="切换主题" title="切换主题"><svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button></div>
</header>
<div class="pills">
  <span class="pill accent"><b>{len(rows)}</b> 个包</span>
  <span class="pill">内核模块 <b>{kmods}</b></span>
  <span class="pill">插件 <b>{plugins}</b></span>
  <span class="pill">翻译 <b>{i18n}</b></span>
  <span class="pill"><b>{human(total)}</b></span>
</div>
<div class="toolbar">
  <label class="search">
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
    <input id="q" type="search" placeholder="搜索包名或版本…" autocomplete="off" spellcheck="false">
    <kbd>/</kbd>
  </label>
  <div class="chips" id="chips">
    <button class="chip on" data-kind="all">全部</button>
    <button class="chip" data-kind="kmod">内核模块</button>
    <button class="chip" data-kind="pkg">插件</button>
    <button class="chip" data-kind="i18n">翻译</button>
  </div>
  <div class="tools">
    <button class="chip" id="sort">按大小排序</button>
    <button class="chip" id="copySel">复制安装命令</button>
  </div>
</div>
<p class="count" id="count"></p>
<div class="table-wrap"><table>
<thead><tr><th>包名</th><th>版本</th><th>大小</th><th></th></tr></thead>
<tbody id="rows"></tbody>
</table></div>
<section class="about">
  <h3>为什么有这个源</h3>
  <p><a href="https://github.com/239239xyz/ponwrt-airoha" target="_blank" rel="noopener noreferrer">ponwrt-airoha</a>
  产出的固件是<strong>精简版</strong>：镜像里只带系统必需的组件，第三方应用一概不打包。
  好处是体积小、启动快、升级干净，代价是想要什么得自己装。</p>
  <p>装，就绕不开内核模块的版本问题。OpenWrt 的内核模块在打包那一刻就和内核版本绑死了：</p>
  <pre><code>kmod-tun  依赖  kernel (=6.18.60~650e59d9…-r1)</code></pre>
  <p><code>~</code> 后面那串是 vermagic，由内核源码和板级补丁算出来。固件和官方源用的不是同一份源码，
  算出的值对不上；官方源里也没有 Airoha AN7581 / AN7583 这套内核的模块。于是想装个
  <code>kmod-tun</code>，等来的只是一句「依赖无法满足」。</p>
  <p>这个源补的就是这个缺口：用<strong>和固件完全相同的上游提交、相同的补丁、相同的 vermagic</strong>
  编译，只发布用得上的模块和插件。</p>
  <p>固件保持精简，想扩展的时候来这里装：</p>
  <ul>
    <li>目录名里的 <code>~vermagic</code> 和固件内核一致，装得上</li>
    <li>系统包（<code>kernel</code>、<code>libc</code>、<code>base-files</code>）强制排除，不会误升级内核</li>
    <li>需要什么装什么，不必为了一个功能重刷整机固件</li>
    <li>只保留最近 3 个内核版本，第 4 个出现时自动删掉最旧的</li>
  </ul>
</section>
<section class="about">
  <h3>关于</h3>
  <p>本站分发的二进制包由以下公开源码编译而来：</p>
  <ul>
    <li>固件源码：<a href="https://github.com/pbs05/ponwrt" target="_blank" rel="noopener noreferrer">pbs05/ponwrt</a>（GPL-2.0-only）</li>
    <li>构建配置与工作流：<a href="https://github.com/239239xyz/ponwrt-airoha" target="_blank" rel="noopener noreferrer">239239xyz/ponwrt-airoha</a></li>
    <li>第三方插件：
      <a href="https://github.com/vad-b/luci-app-tailscale-ng" target="_blank" rel="noopener noreferrer">luci-app-tailscale-ng</a>（GPL-3.0）、
      <a href="https://github.com/sbwml/luci-app-mosdns" target="_blank" rel="noopener noreferrer">luci-app-mosdns / mosdns</a>（GPL-3.0）、
      <a href="https://github.com/muink/openwrt-natmapt" target="_blank" rel="noopener noreferrer">natmapt</a>（MIT / Apache-2.0）、
      <a href="https://github.com/huladabang/luci-theme-maofan" target="_blank" rel="noopener noreferrer">maofan 主题</a>（Apache-2.0）
    </li>
  </ul>
  <p class="note">本项目与 OpenWrt、ImmortalWrt、Nokia、Airoha 官方无关，不代表其立场。
  部分固件组件（如无线/网卡固件）版权归原厂所有，随固件整体分发。源码均可从上述仓库获取，符合 GPL 要求。</p>
</section>
<div class="foot">
  <span>安装：<code>apk update &amp;&amp; apk add &lt;包名&gt;</code> · 只建议 apk add，不要 apk upgrade</span>
  <span>固件仓：<a href="{FW_REPO}" target="_blank" rel="noopener noreferrer">ponwrt-airoha</a>
        · 源码仓：<a href="{SRC_REPO}" target="_blank" rel="noopener noreferrer">pbs05/ponwrt</a></span>
</div>
</main>"""

    data = json.dumps(rows, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    js = f"""<script>
const DATA={data};
const tbody=document.getElementById('rows'),q=document.getElementById('q'),
      cnt=document.getElementById('count'),chips=document.getElementById('chips'),
      sortBtn=document.getElementById('sort'),copyBtn=document.getElementById('copySel');
const LABEL={{kmod:'内核模块',pkg:'插件',i18n:'中文翻译'}};
let kind='all', sort='name';
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function fmt(n){{if(n>=1048576)return (n/1048576).toFixed(1)+' MiB';if(n>=1024)return (n/1024).toFixed(0)+' KiB';return n+' B'}}
function hl(text,term){{
  if(!term)return esc(text);
  const i=text.toLowerCase().indexOf(term);
  if(i<0)return esc(text);
  return esc(text.slice(0,i))+'<mark>'+esc(text.slice(i,i+term.length))+'</mark>'+esc(text.slice(i+term.length));
}}
function current(){{
  const term=q.value.trim().toLowerCase();
  let list=DATA.filter(function(p){{
    if(kind!=='all'&&p.k!==kind)return false;
    return !term||p.n.toLowerCase().indexOf(term)>=0||p.v.toLowerCase().indexOf(term)>=0;
  }});
  list.sort(function(a,b){{
    if(sort==='size')return b.s-a.s;
    return a.n.localeCompare(b.n);
  }});
  return {{list:list,term:term}};
}}
function render(){{
  const r=current(), list=r.list, LIMIT=3000;
  const groups={{kmod:[],pkg:[],i18n:[]}};
  list.forEach(function(p){{(groups[p.k]||groups.pkg).push(p)}});
  let html='';
  ['kmod','pkg','i18n'].forEach(function(k){{
    if(!groups[k].length)return;
    html+='<tr class="group"><td colspan="4">'+LABEL[k]+'<em>'+groups[k].length+'</em></td></tr>';
    html+=groups[k].slice(0,LIMIT).map(function(p){{
      const file=encodeURIComponent(p.n)+'-'+encodeURIComponent(p.v)+'.apk';
      return '<tr><td class="name">'+hl(p.n,r.term)+'</td><td class="ver">'+hl(p.v,r.term)+'</td>'
        +'<td class="size">'+fmt(p.s)+'</td>'
        +'<td class="op"><a href="'+file+'">下载</a>'
        +'<button class="mini" data-copy="apk add '+esc(p.n)+'">复制</button></td></tr>';
    }}).join('');
  }});
  tbody.innerHTML=html;
  cnt.textContent='显示 '+Math.min(list.length,LIMIT)+' / '+list.length+' 个包';
  copyBtn.dataset.copy='apk add '+list.slice(0,50).map(function(p){{return p.n}}).join(' ');
  copyBtn.title='复制当前筛选结果的安装命令（最多 50 个）';
}}
q.addEventListener('input',render);
chips.addEventListener('click',function(e){{
  const b=e.target.closest('.chip');if(!b||b.id==='sort'||b.id==='copySel')return;
  Array.prototype.forEach.call(chips.querySelectorAll('.chip'),function(c){{c.classList.toggle('on',c===b)}});
  kind=b.dataset.kind;render();
}});
sortBtn.addEventListener('click',function(){{
  sort=sort==='name'?'size':'name';
  sortBtn.textContent=sort==='name'?'按大小排序':'按名称排序';
  render();
}});
copyBtn.addEventListener('click',render);
render();
</script>"""
    open(os.path.join(d, 'index.html'), 'w').write(page(f"{ver_name} · 包列表", body, js))


def main():
    try:
        state = json.load(open('state.json'))
    except (OSError, ValueError):
        state = {}

    entries = scan()
    keep = state.get('keep') or []
    if keep:
        order = {k: i for i, k in enumerate(keep)}
        entries.sort(key=lambda e: order.get(os.path.basename(e[0]), 99))
    else:
        entries.sort(reverse=True)

    total_pkgs = sum(e[1] for e in entries)
    total_size = sum(e[2] for e in entries)
    latest = state.get('latest', '-')
    updated = bj_str(state.get('updated', '-'))
    up = (state.get('ponwrt') or state.get('tag') or '-')
    up = up[:10] if up != '-' else '-'

    cards = []
    for i, (rel, n, size, date) in enumerate(entries):
        base = os.path.basename(rel)
        is_latest = base == latest
        cards.append(f"""<article class="card" data-name="{html.escape(base)}" data-meta="{n} {human(size)} {date}" style="animation-delay:{min(i*40,240)}ms">
  <h2>{html.escape(base)}{'<span class="tag">最新</span>' if is_latest else ''}</h2>
  <div class="meta"><span><b>{n}</b> 个包</span><span><b>{human(size)}</b></span><span>{date}</span></div>
  <div class="row">
    <a class="chip-link primary" href="{html.escape(rel)}/index.html">浏览 {n} 个包</a>
    <a class="chip-link" href="{html.escape(rel)}/packages.adb">packages.adb</a>
    <a class="chip-link" href="{html.escape(rel)}/index.json">index.json</a>
  </div>
</article>""")

    if not cards:
        cards.append('<div class="empty"><strong>还没有可用版本</strong>等第一次构建推送后这里会出现。</div>')

    body = f"""<main class="wrap">
<header class="hero">
  <div>
    <h1><span class="dot">PonWrt</span> 软件源</h1>
    <p class="sub">PonWrt 固件 · 内核模块与插件 · 更新于 <b>{html.escape(updated)}</b> · 上游 <code>{html.escape(up)}</code></p>
  </div>
  <div class="actions">{FW_BTN}<button class="btn icon-btn" data-theme-toggle aria-label="切换主题" title="切换主题"><svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button></div>
</header>
<div class="pills">
  <span class="pill accent"><b>{len(entries)}</b> 个内核版本</span>
  <span class="pill"><b>{total_pkgs}</b> 个包</span>
  <span class="pill"><b>{human(total_size)}</b></span>
</div>
<div class="install">
  <div class="lbl">固件已内置本源，直接装</div>
  <div class="cmd">
    <pre>apk update &amp;&amp; apk add kmod-tun</pre>
    <button class="copy" data-copy="apk update && apk add kmod-tun">复制</button>
  </div>
</div>
<div class="toolbar">
  <label class="search">
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
    <input id="q" type="search" placeholder="搜索内核版本…" autocomplete="off" spellcheck="false">
    <kbd>/</kbd>
  </label>
</div>
<div class="cards" id="cards">{''.join(cards)}</div>
<section class="about">
  <h3>为什么有这个源</h3>
  <p><a href="https://github.com/239239xyz/ponwrt-airoha" target="_blank" rel="noopener noreferrer">ponwrt-airoha</a>
  产出的固件是<strong>精简版</strong>：镜像里只带系统必需的组件，第三方应用一概不打包。
  好处是体积小、启动快、升级干净，代价是想要什么得自己装。</p>
  <p>装，就绕不开内核模块的版本问题。OpenWrt 的内核模块在打包那一刻就和内核版本绑死了：</p>
  <pre><code>kmod-tun  依赖  kernel (=6.18.60~650e59d9…-r1)</code></pre>
  <p><code>~</code> 后面那串是 vermagic，由内核源码和板级补丁算出来。固件和官方源用的不是同一份源码，
  算出的值对不上；官方源里也没有 Airoha AN7581 / AN7583 这套内核的模块。于是想装个
  <code>kmod-tun</code>，等来的只是一句「依赖无法满足」。</p>
  <p>这个源补的就是这个缺口：用<strong>和固件完全相同的上游提交、相同的补丁、相同的 vermagic</strong>
  编译，只发布用得上的模块和插件。</p>
  <p>固件保持精简，想扩展的时候来这里装：</p>
  <ul>
    <li>目录名里的 <code>~vermagic</code> 和固件内核一致，装得上</li>
    <li>系统包（<code>kernel</code>、<code>libc</code>、<code>base-files</code>）强制排除，不会误升级内核</li>
    <li>需要什么装什么，不必为了一个功能重刷整机固件</li>
    <li>只保留最近 3 个内核版本，第 4 个出现时自动删掉最旧的</li>
  </ul>
</section>
<section class="about">
  <h3>关于</h3>
  <p>本站分发的二进制包由以下公开源码编译而来：</p>
  <ul>
    <li>固件源码：<a href="https://github.com/pbs05/ponwrt" target="_blank" rel="noopener noreferrer">pbs05/ponwrt</a>（GPL-2.0-only）</li>
    <li>构建配置与工作流：<a href="https://github.com/239239xyz/ponwrt-airoha" target="_blank" rel="noopener noreferrer">239239xyz/ponwrt-airoha</a></li>
    <li>第三方插件：
      <a href="https://github.com/vad-b/luci-app-tailscale-ng" target="_blank" rel="noopener noreferrer">luci-app-tailscale-ng</a>（GPL-3.0）、
      <a href="https://github.com/sbwml/luci-app-mosdns" target="_blank" rel="noopener noreferrer">luci-app-mosdns / mosdns</a>（GPL-3.0）、
      <a href="https://github.com/muink/openwrt-natmapt" target="_blank" rel="noopener noreferrer">natmapt</a>（MIT / Apache-2.0）、
      <a href="https://github.com/huladabang/luci-theme-maofan" target="_blank" rel="noopener noreferrer">maofan 主题</a>（Apache-2.0）
    </li>
  </ul>
  <p class="note">本项目与 OpenWrt、ImmortalWrt、Nokia、Airoha 官方无关，不代表其立场。
  部分固件组件（如无线/网卡固件）版权归原厂所有，随固件整体分发。源码均可从上述仓库获取，符合 GPL 要求。</p>
</section>
<div class="foot">
  <span>固件仓：<a href="{FW_REPO}" target="_blank" rel="noopener noreferrer">ponwrt-airoha</a>
        （<a href="{FW_RELEASES}" target="_blank" rel="noopener noreferrer">下载固件</a>）
        · 源码仓：<a href="{SRC_REPO}" target="_blank" rel="noopener noreferrer">pbs05/ponwrt</a></span>
</div>
</main>"""

    js = """<script>
(function(){
  var q=document.getElementById('q'),box=document.getElementById('cards');
  var cards=[].slice.call(box.querySelectorAll('.card'));
  q.addEventListener('input',function(){
    var v=q.value.trim().toLowerCase(),shown=0,tip=box.querySelector('.empty.tmp');
    cards.forEach(function(c){
      var hit=!v||(c.dataset.name+' '+c.dataset.meta).toLowerCase().indexOf(v)>=0;
      c.style.display=hit?'':'none';if(hit)shown++;
    });
    if(!shown){if(!tip){tip=document.createElement('div');tip.className='empty tmp';
      tip.innerHTML='<strong>没有匹配的版本</strong>换个关键词试试。';box.appendChild(tip);}}
    else if(tip){tip.remove();}
  });
})();
</script>"""

    open('index.html', 'w').write(page('PonWrt 软件源', body, js))
    for rel, n, size, date in entries:
        write_version_page(rel, n, size, date)

    print(f'{len(entries)} 个版本，{total_pkgs} 个包，{human(total_size)}')


if __name__ == '__main__':
    main()
