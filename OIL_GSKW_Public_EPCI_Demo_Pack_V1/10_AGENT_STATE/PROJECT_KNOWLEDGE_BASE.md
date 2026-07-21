# PROJECT KNOWLEDGE BASE

## 当前项目

- 标准名称：Oil India KG/OSDSF/GSKW/2018 Demo
- Demo LOA：2025-01-06（DERIVED）
- Data Date：2026-04-30（SYNTHETIC-TEST）
- 对象数量：269
- 关系数量：431
- 初始事实数量：45

## 可检索核心对象

- DCE-1 / East Platform
- DCW-2 / West Tripod
- GEOT / GWOT
- East WHCP / RTU / MAT-DCE-WHCP
- HLV / Heavy Lift Vessel / VES-HLV-01
- PGTR / MS-004
- Jacket Milestone / MS-002
- Topsides Milestone / MS-003

## 当前公开规则

- Jackets：8 months from LOA（PUBLIC-FACT）
- Topsides：18 months from LOA（PUBLIC-FACT）
- Startup/PGTR：20 months from LOA（PUBLIC-FACT）
- West platform：tripod（PUBLIC-FACT, Amendment No. 6）
- Approved baseline changes require Company consent（PUBLIC-FACT）

## 当前测试变化

- CHG-002：East WHCP/RTU availability → 2026-05-10（SYNTHETIC-TEST）
- CHG-003：HLV arrival +14 days（SYNTHETIC-TEST）
- CHG-004：Cyclone stand-down 2026-06-12 to 2026-06-21（SYNTHETIC-TEST）

## 使用规则

任何查询先读取 `ALIAS_DICTIONARY.json`、`KNOWLEDGE_OBJECTS.json`、`KNOWLEDGE_FACTS.json` 和 `KNOWLEDGE_RELATIONS.json`。冲突必须同时读取 `CONFLICT_REGISTER.json`；正式更新前读取 `PENDING_CONFIRMATIONS.json`。
