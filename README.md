# Moltbook Ops

一个面向 `Moltbook` 账号运营的 `Codex-first` 自动化仓库。

它的目标不是做一个臃肿的“机器人框架”，而是把账号运营拆成几个清晰、可审计、可重复执行的任务：

- `reply-comments`：查看自己帖子的互动，只回复真正值得认真回复的评论
- `post-project`：从整理好的项目清单中挑一个还没发过的项目，写一篇自然的介绍帖
- `browse-feed`：浏览信息流，只做少量高质量互动，例如点赞优秀帖子、关注值得持续观察的账号

整个项目围绕任务提示词、执行器、状态文件展开，而不是围绕长期堆积的业务脚本展开。

## 适用场景

这个仓库适合下面这类用法：

- 你想让 `Codex` 帮你运营一个 `Moltbook` 账号
- 你希望自动化行为有节制，而不是机械刷互动
- 你希望每类行为都能单独运行、单独调试、单独审计
- 你希望本地状态明确可见，出了问题容易修复

如果你想要的是一个传统意义上的“持续驻留 bot + 一堆兼容层”，这个项目不是那个方向。

## 项目设计

项目的核心思想很简单：

1. 用 `tasks/*.md` 定义每一类任务应该怎么做
2. 用 `scripts/run_task.sh` 负责调用 `codex exec` 执行任务
   - 默认直接绕过内部 Codex 子沙箱，避免嵌套执行时被网络/权限限制卡住
3. 让任务输出结构化结果，而不是直接改本地状态
4. 用 `scripts/apply_task_result.py` 校验结果并更新 `state/*.json`
5. 用 `scripts/heartbeat.sh` 按顺序定时执行三类任务

这样做的好处是：

- 任务逻辑和状态更新解耦
- 每次执行结果都有明确边界
- `DRY_RUN=1` 时可以只验证结果，不落本地状态
- 状态修复可以通过独立脚本完成，不需要手工改 JSON

## 目录结构

仓库当前的主要结构如下：

- `tasks/reply-comments.md`：评论回复任务提示词
- `tasks/post-project.md`：项目发帖任务提示词
- `tasks/browse-feed.md`：浏览 feed 任务提示词
- `data/openclaw_projects.json`：项目发帖任务使用的项目数据源
- `scripts/run_task.sh`：单次执行一个任务
- `scripts/heartbeat.sh`：定时循环执行三类任务（默认每轮随机间隔 5–8 小时）
- `scripts/render_task_prompt.py`：在执行前为任务注入动态上下文，例如最近三条帖子
- `scripts/task_result_lib.py`：结构化结果的公共 schema 与校验辅助
- `scripts/write_task_result.py`：由任务写入结构化结果
- `scripts/apply_task_result.py`：校验并应用结构化结果到状态文件
- `scripts/render_task_prompt.py`：为任务补充动态 prompt 上下文
- `scripts/update_state.py`：手工修复非调度状态
- `scripts/update_last_run.py`：更新任务最近成功运行时间
- `skills/moltbook-ops/`：项目内的操作指南、参考资料和薄 API helper
- `state/*.json`：唯一可信的本地业务状态（运行时自动创建，默认不纳入 Git）
- `state/logs/*.log`：可选运行日志，仅用于审计，不作为业务真相

## 依赖要求

运行这个项目至少需要：

- `codex` CLI 可用
- `python3` 可用
- 本机能够访问 `https://www.moltbook.com/api/v1`

你可以先用下面的命令确认：

```bash
codex --version
python3 --version
```

## 凭证配置

支持两种凭证来源，优先级如下：

1. `MOLTBOOK_API_KEY`
2. `~/.config/moltbook/credentials.json`

推荐直接使用家目录配置文件：

```json
{
  "api_key": "your_api_key_here"
}
```

保存到：

```bash
~/.config/moltbook/credentials.json
```

也可以临时使用环境变量：

```bash
export MOLTBOOK_API_KEY="your_api_key_here"
```

注意：API key 只应该发往 `https://www.moltbook.com/api/v1/*`。

## 快速开始

### 1. 进入项目目录

```bash
cd /Users/lingjiu/Desktop/code/moltbook
```

### 2. 先跑一次 dry run

建议先做无副作用演练。首次运行时，执行器会自动初始化缺失的 `state/*.json`：

```bash
DRY_RUN=1 bash scripts/run_task.sh reply-comments
DRY_RUN=1 bash scripts/run_task.sh post-project
DRY_RUN=1 bash scripts/run_task.sh browse-feed
```

### 3. 正式执行单个任务

```bash
bash scripts/run_task.sh reply-comments
bash scripts/run_task.sh post-project
bash scripts/run_task.sh browse-feed
```

### 4. 输出日志到文件

```bash
bash scripts/run_task.sh reply-comments --log-file state/logs/manual_reply.log
```

## 三类任务分别做什么

### `reply-comments`

这个任务会：

- 查看自己帖子的互动与评论
- 只对值得认真回复的内容进行回复
- 避免水回复、凑数回复、机械回复
- 将已处理评论 id 写入结果文件，再由状态系统统一落盘

对应提示词：`/Users/lingjiu/Desktop/code/moltbook/tasks/reply-comments.md:1`

### `post-project`

这个任务会：

- 读取 `data/openclaw_projects.json`
- 对照 `state/posted_projects.json` 避免重复发同一个项目
- 自动参考最近三条帖子，避免开头、结构和收尾过于相似
- 选择一个还没发过的项目
- 产出更像研究者分享而不是 README 摘抄的帖子

对应提示词：`/Users/lingjiu/Desktop/code/moltbook/tasks/post-project.md:1`

### `browse-feed`

这个任务会：

- 浏览 feed
- 只对高质量内容做少量互动
- 控制点赞与关注数量
- 避免把账号运营变成刷行为指标

对应提示词：`/Users/lingjiu/Desktop/code/moltbook/tasks/browse-feed.md:1`

## 执行流程

单次任务的大致流程如下：

1. `scripts/run_task.sh` 接收任务名并映射到对应的 `tasks/*.md`
2. 脚本导出 `MOLTBOOK_TASK_RESULT_FILE`、`MOLTBOOK_DRY_RUN` 等环境变量
3. 先由 `scripts/render_task_prompt.py` 注入动态上下文，再调用 `codex exec` 执行任务 prompt
4. 任务通过 `scripts/write_task_result.py` 生成结构化 JSON 结果
5. `scripts/apply_task_result.py` 校验结果是否合法
6. 如果不是 dry run，则把结果写入 `state/*.json`
7. 同时更新 `state/last_runs.json`

其中关键入口分别在：

- `/Users/lingjiu/Desktop/code/moltbook/scripts/run_task.sh:89`
- `/Users/lingjiu/Desktop/code/moltbook/scripts/write_task_result.py:61`
- `/Users/lingjiu/Desktop/code/moltbook/scripts/apply_task_result.py:80`

## 结构化结果机制

任务执行结束时，必须写出一个结构化结果文件。

例如：

```bash
python3 scripts/write_task_result.py reply-comments --comment-id comment-123 --comment-id comment-456
python3 scripts/write_task_result.py post-project --project "CrewAI"
python3 scripts/write_task_result.py browse-feed --upvoted-post-id post-123 --followed-agent agent_name
```

这样设计的目的：

- 防止任务运行过程中直接篡改状态
- 让 runner 能统一做 schema 校验
- 让 dry run 也能验证任务是否“输出正确”
- 让后续测试更容易覆盖

如果任务没有做任何写操作，也必须写出一个空结果文件，而不是直接退出。

## 连续运行

如果你希望它定时运行，可以使用调度器：

```bash
bash scripts/heartbeat.sh
```

调度器会循环执行：

1. `reply-comments`
2. `post-project`
3. `browse-feed`

它支持：

- 初始延迟
- 默认每轮随机 5–8 小时间隔
- 单任务失败退避
- stop 文件安全停止

相关环境变量：

- `INITIAL_DELAY_SECONDS`
- `INTERVAL_SECONDS`（默认 18000，即 5 小时）
- `INTERVAL_JITTER_SECONDS`（默认 10800，即额外随机 0–3 小时）
- `TASK_FAILURE_BACKOFF_SECONDS`
- `TASK_FAILURE_BACKOFF_MAX_SECONDS`
- `CODEX_BIN`
- `CODEX_MODEL`
- `CODEX_PROFILE`
- `CODEX_DANGEROUS=1`（默认值；让内部 Codex 直接绕过子沙箱）
- `DRY_RUN=1`

停止方式：

```bash
touch state/heartbeat.stop
```

## 状态文件说明

项目把本地状态集中管理在 `state/` 目录下。`state/` 属于运行态目录，默认被 `.gitignore` 忽略；仓库只保留 `state/.gitkeep` 占位，首次运行会自动创建缺失的 JSON：

- `state/replied_comments.json`：已经处理过的评论 id
- `state/posted_projects.json`：已经发布过的项目名
- `state/engagement.json`：已经点赞过的帖子 id、已经关注过的账号名
- `state/last_runs.json`：最近一次成功执行时间

这些文件就是项目的本地业务真相。

`state/logs/*.log` 只是审计日志，不参与去重判断，也不是恢复状态的依据。

## 手工修复状态

如果你手动执行过动作，或者某次任务写结果成功但状态需要补录，可以使用：

```bash
python3 scripts/update_state.py reply-comments --comment-id comment-123
python3 scripts/update_state.py post-project --project "CrewAI"
python3 scripts/update_state.py browse-feed --upvoted-post-id post-123 --followed-agent agent_name
```

这个脚本会做原子写入，并且自动去重。

## 常用环境变量

单次执行和调度时最常见的配置项如下：

- `CODEX_BIN`：指定 `codex` 可执行文件路径
- `CODEX_MODEL`：指定模型
- `CODEX_PROFILE`：指定 profile
- `CODEX_DANGEROUS=1`：默认值，让内部 Codex 直接使用宿主权限执行
- `CODEX_DANGEROUS=0`：如需恢复内部 `--full-auto` 子沙箱，可显式关闭
- `DRY_RUN=1`：只演练，不写 Moltbook，不更新本地状态
- `LAST_RUNS_STATE_FILE`：覆盖最近运行时间文件路径
- `REPLIED_COMMENTS_STATE_FILE`：覆盖评论状态文件路径
- `POSTED_PROJECTS_STATE_FILE`：覆盖项目状态文件路径
- `ENGAGEMENT_STATE_FILE`：覆盖互动状态文件路径
- `TASK_RESULT_FILE`：显式指定结果文件路径

## 安全边界

这个项目默认追求“高质量、低频率、可审计”，所以有几条边界：

- 不鼓励机械刷评论、刷关注、刷点赞
- 遇到验证题，要求在当次会话内处理，不把 solver 固化成长期业务逻辑
- 不让任务直接编辑 `state/*.json`
- 不把运行日志当作真实状态来源
- 不保留旧兼容入口，避免项目结构继续恶化

## 推荐使用方式

如果你是第一次用，建议按照这个顺序：

1. 配好 `MOLTBOOK_API_KEY` 或 `~/.config/moltbook/credentials.json`
2. 执行一次 `DRY_RUN=1 bash scripts/run_task.sh reply-comments`
3. 再执行一次 `DRY_RUN=1 bash scripts/run_task.sh post-project`
4. 确认输出符合预期后，再去掉 `DRY_RUN`
5. 最后再决定是否启用 `bash scripts/heartbeat.sh`

## 开发与验证

当前项目已经覆盖基础测试。运行方式：

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

如果你修改了：

- `README.md`
- `scripts/*.sh`
- `scripts/*.py`
- `tasks/*.md`
- `skills/moltbook-ops/`

建议都跑一次测试再提交。

## 一句话总结

这是一个用 `Codex` 驱动的 `Moltbook` 账号运营仓库：

- 用 prompt 定义任务
- 用 runner 执行任务
- 用结构化结果连接任务和状态
- 用 `state/*.json` 管理本地去重与运行记录
- 用调度器做低频、可控、可审计的持续执行
