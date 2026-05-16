# 数据库实体关系设计

## 实体关系说明

| 实体 | 说明 |
|------|------|
| `students` | 学生基础信息，被诊断的学习者 |
| `knowledge_points` | 知识点定义，如变量、循环、函数等 |
| `questions` | 诊断题目，每道题可考察多个知识点 |
| `q_matrix` | 题目与知识点的考察关系（多对多关联表） |
| `x_matrix` | 学生作答记录，是否答对用 0/1 表示（多对多关联表） |
| `kp_graph` | 知识点前序依赖关系，有向边（自关联多对多） |

---

## ER 图

```mermaid
erDiagram
    STUDENTS {
        int id PK "学生ID"
        varchar name "姓名"
    }

    KNOWLEDGE_POINTS {
        int id PK "知识点ID"
        varchar name "知识点名称"
        text description "描述"
    }

    QUESTIONS {
        int id PK "题目ID"
        text stem "题干"
        varchar correct_answer "正确答案"
    }

    Q_MATRIX {
        int question_id PK, FK "题目ID"
        int kp_id PK, FK "知识点ID"
    }

    X_MATRIX {
        int student_id PK, FK "学生ID"
        int question_id PK, FK "题目ID"
        int is_correct "是否答对(0/1)"
    }

    KP_GRAPH {
        int prerequisite_id PK, FK "前序知识点ID"
        int successor_id PK, FK "后继知识点ID"
    }

    STUDENTS ||--o{ X_MATRIX : "作答"
    QUESTIONS ||--o{ X_MATRIX : "被作答"
    QUESTIONS ||--o{ Q_MATRIX : "考察"
    KNOWLEDGE_POINTS ||--o{ Q_MATRIX : "被考察"
    KNOWLEDGE_POINTS ||--o{ KP_GRAPH : "作为前序"
    KNOWLEDGE_POINTS ||--o{ KP_GRAPH : "作为后继"
```

---

## 关键设计决策

1. **联合主键设计**
   `q_matrix`、`x_matrix`、`kp_graph` 三表均采用联合主键（如 `(student_id, question_id)`），而非额外引入代理主键。这能天然保证关联唯一性，减少冗余索引，且与 DINA 模型中 Q/X 矩阵的数学定义直接对应。

2. **布尔值用 INTEGER(0/1) 存储**
   `x_matrix.is_correct` 采用整数 0/1 表示作答正误，而非 BOOLEAN 类型。SQLite 对布尔型缺乏原生支持，使用整数可确保跨工具访问时行为一致，也方便直接代入矩阵运算。

3. **知识点依赖用显式关联表而非递归外键**
   `kp_graph` 采用独立的关联表表达自引用多对多关系，而非在 `knowledge_points` 中添加 `parent_id` 类字段。这样可支持一个知识点拥有多个前序和多个后继，更贴合真实知识图谱的网状结构。
