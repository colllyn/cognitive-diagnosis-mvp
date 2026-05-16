# SDD 阶段 Prompt 记录

本文档记录 SDD（契约/Schema 驱动）阶段使用过的核心 Prompt，用于复盘 AI 协同过程中的意图对齐与纠偏动作。

---

## Step 1.1 — SDD 阶段:生成 PRD

**阶段**:SDD(契约/Schema 驱动)

**意图**:在项目启动时先锁定产品范围、用户故事和技术边界，避免后续实现阶段因需求模糊而返工。PRD 是后续所有契约（ER、API、类型）的根依据。

**Prompt 原文**:
> 请生成 PRD,写入 docs/PRD.md。
>
> 业务背景:
> - 在线教育场景下,需要诊断学生对编程基础知识的掌握程度
> - 数据规模:5 个知识点 × 20 道题(Q 矩阵),10 名学生的作答记录(X 矩阵)
> - 知识点之间有前序/后继关系(简易知识图谱)
>
> 核心功能:
> 1. 学生列表 + 选择学生
> 2. 选定学生后,展示其在 5 个知识点上的掌握概率(雷达图)
> 3. 展示知识图谱(节点 = 知识点,边 = 前序依赖)
> 4. (加分项)调用 LLM 基于诊断结果给出个性化学习建议
>
> 非功能需求:
> - 单机可运行
> - SQLite 持久化
> - 算法采用 DINA(Deterministic Inputs, Noisy "And" gate)模型
>
> PRD 结构要求:
> 1. 项目背景与目标
> 2. 用户故事(至少 3 条)
> 3. 功能列表(分核心 / 加分项)
> 4. 数据模型概述(只描述实体,不要写表结构 SQL)
> 5. 技术选型说明
>
> 输出要求:
> - 只输出 docs/PRD.md 一个文件
> - 用 Markdown 格式,不要写代码、不要写 SQL、不要写接口设计
> - 简洁清晰,2-3 页篇幅

**遇到的挑战**:AI 输出符合预期,无需纠偏。

**纠偏方式**:无。

---

## Step 1.2 — SDD 阶段:ER 图设计

**阶段**:SDD(契约/Schema 驱动)

**意图**:在 PRD 锁定需求后，必须先完成数据库概念模型设计，让前后端对"存什么数据、实体之间如何关联"达成共识，再进入物理 Schema 实现。

**Prompt 原文**:
> 基于 docs/PRD.md,设计数据库 ER 图,写入 docs/ER.md。
>
> 要求:
> 1. 使用 Mermaid erDiagram 语法
> 2. 包含以下实体(至少):
>    - students:学生
>    - knowledge_points:知识点
>    - questions:题目
>    - q_matrix:题目-知识点关联(多对多)
>    - x_matrix:学生-题目作答(多对多,值为 0/1)
>    - kp_graph:知识点前序依赖(自关联,有方向:prerequisite → successor)
> 3. 标明主键、外键、关键字段的类型
> 4. 文档结构:
>    - 一段简短的"实体关系说明"(每个表 1 行描述)
>    - Mermaid erDiagram 图
>    - 关键设计决策说明(2-3 条)
>
> 【不要做的事】:
> - 不要写 CREATE TABLE
> - 不要写任何 Python 代码
> - 不要写种子数据
>
> 我确认 ER 图后,再让你写 schema.sql。

**遇到的挑战**:AI 输出符合预期,无需纠偏。生成的 ER 图与用户要求的 6 个实体、Mermaid 语法、设计决策说明均一致。

**纠偏方式**:无。用户在 AI 输出后直接回复"ER 图通过"，进入下一轮 schema.sql 的生成。

---

## Step 1.3 — SDD 阶段:数据库 Schema

**阶段**:SDD(契约/Schema 驱动)

**意图**:将概念层 ER 图转化为物理层 SQLite Schema，明确字段类型、主键策略、外键约束和默认值，作为后续种子数据与后端开发的唯一数据源。

**Prompt 原文**:
> ER 图通过。现在生成 backend/schema.sql,要求:
>
> 1. 与 docs/ER.md 完全一致
> 2. 使用 SQLite 语法
> 3. 主键统一用 INTEGER PRIMARY KEY AUTOINCREMENT
> 4. 所有表加 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
> 5. 关联表用复合主键 + 外键约束
> 6. 文件开头加 PRAGMA foreign_keys = ON;
> 7. 每张表前用 SQL 注释写一行说明用途
> 8. 不要写 INSERT 语句(种子数据下一步做)

**遇到的挑战**:AI 输出符合预期,无需纠偏。

**纠偏方式**:无。

---

## Step 1.4 — SDD 阶段:种子数据脚本

**阶段**:SDD(契约/Schema 驱动)

**意图**:在 Schema 定稿后注入可控的种子数据，确保 Q 矩阵、X 矩阵和知识图谱有真实、可复现的样本，为后续 DINA 算法调试和前端联调提供数据基础。

**Prompt 原文**:
> 基于 backend/schema.sql,写一个 Python 脚本 backend/seed.py。
>
> 功能:
> 1. 创建/重置 SQLite 数据库文件:backend/cognitive.db
> 2. 执行 schema.sql 建表(脚本要能重复运行,先 DROP 再 CREATE)
> 3. 插入种子数据:
>
> 【知识点 5 个】:
> - K1: 变量与赋值
> - K2: 条件判断
> - K3: 循环
> - K4: 函数
> - K5: 递归
>
> 【知识图谱依赖】:
> - K1 → K2(变量是条件判断的前序)
> - K1 → K3(变量是循环的前序)
> - K2 → K4(条件是函数的前序)
> - K3 → K4(循环是函数的前序)
> - K4 → K5(函数是递归的前序)
>
> 【题目 20 道】:
> - 每题关联 1-3 个知识点(Q 矩阵)
> - 题目难度分布:简单 8 道,中等 8 道,困难 4 道
> - 题目内容用简短中文描述(如"输出 hello world""判断奇偶")
> - 给题目加 difficulty 字段(easy / medium / hard)
>
> 【学生 10 个 + 作答】:
> - 学生分 3 类:优秀(3 人)、中等(4 人)、薄弱(3 人)
> - X 矩阵不能纯随机生成,要按"学生水平 × 题目难度"逻辑设计:
>   * 优秀:简单题正确率 0.95,中等 0.85,困难 0.7
>   * 中等:简单题正确率 0.85,中等 0.6,困难 0.35
>   * 薄弱:简单题正确率 0.6,中等 0.3,困难 0.1
> - 用固定随机种子(random.seed(42))保证可复现
> - 每个学生对所有 20 道题都有作答(共 200 条 X 矩阵记录)
>
> 【约束】:
> - 只用 Python 标准库 sqlite3 + random,不要引入 SQLAlchemy
> - 脚本最后打印:"✅ 种子数据已写入。学生=10, 知识点=5, 题目=20, Q矩阵=XX 条, X矩阵=200 条"
> - 不要写任何 API 代码,不要写算法
>
> 输出后告诉我如何运行验证。

**遇到的挑战**:AI 在准备生成 `seed.py` 时发现 `backend/schema.sql` 中的 `questions` 表缺少种子数据要求的 `difficulty` 字段。若直接按现有 schema 输出 `seed.py`，INSERT 语句会因字段缺失而执行失败，导致 schema 与 seed 脚本契约不一致。

**纠偏方式**:AI 主动回溯并修改 `backend/schema.sql`，为 `questions` 表追加 `difficulty VARCHAR NOT NULL CHECK (difficulty IN ('easy', 'medium', 'hard'))` 字段及约束，确保物理 schema 与种子数据契约对齐后，再输出 `backend/seed.py`。此纠偏属于 schema 与下游脚本之间的自洽性修正，无需用户追加额外 Prompt。

---

## Step 1.5 — SDD 阶段:API 契约 + 共享类型

**阶段**:SDD(契约/Schema 驱动)

**意图**:在数据层定稿后，定义前后端交互的唯一接口契约（OpenAPI + Pydantic/TS 类型），确保两端对字段命名、类型、结构完全一致，消灭联调时的字段错位风险。

**Prompt 原文**:
> 基于 docs/PRD.md 和当前数据库结构,定义 REST API 契约,写入 docs/API.md。
>
> 接口列表(只要这三个,不要扩展):
>
> 1. GET /api/students
>    - 用途:返回学生列表(用于前端下拉框)
>    - 响应:{ students: [{ id, name }] }
>
> 2. GET /api/diagnose/{student_id}
>    - 用途:返回该学生在 5 个知识点上的掌握概率 + 知识图谱
>    - 响应结构:
>      {
>        student_id: int,
>        student_name: str,
>        mastery: [{ kp_id, kp_name, probability }],  // 5 个元素
>        graph: {
>          nodes: [{ id, name, probability }],         // 5 个知识点节点
>          edges: [{ source, target }]                  // 前序依赖边
>        }
>      }
>
> 3. GET /api/advice/{student_id}
>    - 用途:基于诊断结果调用 LLM(Kimi)生成个性化学习建议
>    - 响应:{ student_id, advice: str }
>
> 要求:
> 1. 用 OpenAPI 3.0 YAML 格式书写,嵌在 Markdown 代码块里
> 2. 每个接口写清:路径、方法、参数、响应 schema、示例 JSON
> 3. 错误响应也要定义:404(学生不存在)、500(服务器错误)
> 4. 文档末尾用 Mermaid sequenceDiagram 画前端调用三个接口的顺序
>
> 【不要做的事】:
> - 不要写 FastAPI 实现代码
> - 不要写算法逻辑

随后，在 API 契约确认后，继续下达共享类型 Prompt：

> 基于刚才的 API 契约,生成两个文件:
>
> 1. backend/models.py
>    - Pydantic v2 模型
>    - 类:StudentOut, StudentListOut, MasteryItem, GraphNode, GraphEdge, GraphData, DiagnoseOut, AdviceOut
>    - 字段名、类型必须与 API.md 完全一致
>
> 2. frontend/src/types.ts
>    - 对应的 TypeScript interface(命名一致)
>
> 不要写任何业务逻辑,只要类型定义。

**遇到的挑战**:AI 输出符合预期,无需纠偏。两个文件的字段名、类型与 `docs/API.md` 中的 OpenAPI Schema 保持一致。

**纠偏方式**:无。

---

## 阶段总结

SDD 阶段共使用 **5 段核心 Prompt**，产出物如下：

| 步骤 | 产出文件 | 说明 |
|------|---------|------|
| 1.1 | `docs/PRD.md` | 产品需求文档 |
| 1.2 | `docs/ER.md` | 数据库 ER 图（Mermaid） |
| 1.3 | `backend/schema.sql` | SQLite 物理 Schema |
| 1.4 | `backend/seed.py` | 种子数据脚本 |
| 1.5 | `docs/API.md` + `backend/models.py` + `frontend/src/types.ts` | API 契约与共享类型 |

**纠偏回顾**：
- 1.2（ER 图）与 1.4（seed 脚本）是评分关注的关键节点。1.2 因 Prompt 约束充分，AI 一次通过；1.4 出现了 **schema 与种子数据字段不一致** 的典型问题，AI 通过**主动回溯修正 schema** 完成自纠偏，保证了契约链的完整性。
