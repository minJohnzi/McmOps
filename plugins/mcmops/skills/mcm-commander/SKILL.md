---
name: mcm-commander
description: >-
  Unified wartime commander for mathematical modeling contests (MCM/ICM & CUMCM)
  backed by McmOps. Use whenever the user asks to initialize a new contest
  workspace, check LOCK.md/metrics status, query the distilled vault knowledge
  base (after the 2h human cold-start gate), pull plotting or solver templates,
  freeze/reject modeling routes, run Phase 3 adversarial review, or polish the
  MCM Summary, Memo, and COMAP Triage final checks.
---

# McmOps 战时总指挥 (`mcm-commander`)

通过零依赖统一 CLI `python e:\McmOps\scripts\mcmops.py`（若迁移目录可用 `%MCMOPS_ROOT%\scripts\mcmops.py` 替代）将底层知识库、模板脚本与状态锁接管为大白话指令，不强制锁死单一解题流水线。

---

## 5 类自然语言指挥路由

### 1. 开赛初始化（Phase 1 · 0–2h 冷启动）
- **触发信号**：“用 McmOps 开赛”、“初始化美赛/国赛工程”、“建到某目录”
- **执行动作**：
  1. 在仓库外部目录运行 `init`（绝不写入 `e:\McmOps` 根目录）：
     ```bash
     python e:\McmOps\scripts\mcmops.py init --name <赛题名> --mode <mcm|cumcm> --tasks <N> --out <外部目录> --git-init
     ```
  2. 输出 `0–2h` 人脑破题核对清单：帮助读题、整理数据表头与量纲台账、确认 `LOCK.md` 止损闹钟。
  3. **红线**：若用户在开赛 2h 内要求直接套高阶算法，必须先确认手推实体拓扑与代理指标是否已完成。

### 2. 2h 后查库定调（Gate 1 · 路线选型）
- **触发信号**：“2h 到了，去 McmOps 查路由/翻译/野路子/避坑”、“帮我对比主备路线”
- **执行动作**：
  1. 先按需查库，再读具体卡片或总表条目（切忌瞎猜路径）：
     ```bash
     python e:\McmOps\scripts\mcmops.py search "<关键词>" --scope all --top 8
     python e:\McmOps\scripts\mcmops.py search "<关键词>" --scope routes
     python e:\McmOps\scripts\mcmops.py search "<关键词>" --scope blacklist
     ```
  2. 给出**主轨方案 + 必须警惕的 `FAILURE_MODE` + 降级 `Plan B` + 可迁移野路子与现成脚本名**。
  3. 用户拍板或毙掉路线后，立即更新 `LOCK.md`：
     ```bash
     python e:\McmOps\scripts\mcmops.py lock q1 --state ACTIVE --note "主线/Plan B 描述" --dir .
     python e:\McmOps\scripts\mcmops.py reject --note "方案名（驳回原因）" --dir .
     ```

### 3. 分问攻坚与拉模板（Gate 1 → Gate 2）
- **触发信号**：“拉取画图/求解模板”、“冻结 Q1”、“给 Q2 生成 Mock 接口”、“查看战情进度”
- **执行动作**：
  1. 查可用脚本与战情：
     ```bash
     python e:\McmOps\scripts\mcmops.py list-snippets
     python e:\McmOps\scripts\mcmops.py status --dir .
     ```
  2. 按需把实测模板拉入指定小问目录（若该问已 `[FROZEN]` 会自动拒绝写入）：
     ```bash
     python e:\McmOps\scripts\mcmops.py pull <stem1,stem2> --to . --task q2
     ```
  3. 所有自写脚本必须导入 `src/plot_style.py`（`apply_style()` + `save_fig()` 出 300-DPI PNG/PDF），把核心数值写入 `results/qX/metrics.json`，并通过 `results/qX/handoff_qX_to_qY.csv` 与下游交接（严禁跨 `src/qX/` `import`）。
  4. **冻结前门禁**：先运行 `python src/check_contest.py` 全绿，再执行 `mcmops.py lock qX --state FROZEN --dir .`。

### 4. Phase 3 魔鬼审稿排雷（Gate 2 → Gate 3）
- **触发信号**：“进 Phase 3 魔鬼审稿”、“按 P0/P1 查漏洞”、“对照黑名单排雷”
- **强制动作**：先读取 [references/audit_checklist.md](references/audit_checklist.md)，执行 `python e:\McmOps\scripts\mcmops.py check --dir .`，逐条排查 `BL-01 ~ BL-10`，仅输出 `[P0]` 与 `[P1]`，**静默丢弃所有 `P2` 发散算法建议**。

### 5. Phase 4 摘要、Memo 与交卷终审（Gate 3 → 提交）
- **触发信号**：“写美赛 Summary / 国赛摘要”、“写 Memo / Article”、“过一遍交卷门禁”
- **强制动作**：先读取 [references/paper_polish_checklist.md](references/paper_polish_checklist.md)，直读全部 `results/q*/metrics.json` 校验零手抄幻数，套用五段式零公式摘要与 COMAP 15 分钟初筛 5 条封顶门禁完成清零。

---

## 可直接 `pull` 的 12 个实测代码组件速查

| 类别 | 组件名（`pull <stem>`） | 核心用途 |
| :--- | :--- | :--- |
| `plotting` | `inset_zoom_recovery_timeseries` | 脉冲冲击双局部放大（Inset Zoom）与恢复时长标尺 |
| `plotting` | `equity_curve_with_inset_zooms` | 净值与回撤双轨对照 + 局部危机窗放大图 |
| `plotting` | `nested_donut_and_step_sensitivity` | 多级权重嵌套环形图 + 阶梯滑窗敏感性双图 |
| `plotting` | `decomposed_equity_and_tile_matrix` | 政策干预前后时序分解 + 跨区域矩阵瓦片对比图 |
| `plotting` | `potential_field_and_cliff_tradeoff` | 空间引力势场分布 + 断崖收益权衡曲线图 |
| `plotting` | `spatiotemporal_heatmap_and_dumbbell_sensitivity` | 时空剖面热力图 + 参数敏感性哑铃/提琴特效图 |
| `solvers` | `three_r_stability_and_envelope` | 3-R 稳定性三维量化 + 上下包络与相轨分析 |
| `solvers` | `leak_free_backtest_and_fee_decay` | 单向前向防泄露回测 + 复利费率解析衰减检验 |
| `solvers` | `coupled_reservoir_dispatch_lp_and_tradeoff` | 串联网络 LP + 不可行临界 `T*` 切换底线降额规划 |
| `solvers` | `hybrid_ahp_ewm_theil_and_cournot` | AHP+截面熵权、可分解泰尔指数与 Cournot 均衡仿真 |
| `solvers` | `spatial_bipartite_matching_and_cliff_gate` | 正定势场 `e^z` + 容量二分图匹配 + 累进止损门控 |
| `solvers` | `implicit_2r2c_thermal_and_nsga_shading` | 能量封闭 Crank-Nicolson 2R2C 与双目标寻优 |
