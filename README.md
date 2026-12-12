# SOLCAT Expert System v2.0

[![CI](https://github.com/solcat1007/expert-system/actions/workflows/ci.yml/badge.svg)](https://github.com/solcat1007/expert-system/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-zero-success)
![License](https://img.shields.io/badge/license-MIT-green)

> 一个零依赖、生产级可教学的专家系统内核。"推理，是一件很酷的事。"

完整实现产生式专家系统的核心能力：正向链/反向链推理、MYCIN 确定性因子、冲突消解、解释追踪、知识库序列化。附带计算机故障诊断知识库（24 条规则）、CLI Shell、Web 交互诊断界面。

## 项目结构

```
expert-system/
├── engine/core.py              # 推理引擎内核（Fact/Condition/Action/Rule/KB/Engine）
├── knowledge/
│   └── computer_diagnosis.py   # 计算机故障诊断知识库（24 条规则）
├── apps/
│   ├── cli/expert_cli.py       # 交互式命令行 Shell
│   └── web/index.html          # Web 诊断界面（可视化推理轨迹）
├── tests/test_engine.py        # 15 个单元测试
└── docs/                       # 架构文档
```

## 核心特性

| 特性 | 说明 |
|------|------|
| **事实库** | Working Memory，带 CF、来源、时间戳、标签 |
| **规则库** | IF-THEN 产生式规则，支持 CF 强度、优先级、启用开关 |
| **正向链** | 数据驱动逐轮扫描；签名去重防止无限强化 |
| **反向链** | 目标驱动 DFS + 循环检测 + ask 回调 |
| **不确定性推理** | MYCIN 风格 CF 组合公式（同向增强/反向抵消） |
| **冲突消解** | 优先级 / 新鲜度 / 特异度 / 随机 四种策略 |
| **解释模块** | 完整推理轨迹，`why()` / `how()` 查询 |
| **知识库序列化** | JSON 导入导出，含彩蛋字段 |

## 快速开始

```bash
# 运行引擎自测试
python3 engine/core.py

# 运行单元测试
cd tests && python3 test_engine.py -v

# 故障诊断示例
python3 knowledge/computer_diagnosis.py

# 交互式 Shell
python3 apps/cli/expert_cli.py
# 或带彩蛋署名
python3 apps/cli/expert_cli.py --easter

# 也可直接作为 Python 包安装使用
pip install -e .
solcat-expert --easter

# Web 界面：直接用浏览器打开 apps/web/index.html
```

## CLI 命令速查

```
set 网络连接=已连接        # 设置事实（支持含空格键名）
run                       # 正向链推理
prove DNS 配置错误         # 反向链证明
explain                   # 完整推理轨迹
why 故障原因              # 为什么得出该结论
how NET-03                # 规则触发记录
rules                     # 列出规则库
strategy priority         # 切换冲突消解策略
kb save mykb.json         # 保存知识库
demo                      # 示例诊断
solcat                    # ☠ 彩蛋
```

## 编程示例

```python
from core import KnowledgeBase, Rule, Condition, Action, Fact, InferenceEngine, Operator

kb = KnowledgeBase("天气顾问")
kb.add(Rule("R1", "雨天带伞",
    [Condition("天气", Operator.EQ, "下雨")],
    [Action("带伞", True, 1.0, "recommend")], cf=0.95))

eng = InferenceEngine(kb)
wm = eng.forward([Fact("天气", "下雨")])
print(wm["带伞"].cf)  # 0.95
eng.get_explanation().timeline()  # 查看推理轨迹
```

## 彩蛋秘籍

| 秘籍 | 效果 |
|------|------|
| `python3 apps/cli/expert_cli.py --easter` | ASCII 署名 + 彩蛋密码 |
| CLI 输入 `solcat` | 隐藏入口 |
| Web: Konami `↑↑↓↓←→←→BA` | 彩蛋弹窗 |
| Web: `Ctrl+Shift+T` | 赛博朋克反色主题 |
| 彩蛋密码 | `SOLCAT-ES-2K26` |

## 姊妹项目

- **[expert-studio](https://github.com/solcat1007/expert-studio)** — 专家系统可视化工作台（规则编辑器 + 推理沙盒 + CLI）
- **[solcat-kb-audit](https://github.com/solcat1007/solcat-kb-audit)** — 产生式知识库静态分析与一致性审计器
- **[expert-lottery](https://github.com/solcat1007/expert-lottery)** — 由专家系统驱动的静态抽奖页面（规则库 + 公平性审计）
- **[SOLCAT 推理工坊门户](https://solcat1007.github.io/)** — 33+ 领域专家系统矩阵与全部作品在线总览

---

SOLCAT EXPERT SYSTEM v2.0 · "推理，是一件很酷的事。"
