# 样式规范与验证

所有产出为单文件 HTML，内联 CSS，无外部依赖。以下规则已在 `assets/` 模板中实现，修改模板时保持一致。

## 配色（浅色主题）

| 用途 | 色值 | 说明 |
|---|---|---|
| 主标题 | `#1f4e79` | h1、表格表头文字 |
| 次标题 / 强调 | `#2b5c8a` | h2、编号、链接、折叠三角 |
| 答案区底色 | `#f5fbf7` / `#f4fbf6` | 浅绿 |
| 答案区左边框 | `#2e7d4f` | 绿色竖线，宽 3px |
| 警告 / 易错 | `#c0392b` | 红色，配 `#fdf4f3` 底 |
| 提示 / 结论 | `#2b5c8a` | 蓝色，配 `#f4f8fc` 底 |
| 代码底色 | `#eef2f6` | 文字 `#b03a2e` |
| 表格边框 | `#dde3ea` | 表头底 `#f2f6fa` |
| 正文 | `#222` | 页面背景 `#f5f6f8` |

在答案区内部，代码底色改为 `#e6f2ea`、文字 `#1e5a35`，避免红字与绿底冲突。

## 字体与尺寸

```css
font-family: "Microsoft YaHei", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
body { font-size: 15px; line-height: 1.75; }
code { font-family: Consolas, "Courier New", monospace; font-size: 12.8px; }
```

容器宽度：总结 960px、题库 920px、命令表 1000px、模拟卷 940px。窄于 700px 时单列化。

## 打印规则

三个必须项：

1. **隐藏答案与交互元素**
   ```css
   @media print { details > .ans { display: none; } .switchbar { display: none; } }
   ```
2. **遮挡条换成答题横线**（命令表）
   ```css
   @media print {
     .txt { display: none !important; }
     .mask::before { content: "__________________________"; color: #aaa; }
   }
   ```
   不要用 `border-bottom` 画线——无头浏览器与部分打印引擎会渲染成双线。直接用下划线字符最稳。
3. **打印时即使曾点开过答案也要强制隐藏**（`!important`）。否则打印出来的卷子带着答案。

页面边距 `@page { margin: 14mm; }`，正文 10.5pt。

## 必做：把 `&` `<` `>` 转义

命令类内容充斥 `>` `>>` `2>&1`。在 `<code>` 内必须写成 `&gt;` `&gt;&gt;` `2&gt;&amp;1`。漏掉不会报错，但会静默破坏 DOM 结构，表现为后半个表格消失。

`scripts/build_cmd_table.py` 自动处理转义，手写模板时需要自查。

## 验证命令

生成后逐项验证，不要只靠肉眼扫一遍源码。

### 1. 结构检查

```bash
python -c "
import io,re
s=io.open('FILE.html',encoding='utf-8').read()
print('div:', len(re.findall(r'<div\b',s)), s.count('</div>'))
print('span:', len(re.findall(r'<span\b',s)), s.count('</span>'))
print('table:', s.count('<table'), s.count('</table>'))
print('裸&:', len(re.findall(r'&(?!(amp|lt|gt|quot|nbsp|#\d+);)', s)))
"
```

开闭标签数必须相等，`裸&` 必须为 0。

### 2. 渲染检查

```bash
chrome --headless=new --disable-gpu --hide-scrollbars \
  --screenshot="OUT.png" --window-size=1000,1100 \
  --virtual-time-budget=3000 "file:///ABS/PATH/FILE.html"
```

Windows 下 Chrome 路径通常为 `C:/Program Files/Google/Chrome/Application/chrome.exe`，Edge 为 `C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`。

截图后用看图工具核对：文字是否溢出、表格是否错位、折叠是否默认收起。

### 3. 打印检查

无头浏览器无法直接模拟 `print` 媒体。做法是把样式临时提升为全局：

```bash
python -c "
import io
s=io.open('FILE.html',encoding='utf-8').read()
io.open('_print_check.html','w',encoding='utf-8').write(
    s.replace('@media print {','@media all {',1))
"
```

再对 `_print_check.html` 截图，即为打印布局。检查完删除临时文件。

### 4. 截取页面中段

页面很长时，滚动截图不方便。抽出目标段落与 `<head>` 拼成临时页：

```bash
python -c "
import io,re
s=io.open('FILE.html',encoding='utf-8').read()
head=re.search(r'<head>.*?</head>',s,re.S).group(0)
frag=s[s.index('<!-- SECTION-A -->'):s.index('<!-- SECTION-B -->')]
io.open('_frag.html','w',encoding='utf-8').write(
    '<!DOCTYPE html><html><head>'+head[6:]+'<body><div class=\"wrap\">'+frag+'</div></body></html>')
"
```

## 交付前清理

删除所有 `_*.png`、`_*.html` 临时文件。工作区只留最终交付物。
