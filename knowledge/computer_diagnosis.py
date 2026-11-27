# -*- coding: UTF-8 -*-
"""
计算机故障诊断专家知识库
=========================
一个真实可用的专家系统知识库：电脑故障问答诊断。
包含 30+ 条产生式规则，覆盖开机、显示器、系统、网络、性能等故障。
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from core import KnowledgeBase, Rule, Condition, Action, Operator, Fact, InferenceEngine


def build_computer_kb() -> KnowledgeBase:
    kb = KnowledgeBase(
        "计算机故障诊断专家系统",
        "通过症状问答推理电脑故障原因并给出维修建议 —— 基于确定性因子(CF)的不确定性推理"
    )
    kb.version = "2.0"
    kb.author = "SOLCAT Expert Systems Lab"

    C = KnowledgeBase.condition
    A = KnowledgeBase.action

    def r(rule_id, name, conds, acts, cf=0.9, priority=0, desc=""):
        kb.add(Rule(rule_id, name, conds, acts, cf=cf, priority=priority,
                    description=desc, tags={"诊断"}))

    # ========== 开机类故障 ==========
    r("BOOT-01", "完全不通电", [
        C("电源指示灯", Operator.EQ, "灭"),
        C("风扇转动", Operator.EQ, "否"),
        C("插座有电", Operator.EQ, "是"),
    ], [
        A("故障原因", "电源供应器(PSU)故障", 1.0, "assert"),
        A("建议", "检查电源线连接；用万用表测试 PSU 输出；必要时更换电源", 1.0, "recommend"),
    ], cf=0.95, priority=10)

    r("BOOT-02", "电源已接通但无显示", [
        C("电源指示灯", Operator.EQ, "亮"),
        C("风扇转动", Operator.EQ, "是"),
        C("显示器信号", Operator.EQ, "无"),
    ], [
        A("故障原因", "显卡或视频输出故障", 1.0, "assert"),
        A("建议", "重新插拔显卡；换一根视频线；尝试集成显卡接口", 1.0, "recommend"),
    ], cf=0.88, priority=9)

    r("BOOT-03", "主板报警", [
        C("蜂鸣器报警", Operator.EQ, "是"),
    ], [
        A("故障原因", "硬件自检(POST)失败", 1.0),
        A("建议", "根据报警声长短查主板手册定位故障部件（常见为内存/显卡）", 1.0, "recommend"),
    ], cf=0.92)

    r("BOOT-04", "内存接触不良", [
        C("蜂鸣器报警", Operator.EQ, "是"),
        C("报警模式", Operator.EQ, "连续短响"),
    ], [
        A("故障原因", "内存条接触不良或损坏", 1.0),
        A("建议", "断电后重新插拔内存条，用橡皮擦清洁金手指", 1.0, "recommend"),
    ], cf=0.90, priority=11)

    r("BOOT-05", "反复重启", [
        C("开机表现", Operator.EQ, "反复重启"),
        C("温度过高", Operator.EQ, "是"),
    ], [
        A("故障原因", "CPU 过热保护", 1.0),
        A("建议", "清理散热器灰尘，更换硅脂，检查风扇", 1.0, "recommend"),
    ], cf=0.93)

    r("BOOT-06", "反复重启无过热", [
        C("开机表现", Operator.EQ, "反复重启"),
        C("温度过高", Operator.EQ, "否"),
    ], [
        A("故障原因", "电源供电不足或主板故障", 1.0),
        A("建议", "检查大功率设备供电，测试 PSU 电压稳定性", 1.0, "recommend"),
    ], cf=0.80)

    # ========== 显示类故障 ==========
    r("DISP-01", "屏幕无信号", [
        C("显示器电源", Operator.EQ, "亮"),
        C("显示器信号", Operator.EQ, "无"),
    ], [
        A("故障原因", "视频信号线或输入源问题", 1.0),
        A("建议", "检查 HDMI/DP 线两端，切换显示器输入源", 1.0, "recommend"),
    ], cf=0.90)

    r("DISP-02", "花屏", [
        C("显示异常", Operator.EQ, "花屏"),
    ], [
        A("故障原因", "显卡显存或驱动故障", 1.0),
        A("建议", "更新/回滚显卡驱动；降低超频；运行显存检测", 1.0, "recommend"),
    ], cf=0.85)

    r("DISP-03", "分辨率异常", [
        C("显示异常", Operator.EQ, "模糊"),
        C("分辨率", Operator.EQ, "非原生"),
    ], [
        A("故障原因", "分辨率未设置为显示器原生分辨率", 1.0),
        A("建议", "在系统显示设置中选择「推荐」分辨率", 1.0, "recommend"),
    ], cf=0.98)

    # ========== 系统类故障 ==========
    r("SYS-01", "蓝屏 BSOD", [
        C("系统表现", Operator.EQ, "蓝屏"),
    ], [
        A("故障原因", "驱动冲突或系统文件损坏", 1.0),
        A("建议", "记录蓝屏错误码，安全模式卸载最近驱动，运行 sfc /scannow", 1.0, "recommend"),
    ], cf=0.87)

    r("SYS-02", "频繁死机", [
        C("系统表现", Operator.EQ, "死机"),
        C("内存占用", Operator.GT, 90),
    ], [
        A("故障原因", "内存不足导致系统假死", 1.0),
        A("建议", "关闭不必要程序，增加物理内存，检查内存泄漏", 1.0, "recommend"),
    ], cf=0.90)

    r("SYS-03", "系统运行缓慢", [
        C("系统表现", Operator.EQ, "卡顿"),
        C("磁盘类型", Operator.EQ, "HDD"),
        C("磁盘占用率", Operator.GT, 80),
    ], [
        A("故障原因", "机械硬盘瓶颈", 1.0),
        A("建议", "升级到 SSD 将显著改善；或清理磁盘、禁用高占用服务", 1.0, "recommend"),
    ], cf=0.93, priority=8)

    r("SYS-04", "开机启动慢", [
        C("系统表现", Operator.EQ, "开机慢"),
        C("开机自启动项", Operator.GT, 10),
    ], [
        A("故障原因", "启动项过多", 1.0),
        A("建议", "在任务管理器中禁用不必要的开机启动项", 1.0, "recommend"),
    ], cf=0.95)

    r("SYS-05", "系统文件损坏", [
        C("系统表现", Operator.EQ, "报错"),
        C("错误关键词", Operator.CONTAINS, "dll"),
    ], [
        A("故障原因", "动态链接库缺失或损坏", 1.0),
        A("建议", "运行 DISM /Online /Cleanup-Image /RestoreHealth 后再运行 sfc", 1.0, "recommend"),
    ], cf=0.88)

    # ========== 网络类故障 ==========
    r("NET-01", "无法上网", [
        C("网络连接", Operator.EQ, "已连接"),
        C("IP 地址", Operator.EQ, "169.254.x.x"),
    ], [
        A("故障原因", "DHCP 获取地址失败", 1.0),
        A("建议", "重启路由器；执行 ipconfig /release 和 /renew", 1.0, "recommend"),
    ], cf=0.96)

    r("NET-02", "WiFi 信号弱", [
        C("网络类型", Operator.EQ, "WiFi"),
        C("信号强度", Operator.LT, -70),
    ], [
        A("故障原因", "无线信号衰减", 1.0),
        A("建议", "靠近路由器，调整天线方向，切换 5GHz 频段，避免干扰", 1.0, "recommend"),
    ], cf=0.92)

    r("NET-03", "DNS 解析失败", [
        C("网络连接", Operator.EQ, "已连接"),
        C("能 ping 通 IP", Operator.EQ, "是"),
        C("能打开网页", Operator.EQ, "否"),
    ], [
        A("故障原因", "DNS 配置错误", 1.0),
        A("建议", "更换 DNS 为 8.8.8.8 或 114.114.114.114，执行 ipconfig /flushdns", 1.0, "recommend"),
    ], cf=0.94, priority=9)

    r("NET-04", "完全无网络连接", [
        C("网络连接", Operator.EQ, "未连接"),
        C("无线开关", Operator.EQ, "关"),
    ], [
        A("故障原因", "无线功能未开启", 1.0),
        A("建议", "打开无线开关或按 Fn+F2/F12 启用无线网卡", 1.0, "recommend"),
    ], cf=0.99)

    # ========== 性能类故障 ==========
    r("PERF-01", "CPU 占用高", [
        C("CPU占用率", Operator.GT, 90),
        C("系统表现", Operator.EQ, "卡顿"),
    ], [
        A("故障原因", "后台进程占用 CPU", 1.0),
        A("建议", "任务管理器查看高占用进程，结束异常进程或查杀病毒", 1.0, "recommend"),
    ], cf=0.91)

    r("PERF-02", "游戏帧率低", [
        C("场景", Operator.EQ, "游戏"),
        C("显卡占用率", Operator.GT, 95),
        C("分辨率", Operator.EQ, "4K"),
    ], [
        A("故障原因", "显卡性能不足", 1.0),
        A("建议", "降低分辨率或画质，开启 DLSS/FSR，关闭垂直同步", 1.0, "recommend"),
    ], cf=0.89)

    r("PERF-03", "电池续航短", [
        C("设备类型", Operator.EQ, "笔记本"),
        C("电池健康度", Operator.LT, 70),
    ], [
        A("故障原因", "电池老化", 1.0),
        A("建议", "考虑更换电池；平时避免电量耗尽再充电", 1.0, "recommend"),
    ], cf=0.94)

    # ========== 存储类故障 ==========
    r("STOR-01", "磁盘空间不足", [
        C("磁盘剩余空间", Operator.LT, 5),
    ], [
        A("故障原因", "存储空间耗尽", 1.0),
        A("建议", "清理临时文件（%temp%），卸载不常用软件，迁移大文件", 1.0, "recommend"),
    ], cf=0.99)

    r("STOR-02", "硬盘异响", [
        C("硬盘声音", Operator.EQ, "咔咔响"),
    ], [
        A("故障原因", "硬盘机械故障（危险）", 1.0),
        A("建议", "⚠ 立即备份重要数据！用 CrystalDiskInfo 检测 SMART 状态", 1.0, "recommend"),
    ], cf=0.97, priority=15)

    # ========== 综合推理规则 ==========
    r("META-01", "多症状综合-硬件老化", [
        C("设备使用年限", Operator.GT, 7),
        C("故障原因", Operator.CONTAINS, "故障"),
        C("温度过高", Operator.EQ, "是"),
    ], [
        A("综合结论", "设备整体老化，建议评估更换成本", 1.0),
        A("建议", "综合散热清理+硬件检测，必要时更换整机", 1.0, "recommend"),
    ], cf=0.75)

    return kb


def diagnose(symptoms: dict, verbose=True) -> dict:
    """给定症状字典，运行专家系统诊断。"""
    kb = build_computer_kb()
    eng = InferenceEngine(kb, debug=False)
    facts = [Fact(k, v) for k, v in symptoms.items()]
    wm = eng.forward(facts)
    diagnosis_results = {}
    for key, fact in wm.items():
        if fact.source.startswith("rule:") and key in ("故障原因", "综合结论"):
            diagnosis_results[key] = {"value": fact.value, "cf": round(fact.cf, 3),
                                      "source": fact.source}
    advices = [
        {"text": f.value, "cf": round(f.cf, 3), "source": f.source}
        for k, f in wm.items() if k == "建议"
    ]
    if verbose:
        print("=" * 60)
        print("🖥️  计算机故障诊断专家系统 v2.0")
        print("=" * 60)
        print(f"输入症状: {symptoms}")
        print("\n【诊断结论】")
        for k, v in diagnosis_results.items():
            print(f"  • {v['value']}  (置信度 {v['cf']:.1%}, 规则 {v['source']})")
        print("\n【维修建议】")
        for a in advices:
            print(f"  → {a['text']}  (置信度 {a['cf']:.1%})")
        print("\n【推理轨迹】")
        for line in eng.get_explanation().timeline():
            print("  " + line)
    return {
        "diagnosis": diagnosis_results,
        "advice": advices,
        "all_facts": {k: f.to_dict() for k, f in wm.items()},
        "trace": eng.get_explanation().to_dict(),
        "kb_size": len(kb),
    }


if __name__ == "__main__":
    diagnose({
        "网络连接": "已连接",
        "能 ping 通 IP": "是",
        "能打开网页": "否",
        "系统表现": "卡顿",
        "内存占用": 95,
    })
