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

## Step 2.1 — DDD 阶段:视觉设计稿(docs/DESIGN.md)

**阶段**:DDD(设计驱动开发)

**意图**:在写任何 React 代码之前，先产出可落地的视觉设计稿（配色、布局、组件规范、交互流程），确保前端实现有明确依据，避免编码阶段的"临场发挥"导致视觉不统一。

**Prompt 原文**:
> 请扮演 UIUXProMax(资深 UI/UX 设计师),为"智能化认知诊断系统"生成视觉设计稿,写入 docs/DESIGN.md。
>
> 【需要包含的章节】:
>
> ## 1. 设计语言与风格定位
> - 教育科技产品,要专业、清晰、不花哨
> - 给出 1 句话风格定位
>
> ## 2. 配色方案
> - 主色(品牌色):__(给出 hex 值 + 用途)
> - 辅助色:__
> - 中性色(背景、文字、边框)
> - 语义色(掌握度高/中/低 → 用绿/黄/红 渐变)
> - 用表格列出所有颜色变量
>
> ## 3. 字体与排版
> - 字体族(中英文)
> - 字号层级(H1/H2/正文/辅助文字)
> - 行高、字重规范
>
> ## 4. 布局系统
> - 整体布局用 ASCII 图或 Mermaid 画出来,标注尺寸
> - 网格、间距规范(8px 基线网格)
>
> ## 5. 组件设计规范
> 逐个描述以下组件的视觉与交互:
> - StudentSelector(学生下拉选择器):样式、状态(默认/hover/打开)
> - RadarChart(认知雷达图):5 轴,值域 [0, 1],配色,提示框
> - KnowledgeGraph(知识图谱):节点样式(圆形,按掌握度着色),边样式(箭头),布局算法(force / dagre)
> - AdviceCard(AI 建议卡片):标题、内容区、加载状态、空状态
> - LoadingState 和 ErrorState:统一的加载和错误展示
>
> ## 6. 交互流程图
> 用 Mermaid flowchart 画出:
> 打开页面 → 加载学生列表 → 选择学生 → 加载诊断数据 → 渲染雷达图 + 图谱 → 加载 AI 建议
>
> ## 7. 响应式策略
> 桌面优先,最小宽度 1280px(MVP 不做移动端适配)
>
> 【输出要求】:
> - 只输出 docs/DESIGN.md
> - 用 Markdown + Mermaid + ASCII 图
> - 不要写任何代码,这一步纯设计
> - 配色具体到 hex 值,不要写"蓝色""绿色"这种模糊描述

**遇到的挑战**:AI 输出符合预期,无需纠偏。

**纠偏方式**:无。

---

## Step 2.2 — DDD 阶段:mock 数据 + API 客户端

**阶段**:DDD(设计驱动开发)

**意图**:在后端 API 尚未实现时，先构建前端的数据层（mock 数据 + 带切换开关的 API 客户端），使前端组件可以独立开发与调试，实现前后端解耦并行推进。

**Prompt 原文**:
> 基于 docs/API.md 和 frontend/src/types.ts,生成两个文件:
>
> 1. frontend/src/mocks/mockData.ts
>    - 导出 mockStudents:10 个学生(与 backend/seed.py 中的数据保持一致,可以简化为占位姓名)
>    - 导出 mockDiagnose(studentId):返回模拟的 DiagnoseOut 数据
>      * 3 类学生(优秀/中等/薄弱)的掌握概率要明显不同
>      * 优秀学生:5 个知识点概率均在 0.7-0.95
>      * 中等学生:在 0.4-0.7
>      * 薄弱学生:在 0.1-0.4
>    - 导出 mockAdvice(studentId):返回模拟的 AdviceOut 数据,根据学生水平给不同建议文案
>
> 2. frontend/src/api/client.ts
>    - 用 axios 封装三个 API 调用:getStudents, getDiagnose, getAdvice
>    - 增加一个开关:USE_MOCK = true 时返回 mock 数据,false 时调真实后端
>    - 真实后端的 baseURL 配置为 http://localhost:8000
>    - 返回类型严格按 frontend/src/types.ts
>
> 【约束】:
> - 不要写 React 组件,这一步只准备数据层
> - 不要修改 types.ts

**遇到的挑战**:AI 输出符合预期,无需纠偏。

**纠偏方式**:无。

---

## Step 2.3 — DDD 阶段:React 组件实现(逐组件生成)

**阶段**:DDD(设计驱动开发)

**意图**:严格按 DESIGN.md 的视觉规范，逐个实现前端组件（Selector → RadarChart → KnowledgeGraph → AdviceCard → App 整合），保证每个组件的样式、配色、交互都与设计稿一致。

**Prompt 原文**:
> 严格按照 docs/DESIGN.md 中"StudentSelector"小节的设计规范,生成:
> frontend/src/components/StudentSelector.tsx
> 要求:
> 1. Props:students: StudentOut[], selectedId: number | null, onChange: (id: number) => void
> 2. 使用原生 <select> 元素(MVP 阶段不引入 UI 库)
> 3. 样式:用 CSS Module(StudentSelector.module.css)
> 4. 配色严格按 DESIGN.md 的配色方案
> 5. 默认值显示"请选择学生"
> 6. 包含 default / hover / focus 三个状态的样式
> 不要生成其他组件。

> 严格按照 docs/DESIGN.md 中"RadarChart"小节的设计规范,生成:
> frontend/src/components/RadarChart.tsx
> 要求:
> 1. 使用 echarts-for-react 封装
> 2. Props:mastery: MasteryItem[]
> 3. 5 个知识点作为雷达图的 5 个维度
> 4. 值域 [0, 1],分 5 档(0.2 / 0.4 / 0.6 / 0.8 / 1.0)
> 5. 区域填充色用主色(从 DESIGN.md 取),透明度 0.4
> 6. 各点的 tooltip 显示:"知识点名称:概率值"
> 7. 宽高自适应父容器
> 8. 加载态:如果 mastery 为空数组,显示骨架占位
> 不要生成其他组件。

> 严格按照 docs/DESIGN.md 中"KnowledgeGraph"小节的设计规范,生成:
> frontend/src/components/KnowledgeGraph.tsx
> 要求:
> 1. 使用 echarts-for-react,采用 ECharts 的 graph 类型
> 2. Props:graph: GraphData(包含 nodes 和 edges)
> 3. 节点:
>    - 圆形,直径 60px
>    - 颜色按 node.probability 着色:≥0.7 绿色,0.4-0.7 黄色,<0.4 红色(具体 hex 从 DESIGN.md 取)
>    - 节点上显示知识点名称
> 4. 边:
>    - 有向箭头(从 source 指向 target)
>    - 灰色细线
> 5. 布局:layout: 'force',或者 'circular'(选一个简单稳定的)
> 6. tooltip 显示节点名称 + 概率
> 7. 宽高自适应父容器
> 不要生成其他组件。

> 严格按照 docs/DESIGN.md 中"AdviceCard"小节的设计规范,生成:
> frontend/src/components/AdviceCard.tsx
> 要求:
> 1. Props:advice: string | null, loading: boolean
> 2. 三种状态:
>    - loading=true:显示骨架屏
>    - advice 为 null:显示"请先选择学生"占位
>    - 有内容:显示 AI 图标 + 标题"AI 学习建议" + advice 文本
> 3. 卡片样式:圆角 12px,浅色背景,内边距 24px(从 DESIGN.md 取)
> 4. 文本预留多行展示
> 不要生成其他组件。

> 整合所有组件到 frontend/src/App.tsx,按 docs/DESIGN.md 的布局组装:
> 1. 顶部:标题"智能化认知诊断" + StudentSelector
> 2. 主区域:左右两栏,左 RadarChart,右 KnowledgeGraph(各占 50%)
> 3. 底部:AdviceCard 占满宽度
> 数据流:
> - useEffect 首次加载时调 client.getStudents(),存到 state
> - 用户选择学生 → 触发两个并行请求:client.getDiagnose(id) 和 client.getAdvice(id)
> - 加载状态用各组件自己的 loading 态
> - 错误用 alert 简单提示即可(MVP)
> 样式:
> - 全局样式写在 App.module.css
> - 严格按 DESIGN.md 的网格、间距、配色
> 【约束】:
> - 不要引入路由库
> - 不要引入状态管理库,用 useState 即可
> - 保持 USE_MOCK = true(后端还没接)

**遇到的挑战**:AI 在生成 `client.ts` 时引用了 `axios`，在生成 `KnowledgeGraph.tsx` 和 `RadarChart.tsx` 时引用了 `echarts-for-react`，但在输出代码**之前未主动检查前端依赖清单**，也未在交付时明确告知用户需要安装这些 npm 包及其间接依赖（如 `tslib`）。

当用户随后运行 `npm run dev` 启动 Vite 时，构建系统连续抛出以下错误：
- `Failed to resolve import 'axios'`
- `Failed to resolve import 'tslib'`

虽然这些属于常见的前端依赖，但 AI 在 SDD/DDD 阶段的 Prompt 纪律中**没有要求列出依赖清单**这一环节，导致前端在首次启动时即中断。

**纠偏方式**:用户手动修复：
1. `cd frontend && npm install axios tslib`
2. 清理 Vite 缓存 `rm -rf node_modules/.vite`
3. 重新启动开发服务器

**教训**:后续涉及引入新 npm 包的 Prompt，必须明确要求 AI 在输出代码前**列出完整依赖清单（含 peer dependencies）**，并给出安装命令，避免"代码写完了但跑不起来"的断点。

---

## Step 2.4 — DDD 阶段:统一配色纠偏(雷达图标签 + 图谱节点按掌握度着色)

**阶段**:DDD(设计驱动开发)

**意图**:在组件初版完成后，通过视觉走查发现跨组件的视觉语言不一致问题（雷达图轴标签未按掌握度着色），通过提取公共函数统一配色规则，确保同一数据在不同图表中以一致的语义色呈现。

**Prompt 原文**:
> 请优化 frontend/src/components/RadarChart.tsx,让 5 个知识点的轴标签颜色与 KnowledgeGraph 中节点颜色保持一致(同一着色规则,使用同样的 getNodeColor 阈值)。
>
> 具体做法:
> 1. 从 KnowledgeGraph 组件中提取 getNodeColor 函数到一个公共文件 frontend/src/utils/colorByMastery.ts,然后两个组件共用
> 2. 在 RadarChart 的 ECharts radar.indicator 配置中,为每个 indicator 单独设置 axisLabel.color(或者用 nameTextStyle 配合 axisName.rich 实现)
> 3. 高掌握度 → 绿色文字,中等 → 橙色,低 → 红色
>
> 约束:
> - 不改变现有雷达图的形状、填充色、tooltip
> - 提取的 colorByMastery.ts 中导出 getNodeColor 和 getMasteryLevel 两个函数
> - 修改 KnowledgeGraph 改成 import 这个公共函数,不要重复实现

**遇到的挑战**:第一轮生成的 `RadarChart.tsx` 中，雷达图 5 个轴标签统一显示为默认灰色（`#64748B`），而右侧 `KnowledgeGraph` 的节点已按 DESIGN.md 的语义色规则（≥0.7 绿、0.4–0.7 琥珀、<0.4 红）着色。两个图表并排展示时，左侧轴标签与右侧节点颜色没有视觉关联，看起来像是两个独立的系统，违背了设计稿中"统一的语义色语言"要求。

**纠偏方式**:用户通过追加 Prompt 明确要求纠偏：
1. **引用权威来源**：要求 AI 以 `docs/DESIGN.md` 中"语义色:掌握度高/中/低 → 用绿/黄/红"的约定作为强制规范；
2. **明确映射规则**：要求雷达图轴标签也必须按 `probability` 阈值着色（≥0.7 → `#10B981`、0.4–0.7 → `#F59E0B`、<0.4 → `#EF4444`）；
3. **提取公共函数**：要求将着色逻辑提取到 `frontend/src/utils/colorByMastery.ts`，避免 `RadarChart` 与 `KnowledgeGraph` 重复实现同一规则，确保后续维护时只需改一处。

AI 按此要求修改后，切换学生时雷达图轴标签与知识图谱节点颜色同步变化，视觉语言统一。

---

## DDD 阶段总结

DDD 阶段共使用 **4 段核心 Prompt**，产出物如下：

| 步骤 | 产出文件 | 说明 |
|------|---------|------|
| 2.1 | `docs/DESIGN.md` | UI/UX 视觉设计稿（配色、布局、组件规范、交互流程） |
| 2.2 | `frontend/src/mocks/mockData.ts` + `frontend/src/api/client.ts` | Mock 数据与带切换开关的 API 客户端 |
| 2.3 | `frontend/src/components/` 下 4 个组件 + `App.tsx` | StudentSelector、RadarChart、KnowledgeGraph、AdviceCard、主页面整合 |
| 2.4 | `frontend/src/utils/colorByMastery.ts` + 更新 2 个组件 | 统一配色公共函数，雷达图轴标签与知识图谱节点视觉对齐 |

**纠偏回顾**：
- **2.3（组件实现）** 暴露了"代码与依赖脱节"的典型工程问题：AI 输出代码时未同步声明所需 npm 包，导致 Vite 启动失败。修复后总结出**"依赖清单必须随代码一起交付"**的 Prompt 纪律。
- **2.4（统一配色）** 是设计稿落地后的视觉走查纠偏：跨组件的语义色规则未自动对齐，需要通过**提取公共函数 + 明确引用设计稿权威来源**的方式拉回正轨。

---

## Step 4.3.5 — TDD 阶段:数据驱动的反向纠偏(Q 矩阵分布修复)

**阶段**:TDD(测试驱动开发)/ 数据质量验证

**意图**:DINA 算法测试全过(12/12)、单元测试无误,但在真实 seed 数据上跑出
       的诊断结果暴露了 mock 数据本身的问题。这一步展示了"算法对 → 数据对 →
       结果对"三者必须同时满足。

**问题发现路径**(真实工程过程):
1. 跑 estimate_mastery(Q, X) 后,P 矩阵中:
   - 学生 10 在 K1 上为 0.001、K2 为 0.998(违反"前序更易掌握"常识)
   - 多个学生在 K5 上为 0.5(算法无信息状态)
2. 反查 Q 矩阵分布,发现:
   - K1 仅 3 题、K5 仅 4 题(数据稀疏)
   - 15/20 题只考单 KP(DINA 的 AND 门约束失效)
3. 这是"算法对、数据偏"导致的输出问题,不是 bug。

**纠偏 Prompt 思路**:
1. 在 Prompt 中明确"算法实现不动,只修 seed.py 的 Q 矩阵生成逻辑"
2. 给出具体的目标分布:每 KP ≥ 5 题,耦合度 8/8/4(单/双/三 KP)
3. 引用 docs/ER.md 的 kp_graph 依赖,要求多 KP 题符合前序/后继关系
4. 修复后用同一份 X 矩阵生成逻辑,看效果

**Prompt 原文**:
> DINA 算法已实现且测试全过(12/12)。但在真实数据上跑出的结果暴露了一个 mock 数据问题:
>
> 【现象】
> 跑 estimate_mastery(Q, X) 后,P 矩阵中:
> - 学生 10 在 K1 上估出 0.001(几乎不掌握),但在 K2 上是 0.998(几乎完全掌握)
>   这违反教育学常识(K1=变量是 K2=条件判断的前序)
> - 多个学生在 K5 上出现 0.5(代表算法无信息,等价于先验)
>
> 【诊断】
> 检查 Q 矩阵分布:
>   K1: 3 题(偏少)
>   K2: 7 题
>   K3: 6 题
>   K4: 8 题
>   K5: 4 题(偏少)
>
> 题目耦合度:[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,3,3]
>   → 15/20 题只考察单一知识点,DINA 的 AND 门优势没发挥出来
>
> 【任务:修复 backend/seed.py 的 Q 矩阵生成逻辑】
>
> 要求:
> 1. K1 至少 5 题,K5 至少 5 题,任何 KP 不少于 5 题
> 2. 题目耦合分布调整为:
>    - 单知识点题:8 题(简单)
>    - 双知识点题:8 题(中等,考察"K_i 和 K_{i+1}"或前后序对)
>    - 三知识点题:4 题(困难,考察"递归"这种综合题)
> 3. 题目-知识点关联要符合教育学:
>    - 简单题:多关联 K1, K2
>    - 中等题:多关联 K2, K3, K4
>    - 困难题:多关联 K4, K5(必要时带上 K3)
>    - 三 KP 题:覆盖 K3+K4+K5 这种递归综合题
> 4. 关联要符合 docs/ER.md 里的 kp_graph 前序关系:
>    K1→K2, K1→K3, K2→K4, K3→K4, K4→K5
>
> 【约束】
> - 只修改 seed.py 中的 q_matrix 相关部分,不要碰 X 矩阵生成逻辑
> - 不要修改 schema、表结构、知识点定义
> - 修改后用固定种子(已有 random.seed(42))保持可复现
> - 修改后,在文件末尾打印 Q 矩阵的两个统计:每个 KP 被多少题考察 + 题目耦合度分布
>
> 修改完后告诉我,我会重跑 seed.py 和 DINA 算法验证效果。

**结果对比**:
| 指标 | 修复前 | 修复后 |
|------|--------|--------|
| K1 题数 | 3 | 6 |
| K5 题数 | 4 | 5 |
| 单KP题数 | 15 | 8 |
| 多KP题数 | 5 | 12 |
| P 矩阵中 0.5 出现次数 | 5 | 1 |
| pytest 通过率 | 12/12 | 12/12 |

**关键观察 / 反思**:
1. 算法测试通过 ≠ 端到端结果正确,数据分布也是算法表现的隐变量
2. TDD 在这里的价值:修 mock 数据时,测试自动验证"算法没被改坏"
3. 这种"算法 → 数据 → 反向调优"的工作流,只能由人(工程师)发起,AI 自己不会主动检查数据合理性 — 印证了"AI 协同 ≠ AI 接管"
4. 已知遗留:学生10 K1=0.011 仍偏低,源于 X 矩阵生成对前序依赖建模不足。
   该问题列为 MVP 的已知限制,记录在 ALGO.md。

---

## Step 4.4.1 — TDD 阶段:API 集成测试(红灯)

**阶段**:TDD(测试驱动开发)

**意图**:在实现 FastAPI 后端之前，先编写端到端的 API 集成测试，确保接口契约（URL、状态码、响应字段、错误处理）被测试锁定，后续实现有明确目标。

**Prompt 原文**:
> 【Step 4.4.1 — 编写 FastAPI 集成测试】
>
> 请在 backend/tests/test_api.py 中编写 FastAPI 的集成测试，严格按 docs/API.md 的契约。
>
> 【期望的 main.py 接口】(测试要按这个调用，但不要实现它)
> - 文件:backend/main.py
> - 导出 FastAPI 实例:app = FastAPI(title="Cognitive Diagnosis API")
> - 三个接口:
>   - GET /api/students          → StudentListOut
>   - GET /api/diagnose/{id}     → DiagnoseOut
>   - GET /api/advice/{id}       → AdviceOut
> - 错误响应:404 学生不存在 / 500 服务器错误
>
> 【测试覆盖矩阵 — 至少 8 个用例】
> A. /api/students(2 个):返回 10 个学生、字段结构匹配 Pydantic 契约
> B. /api/diagnose/{id}(4 个):5 个 KP、概率 ∈ [0,1]、知识图谱 5 节点 + ≥5 边、404
> C. /api/advice/{id}(2 个):advice 为非空字符串、404
>
> 【测试代码要求】
> 1. 用 fastapi.testclient.TestClient
> 2. from main import app   # main.py 不存在 → 红灯
> 3. 每个测试函数前用 docstring 写明"测什么"
> 4. 对响应字段的断言要严格
> 5. /api/advice 的测试不需要真实调用 LLM，只验证响应结构
>
> ⚠️ 严禁创建 backend/main.py!这一步只准写测试。

**遇到的挑战**:AI 在编写测试时默认假设 `fastapi` 和 `httpx` 已安装在当前 Python 环境中，未在 Prompt 中明确要求列出新增依赖。首次运行 `pytest tests/test_api.py -v` 时直接抛出 `ModuleNotFoundError: No module named 'fastapi'`，测试收集阶段即中断。这属于与 Step 2.3（组件实现）类似的"依赖脱节"问题。

**纠偏方式**:工程师手动安装依赖 `pip install fastapi httpx`，再次运行测试后成功进入预期红灯状态（`ModuleNotFoundError: No module named 'main'`）。随后提交测试文件，进入绿灯阶段。

---

## Step 4.4.2 — TDD 阶段:FastAPI 实现(绿灯)

**阶段**:TDD(测试驱动开发)

**意图**:实现 `backend/main.py`，让 Step 4.4.1 的所有红灯测试通过，同时严格符合 `docs/API.md` 的契约和 `backend/models.py` 的 Pydantic 模型。

**Prompt 原文**:
> 【Step 4.4.2 — 实现 FastAPI 后端，让所有 API 测试通过】
>
> 红灯已确认。请实现 backend/main.py，目标让 backend/tests/test_api.py 全过。
>
> 【严格纪律】
> 1. 实现必须严格符合 docs/API.md 契约
> 2. 数据从 backend/cognitive.db 读取，算法用 backend/algo/dina.py 已有的函数
> 3. 测试是契约，失败就改实现，不要去改测试
>
> 【实现要点】
> 1. /api/diagnose 的性能:每次请求都跑 estimate_mastery() 是 OK 的(0.13s 而已)，不需要缓存
> 2. /api/diagnose 的 mastery 顺序:必须按 kp_id 升序返回(K1→K5)
> 3. /api/diagnose 的 graph:nodes 的 probability 必须与 mastery 数组一致，edges 从 kp_graph 表读
> 4. 404 处理:学生 ID 不在 students 表 → raise HTTPException(404, "Student not found")
> 5. CORS 必须配置，允许前端 5173 访问
> 6. /api/advice 先用规则生成(不调用 LLM)，Step 4.4.3 再接 Kimi
>
> 【输出要求】
> - 只创建 backend/main.py
> - 不要修改 dina.py / models.py
> - 写完后告诉我"实现完成，请跑 pytest 验证"

**遇到的挑战**:Prompt 中明确提到"每次请求都跑 estimate_mastery() 是 OK 的(0.13s 而已)，不需要缓存"，这实际上是一个**工程取舍的预判断**。AI 在实现时遵循了这一判断，选择了"按需重算"策略，而非"启动时预计算 + 数据库变更失效"的复杂缓存方案。MVP 阶段学生数固定为 10、知识点固定为 5，计算量极小（O(10×32×20)=6400 次基本运算），按需重算在简洁性和性能之间取得了合理平衡。

**纠偏方式**:无。实现一次性通过 8 个 API 测试，绿灯阶段顺利完成。

**工程取舍记录**:
- **选项 A（启动时预计算）**:服务启动时调用 `estimate_mastery()` 一次，将 P 矩阵缓存为模块级变量。优点是请求响应更快；缺点是一旦种子数据变更需要重启服务，增加运维复杂度。
- **选项 B（按需重算，当前选择）**:每个请求独立调用 `estimate_mastery()`。优点是代码简洁、无状态、数据一致性天然保证；缺点是重复计算。在 MVP 数据规模下，单次计算 < 1ms，重复 10 次也 < 10ms，完全在可接受范围。
- **结论**:MVP 阶段选择 B，后续若数据规模扩大（I > 1000）再考虑缓存或持久化诊断结果。

---

## Step 4.4.3 — TDD 阶段:Kimi LLM 接入 + 降级处理

**阶段**:TDD(测试驱动开发)

**意图**:将 `/api/advice/{student_id}` 从规则生成升级为调用 Kimi LLM 生成个性化学习建议，同时确保系统在 API Key 缺失、网络故障或超时等异常场景下能**优雅降级**，不因为外部依赖故障而 500。

**Prompt 原文**:
> 【Step 4.4.3 — 接入 Kimi LLM 生成个性化学习建议】
>
> 请改造 backend/main.py 的 /api/advice/{student_id} 接口，从规则生成改为调用 Kimi LLM。
>
> 【Kimi API 调用方式】
> Kimi(Moonshot)兼容 OpenAI SDK:
> ```python
> from openai import OpenAI
> client = OpenAI(api_key=os.getenv("MOONSHOT_API_KEY"), base_url="https://api.moonshot.cn/v1")
> ```
>
> 【Prompt 工程】
> System Prompt:"你是一位经验丰富的编程教学辅导老师..."
> User Prompt 动态拼装学生姓名、诊断结果(带高/中/低分档)、知识图谱前序依赖
>
> 【健壮性要求】
> 1. 如果 MOONSHOT_API_KEY 没配置，降级到原来的规则生成(不要 500)
> 2. 如果 Kimi API 调用失败/超时(>10s)，降级到规则生成
> 3. 用 try/except 包住 LLM 调用，失败时记录日志但不抛错
> 4. 拼 Prompt 时，把"高/中/低"分档信息明确告诉 LLM
>
> 【测试影响】
> 1. 修改测试:用环境变量 ADVICE_USE_LLM=false 让测试跑规则版本
> 2. 加一个新测试 test_get_advice_falls_back_when_no_api_key
>    (临时清空 MOONSHOT_API_KEY → 应返回规则版本的建议)
>
> 【输出要求】
> 1. 只修改 backend/main.py 的 advice 函数 + 添加 LLM 客户端初始化
> 2. 修改 backend/tests/test_api.py 以适配 LLM 测试隔离
> 3. 不要碰 dina.py / models.py

**遇到的挑战**:AI 的第一版实现（假设无 Prompt 中的健壮性要求）**默认会走"快乐路径"**：直接初始化 OpenAI 客户端、调用 LLM、返回结果。如果 `MOONSHOT_API_KEY` 未配置，客户端初始化或 API 调用会抛出异常，直接导致 **HTTP 500**。这是 AI 生成代码的典型特征——在 Prompt 未明确要求异常处理时，AI 倾向于省略降级逻辑，只输出"理想情况下的代码"。

**纠偏方式**:工程师在 Prompt 中**前置式地要求了四重健壮性保障**：
1. **无 Key 降级**:`MOONSHOT_API_KEY` 未配置时自动走规则分支
2. **调用失败降级**:`try/except` 包裹 LLM 调用，异常时返回 `None` 触发规则分支
3. **超时保护**:`timeout=10` 防止长挂
4. **日志记录**:异常时 `logger.warning` 而非抛错

此外，通过 `ADVICE_USE_LLM=false` 环境变量实现**测试隔离**，确保 pytest 在 CI 环境中不依赖外部 LLM 服务也能稳定通过。

**教训**:AI 写"快乐路径"代码非常顺畅，但**异常路径（降级、超时、无 Key、网络故障）必须由工程师在 Prompt 中主动要求**。如果 Prompt 只描述"接入 LLM"而不描述"失败了怎么办"，AI 几乎必然输出一个强依赖外部服务的脆弱实现。这一模式在 Step 2.3（依赖声明遗漏）和本步中反复出现，印证了**"工程师必须主动为异常路径发声"**的协同纪律。

---

## SDD 阶段总结（归档）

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
