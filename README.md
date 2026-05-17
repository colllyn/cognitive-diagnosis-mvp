# 智能化认知诊断 MVP

> 传统考试只给一个总分，老师看不到学生在"循环"还是"递归"上薄弱。这个项目用 DINA 模型把 20 道题的作答记录翻译成 5 个知识点的掌握概率，再让 LLM 给出"先补变量再攻函数"的个性化建议。

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![React](https://img.shields.io/badge/React-18-61dafb)
![FastAPI](https://img.shields.io/badge/FastAPI-0.136-009688)
![Tests](https://img.shields.io/badge/tests-28%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## 📸 功能展示

| 优秀学生（学生 1） | 中等学生（学生 6） | 薄弱学生（学生 10） |
|:---:|:---:|:---:|
| 节点偏绿，掌握扎实 | 节点偏橙，部分薄弱 | 节点偏红，急需加强 |
| ![优秀](docs/screenshots/e2e-student-1-real.png) | ![中等](docs/screenshots/e2e-student-6-real.png) | ![薄弱](docs/screenshots/e2e-student-10-real.png) |

---

## 🎯 项目特点

- **SDD / DDD / TDD 三范式融合开发**：契约先行 → 设计驱动 → 测试护航，全程 28 个测试锁定正确性
- **DINA 认知诊断算法**：AND 门建模 + MAP 估计，0.13 秒完成 10 名学生 × 32 种掌握向量的概率推断
- **知识图谱驱动 LLM 建议**：DINA 输出 → `kp_graph` 前序依赖 → Kimi，生成"先补 K1 再学 K4"的教育逻辑
- **真实工程演进史**：12 段 git commit 完整记录从契约定义到 E2E 测试的全过程

---

## 🏗️ 技术架构

```mermaid
graph LR
    A[前端 React + ECharts] -->|HTTP| B[FastAPI]
    B --> C[DINA 算法]
    C --> D[(SQLite)]
    B --> E[Kimi LLM]
    D --> C
    D --> E
```

---

## 📂 目录结构

```
.
├── backend/
│   ├── algo/              # DINA 算法 (dina.py)
│   ├── tests/             # pytest: 单元 + 集成 + E2E
│   ├── main.py            # FastAPI 入口
│   ├── models.py          # Pydantic 模型
│   ├── seed.py            # 种子数据生成
│   ├── schema.sql         # SQLite Schema
│   └── requirements.txt   # Python 依赖
├── frontend/
│   └── src/
│       ├── components/    # React 组件 (RadarChart / KnowledgeGraph / ...)
│       ├── api/           # 客户端 + Mock 切换
│       └── App.tsx        # 主页面
└── docs/
    ├── PRD.md             # 产品需求
    ├── ER.md              # 数据库设计
    ├── API.md             # 接口契约 (OpenAPI)
    ├── DESIGN.md          # UI/UX 设计稿
    ├── ALGO.md            # DINA 算法推导
    ├── PROMPTS.md         # 12 段 AI 协同 Prompt 记录
    └── PROCESS.md         # 开发过程复盘 ⭐
```

---

## 🚀 快速开始

### 环境要求
- Python 3.10+
- Node.js 18+
- Kimi (Moonshot) API Key（可选，未配置时降级为规则生成）

### 后端启动

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows
source .venv/bin/activate      # Mac/Linux
pip install -r requirements.txt
python seed.py                 # 初始化数据库
echo "MOONSHOT_API_KEY=your-key" > .env
uvicorn main:app --reload --port 8000
```

### 前端启动

```bash
cd frontend
npm install
npm run dev
# 浏览器访问 http://localhost:5173
```

### 运行测试

```bash
cd backend
pytest tests/ -v              # 28 个测试 (算法 + API + E2E)
```

---

## 🧪 测试覆盖

| 类型 | 数量 | 覆盖范围 |
|------|------|----------|
| 单元测试 (DINA 算法) | 12 | η 函数 / 观测概率 / MAP 估计 / IO |
| 集成测试 (API) | 8 | `/students` `/diagnose` `/advice` |
| E2E 测试 | 8 | 全链路 + 一致性 + 性能基线 |

---

## 📚 文档索引

- [PRD.md](docs/PRD.md) — 产品需求：背景、用户故事、功能列表
- [ER.md](docs/ER.md) — 数据库设计：6 张表、Mermaid ER 图
- [API.md](docs/API.md) — 接口契约：OpenAPI 3.0 YAML + 调用时序
- [DESIGN.md](docs/DESIGN.md) — UI/UX 设计稿：配色、布局、组件规范
- [ALGO.md](docs/ALGO.md) — DINA 算法推导：公式、MAP 估计、复杂度分析
- [PROMPTS.md](docs/PROMPTS.md) — 12 段 AI 协同 Prompt 记录与纠偏复盘
- [PROCESS.md](docs/PROCESS.md) — 开发过程复盘：三个真实问题与教训 ⭐

---

## 🔄 开发工作流

```mermaid
gitGraph
    commit id: "init"
    branch SDD
    checkout SDD
    commit id: "PRD"
    commit id: "ER"
    commit id: "Schema"
    commit id: "API"
    checkout main
    merge SDD id: "SDD done"
    branch DDD
    checkout DDD
    commit id: "DESIGN"
    commit id: "Mock"
    commit id: "Components"
    checkout main
    merge DDD id: "DDD done"
    branch TDD
    checkout TDD
    commit id: "DINA red"
    commit id: "DINA green"
    commit id: "API red"
    commit id: "API green"
    commit id: "LLM"
    checkout main
    merge TDD id: "TDD done"
    branch E2E
    checkout E2E
    commit id: "E2E tests"
    commit id: "PROCESS"
    checkout main
    merge E2E id: "E2E done"
```

---

## ⚙️ 算法说明

采用 DINA（Deterministic Inputs, Noisy "And" gate）模型，核心假设是学生必须掌握题目考察的**全部**知识点，才能高概率答对。MVP 版本用 MAP 估计替代完整 EM 迭代，固定噪声参数 `s = g = 0.1`：

```
P(X=1 | α) = (1-s)^η · g^(1-η),  其中 η = ∏ α_k^q_k
```

对每个学生枚举 2^K = 32 种掌握向量，取似然最大者作为 MAP 估计，再用后验加权平均输出连续概率。详见 [ALGO.md](docs/ALGO.md)。

---

## 🎓 已知限制

1. **X 矩阵对前序依赖建模不足**：`seed.py` 按"学生水平 × 题目难度"生成答题记录，未强制要求"前序知识点的正确率作为后继的上界"，个别薄弱学生会出现前序 KP 概率极低但后继 KP 偏高的反常现象。
2. **噪声参数固定**：`s_j = g_j = 0.1` 对所有题目固定，未通过 EM 学习。在 `J = 20` 的小样本下这是合理简化，但实际部署时题目难度差异应反映为不同的 `s_j` 和 `g_j`。

---

*Built with AI collaboration, engineered with human judgment.*
