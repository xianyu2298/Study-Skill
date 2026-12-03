---
name: note-to-exam
description: Generate exam-prep deliverables from any course notes (.md or plain text) — a structured knowledge summary, a bidirectional-masked reference table, a short-answer bank, and a mock exam. Use when the user asks to review notes (复习笔记/整理笔记), make a mock or weekly exam (模拟卷/周考/月考题), build a cheat sheet with hidden answers (命令总表/速查表/对照表/遮住答案), create short-answer or interview questions (简答题/面试题/问答), Adapts to the knowledge form found in the notes — commands, APIs, annotations, algorithms, or pure concepts — rather than assuming a fixed course structure.
agent_created: true
---

# Note To Exam

## Overview

Turn a set of technical course notes into four self-contained HTML study artifacts. The value is not in summarizing — it is in producing material the student can **actively test themselves with**: masked answers, one-click reveal, print-to-paper mode.

All output is single-file HTML with no external dependencies (no CDN, no JS framework), so it opens by double-click and prints correctly.

## Adapts to Knowledge Form, Not to Courses

Do not hard-code course names, stage numbers, or a syllabus. Any course fits, as long as the notes are readable.

What decides the shape of the output is **how knowledge exists in the notes**, not which course it is:

| 形态 | 识别特征 | 对照表左列 | 适合题型 |
|---|---|---|---|
| 概念型 | 「什么是 / 区别 / 分类」，几乎无代码 | `概念 / 术语` | 单选、简答、填空 |
| 语法/API 型 | 代码片段、类名、方法名、关键字 | `API / 关键字` | 单选、填空、代码题 |
| 框架/注解型 | `@Xxx`、配置项、生命周期 | `注解 / 配置 / API` | 单选、多选、简答 |
| 命令型 | 命令行、参数、路径、服务名 | `命令 / 写法` | 单选、填空 |
| 算法/逻辑型 | 复杂度、排序、递归、伪代码 | `算法 / 结构` | 代码题、分析题 |
| 流程/架构型 | 分层、调用链、职责划分 | `环节 / 职责` | 简答、设计题 |

A single course is usually a mix: pick the dominant form for the summary and exam tone, and split the reference table into several tables — one per form — rather than forcing everything into one.

判定方法与题型配比见 `references/knowledge-forms.md`。

## Two Hard Preconditions

Do not generate anything until both are explicit. Guessing either one produces material the student cannot use.

**1. 考点范围 + 对应笔记**

The user must state which topics this exam covers and which note files map to them. Record it as a table before writing:

| 考点 | 对应笔记 | 是否已读 |
|---|---|---|
| 面向对象、集合 | day10–day17 | 是 |
| JDBC、SQL | day18–day25 | 是 |

If the user says "本周考什么" without naming files, locate the notes yourself and **show the mapping for confirmation** before generating. Never silently pick a range — a wrong range wastes the whole document.

**2. 考试形态**

A weekly quiz (周考) and a stage exam (阶段考) differ in scope and item mix. Ask, or infer from the user's words, then confirm the item types: 单选 / 多选 / 填空 / 简答 / 编程题.

## When to Use

Trigger when the user supplies technical notes and asks for any of:

| User says | Produce |
|---|---|
| 复习 / 整理笔记 / 总结一下 | Doc 1 — knowledge summary |
| 命令总表 / 速查表 / 对照表 / 遮住答案 | Doc 2 — masked reference |
| 简答题 / 面试题 / 问答题 / 出题给我练 | Doc 3 — short-answer bank |
| 模拟卷 / 周考 / 月考 / 押题卷 / 按这份卷子的格式 | Doc 4 — mock exam |

Default to producing all four. If the user names only one, produce that one and offer the rest.

## Workflow

### Step 0 — Judge the knowledge form, then confirm scope

Two things must be settled before writing anything:

**a) 知识形态**：按 `references/knowledge-forms.md` 的 30 秒判定法扫一遍笔记 —— 有没有命令行、有没有 `@` 注解、代码块占比多少。定下主形态，Doc 2 的列名和题型配比都随之确定。

**b) 考点范围**：见上一节的硬性前置条件。范围由用户给定；不要用"第几阶段"去推断形态，也不要用形态去推断范围。

If the user names only "这几天" or a subset of files, check what else exists in the workspace before answering — there may be a longer note series they expect covered. Ask rather than silently assuming.

Whatever the range, the four deliverables stay the same; only Doc 2's form changes.

### Step 1 — Read and inventory

Read every note file in scope. While reading, build an inventory with these columns:

- 模块 (module) — note heading level 2/3
- 知识点 (concept)
- 是否含命令/代码 (yes/no)
- 老师标注的易错点 (any `<mark>`, 「注意」「容易」「别」「禁止」「重要」)
- 是否面试向 (has 面试/原理/对比/为什么)

Do not skip the teacher's inline warnings — they are the highest-value content and usually become ★★★ items.

### Step 2 — Locate exam scope

Search the notes for exam hints before generating anything: `考试`, `考纲`, `范围`, `必考`, `作业`, `抽人`. A line like「周五考试，范围 linux+shell+docker+redis 命令，核心就是各种命令」changes the weighting of all four documents — a command-centric exam means Doc 2 and Doc 4 carry the weight, and Doc 1 stays short.

If no hint exists, infer from what the notes spend most lines on.

### Step 3 — Generate in fixed order

Generate in this order. Each later document reuses the inventory from Step 1, so do not regenerate knowledge.

1. **Knowledge summary** (`assets/template-summary.html`) — for understanding
2. **Masked reference** (`scripts/build_cmd_table.py`) — for memorization; pass `--col1` matching the knowledge form
3. **Short-answer bank** (`assets/template-quiz.html`) — for verbal output
4. **Mock exam** (`assets/template-mock.html`) — for timed rehearsal

Content rules for each are in `references/doc-types.md`. Read it before writing content — it defines what makes each document useful rather than filler.

## Doc 1 Is Mandatory and Must Carry Predicted Questions

The summary is not optional — it is the document the student actually reads the night before. It must contain, beyond the knowledge sections:

1. **可能出的简答题** with answers, ranked by likelihood
2. **可能出的填空题** — blank out the exact keywords that get graded
3. **可能出的代码题** — only when the notes contain code；give the prompt plus a runnable reference solution
4. **速查附录** — 对照表，列名由知识形态决定（API / 注解 / 命令 / 术语）

Structure and per-item rules: `references/doc-types.md` → Doc 1. Question-type design: `references/question-types.md`.

If the user asks for "四份全套", Doc 1 still carries these appendices; Docs 2–4 then go deeper on the same material rather than substituting for it.

### Step 5 — Verify before delivering

For each generated file:

1. Structural check — balanced tags, unique IDs, no unescaped `&`
2. Render check — screenshot with headless Chrome at 1000px width and inspect
3. Print check — swap `@media print` to `@media all` in a temp copy and screenshot

Commands for these are in `references/style-guide.md` → Verification.

## Masking Mechanism

Doc 2 uses a pure-CSS bidirectional mask. The core rules (already embedded in the generated HTML, do not redesign):

- Per-row reveal: `tr:has(.rv:checked)` toggles `.mask` / `.txt`, and `.cmdmask` / `.cmd`
- Direction switch: `body:has(#flip:checked)` swaps which side is masked
- A single checkbox may be referenced by **multiple** `<label for>` — this is what lets one switch control both columns
- Revealed rows keep a `↺` button so the user can re-hide without reloading
- `:has()` requires Chrome/Edge 105+; include the `@supports not selector(:has(*))` fallback so old browsers degrade to default masking instead of leaking answers

Doc 3 and Doc 4 use plain `<details>` — answers are long-form, so collapsible blocks read better than masked strips.

## Resources

| Path | Purpose |
|---|---|
| `assets/template-summary.html` | Skeleton for Doc 1; sections, tables, callout blocks |
| `assets/template-quiz.html` | Skeleton for Doc 3; `<details>` items, star ratings |
| `assets/template-mock.html` | Skeleton for Doc 4; stem/options/answer/score layout |
| `scripts/build_cmd_table.py` | Builds Doc 2 from a simple TSV/JSON input; handles masking HTML, ID numbering, print rules |
| `references/doc-types.md` | What each of the four documents must contain, and the anti-patterns to avoid |
| `references/question-types.md` | Design rules for 单选 / 多选 / 填空 / 简答 / 编程题 |
| `references/knowledge-forms.md` | Six knowledge forms, how to identify them, and the item-type mix each implies |
| `references/style-guide.md` | Colors, typography, table conventions, print rules, verification commands |

## Non-negotiables

- **Never invent knowledge the notes do not contain.** If a concept is commonly tested but absent from the notes, either omit it or mark it explicitly as 延伸 (extension) so the student knows it is not from class.
- **Keep the teacher's judgments.** If the notes call something「开除命令」「不要用」「坑」, preserve that framing — it encodes the teacher's grading preference.
- **No external resources.** No CDN links, no web fonts, no JS libraries. Files must work offline.
- **Escape `<`, `>`, `&` inside `<code>`.** Command references are full of redirection operators; unescaped they break the layout silently.
