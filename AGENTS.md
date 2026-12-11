# AGENTS.md · 数学知识库维护约定

> 任何接手本项目的 AI/人类，动手前先读完本文件。
> 站点：https://yunmenglee.github.io/math-explorer/
> 仓库：`yunmenglee/math-explorer`（public，GitHub Pages，纯静态，无构建步骤）

---

## 1. 项目速览

初中（含小学、中考）数学知识库网站，两块内容：

- **教材库**：出版社 + 年级 → 章 → 小节 → 知识点（109 本教材，633 章，2334 小节）
- **学科知识库**：知识点条目检索、分类、收藏、学习进度、知识图谱（D3 v7，走 CDN）

技术栈：单个 `index.html`（内联 JS）+ `css/style.css` + `data/*.json` + `images/*.webp`。没有打包、没有后端、没有测试框架，唯一的质量闸门是 `tools/check_data.py`。

## 2. 目录

```
index.html          # 主 SPA，内联脚本（约 2000 行）
css/style.css       # 全部样式；改完必须把 index.html 里 ?t=N 加一
data/entries.json   # 知识点条目（3708 条）
data/textbooks.json # 教材树
data/*.json         # summary / categories / meta / quotes / regions
images/             # 卡片图（.webp，卡片框高 180px）
tools/check_data.py # 数据校验，CI 也跑这个
docs/               # 交接说明、审核清单、历史报告
```

## 3. 数据结构

`entries.json` 每条：

```json
{"m":"初中","t":"标题","d":"描述","c1":"一级","c2":"二级","c3":"三级",
 "x":"备注(前置知识点，分号分隔)","src":"de","tp":"extend",
 "img":"image179_v2.webp","imt":"","areas":[]}
```

- `m`：`小学` / `初中` / `中考数学`；`tp`：`basic` / `extend` / `exam`
- `img`：**支持逗号分隔多张**；`imt`（base64 内联图）已清空，**不要再写回**
- `x`（备注）：只保留在数据里，卡片不显示，检索也不包含
- `todo:true` → 卡片显示「待更新」角标

`textbooks.json`：`{id, publisher, grade, label, stage, chapters:[{num,name,sections:[{num,name,pages,kps,des}]}]}`；`kps`/`des` 元素是字符串或 `{name,evidence}`，推断新增带 `inferred:true`。

## 4. 硬规则（违反会被回滚）

**换图**
1. 换图前**逐字核对图里的条件文字**（曾把 `AB=BD` 换成 `AB=CD` 已回滚）。
2. 新图存 `images/<原文件名>_v2.webp`，**不覆盖旧文件**；只改 `entries.json` 的 `img`。
3. 处理规范：裁掉重复标题/多余留白 → 背景归一纯白 → 必要时 1.5× 放大 → webp q≈90。
4. 换完要在 180px 卡片框里看一眼是否可读，再提交。

**内容**
- 教材章节目录**以工作台抓取结果为准**；初中教材只增不改。
- 发现图/描述有疑似错误：**先指出并给选项**，不要擅自改，也不要沉默上线。

**展示**
- 卡片最下一行显示 `c1 › c2`（不显示教材出处）。
- 配图统一白底黑线；卡片图框 180px，别做大图。
- 首页文案用「N 本教材 / N 小节」。

**检索**
- 所有知识点都参与检索（不再限定「已挂教材小节」）；备注不参与检索。

## 5. 改动流程

```bash
python3 tools/check_data.py          # 必须输出「✅ 数据体检通过」
git add -A && git commit -m "data: xxx 换白底配图(imageXXX_v2)"
git push                             # 本机走 443，见 §7
# 等 GitHub Pages 重建 20–60 秒，然后线上核对：
curl -s "https://yunmenglee.github.io/math-explorer/data/entries.json?q=$RANDOM" | md5 -q
md5 -q data/entries.json             # 两者必须一致
```

- 提交前缀：`feat:` / `fix:` / `data:` / `perf:` + 一句要点
- **改 `css/style.css` 必须把 `index.html` 里的 `css/style.css?t=N` 加一**，否则用户拿到旧缓存
- 有界面改动时，用 headless Chrome 截图确认（务必带 `--user-data-dir=/tmp/xxx`）

## 6. 协作协议（多人/多 AI 同时维护）

- 开工先 `git pull --rebase origin master`；收工立刻 push，不要攒。
- **同一时间只让一个人改 `data/entries.json`**。领任务在 `docs/任务板.md` 里登记（谁、改哪条、时间）。
- 分支命名：`<agent>/<主题>`，例如 `gemini/图片处理`、`codex/界面`。
- 一次提交只做一件事（一条知识点 / 一次换图），冲突好解。
- **禁止 `git push --force`**，禁止改写已推送的历史。
- 图片文件名带 `_v2`/`_v3`，不覆盖已有文件，避免两边同时换图互相冲掉。
- 推送后 5 分钟内不要有第二个人再推，Pages 重建会串；谁推的谁负责线上核对，并把 md5 + 截图贴出来。

## 7. 环境

- macOS；本机推送 22 端口不通，必须走 443：
  ```bash
  GIT_SSH_COMMAND='ssh -o IdentitiesOnly=yes -o StrictHostKeyChecking=no \
    -o ConnectTimeout=20 -p 443 -i ~/.ssh/math_explorer' \
    git push git@ssh.github.com:yunmenglee/math-explorer.git master
  ```
- `timeout` 命令不存在；`ps` 受限，用 `pgrep -f`。
- Python 需要 arm64 的 Pillow / numpy（旧机器迁移过来常是 x86_64，会报架构不兼容，重装即可）。

## 8. 常见任务

**换一张卡片图**：按 §4 处理图片 → 存 `_v2` → 改 `entries.json` 的 `img` → `check_data.py` → 本地 180px 预览 → 提交 → 推送 → 线上核对。

**新增知识点条目**：先查重（同书/前置年级已有就按规则拦截）→ 补 `m/t/d/c1/c2/c3/tp` → `check_data.py`。

**修小节知识点**：以工作台为准；冲突章（小节编号重复）整章跳过，要么全改要么不改。

## 9. 不要做

- 不要 `git push --force`、不要 rebase 已推送的提交
- 不要把 `imt` 内联图写回数据
- 不要在没有线上核对的情况下声称「已修复」
- 不要改动 `docs/` 里审核清单的结论去「凑」数据
