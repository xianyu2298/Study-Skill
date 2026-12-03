# Study-Skill

把课堂笔记变成**能自测**的复习材料。

> 不是把笔记重新排版一遍，而是生成四种"能拿来考自己"的文档：总结、对照表、题库、模拟卷。

**不绑定任何 AI 平台。** 核心是纯文本规范 + 一个 Python 脚本 + 几个 HTML 模板，WorkBuddy、Claude Code、Cursor、Codex、豆包、DeepSeek 都能用，接入方式见[下文](#接入方式)。

---

## 它解决什么问题

备考时真正缺的不是"再看一遍笔记"，而是三件事：

1. **不知道哪里没记住** —— 看笔记很顺，合上就想不起来
2. **不知道会怎么考** —— 知识点都懂，但不知道考选择还是简答
3. **不知道写多少** —— 简答题到底写两点还是五点

这份 skill 针对这三点：把知识整理成"结论 + 对比 + 易错"，把记忆做成"遮住答案自测"，把输出做成"按分值给采分点"。

---

## 四份产出

| 文档 | 解决什么 | 核心机制 |
|---|---|---|
| **知识总结** | 建立整体骨架 | 每节一句话结论 + 对比表格 + 五个预测附录 |
| **对照表** | 形成肌肉记忆 | 双向遮挡：命令/API 与说明互为答案，一键换向 |
| **题库** | 练口述表达 | 答案按采分点写，标出"写出哪几个词就能拿分" |
| **模拟卷** | 校准考场手感 | 题干只考一个点，干扰项全部同类，答案折叠 |

### 一个可能被忽略的设计：双向遮挡

普通速查表只能"看"，不能"考"。这份对照表的每一行都挂了两个开关：

- 默认：**左列可见，说明遮住** —— 看命令，想作用
- 翻转：**说明可见，左列遮住** —— 看需求，默写命令（这才是考试方向）

单条点灰条揭晓，点 `↺` 收回。打印时答案强制隐藏，直接变成一张手写默写表。

---

## 效果预览

`examples/` 下有两份**纯虚构示例**（演示数据，不对应任何真实课程）：

- [`examples/demo-api-table.html`](examples/demo-api-table.html) —— 对照表，试试点开关换向
- [`examples/demo-mock-exam.html`](examples/demo-mock-exam.html) —— 模拟卷，含单选/简答/编程三种题型

下载后用浏览器打开即可，无需联网。

---

## 接入方式

**先说清楚一件事**：这个 skill 的本质是 **纯文本规范 + 一个 Python 脚本 + 几个 HTML 模板**，不依赖任何特定平台。

| 组成 | 作用 | 平台相关性 |
|---|---|---|
| `SKILL.md` | 告诉 AI「怎么做」的操作手册 | 内容通用，只有头部 frontmatter 是 WorkBuddy 私有格式 |
| `references/*.md` | 出题、排版、形态判定的细则 | 完全通用 |
| `assets/*.html` | 输出的版式骨架 | 完全通用 |
| `scripts/build_cmd_table.py` | 生成对照表 | 零依赖 Python 3.6+ |

换句话说：**除了 frontmatter，剩下的东西给任何一个能读文件的 AI 都能用。**

### 方式一：WorkBuddy（原生 skill）

```bash
# 用户级：所有项目可用
~/.workbuddy/skills/note-to-exam/

# 项目级：跟仓库共享
<你的项目>/.workbuddy/skills/note-to-exam/
```

Windows 用户目录通常是 `C:\Users\<用户名>\.workbuddy\skills\`。装好后新开会话，按描述自动触发。

### 方式二：Claude Code / 其他支持 SKILL.md 的 CLI

Claude Code 的 skill 目录是 `~/.claude/skills/`，格式同样是 `SKILL.md` + YAML frontmatter，直接复制过去即可：

```bash
cp -r note-to-exam ~/.claude/skills/
```

如果它不认 `agent_created` 这个字段，删掉那一行即可，不影响其余内容。

### 方式三：Cursor / Windsurf / Copilot 等编辑器

这类工具没有 skill 机制，用「规则文件」代替：

```bash
# Cursor：.cursor/rules/ 下放 mdc 规则，或用 .cursorrules
cp note-to-exam/SKILL.md <你的项目>/.cursor/rules/note-to-exam.mdc
```

然后在对话里说「按 note-to-exam.mdc 里的流程生成学习材料」，它就会去读 `references/` 和 `assets/`。

### 方式四：Codex / 纯命令行 Agent

在项目根目录放一个 `AGENTS.md`，写一行指向它：

```markdown
## 学习材料生成

需要生成复习资料、模拟卷时，先读 `note-to-exam/SKILL.md`，再按其工作流执行。
细则见 `note-to-exam/references/`。
```

### 方式五：网页版（豆包 / DeepSeek / ChatGPT / 通义等）

网页版没有文件系统，两条路：

**A. 上传目录**（支持上传的平台）
把整个 `note-to-exam/` 打包上传，然后说明「按 SKILL.md 的流程，用 references 里的规范生成」。

**B. 只贴提示词**（不支持上传的平台）
用 [`docs/prompt-for-web-ai.md`](docs/prompt-for-web-ai.md) 里那段压缩版提示词，直接粘贴到对话开头，再把笔记贴进去。它把核心规则压缩到了几百字，够用但不如完整版精细。

### 一句话选型

| 你的情况 | 用哪种 |
|---|---|
| 用 WorkBuddy / Claude Code | 方式一或二，装进 skill 目录，最省事 |
| 用 Cursor 写代码顺便复习 | 方式三，规则文件 |
| 用 CLI agent | 方式四，AGENTS.md 指个路 |
| 只用网页聊天 | 方式五，贴提示词 |

---

## 使用

直接用自然语言说需求，不需要记命令：

```
读 day01 到 day05 的笔记，帮我整理复习资料
这周考 JDBC 和 SQL，对应 day18 到 day25，出一份模拟卷
把这章的命令做成能遮答案的对照表
这是上次的卷子，看看都考了哪些题型
```

**触发前它必须先问清两件事**（这是硬性设计）：

1. 本次考点范围是什么
2. 对应哪几个笔记文件

范围不确认就不动手 —— 猜错范围，整套资料都白做。

---

## 三条设计原则

### 1. 以笔记为唯一依据

所有题目必须能在本次笔记里找到出处。不引入笔记之外的知识，也不复用网上现成的题库。

判断标准：*合上笔记，某道题你还说得出它来自哪一节吗？* 说不出就该重出。

### 2. 总结文档必须交付

四份里如果只能给一份，给总结。

它不是可选项，而且必须带五个附录：

| 附录 | 内容 |
|---|---|
| A | 可能出的简答题（带答案要点） |
| B | 可能出的填空题（挖空 + 答案） |
| C | 可能出的代码题（需求 + 参考实现） |
| D | 速查对照（API / 注解 / 命令） |
| E | 最容易答反的 10 条 |

### 3. 题型跟着知识形态走

不写死"单选 40 题"。命令类课程考参数识别，面向对象考区别辨析，算法课考代码实现 —— 形态不同，题型就不同。

详见 [`references/question-types.md`](note-to-exam/references/question-types.md)。

---

## 适配哪些课

**不限定课程，也不限定学科。** 只要笔记能读，就能生成材料。

决定输出形态的不是"这门课叫什么"，而是"知识以什么形式存在"：

| 形态 | 识别特征 | 对照表左列 | 典型课程 |
|---|---|---|---|
| 概念型 | 「什么是 / 区别 / 分类」，几乎无代码 | `概念 / 术语` | 计算机组成、网络原理、专业课理论 |
| 语法/API 型 | 代码片段、类名、方法名、关键字 | `API / 关键字` | Java 基础、C、Python、Go |
| 框架/注解型 | `@Xxx`、配置项、生命周期 | `注解 / 配置 / API` | Spring、Vue、React、.NET |
| 命令型 | 命令行、参数、路径、服务名 | `命令 / 写法` | Linux、Docker、Git、数据库运维 |
| 算法/逻辑型 | 复杂度、排序、递归、伪代码 | `算法 / 结构` | 数据结构、算法、编译原理 |
| 流程/架构型 | 分层、调用链、职责划分 | `环节 / 职责` | 系统设计、业务架构、中间件原理 |

一门课通常是混合的：按占比最高的定主基调，对照表可以拆成多张（每张一种形态），比硬塞进一张更好读。

判定方法与题型配比见 [`references/knowledge-forms.md`](note-to-exam/references/knowledge-forms.md)。

## 目录结构

```
Study-Skill/
├── README.md
├── LICENSE
├── note-to-exam/                skill 本体
│   ├── SKILL.md                 工作流与硬性规则
│   ├── assets/
│   │   ├── template-summary.html    总结骨架（含五附录）
│   │   ├── template-quiz.html       题库骨架
│   │   └── template-mock.html       模拟卷骨架（含填空/多选/编程）
│   ├── scripts/
│   │   └── build_cmd_table.py       TSV/JSON → 双向遮挡对照表
│   └── references/
│       ├── doc-types.md             四份文档的内容规范与反模式
│       ├── question-types.md        五种题型的设计规则
│       └── knowledge-forms.md       六种知识形态与判定方法
│       ├── style-guide.md           样式、打印、验证命令
├── examples/                    纯虚构示例
│   ├── demo-api-table.html
│   └── demo-mock-exam.html
└── docs/
    └── prompt-for-web-ai.md     网页版 AI 用的压缩提示词
```

### 关于 `build_cmd_table.py`

对照表不需要手写 HTML。给它一份制表符分隔的清单：

```
分组	命令或 API	说明
基本类型	int	32 位整数，范围 -2^31 ~ 2^31-1
比较	==	基本类型比值，引用类型比地址
```

```bash
python scripts/build_cmd_table.py list.tsv -o out.html \
  --title "命令总表" --col1 "API / 关键字" --w1 30%
```

脚本负责分组、编号、转义（`>` `>>` `2>&1` 这类符号很容易破坏 DOM）、生成双向遮挡结构与打印样式。

零依赖，Python 3.6+ 即可运行。

---

## 技术说明

- 全部产出为**单文件 HTML**，内联 CSS，无 CDN、无 JS 框架，离线可用
- 遮挡与换向用纯 CSS 实现（`:has()` 选择器），仅需 Chrome / Edge 105+
- 老浏览器有降级兜底：退回默认遮挡，不会泄露答案
- 打印时答案自动隐藏并留下答题横线

---

## 许可

[MIT](LICENSE)
