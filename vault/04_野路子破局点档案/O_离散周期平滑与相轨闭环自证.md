---
type: outlier
trick_name: 离散周期平滑与相轨闭环自证
trigger_trap: 离散阶段/年龄模型产生固有锯齿周期波，直接取终值不稳、直接平滑又怕被质疑掩盖发散
sources:
  - "[[90_蒸馏档案/cards/2024_MCM_A/paper_03_2425397_card|24A-P3]]"
  - "[[90_蒸馏档案/collisions/2024_MCM_A_collision|24A对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/机理优化, stage/验证]
---

# 野路子破局点：离散周期平滑与相轨闭环自证

## 1. 常规思路的死胡同
- 只要离散模型包含固定发育周期或仅在末期集中爆发/繁殖（例如 7 龄组仅第 7 龄繁殖），仿真时序天然出现等周期锯齿震荡；若只截单点比较容易受相位高低影响得出错误结论，若直接做移动平均又容易被评委质疑“人为磨平了数值发散”。

## 2. 降维破局的核心巧思（已去背景化）
- **两步组合拳**：
  1. **等周期对称居中滑动平均**：窗口长度严格取系统固有发育/滞后周期 $T$（如 7 步居中平均 $\bar{X}_t = \frac{1}{T}\sum_{\tau} X_{t+\tau}$），精确抵消结构性谐波以提取长期趋势均衡线；
  2. **二维相空间闭环轨迹自证**：用未经平滑的原始数据绘制关键双变量（如幼体 vs 底层资源、供给 vs 需求）二维相轨迹，用**封闭极限环（Closed Limit Cycle）**从几何上铁证“原始系统处于有界周期稳态而非发散”。

## 3. 未来新题迁移触发信号
- 当看到以下题面或数据特征时立即联想本卡片：
  - 年龄结构种群（Leslie）、带固定交货延迟的库存牛鞭效应（Bullwhip Effect）、周期性脉冲调度输出呈现规律锯齿波时。

## 4. 使用边界与论文防御性话术
- **适用边界**：必须先在相平面确认轨迹收敛至封闭环或有界吸引子；若轨迹螺旋发散或出现混沌非周期漂移，严禁使用等周期滑动平均掩盖不稳定。
- **写入《假设与局限性》的防御表述**：*“Because discrete semelparous reproduction inherently induces structural harmonics matching the maturation period, we validate limit-cycle stability in phase space prior to applying an exact period-length centered moving average to extract long-run equilibrium trends.”*
- **溯源双链**：[[90_蒸馏档案/cards/2024_MCM_A/paper_03_2425397_card|24A-P3]] p.10, p.13
