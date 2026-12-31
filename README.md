# 端侧 Agent 受控调度中枢 · v0.1 打磨稿

> 不统一智能体，只统一调度智能体——替「人」在一座座烟囱之间做路由、桥接与授权。

| 版本 | 一句话定位 |
|---|---|
| 推荐版 | 端侧 Agent 的受控调度中枢：不统一智能体，只统一调度它们。 |
| 精简版 | 一句话，穿过你手机上所有各管各的 AI Agent。 |
| 一句话版 | 给端侧烟囱装一根总线：路由、桥接、授权。 |

## 仓库命名（v0.1 定稿）

- **仓库名**：`agent-bus`（Agent Bus）。**Bus 是主语、Agent 是修饰语**——总线不假设上面挂的是今天的 Mika / dsh-Go / nanoMuse，还是明天被模型吞并后的原生能力、系统服务或单个全能模型；形态会更替，总线长存。这正是对「模型够强、Agent 会消失」的免疫：消失的是某一类执行者，不消失的是「多执行者之间路由、桥接与授权」这根总线，且模型越强、治理越刚需。总线也逐字对应定稿口径——不拥有挂在上面的设备，只做「不统一智能体，只统一调度」与「打通≠吞并」。
- **Slogan**：*The bus that outlives the agents*（Agent 会更替，Bus 长存）。
- **备选名**：`switchboard`（授权/接线画面感最强）、`junction`（更短）。
- **命名风格**：仓库名保持独立概念词，**不加 `agent-os-` 前缀**（中枢是独立开源项目，不绑厂商）；**Adapter 插件统一用 `adapter-*` 前缀**（`adapter-dsh-go`、`adapter-mika`、`adapter-nanomuse`），放在 `adapters/` 目录，社区照模板扩展。

## 它在哪一层

端侧 AI Agent 的技术路线已高度收敛（虚拟屏/无障碍 + 截图 + 多模态 + 注入点按），但每个都是一座烟囱：私有记忆、私有权限、私有执行环境，彼此不认。本工程**横切于它们之上**，不做手、不做眼，只做脑和治理里最薄的一层。

核心原则：**打通 ≠ 吞并**。不改任何 Agent 源码，不拷贝它的私有记忆，只在它外面挂一个极薄 Adapter，按需借、用完还、全程留痕。中枢自身不落盘任何 Agent 的私有数据。

```
用户一句话 → [意图识别 → 路由 → 协议转换/Adapter → 受控记忆桥接] ──虚线受控桥接──> 三座烟囱
                    权限隔离 · 安全沙箱 · 可观测留痕                         (GUI型 / Coding型 / 个人智能体型)
```

## Adapter Schema（v0.1 定稿）

一个 Adapter 就是一份「能力 + 记忆 + 调用」的声明，目标是**十几行就能接进来**。完整机器可读定义见 `adapter.schema.json`。

| 字段 | 必填 | 含义 |
|---|---|---|
| `schema_version` | 是 | 固定 `"0.1"` |
| `id` / `name` | 是 | 稳定标识 / 显示名，如 `dsh-go` |
| `kind` | 是 | `gui` / `coding` / `personal` / `utility` |
| `capabilities[]` | 是 | 每项 `{ id, intent, risk, input, output }`；`intent` 供 Router 分派 |
| `capabilities[].risk` | 是 | `read` / `write` / `external` / `payment`，驱动授权闸门 |
| `memory.namespace` | 是 | 私有记忆命名空间，中枢只按 namespace 借，不拥有 |
| `memory.access` | 是 | 固定 `bridge-only`（受控、按需、带来源、可撤销） |
| `memory.bridge` | 是 | `{ read, write?, source_link, revocable }` |
| `invoke` | 是 | `{ transport, endpoint }`；transport = `stdio`/`http`/`mcp`/`adb`/`intent` |
| `version` | 否 | 所适配 Agent 的版本 |
| `permissions` | 否 | `{ scopes[], sandbox }`；sandbox = `none`/`process`/`container` |
| `protocol` | 否 | `{ model_bridge[], runs_on }`；对齐多模型协议桥与端云协同 |

**授权策略由中枢统一治理，Adapter 只声明 `risk`、不自行决定弹窗：**

| risk | 中枢动作 |
|---|---|
| `read` | 自动放行，记入时间线 |
| `write` | 弹一次确认，展示将写内容 |
| `external` | 弹确认 + 展示对外载荷（提交、发消息、发请求） |
| `payment` | 强确认（二次确认） |

最小示例（`dsh-go` 的偏好读取能力；完整声明见 `adapters/adapter-dsh-go.json`）：

```json
{
  "schema_version": "0.1",
  "id": "dsh-go",
  "name": "dsh-Go",
  "kind": "coding",
  "capabilities": [
    { "id": "edit_comments", "intent": "改写代码注释", "risk": "write",
      "input": "文件与注释规范", "output": "改动结果" }
  ],
  "memory": {
    "namespace": "dsh-go:/preferences",
    "access": "bridge-only",
    "bridge": { "read": "read_pref(key)", "source_link": "dsh-go://pref/{key}",
                "revocable": true }
  },
  "invoke": { "transport": "http", "endpoint": "127.0.0.1:8765" }
}
```

## 首批 3 个 Adapter（v0.1 定稿）

选型原则：**接口最开放、零侵入、且正好覆盖 demo 的三种角色**（偏好只读 / GUI 读 / 记忆写），三种 `risk` 形态一次演示全。声明文件在 `adapters/` 下，均可直接过 `adapter.schema.json` 校验。

| 文件 | 烟囱类型 | 在 demo 中的角色 | 命名空间 | 涉及 risk |
|---|---|---|---|---|
| `adapter-dsh-go.json` | `coding` | 提供「待办用祈使句、每条带截止日」偏好（只读） | `dsh-go:/preferences` | `read`（附带 `edit_comments` 为 `write`） |
| `adapter-mika.json` | `gui` | 读会议纪要截图/屏幕取字 | `mika:/session` | `read` |
| `adapter-nanomuse.json` | `personal` | 把整理好的 3 条待办写入跨设备记忆 | `nanomuse:/todos` | `write`（带 `source_link` + `revocable`） |

**为什么不选别的**：
- **Operit** 工具链最全但接入面更重，v0.2 再补；Mika 的「后台虚拟屏取字」正好是 demo 要的那一刀。
- **OpenMinis** 是端侧地基（nanoMuse 就长在它上面），v0.1 直接接 nanoMuse 更贴近「跨设备记忆」的验收点。
- **memU** 是记忆桥接的参考实现（SKILL.md 一行接入），作为 v0.2 的「共享记忆」对接对象，而非端侧烟囱本身。

**接入点说明**：`invoke` 里的 `endpoint` 与 `bridge.read/write` 为 v0.1 契约假设（本地回环 HTTP / 无线调试 adb），真机联调时按实际端口替换，**Schema 与字段约束不变**——这正是「先定契约、后接实现」的好处。

## 第一个跨烟囱 demo（v0.1 唯一验收场景，敲死）

> **用户一句话：「按我上次跟 dsh-Go 说的规矩，把这份会议纪要整理成待办存进 nanoMuse。」**

| 步 | 中枢动作 | 落到哪座烟囱 |
|---|---|---|
| 1 | 意图识别：拆出「取回偏好 + 读纪要 + 写待办」 | — |
| 2 | 受控记忆桥接：按 `dsh-go:/preferences` 按需取出「待办用祈使句、每条带截止日」 | dsh-Go（只读） |
| 3 | 路由：读会议纪要（`screen_read`，截图/文本取字） | Mika（GUI 型） |
| 4 | 路由：按偏好写 3 条待办 | nanoMuse（个人智能体型） |
| 5 | 授权闸门：步骤 2、3 自动放行；步骤 4 为 `write`，弹一次确认 | 用户 |
| 6 | 聚合回复 + 时间线留痕：每条附 `source_link`，可逐条撤销 | — |

**验收标准（全部满足才算 v0.1 成立）：**
1. 三个 Adapter 各自独立、零源码改动；
2. 中枢不落盘任何 Agent 的私有数据（偏好留在 dsh-Go，待办留在 nanoMuse）；
3. 所有 `write/external/payment` 操作均经过一次用户确认；
4. 时间线可完整回放「哪句话 → 派给谁 → 取了什么记忆 → 谁批准」，并支持撤销。

一句话讲清这个 demo 的价值：**一句话穿过三座烟囱，「打通≠吞并」被亲眼验证**——30 秒录屏既是仓库主视觉，也是演讲的活证据。

## 演进与边界

- **v0.1**：Adapter Schema + 3 个零侵入 Adapter + 上面这一个闭环。
- **v0.2**：补多模型协议桥（OpenAI / Anthropic / Gemini 兼容）、端云协同、更多社区 Adapter。
- **v1.0**：系统层授权对接（待厂商正门开放），成为事实编排层。

**不做什么**：不做第 101 个 Agent，不造 GUI 执行器，不做 IM 聊天入口，不建统一大记忆库，不碰 Shizuku 之外的系统权限。

**最大风险**：冷启动悖论（没 Agent 接就没价值）。破法是零侵入只读起步，先接接口最开放的 2–3 个跑通 demo，再发《Adapter 接入指南》请社区补。第二个坑是别滑回控制面或 IM 入口。

## 快速开始（v0.1 可运行）

```bash
pip install -e ".[dev]"
pytest -q                  # 44 个测试，含 4 条验收标准
python -m agent_bus.demo   # 跑通验收 demo，逐次确认写操作
```

目录：`agent_bus/`（`schema` / `policy` / `bridge` / `router` / `bus` / `config` / `demo`）、`adapters/`（三份声明）、`tests/`（TDD 测试，其中 `test_demo_acceptance.py` 逐条断言 4 条验收标准）。

**真机联调**：声明文件里的 `invoke.endpoint` 是契约假设，联调时用环境变量覆盖即可，不改声明、不破 Schema：

```bash
export AGENT_BUS_ENDPOINTS='{"dsh-go": "http://127.0.0.1:9001", "nanomuse": "http://127.0.0.1:9003"}'
```

## 决策定稿

- [x] 仓库名与 `id` 命名风格 → `agent-bus` + `adapter-*` 前缀
- [x] 首个接入的 3 个 Adapter → dsh-Go / Mika / nanoMuse
- [x] `intent` 表达 → **受控标签表**（`get_preference` / `read_notes` / `write_todos`），关键词别名通过 `keywords` 参数可插拔，不依赖模型自由发挥
- [x] 授权策略 → **默认表 + 按场景可配置**：`ApprovalGate(confirm, policy_overrides={"external": 2})`，默认 `read=0 / write=1 / external=1 / payment=2`
- [x] 撤销粒度 → **按回执（单条写入）**：一次写入一个 `Receipt`，可独立撤销，不牵连其他写入
