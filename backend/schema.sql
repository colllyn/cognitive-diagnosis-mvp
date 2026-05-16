PRAGMA foreign_keys = ON;

-- 学生基础信息表：存储被诊断的学习者
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 知识点定义表：存储编程基础知识点（如变量、循环、函数等）
CREATE TABLE knowledge_points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 诊断题目表：存储用于认知诊断的测试题
CREATE TABLE questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stem TEXT NOT NULL,
    correct_answer VARCHAR NOT NULL,
    difficulty VARCHAR NOT NULL CHECK (difficulty IN ('easy', 'medium', 'hard')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 题目-知识点关联表（Q 矩阵）：描述每道题目考察哪些知识点
CREATE TABLE q_matrix (
    question_id INTEGER NOT NULL,
    kp_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (question_id, kp_id),
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
    FOREIGN KEY (kp_id) REFERENCES knowledge_points(id) ON DELETE CASCADE
);

-- 学生作答记录表（X 矩阵）：存储学生对每道题目的作答正误（0/1）
CREATE TABLE x_matrix (
    student_id INTEGER NOT NULL,
    question_id INTEGER NOT NULL,
    is_correct INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id, question_id),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

-- 知识点前序依赖表（知识图谱边）：描述知识点之间的前序/后继关系
CREATE TABLE kp_graph (
    prerequisite_id INTEGER NOT NULL,
    successor_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (prerequisite_id, successor_id),
    FOREIGN KEY (prerequisite_id) REFERENCES knowledge_points(id) ON DELETE CASCADE,
    FOREIGN KEY (successor_id) REFERENCES knowledge_points(id) ON DELETE CASCADE
);
