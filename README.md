# 智能化认知诊断 MVP

基于 DINA 模型的编程基础知识认知诊断系统，支持知识点掌握概率推断、知识图谱可视化与 AI 个性化学习建议。

---

## 技术栈

- **后端**: FastAPI + SQLite + Python 3.10+
- **前端**: React + Vite + ECharts
- **算法**: DINA (Deterministic Inputs, Noisy "And" gate) 模型
- **LLM**: Kimi (通过 Claude Code 调用)

---

## 目录结构

```
.
├── backend/
│   ├── algo/              # DINA 算法模块
│   ├── tests/             # pytest 测试 (20 测试全过)
│   ├── models.py          # Pydantic 共享类型
│   ├── schema.sql         # SQLite 数据库 Schema
│   └── seed.py            # 种子数据脚本
├── frontend/
│   └── src/
│       └── types.ts       # TypeScript 共享类型
├── docs/
│   ├── PRD.md             # 产品需求文档
│   ├── ER.md              # 数据库 ER 图
│   ├── API.md             # REST API 契约 (OpenAPI)
│   ├── ALGO.md            # DINA 算法文档 + MVP 已知限制
│   └── PROMPTS.md         # SDD / DDD / TDD 阶段 Prompt 记录与纠偏复盘
└── README.md
```

---

## 环境要求

- Python 3.10+
- Node.js 18+

---

## 当前进度

| 阶段 | 状态 | 说明 |
|------|------|------|
| **SDD** | ✅ 已完成 | 契约已定义：PRD / ER / Schema / API / 类型 |
| **DDD** | ✅ 已完成 | 前端组件已完成（基于 mock 数据） |
| **TDD** | ✅ 已完成 | DINA 算法 + FastAPI 后端 + Kimi LLM（20 测试全过） |
| **E2E** | ⏳ 待开始 | 端到端测试 + 完整工作流文档 |

---

## 快速开始

### 1. 生成种子数据

```bash
cd backend
python seed.py
```

输出示例：

```
[OK] 种子数据已写入。学生=10, 知识点=5, 题目=20, Q矩阵=36 条, X矩阵=200 条
```

### 2. 启动后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows
pip install -r requirements.txt
python seed.py               # 初始化数据（如尚未生成）
uvicorn main:app --reload --port 8000
```

### 3. 环境变量（可选）

在 `backend/.env` 配置 Kimi API Key，启用 LLM 生成个性化建议：

```bash
MOONSHOT_API_KEY=your-api-key-here
```

未配置时自动降级为规则生成。

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

浏览器访问 http://localhost:5173

### 5. 运行测试

```bash
cd backend && pytest tests/ -v
```

---

## 功能预览

- 优秀学生（学生 1）：节点偏绿
  ![优秀学生](docs/screenshots/e2e-student-1-real.png)

- 中等学生（学生 6）：节点偏橙
  ![中等学生](docs/screenshots/e2e-student-6-real.png)

- 薄弱学生（学生 10）：节点偏红
  ![薄弱学生](docs/screenshots/e2e-student-10-real.png)

---

## 文档索引

| 文档 | 说明 |
|------|------|
| [docs/PRD.md](docs/PRD.md) | 产品需求文档：背景、用户故事、功能列表、技术选型 |
| [docs/ER.md](docs/ER.md) | 数据库实体关系设计：6 张表、Mermaid ER 图、设计决策 |
| [docs/API.md](docs/API.md) | REST API 契约：OpenAPI 3.0 YAML + 前端调用时序图 |
| [docs/DESIGN.md](docs/DESIGN.md) | UI/UX 视觉设计稿（配色、布局、组件规范） |
| [docs/ALGO.md](docs/ALGO.md) | 算法说明（预留） |
| [docs/PROMPTS.md](docs/PROMPTS.md) | SDD & DDD 阶段 Prompt 记录与纠偏复盘 |
