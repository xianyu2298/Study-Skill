#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build a bidirectional-masked command reference (single-file HTML).

Input  : TSV or JSON listing (group, command, description) triples.
Output : A self-contained HTML file with per-row reveal and a global
         direction switch, plus print rules that hide all answers.

TSV format (UTF-8, tab separated, blank line separates groups):

    # 分组名可重复出现，相同名称自动合并
    Redis 数据结构	keys *	列出所有 key。<b>生产慎用</b>，会阻塞单线程。
    Redis 数据结构	ttl key	剩余秒数；-1 永不过期，-2 不存在。

JSON format:

    [{"group": "Redis 数据结构", "cmd": "keys *", "desc": "..."}]

Usage:
    python build_cmd_table.py list.tsv -o out.html --title "Day51-54 命令总表"
"""

import argparse
import html
import io
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- parsing

def parse_tsv(text):
    """Return [(group, cmd, desc)] preserving group order of first appearance."""
    rows = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            raise ValueError(
                "第 %d 行不是三列（组名 / 命令 / 说明），实际 %d 列。\n"
                "TSV 必须用制表符分隔，不是空格：\n  %s"
                % (lineno, len(parts), line[:80])
            )
        group, cmd, desc = parts[0].strip(), parts[1].strip(), "\t".join(parts[2:]).strip()
        if not group or not cmd:
            raise ValueError("第 %d 行的组名或命令为空：%s" % (lineno, line[:80]))
        rows.append((group, cmd, desc))
    return rows


def parse_json(text):
    data = json.loads(text)
    rows = []
    for i, item in enumerate(data, 1):
        try:
            rows.append((item["group"].strip(), item["cmd"].strip(), item.get("desc", "").strip()))
        except KeyError as exc:
            raise ValueError("JSON 第 %d 条缺少字段 %s" % (i, exc))
    return rows


def load_rows(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError("找不到输入文件：%s" % path)
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        return parse_json(text)
    return parse_tsv(text)


# ---------------------------------------------------------------- escaping

def esc_cmd(s):
    """Escape a command for use inside <code>. Command text is never raw HTML."""
    return html.escape(s, quote=False)


def esc_desc(s):
    """Escape bare ampersands only; descriptions may carry intentional tags."""
    return re.sub(r"&(?!(amp|lt|gt|quot|nbsp|#\d+);)", "&amp;", s)


# ---------------------------------------------------------------- template

PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Microsoft YaHei", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
    background: #f5f6f8; color: #222; margin: 0;
    padding: 22px 14px 56px; line-height: 1.6; font-size: 14.5px;
  }}
  .wrap {{ max-width: 1000px; margin: 0 auto; background: #fff; padding: 30px 32px 42px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}

  h1 {{ font-size: 23px; color: #1f4e79; margin: 0 0 6px; letter-spacing: .5px; }}
  .sub {{ color: #666; font-size: 13px; margin-bottom: 20px; }}
  h2 {{
    font-size: 17px; color: #2b5c8a; margin: 30px 0 4px;
    padding-bottom: 6px; border-bottom: 2px solid #dce6f0;
    page-break-after: avoid;
  }}
  h2 .cnt {{ font-size: 12px; color: #8a97a5; font-weight: normal; margin-left: 8px; }}

  .howto {{
    background: #f4f8fc; border-left: 4px solid #2b5c8a;
    padding: 12px 16px; margin: 0 0 18px; font-size: 13.5px; color: #33475b;
  }}
  .howto b {{ color: #1f4e79; }}
  .howto ol {{ margin: 5px 0 0 18px; padding: 0; }}
  .howto li {{ margin: 2px 0; }}

  table.cmds {{ border-collapse: collapse; width: 100%; margin: 8px 0 4px; font-size: 13.5px; }}
  table.cmds th {{
    background: #f2f6fa; color: #1f4e79; font-weight: 600;
    border: 1px solid #dde3ea; padding: 6px 10px; text-align: left;
  }}
  table.cmds td {{ border: 1px solid #e6ebf0; padding: 5px 10px; vertical-align: top; }}
  table.cmds tr:nth-child(even) td {{ background: #fbfcfd; }}
  table.cmds tr:hover td {{ background: #f6fafd; }}
  table.cmds td.c {{ white-space: nowrap; }}

  code {{
    font-family: Consolas, "Courier New", monospace; font-size: 12.8px;
    background: #eef2f6; color: #b03a2e; border-radius: 3px; padding: 1px 5px;
  }}
  td.c code {{ background: #eaf1f7; color: #1a4f7a; font-weight: 600; }}

  /* ===== 双向遮挡（纯 CSS，无 JS）=====
     默认：命令可见 / 说明遮住；反向：说明可见 / 命令遮住 */
  .rv {{ display: none; }}

  .mask, .cmdmask {{
    display: inline-block; cursor: pointer; user-select: none;
    background: #e4e9ee; color: #9aa5b1;
    border: 1px dashed #c2ccd6; border-radius: 3px;
    padding: 0 12px; font-size: 12px; line-height: 20px;
    white-space: nowrap; transition: background .12s;
  }}
  .mask::before {{ content: "\\25A8 点击揭晓"; }}
  .cmdmask::before {{ content: "\\25A8 揭晓"; }}
  .mask:hover, .cmdmask:hover {{ background: #d8e1e9; color: #6d7a88; }}

  .txt {{ display: none; color: #1f3b57; }}
  .cmd {{ display: inline; }}
  .cmdmask {{ display: none; }}

  tr:has(.rv:checked) .mask {{
    display: inline-block; padding: 0 6px;
    background: transparent; border-color: transparent; color: #a7b3bf;
  }}
  tr:has(.rv:checked) .mask::before {{ content: "\\21BA"; font-size: 13px; }}
  tr:has(.rv:checked) .mask:hover {{ background: #eef2f6; border-color: #d5dde5; color: #2b5c8a; }}
  tr:has(.rv:checked) .txt {{ display: inline; }}

  body:has(#flip:checked) .cmd {{ display: none; }}
  body:has(#flip:checked) .cmdmask {{ display: inline-block; }}
  body:has(#flip:checked) .mask {{ display: none; }}
  body:has(#flip:checked) .txt {{ display: inline; }}
  body:has(#flip:checked) tr:has(.rv:checked) .cmdmask {{
    display: inline-block; padding: 0 6px;
    background: transparent; border-color: transparent; color: #a7b3bf;
  }}
  body:has(#flip:checked) tr:has(.rv:checked) .cmdmask::before {{ content: "\\21BA"; font-size: 13px; }}
  body:has(#flip:checked) tr:has(.rv:checked) .cmd {{ display: inline; }}

  @supports not selector(:has(*)) {{
    .txt {{ display: none !important; }}
    .mask {{ display: inline-block !important; }}
    .cmdmask {{ display: none !important; }}
  }}

  .switchbar {{
    position: sticky; top: 0; z-index: 20;
    display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
    background: #fff; border-bottom: 1px solid #e2e8ef;
    padding: 9px 0; margin: -6px 0 16px;
  }}
  .switchbar .lab {{ font-size: 12.5px; color: #6b7a89; }}
  #flip {{ display: none; }}
  .switch {{
    display: inline-flex; align-items: center; gap: 9px;
    cursor: pointer; user-select: none;
    border: 1px solid #cbd7e2; border-radius: 20px;
    background: #f5f9fc; padding: 4px 14px 4px 5px;
    font-size: 13px; color: #1f4e79; font-weight: 600;
    transition: background .15s, border-color .15s;
  }}
  .switch:hover {{ background: #eaf3fa; border-color: #a8c4dc; }}
  .knob {{
    width: 34px; height: 18px; border-radius: 10px;
    background: #c7d4e0; position: relative; flex: none; transition: background .18s;
  }}
  .knob::after {{
    content: ""; position: absolute; top: 2px; left: 2px;
    width: 14px; height: 14px; border-radius: 50%;
    background: #fff; box-shadow: 0 1px 2px rgba(0,0,0,.25); transition: transform .18s;
  }}
  body:has(#flip:checked) .knob {{ background: #2b5c8a; }}
  body:has(#flip:checked) .knob::after {{ transform: translateX(16px); }}
  .sw-on {{ display: none; }}
  body:has(#flip:checked) .sw-off {{ display: none; }}
  body:has(#flip:checked) .sw-on {{ display: inline; }}

  .warn {{ color: #c0392b; font-weight: 600; }}
  .key {{ background: #fff3cd; padding: 0 2px; }}

  footer {{ margin-top: 36px; padding-top: 14px; border-top: 1px dashed #d5dbe1; color: #8a8a8a; font-size: 12px; }}

  @media print {{
    body {{ background: #fff; padding: 0; font-size: 9.5pt; }}
    .wrap {{ box-shadow: none; padding: 0; max-width: 100%; }}
    .switchbar {{ display: none; }}
    .howto {{ border: 1px solid #ccc; background: #fff; }}
    table.cmds {{ font-size: 9pt; }}
    table.cmds td, table.cmds th {{ padding: 3px 6px; }}
    table.cmds td.c {{ white-space: normal; }}
    .rv {{ display: none; }}
    .txt {{ display: none !important; }}
    .mask {{
      display: inline-block !important; padding: 0;
      background: none; border: 0; border-radius: 0; min-width: 0;
    }}
    .mask::before {{ content: "__________________________"; color: #aaa; letter-spacing: 1px; }}
    .cmdmask {{ display: none !important; }}
    .cmd {{ display: inline !important; }}
    body:has(#flip:checked) .txt {{ display: inline !important; }}
    body:has(#flip:checked) .mask {{ display: none !important; }}
    body:has(#flip:checked) .cmd {{ display: none !important; }}
    body:has(#flip:checked) .cmdmask {{
      display: inline-block !important; padding: 0;
      background: none; border: 0; border-radius: 0; min-width: 0;
    }}
    body:has(#flip:checked) .cmdmask::before {{ content: "____________________"; color: #aaa; letter-spacing: 1px; }}
    @page {{ margin: 12mm; }}
  }}
  @media (max-width: 700px) {{
    .wrap {{ padding: 18px 14px 32px; }}
    table.cmds {{ font-size: 12.5px; }}
    table.cmds td.c {{ white-space: normal; }}
  }}
</style>
</head>
<body>
<div class="wrap">

  <h1>{title}</h1>
  <div class="sub">{subtitle}</div>

  <div class="switchbar">
    <span class="lab">遮挡方向</span>
    <input type="checkbox" id="flip">
    <label for="flip" class="switch">
      <span class="knob"></span>
      <span class="sw-off">左列显示 → 说明遮住</span>
      <span class="sw-on">说明显示 → 左列遮住</span>
    </label>
    <span class="lab" style="margin-left:auto">点灰条单条揭晓 · Ctrl+P 打印时答案自动隐藏</span>
  </div>

  <div class="howto">
    <b>用法</b>：默认模式看左列、想作用；打开开关反向练习，看说明、默写左列——<span class="key">后者才是考试方向</span>。<br>
    每条都能点灰条揭晓，揭晓后点 <b>&#8634;</b> 收回。打印时答案一律隐藏并留出横线。
  </div>

{body}
  <footer>
    共 {total} 条，{groups} 组。答案区为纯 CSS 遮挡（无 JavaScript），打印时强制隐藏。
  </footer>

</div>
</body>
</html>
"""

TABLE = """  <h2>{name}<span class="cnt">{count} 条</span></h2>
  <table class="cmds">
    <thead><tr><th style="width:{w1}">{col1}</th><th>{col2}</th></tr></thead>
    <tbody>
{rows}    </tbody>
  </table>
"""

ROW = ('      <tr><td class="c"><label for="{cid}" class="cmdmask"></label>'
       '<span class="cmd"><code>{cmd}</code></span></td>'
       '<td><input type="checkbox" id="{cid}" class="rv">'
       '<label for="{cid}" class="mask"></label>'
       '<span class="txt">{desc}</span></td></tr>\n')


# ---------------------------------------------------------------- build

def build(rows, title, subtitle, col1="命令 / 写法", col2="作用与说明", w1="34%"):
    groups = []
    index = {}
    for group, cmd, desc in rows:
        if group not in index:
            index[group] = len(groups)
            groups.append((group, []))
        groups[index[group]][1].append((cmd, desc))

    n = 0
    body_parts = []
    for name, items in groups:
        buf = []
        for cmd, desc in items:
            n += 1
            buf.append(ROW.format(cid="c%d" % n, cmd=esc_cmd(cmd), desc=esc_desc(desc)))
        body_parts.append(TABLE.format(name=html.escape(name), count=len(items),
                                       rows="".join(buf), col1=html.escape(col1),
                                       col2=html.escape(col2), w1=w1))

    return PAGE.format(
        title=html.escape(title),
        subtitle=esc_desc(subtitle),
        body="".join(body_parts),
        total=n,
        groups=len(groups),
    ), n, len(groups)


def main():
    ap = argparse.ArgumentParser(description="生成双向遮挡的命令/术语总表 HTML")
    ap.add_argument("input", help="输入文件（.tsv 或 .json）")
    ap.add_argument("-o", "--output", default="command-table.html", help="输出 HTML 路径")
    ap.add_argument("--title", default="命令总表", help="页面主标题")
    ap.add_argument("--subtitle", default="答案默认遮住，点击揭晓", help="副标题")
    ap.add_argument("--col1", default="命令 / 写法",
                    help="左列表头：命令 / API·方法 / 注解·关键字 / SQL 关键字")
    ap.add_argument("--col2", default="作用与说明", help="右列表头")
    ap.add_argument("--w1", default="34%", help="左列宽度，如 34%% 或 46%%")
    args = ap.parse_args()

    try:
        rows = load_rows(args.input)
        page, total, groups = build(rows, args.title, args.subtitle,
                                    args.col1, args.col2, args.w1)
    except (ValueError, FileNotFoundError) as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 1

    out = Path(args.output)
    out.write_text(page, encoding="utf-8")
    print("已生成 %s（%d 条，%d 组，%d KB）"
          % (out, total, groups, len(page.encode("utf-8")) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
