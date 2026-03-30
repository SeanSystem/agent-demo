# Agent 开发 12 课：从循环到自治的渐进式架构

基于项目中 s01-s12 十二个案例，总结 Agent 开发中的关键知识和核心内容。

---

## 第一阶段：基础骨架（s01-s02）

### s01 — Agent Loop：一切的起点

> Agent 的核心就是一个 **while 循环**：调 LLM → 执行工具 → 结果喂回 → 重复，直到模型不再调用工具。

```
User → LLM → tool_call? ──Yes──→ execute → append result → loop
                 │
                 No → return response
```

### s02 — Tool Use：工具分发

> 循环没变，只是多了工具数组和一个 **dispatch map** 路由调用。

```python
TOOL_HANDLERS = {"bash": run_bash, "read_file": run_read, ...}
output = TOOL_HANDLERS[name](**args)
```

**核心认知**：Agent = Loop + Tools。循环是骨架，工具是能力。

---

## 第二阶段：自我管理（s03-s04）

### s03 — Todo Write：进度自追踪 + Nag 提醒

- Agent 通过 `todo` 工具管理自己的任务列表（pending → in_progress → completed）
- 如果连续 3 轮没更新 todo，**注入提醒消息**强制模型回到正轨

**核心认知**：LLM 会"走神"，需要用 **消息注入（nag injection）** 纠正行为。

### s04 — Subagent：层级隔离

- 父 Agent 通过 `task` 工具 **生成子 Agent**
- 子 Agent 用 `messages=[]`（空白上下文）独立执行，共享文件系统
- 子 Agent **不能再生成子 Agent**（防止递归失控）
- 只返回摘要给父 Agent

**核心认知**：上下文隔离靠"新开对话"，能力隔离靠"裁剪工具集"。

---

## 第三阶段：知识与记忆（s05-s07）

### s05 — Skill Loading：两层技能注入

| 层级 | 时机 | 内容 | 成本 |
|------|------|------|------|
| Layer 1 | 始终在 system prompt | 技能名+简述 | ~100 tokens/skill |
| Layer 2 | Agent 调用 `load_skill` 时 | 完整技能文档 | 按需加载 |

**核心认知**：知识分层——**目录常驻，内容按需**，避免 system prompt 膨胀。

### s06 — Context Compact：三层压缩流水线

| 层级 | 触发 | 策略 |
|------|------|------|
| Micro | 每轮 | 替换旧工具结果为 `[Previous: used {tool}]`，只保留最近 3 条 |
| Auto | tokens > 50k | 保存完整记录到 `.transcripts/`，让 LLM 生成摘要替换全部消息 |
| Manual | Agent 调 `compact` | 立即触发 Auto 压缩 |

**核心认知**：Agent 要能**无限运行**，就必须学会"战略性遗忘"。

### s07 — Task System：持久化状态

- 每个任务是 `.tasks/task_{id}.json`，**文件系统即数据库**
- 支持依赖图：`blockedBy[]` / `blocks[]`，完成任务时自动解除下游阻塞
- 任务状态独立于对话历史，**压缩后不会丢失**

**核心认知**：重要状态不能只存在对话里——要持久化到文件系统，才能扛住压缩。

---

## 第四阶段：并发与协作（s08-s10）

### s08 — Background Tasks：异步执行

- `background_run` 在新线程中执行命令，立即返回 task_id
- 每轮 LLM 调用前，**drain 通知队列**，将完成的任务结果注入为 user 消息

```
Agent ──spawn──→ Thread (running...)
  │                    │
  ↓ (继续工作)          ↓ (完成)
  ←── notification queue ←──
```

**核心认知**：用线程+队列桥接异步执行和同步循环。

### s09 — Agent Teams：多 Agent 协作

- **TeammateManager**：每个 teammate 是独立线程中的完整 agent loop
- **MessageBus**：JSONL 文件做收件箱（追加写入 + 批量读取）
- Lead（主 Agent）可以 spawn、broadcast、send_message
- Teammate 可以 send_message、read_inbox

**核心认知**：多 Agent 通过**文件信箱**通信，各自维护独立上下文。

### s10 — Team Protocols：协议层

在 s09 基础上增加两个**请求-响应协议**，用 `request_id` 做关联：

- **Shutdown 协议**：Lead 发关闭请求 → Teammate 响应 → 状态追踪
- **Plan Approval 协议**：Teammate 提交方案 → Lead 审批/驳回 → 反馈

**核心认知**：多 Agent 协作需要**结构化协议**，而非自由文本。`request_id` 关联模式可复用于任何请求-响应场景。

---

## 第五阶段：自治与隔离（s11-s12）

### s11 — Autonomous Agents：自主工作发现

Teammate 有双阶段生命周期：

```
WORK（执行任务，最多 50 轮）
  ↓ 无更多工具调用
IDLE（每 5s 轮询，最多 60s）
  ├─ 收件箱有消息 → 回到 WORK
  ├─ 发现未认领任务 → 自动 claim → 回到 WORK
  └─ 超时 → SHUTDOWN
```

- 上下文压缩后会**重新注入身份信息**，防止 Agent "失忆"

**核心认知**：自治 = 空闲轮询 + 自动认领 + 身份保持。

### s12 — Worktree Task Isolation：目录级隔离

```
Task（控制面）          Worktree（执行面）
.tasks/task_1.json  ←→  .worktrees/auth-refactor/
.tasks/task_2.json  ←→  .worktrees/fix-bug/
```

- 每个任务绑定一个 git worktree（独立目录 + 独立分支 `wt/{name}`）
- `worktree_run` 在隔离目录中执行命令，互不干扰
- EventBus 记录完整生命周期事件，提供可观测性
- 结束时 `keep`（保留）或 `remove`（丢弃）

**核心认知**：**目录隔离执行，任务 ID 协调关联**。失败可安全丢弃，零风险并行。

---

## 核心模式总结

| 模式 | 解决的问题 | 首次出现 |
|------|-----------|---------|
| **While Loop + Tool Dispatch** | Agent 怎么运转 | s01-s02 |
| **Nag Injection** | LLM 偏离轨道 | s03 |
| **Subagent Context Isolation** | 上下文污染 | s04 |
| **Two-Layer Knowledge Loading** | System prompt 膨胀 | s05 |
| **Progressive Compression** | 上下文窗口耗尽 | s06 |
| **File-Based State Persistence** | 压缩后状态丢失 | s07 |
| **Thread + Notification Queue** | 阻塞式执行瓶颈 | s08 |
| **JSONL Message Bus** | 多 Agent 通信 | s09 |
| **Request-ID Correlation Protocol** | 结构化协作 | s10 |
| **Idle Polling + Auto-Claim** | Agent 自治 | s11 |
| **Git Worktree Isolation** | 并行执行安全性 | s12 |

---

> **循环是骨架 → 工具是能力 → 状态要持久 → 上下文要压缩 → 多 Agent 要通信 → 自治要轮询 → 隔离靠目录。**
