#!/usr/bin/env python3
# -*- coding: UTF-8 -*-
"""
SOLCAT 专家系统命令行应用
==========================
交互式专家系统外壳，支持知识库加载、正向/反向推理、解释查询。
"""

import sys, os, json, argparse
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for _sub in ("engine", "knowledge"):
    _p = os.path.join(_ROOT, _sub)
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from core import (KnowledgeBase, Fact, InferenceEngine, Operator,
                      ConflictStrategy, EGG_BANNER, EGG_SECRET)
    from computer_diagnosis import build_computer_kb
except ImportError:
    from engine.core import (KnowledgeBase, Fact, InferenceEngine, Operator,
                             ConflictStrategy, EGG_BANNER, EGG_SECRET)
    from knowledge.computer_diagnosis import build_computer_kb


def make_default_kb():
    return build_computer_kb()


def print_help():
    print("""
╔══════════════════════════════════════════════╗
║  SOLCAT 专家系统 Shell  v2.0                ║
╚══════════════════════════════════════════════╝
命令:
  facts              显示当前事实
  set <键> <值>       添加/修改事实（自动类型推断）
  unset <键>          删除事实
  run                 执行正向链推理
  prove <目标>        反向链推理证明目标
  explain             显示完整推理轨迹
  why <事实>          为什么得出该事实
  how <规则ID>        规则触发记录
  rules               列出知识库规则
  kb info             知识库信息
  kb save <文件>      保存知识库为 JSON
  strategy <名称>     设置冲突消解策略 (priority/recency/specificity/random)
  reset               清空事实与推理状态
  demo                运行示例诊断
  solcat              ☠ 彩蛋
  help                显示本帮助
  quit / exit         退出
""")


def parse_value(s):
    s = s.strip()
    # 保留中文"是/否"为字符串（知识库规则用中文字符串匹配）
    if s.lower() in ("true", "yes"): return True
    if s.lower() in ("false", "no"): return False
    if s in ("是", "否"): return s
    try:
        return int(s)
    except ValueError:
        try:
            return float(s)
        except ValueError:
            return s.strip('"\'')


def main():
    ap = argparse.ArgumentParser(description="SOLCAT 专家系统 Shell")
    ap.add_argument("--kb", help="从 JSON 文件加载知识库")
    ap.add_argument("--demo", action="store_true", help="运行示例诊断")
    ap.add_argument("--easter", action="store_true", help="显示彩蛋署名")
    args = ap.parse_args()

    if args.easter:
        print(EGG_BANNER)
        print(f"彩蛋密码: {EGG_SECRET}")
        return

    kb = KnowledgeBase.load(args.kb) if args.kb else make_default_kb()
    eng = InferenceEngine(kb)
    facts = {}
    wm = {}

    print(EGG_BANNER)
    print(f"知识库已加载: {kb.name} v{kb.version} ({len(kb)} 条规则)")
    print("输入 help 查看命令，quit 退出。")

    if args.demo:
        facts = {"网络连接": "已连接", "能 ping 通 IP": "是", "能打开网页": "否"}
        wm = eng.forward([Fact(k, v) for k, v in facts.items()])
        print("\n=== Demo 诊断结果 ===")
        for k, f in wm.items():
            if f.source.startswith("rule:"):
                print(f"  {k} = {f.value!r} (CF={f.cf:.2f})")

    while True:
        try:
            cmd = input("\nexpert> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！☠")
            break
        if not cmd:
            continue
        parts = cmd.split()
        op = parts[0].lower()

        if op in ("quit", "exit", "q"):
            print("再见！☠")
            break
        elif op == "help":
            print_help()
        elif op == "facts":
            if not facts:
                print("  (暂无事实)")
            for k, v in facts.items(): print(f"  {k} = {v!r}")
        elif op == "set" and len(parts) >= 2:
            rest = " ".join(parts[1:])
            if "=" in rest:
                key, valstr = rest.split("=", 1)
            else:
                # 兼容旧语法：最后一个 token 为值，其余为键
                key, valstr = " ".join(parts[1:-1]), parts[-1]
            key = key.strip()
            val = parse_value(valstr)
            facts[key] = val
            print(f"  ✓ 设置 {key} = {val!r}")
        elif op == "unset" and len(parts) >= 2:
            facts.pop(parts[1], None)
            print(f"  ✓ 删除 {parts[1]}")
        elif op == "run":
            eng.reset()
            wm = eng.forward([Fact(k, v) for k, v in facts.items()])
            print("\n=== 推理结论 ===")
            derived = {k: f for k, f in wm.items() if f.source.startswith("rule:")}
            if not derived:
                print("  (无新结论，事实不足)")
            for k, f in derived.items():
                print(f"  {k} = {f.value!r}  CF={f.cf:.3f}  [{f.source}]")
            print(f"\n共 {len(eng.get_explanation().steps)} 步推理，输入 explain 查看轨迹")
        elif op == "prove" and len(parts) >= 2:
            eng.reset()
            goal = parts[1]
            ok, cf = eng.backward(goal, [Fact(k, v) for k, v in facts.items()])
            print(f"  目标 {goal}: {'成立' if ok else '不成立'} (CF={cf:.3f})")
        elif op == "explain":
            for line in eng.get_explanation().timeline(): print("  " + line)
        elif op == "why" and len(parts) >= 2:
            for line in eng.get_explanation().why(parts[1]): print("  " + line)
        elif op == "how" and len(parts) >= 2:
            for line in eng.get_explanation().how(parts[1]): print("  " + line)
        elif op == "rules":
            for r in kb.rules:
                print(f"  [{r.id}] {r.name} CF={r.cf} 优先级={r.priority}")
                print(f"       {r.describe()}")
        elif op == "kb" and len(parts) >= 2 and parts[1] == "info":
            print(f"  名称: {kb.name}\n  描述: {kb.description}")
            print(f"  版本: {kb.version}\n  作者: {kb.author}\n  规则: {len(kb)}")
        elif op == "kb" and len(parts) >= 3 and parts[1] == "save":
            kb.save(parts[2])
            print(f"  ✓ 知识库已保存到 {parts[2]}")
        elif op == "strategy" and len(parts) >= 2:
            try:
                eng.strategy = ConflictStrategy(parts[1])
                print(f"  ✓ 策略已设为 {eng.strategy.value}")
            except ValueError:
                print("  ✗ 策略名称无效")
        elif op == "reset":
            facts.clear(); wm.clear(); eng.reset()
            print("  ✓ 已重置")
        elif op == "demo":
            facts = {"网络连接": "已连接", "能 ping 通 IP": "是", "能打开网页": "否"}
            eng.reset()
            wm = eng.forward([Fact(k, v) for k, v in facts.items()])
            print("  Demo 诊断完成，输入 explain 查看轨迹")
        elif op == "solcat":
            print(EGG_BANNER)
            print(f"  ☠ 彩蛋密码: {EGG_SECRET}")
            print("  你找到了专家系统的隐藏入口。")
        else:
            print("  未知命令，输入 help 查看帮助")


if __name__ == "__main__":
    main()
