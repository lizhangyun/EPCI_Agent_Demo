# DECISION LOG

> 项目：海工 EPCI 单项目专属 Agent
> 路径：/Users/josh/WorkBuddy/EPCI_Agent_Demo/DECISION_LOG.md

---

## DEC-001 基线版本确认

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-20 23:53 |
| 决策人 | 用户（Josh） |
| 决策内容 | 确认 BASELINE_SCHEDULE_REV00 为有效基线，Data Date 2026-04-30 |
| 决策依据 | BASELINE_SCHEDULE_REV00.xlsx Summary + CURRENT_PROGRESS_REV01.xlsx Summary |
| 影响范围 | 所有后续变更分析基于此基线计算偏差 |
| 数据分类 | 基线=DERIVED，Data Date=SYNTHETIC-TEST |
| 状态 | 已确认 |

## DEC-002 Campaign 2 窗口硬约束确认

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-20 23:53 |
| 决策人 | 用户（Josh） |
| 决策内容 | WIN-004（2026-05-16~07-06）为硬约束，MAR-014 违约 |
| 决策依据 | OPERATION_WINDOWS WIN-004（Hard for demo）vs CONSTRAINTS CON-029（Soft）冲突 |
| 影响范围 | MAR-014 Forecast 2026-08-07 超过窗口结束时间 2026-07-06，判定违约 |
| 数据分类 | DERIVED |
| 冲突处理 | 否决 CON-029 的 Soft 标记，采用 WIN-004 的 Hard for demo |
| 状态 | 已确认 |

## DEC-003 MAT-DCE-WHCP 替代可行性

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-20 23:53 |
| 决策人 | 用户（Josh） |
| 决策内容 | MAT-DCE-WHCP 不可替代 |
| 决策依据 | MATERIAL_REGISTER.xlsx R7（Substitution_Possible=Conditional） |
| 影响范围 | 接受 DCE-017 延误 68 天，无法通过替代减少延误 |
| 数据分类 | SYNTHETIC-TEST |
| 状态 | 已确认 |

## DEC-004 MS-003/004 合同违约处理

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-20 23:53 |
| 决策人 | 用户（Josh） |
| 决策内容 | 接受 MS-003 违约 5 天，MS-004 违约 31 天，记录为 SYNTHETIC-TEST 结果 |
| 决策依据 | CURRENT_PROGRESS Milestone_Forecast + CONSTRAINTS CON-004 |
| 影响范围 | 不申请合同里程碑调整，接受违约并记录 |
| 数据分类 | SYNTHETIC-TEST |
| 状态 | 已确认 |

## DEC-005 Blocked 关键活动处理

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-20 23:53 |
| 决策人 | 用户（Josh） |
| 决策内容 | 接受 DCE-017/018/019 延误 68 天，进入阶段 4 变更分析生成调整方案 |
| 决策依据 | CURRENT_PROGRESS Progress sheet（3 个 Blocked，全在关键路径） |
| 影响范围 | 不探讨加速交付，直接进入变更分析生成恢复方案 |
| 数据分类 | SYNTHETIC-TEST |
| 状态 | 已确认 |

---

## DEC-006 里程碑数量差异（11 vs 5）查清

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-22 22:30 |
| 决策人 | 用户（Josh） |
| 决策内容 | BASELINE_SCHEDULE Summary 的 Milestones=11 指 Schedule 中 Activity_Type=Milestone 的活动行（11 个），MILESTONE_REGISTER 的 5 条（MS-001~005）是正式注册的合同/项目里程碑。两套是不同维度，不冲突。 |
| 决策依据 | Python 交叉比对：Schedule 有 11 个 Milestone-type 行（PM-001/010/014, EPL-014, WPL-013, ON-001/018, MAR-007/011/014, COM-008），MILESTONE_REGISTER 有 5 条（MS-001~005 映射到其中 5 个活动）。 |
| 影响范围 | 阶段 3 基线规划以 MILESTONE_REGISTER 5 条为准；Schedule 中的 11 个 Milestone-type 活动作为活动节点参考。 |
| 数据分类 | DERIVED |
| 状态 | 已确认 |

## DEC-007 关键路径计算方式

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-22 22:30 |
| 决策人 | 用户（Josh） |
| 决策内容 | 阶段 3 基线规划使用 Excel 静态值（Critical_Flag + Total_Float_Days），不做 CPM 独立重算。Agent 的价值在变更影响分析而非重新算 CPM。 |
| 决策依据 | Demo 目标是展示 Agent 的分析能力（变更影响链、延误传播、里程碑违约判定），非展示 CPM 计算能力。Excel 已提供 Critical_Flag 和 Float 值。 |
| 影响范围 | 阶段 3 直接用静态值；阶段 4 变更分析时，延误传播基于活动关系链而非重新跑 CPM。 |
| 数据分类 | DERIVED |
| 状态 | 已确认 |

---

## DEC-008 阶段 4 执行参数确认

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-22 23:08 |
| 决策人 | 用户（Josh） |
| 决策内容 | N1: 变更输入形态=自动读取 08_CHANGE_SCENARIOS/ 下的 4 个文件逐个解析；N2: 分析范围=全部 4 个场景（CHG-001~004）均做完整影响分析 |
| 决策依据 | 阶段 2 推迟的待确认事项，阶段 4 启动前确认 |
| 影响范围 | 阶段 4 自动读取 4 个变更场景文件，每个场景生成完整影响链+里程碑影响+窗口冲突分析 |
| 数据分类 | DERIVED |
| 状态 | 已确认 |

---

## DEC-009 阶段 5 调整方案决策（M1~M6）

| 项 | 内容 |
|---|---|
| 决策时间 | 2026-07-22 23:33 |
| 决策人 | 用户（Josh） |
| 决策内容 | M1=方案 B（全量恢复），M2=批准 REC-005，M3=批准 REC-006，M4=MS-003 buffer +6d 可接受，M5=启动替代 HLV 调查，M6=安排停工后设备巡检 |
| 决策依据 | 阶段5_调整方案报告.md（3 方案对比 + 9 项待确认推荐） |
| 影响范围 | 采纳方案 B：REC-001~007 全部执行，MS-003 恢复达标（buffer +6d），MS-004 恢复达标（buffer +19d），WIN-007 硬约束冲突消除。7 项恢复措施全部需人工批准（已通过 M2/M3 确认关键项） |
| 数据分类 | SYNTHETIC-TEST |
| 状态 | 已确认 |

### 决策明细

| # | 决策 | 选择 | 理由 |
|---|---|---|---|
| M1 | 采纳哪个调整方案 | B（全量恢复） | 唯一使 MS-003/004 同时达标 + 消除 WIN-007 冲突 + 12/12 期望结果匹配 |
| M2 | REC-005 HLV 延长至 06-30 | 批准 | MS-003 达标必要条件；MAR-010~014 需在 WIN-004 窗口内完成 |
| M3 | REC-006 SIMOPS 并行执行 | 批准 | MS-004 达标必要条件；COM-003~005 压缩依赖并行执行 |
| M4 | MS-003 恢复后 6 天 buffer | 可接受 | 海工项目正常范围；7 项措施已达理论上限；建立 3 天预警机制 |
| M5 | CHG-003 替代 HLV 调查 | 启动调查 | 风险缓解备选；不阻塞方案 B 执行；成本极低 |
| M6 | CHG-004 停工后设备巡检 | 安排 | 1 天快速巡检；不影响关键路径（与恢复动员并行）；安全冗余 |

---

## 决策汇总

| 决策 ID | 内容 | 状态 |
|---|---|---|
| DEC-001 | 基线版本 REV00 + Data Date 2026-04-30 | ✅ 已确认 |
| DEC-002 | WIN-004 硬约束，MAR-014 违约 | ✅ 已确认 |
| DEC-003 | MAT-DCE-WHCP 不可替代 | ✅ 已确认 |
| DEC-004 | 接受 MS-003/004 违约 | ✅ 已确认 |
| DEC-005 | 接受 Blocked 延误，进入变更分析 | ✅ 已确认 |
| DEC-006 | 里程碑 11 vs 5 差异查清：不同维度不冲突 | ✅ 已确认 |
| DEC-007 | 用 Excel 静态值，不做 CPM 重算 | ✅ 已确认 |
| DEC-008 | 阶段 4：自动读取 4 个场景文件，全部做完整分析 | ✅ 已确认 |
| DEC-009 | 阶段 5：采纳方案 B 全量恢复 + M2~M6 全部确认 | ✅ 已确认 |
