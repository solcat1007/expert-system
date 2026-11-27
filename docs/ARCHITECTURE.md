# SOLCAT 专家系统架构设计

## 1. 系统概述

SOLCAT 专家系统 v2.0 是一个通用的产生式专家系统内核。它独立于任何领域知识，通过加载不同的知识库可应用于故障诊断、决策支持、智能抽奖等场景。

```
┌─────────────────────────────────────────────────────┐
│                    应用层 (Apps)                     │
│  CLI Shell  │  Web 诊断  │  智能抽奖  │  自定义应用     │
├─────────────────────────────────────────────────────┤
│                  知识库层 (KB)                       │
│  领域规则  │  元数据  │  JSON 序列化  │  规则管理       │
├─────────────────────────────────────────────────────┤
│                  推理引擎层 (Engine)                  │
│  正向链  │  反向链  │  CF 代数  │  冲突消解  │  解释器    │
├─────────────────────────────────────────────────────┤
│                  数据结构层 (Core)                   │
│  Fact  │  Condition  │  Action  │  Rule  │  Trace     │
└─────────────────────────────────────────────────────┘
```

## 2. 核心概念

### 2.1 事实 (Fact)

工作记忆中的最小单元：

```
Fact(key, value, cf, source, timestamp, tags)
```

- `cf`：确定性因子 [-1, 1]，表示对该事实的置信程度
- `source`：来源追踪（user / rule:<id> / derived）
- 同 key 事实用 CF 组合公式合并

### 2.2 规则 (Rule)

产生式规则：

```
IF <conditions> THEN <actions>  [CF=规则强度, 优先级=N]
```

- `Condition` 支持 11 种操作符（==, !=, >, >=, <, <=, in, contains, match, true）
- 支持否定条件（negate）
- `Action` 类型：assert / recommend / warn / ask

### 2.3 确定性因子代数

基于 MYCIN 专家系统的 CF 组合算法：

```
同向组合（都 ≥ 0）：cf1 + cf2 - cf1×cf2
同向组合（都 < 0）：cf1 + cf2 + cf1×cf2
反向组合（一正一负）：(cf1 + cf2) / (1 - min(|cf1|,|cf2|))
合取（AND）：min(cf1, cf2, ...)
```

### 2.4 正向链推理

```
输入事实 → 工作记忆
循环：
  1. 扫描所有启用规则，评估前置条件
  2. 计算签名去重（防止同一事实组合重复触发）
  3. 冲突消解：按策略排序 agenda
  4. 触发最高分规则，执行动作，写入新事实
  5. 若无新结论 → 收敛退出；若达目标 → 提前退出
输出：最终工作记忆 + 完整推理轨迹
```

### 2.5 反向链推理

```
目标 G → 查找所有能推出 G 的规则
对每条规则的前置条件 C：
  - 若 C 在事实库 → 直接用
  - 若有 ask 回调 → 询问用户
  - 否则递归证明 C（带 visited 集合防循环）
组合各规则 CF → 得出目标置信度
```

## 3. 冲突消解策略

| 策略 | 排序依据 | 适用场景 |
|------|----------|----------|
| priority | 规则优先级 | 有明确业务优先级 |
| specificity | 条件数量 | 越具体的规则越优先 |
| recency | 事实新鲜度 | 动态环境 |
| random | 随机 | 抽奖/探索场景 |

## 4. 解释模块

每次推理记录 TraceStep：

```
step / kind / rule_id / message / detail / timestamp
```

kind 包括：start / fire / assert / ask / goal / warn / stop

提供查询接口：
- `why(fact_key)` — 为什么得出某事实
- `how(rule_id)` — 规则触发记录
- `timeline()` — 完整时间线

## 5. 扩展指南

### 创建新知识库

```python
kb = KnowledgeBase("我的知识库")
kb.add(Rule("R1", "规则名",
    [Condition("症状", Operator.EQ, "发烧")],
    [Action("建议", "多喝水休息", 1.0, "recommend")],
    cf=0.85))
kb.save("mykb.json")
```

### Web 前端集成

Web 版（`apps/web/index.html`）用纯 JS 重新实现了引擎的核心逻辑，与 Python 版规则库保持对应。在选择技术栈时：
- 需要复杂推理/知识库管理 → 用 Python 版
- 需要零后端静态部署 → 用 Web 版

## 6. 彩蛋协议

所有 SOLCAT 项目内置 EASTER EGG PROTOCOL v2.0：
- 彩蛋密码：`SOLCAT-ES-2K26`
- Konami 秘籍、Ctrl+Shift+T 赛博主题
- 各应用有专属隐藏彩蛋

---

SOLCAT EXPERT SYSTEM v2.0 · 架构文档
