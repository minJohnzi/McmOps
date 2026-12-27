# McmOps 知识蒸馏总台账 (MANIFEST)

> **全谱系定额策略（18 篇 MCM/ICM A–F + 可选 6 篇 CUMCM，总封顶 ≤ 24 篇，对齐 `docs/DESIGN.md`）**：
> - **Batch 01（已完成 Stage 3 入库）**：`2024_MCM_A`（连续机理）+ `2022_MCM_C`（数据驱动）+ `2019_COMAP_Triage_Rules`（评委红线）。
> - **Batch 02（已完成 Stage 3 入库）**：`2022_MCM_B`（离散/串联优化）+ `2022_ICM_F`（开放政策/公平博弈）。
> - **Batch 03（已完成 Stage 3 入库）**：`2026_ICM_D`（体育组织运营/空间势场与断崖运筹 × 3）+ `2026_ICM_E`（多气候被动式建筑热物理/机理优化 × 3），至此 **18 篇 MCM/ICM A–F 全谱系正式闭合**。
> - **Batch 04（锁定预留 6 篇配额，总封顶 ≤ 24 篇）**：按用户确认，全部留给 **CUMCM 国赛** 高工程约束两题 × 3 篇。

## 1. 蒸馏批次规划

| 批次 | 题号标识 (`problem_id`) | 赛题范式 | 原始材料齐备 | Map 解剖进度 | Reduce 对撞 | 人工视觉复核 | 入库状态 | 备注 |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| B01 | `2024_MCM_A` | 机理物理/生态动力学 | `[x]` | `3 / 3` | `[x]` | `[x]` | **已入库** | 含 8 张 220-DPI 视觉原图 + 2 个实测代码模板 + 3 个 Outlier |
| B01 | `2022_MCM_C` | 数据驱动/时序决策 | `[x]` | `3 / 3` | `[x]` | `[x]` | **已入库** | 已剔除 `2200688` 回测噪音及 p.20 误导图，含 11 张原图 + 2 个洁净代码模板 + 4 个 Outlier |
| 彩蛋 | `2019_MCM_Triage_Guides` | COMAP 官方评委初评指南 | `[x]` | `6 / 6` | `[x]` | `[x]` | **已入库** | 已合入 `02` 统计门禁/权衡红线与 `05` 跨题型验证/终审自检清单 |
| B02 | `2022_MCM_B` | 离散优化/串联调度 | `[x]` | `3 / 3` | `[x]` | `[x]` | **已入库** | 已清洗水电 SI 量纲与闭环噪音，含 11 张原图 + 2 个实测代码模板 + 3 个 Outlier |
| B02 | `2022_ICM_F` | 开放评价/政策博弈 | `[x]` | `3 / 3` | `[x]` | `[x]` | **已入库** | 已清洗未人均化总量与反公式误差，含 14 张原图 + 2 个实测代码模板 + 3 个 Outlier |
| B03 | `2026_ICM_D` | 运筹决策/空间势场与危机止损 | 原题待补（本地仅有论文） | `3 / 3` | `[x]` | `[x]` | **已入库** | 含 11 张无水印视觉原图 + 2 个实测代码模板 + 4 个 Outlier |
| B03 | `2026_ICM_E` | 机理优化/多气候建筑热物理 | 原题待补（本地仅有论文） | `3 / 3` | `[x]` | `[x]` | **已入库** | 含 12 张无水印视觉原图 + 2 个实测隐式热网模板 + 4 个 Outlier |
| B04 | `CUMCM`（2 题 × 3 篇） | 国赛高约束物理与工业排程 | `[ ]` | `0 / 6` | `[ ]` | `[ ]` | **锁定预留（留给国赛）** | 保留最后 6 篇配额给 CUMCM 国赛，全库总计硬上限 ≤ 24 篇 |

---

## 2. 单篇论文明细追踪表

| `problem_id` | `paper_id` | 原始文件路径 (`distill/raw/`) | 奖项 | Map 解剖卡 (`vault/90_蒸馏档案/cards/`) | 视觉核验页码 (`visual_verified_pages`) | 状态 |
| :--- | :--- | :--- | :---: | :--- | :--- | :---: |
| `2024_MCM_A` | `paper_01_2405424` | `distill/raw/2024_MCM_A/paper_01_2405424.pdf` | O奖 | `vault/90_蒸馏档案/cards/2024_MCM_A/paper_01_2405424_card.md` | `[1, 4, 8, 11, 13, 15, 16, 18, 19, 21, 22, 23]` | `reduced` |
| `2024_MCM_A` | `paper_02_2424371` | `distill/raw/2024_MCM_A/paper_02_2424371.pdf` | O奖 | `vault/90_蒸馏档案/cards/2024_MCM_A/paper_02_2424371_card.md` | `[4, 8, 10, 11, 12, 13, 15, 18, 19, 20, 21, 23]` | `reduced` |
| `2024_MCM_A` | `paper_03_2425397` | `distill/raw/2024_MCM_A/paper_03_2425397.pdf` | O奖 | `vault/90_蒸馏档案/cards/2024_MCM_A/paper_03_2425397_card.md` | `[1, 4, 6, 7, 8, 9, 10, 11, 13, 18, 19, 23]` | `reduced` |
| `2022_MCM_C` | `paper_01_2200688` | `distill/raw/2022_MCM_C/paper_01_2200688.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_MCM_C/paper_01_2200688_card.md` | `[1, 4, 9, 10, 12, 13, 14, 15, 16, 17, 20, 22]` | `reduced` |
| `2022_MCM_C` | `paper_02_2208834` | `distill/raw/2022_MCM_C/paper_02_2208834.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_MCM_C/paper_02_2208834_card.md` | `[7, 9, 10, 13, 14, 15, 16, 17, 18, 19, 22, 23]` | `reduced` |
| `2022_MCM_C` | `paper_03_2224507` | `distill/raw/2022_MCM_C/paper_03_2224507.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_MCM_C/paper_03_2224507_card.md` | `[1, 4, 8, 15, 16, 17, 18, 19, 20, 22, 24, 25]` | `reduced` |
| `2022_MCM_B` | `paper_01_2200084` | `distill/raw/2022_MCM_B/paper_01_2200084.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_MCM_B/paper_01_2200084_card.md` | `[4, 7, 8, 9, 11, 12, 13, 14, 16, 17, 18, 23]` | `reduced` |
| `2022_MCM_B` | `paper_02_2207864` | `distill/raw/2022_MCM_B/paper_02_2207864.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_MCM_B/paper_02_2207864_card.md` | `[3, 5, 7, 9, 10, 11, 12, 13, 14, 16, 22, 25]` | `reduced` |
| `2022_MCM_B` | `paper_03_2228168` | `distill/raw/2022_MCM_B/paper_03_2228168.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_MCM_B/paper_03_2228168_card.md` | `[8, 9, 10, 11, 12, 14, 15, 17, 18, 19, 20, 21]` | `reduced` |
| `2022_ICM_F` | `paper_01_2208238` | `distill/raw/2022_ICM_F/paper_01_2208238.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_ICM_F/paper_01_2208238_card.md` | `[6, 7, 8, 9, 10, 11, 12, 13, 14, 17, 18, 20]` | `reduced` |
| `2022_ICM_F` | `paper_02_2211240` | `distill/raw/2022_ICM_F/paper_02_2211240.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_ICM_F/paper_02_2211240_card.md` | `[1, 4, 10, 11, 12, 14, 16, 17, 19, 20, 21, 22]` | `reduced` |
| `2022_ICM_F` | `paper_03_2224021` | `distill/raw/2022_ICM_F/paper_03_2224021.pdf` | O奖 | `vault/90_蒸馏档案/cards/2022_ICM_F/paper_03_2224021_card.md` | `[1, 4, 6, 9, 10, 12, 15, 17, 19, 20, 22, 25]` | `reduced` |
| `2026_ICM_D` | `paper_01_2610917` | `distill/raw/2026_ICM_D/paper_01_2610917.pdf` | O奖 | `vault/90_蒸馏档案/cards/2026_ICM_D/paper_01_2610917_card.md` | `[1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 28, 29]` | `reduced` |
| `2026_ICM_D` | `paper_02_2615887` | `distill/raw/2026_ICM_D/paper_02_2615887.pdf` | O奖 | `vault/90_蒸馏档案/cards/2026_ICM_D/paper_02_2615887_card.md` | `[1, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 25, 26]` | `reduced` |
| `2026_ICM_D` | `paper_03_2631725` | `distill/raw/2026_ICM_D/paper_03_2631725.pdf` | O奖 | `vault/90_蒸馏档案/cards/2026_ICM_D/paper_03_2631725_card.md` | `[1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26]` | `reduced` |
| `2026_ICM_E` | `paper_01_2603456` | `distill/raw/2026_ICM_E/paper_01_2603456.pdf` | O奖 | `vault/90_蒸馏档案/cards/2026_ICM_E/paper_01_2603456_card.md` | `[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27]` | `reduced` |
| `2026_ICM_E` | `paper_02_2604153` | `distill/raw/2026_ICM_E/paper_02_2604153.pdf` | O奖 | `vault/90_蒸馏档案/cards/2026_ICM_E/paper_02_2604153_card.md` | `[1, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 25, 26]` | `reduced` |
| `2026_ICM_E` | `paper_03_2629656` | `distill/raw/2026_ICM_E/paper_03_2629656.pdf` | O奖 | `vault/90_蒸馏档案/cards/2026_ICM_E/paper_03_2629656_card.md` | `[1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27]` | `reduced` |

---

## 3. 已产出对撞报告与 `vault/` 入库统计

| 日期 | `problem_id` | 对撞报告 (`vault/90_蒸馏档案/collisions/`) | 01概念 | 02路由/转化 | 03视觉/代码 | 04野路子 | 05验证/写作 |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 2026-11-25 | `2024_MCM_A` | `vault/90_蒸馏档案/collisions/2024_MCM_A_collision.md` *(promoted)* | 2 | 7 | 4卡(8图) + 2脚本 | 3 | 6 |
| 2026-11-25 | `2022_MCM_C` | `vault/90_蒸馏档案/collisions/2022_MCM_C_collision.md` *(promoted)* | 2 | 9 | 4卡(11图) + 2脚本 | 4 | 6 |
| 2026-11-25 | `2019_MCM_Triage_Guides` | `vault/90_蒸馏档案/collisions/2019_COMAP_Triage_Rules.md` *(promoted)* | 0 | 2 | 0 | 0 | 4 |
| 2026-11-25 | `2022_MCM_B` | `vault/90_蒸馏档案/collisions/2022_MCM_B_collision.md` *(promoted)* | 2 | 6 | 3卡(11图) + 2脚本 | 3 | 4 |
| 2026-11-25 | `2022_ICM_F` | `vault/90_蒸馏档案/collisions/2022_ICM_F_collision.md` *(promoted)* | 1 | 6 | 3卡(14图) + 2脚本 | 3 | 5 |
| 2026-11-25 | `2026_ICM_D` | `vault/90_蒸馏档案/collisions/2026_ICM_D_collision.md` *(promoted)* | 2 | 5 | 2卡(11图) + 2脚本 | 4 | 4 |
| 2026-11-25 | `2026_ICM_E` | `vault/90_蒸馏档案/collisions/2026_ICM_E_collision.md` *(promoted)* | 2 | 7 | 3卡(12图) + 2脚本 | 4 | 5 |
