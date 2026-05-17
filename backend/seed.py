import sqlite3
import random
from pathlib import Path

random.seed(42)

DB_PATH = Path(__file__).parent / "cognitive.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 先 DROP 再 CREATE，支持脚本重复运行
cursor.execute("PRAGMA foreign_keys = OFF")
for table in ["kp_graph", "x_matrix", "q_matrix", "questions", "knowledge_points", "students"]:
    cursor.execute(f"DROP TABLE IF EXISTS {table}")
cursor.execute("PRAGMA foreign_keys = ON")
conn.commit()

with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
    cursor.executescript(f.read())

# ---------- 知识点 ----------
knowledge_points = [
    (1, "变量与赋值", "理解变量的声明、赋值与基本数据类型"),
    (2, "条件判断", "掌握 if、elif、else 等条件分支结构"),
    (3, "循环", "掌握 for、while 等循环结构"),
    (4, "函数", "理解函数的定义、参数传递与返回值"),
    (5, "递归", "理解递归思想与递归函数设计"),
]
cursor.executemany(
    "INSERT INTO knowledge_points (id, name, description) VALUES (?, ?, ?)",
    knowledge_points,
)

# ---------- 知识图谱依赖 ----------
dependencies = [
    (1, 2),  # K1 -> K2
    (1, 3),  # K1 -> K3
    (2, 4),  # K2 -> K4
    (3, 4),  # K3 -> K4
    (4, 5),  # K4 -> K5
]
cursor.executemany(
    "INSERT INTO kp_graph (prerequisite_id, successor_id) VALUES (?, ?)",
    dependencies,
)

# ---------- 题目 & Q 矩阵 ----------
# 格式: (题号, 题干, 正确答案, 难度, [考察知识点ID列表])
questions_data = [
    # 简单 8 道（单知识点，多关联 K1、K2）
    (1, "输出 hello world", "A", "easy", [1]),
    (2, "声明并初始化变量", "A", "easy", [1]),
    (3, "变量基本运算", "A", "easy", [1]),
    (4, "判断数字正负", "A", "easy", [2]),
    (5, "简单条件分支", "A", "easy", [2]),
    (6, "比较两个数大小", "A", "easy", [2]),
    (7, "for 循环打印 1 到 5", "A", "easy", [3]),
    (8, "定义无参函数", "A", "easy", [4]),
    # 中等 8 道（双知识点，体现前后序对 K1→K2、K1→K3、K2→K4、K3→K4、K4→K5）
    (9, "变量在条件中的使用", "A", "medium", [1, 2]),
    (10, "循环中的变量更新", "A", "medium", [1, 3]),
    (11, "条件判断与函数结合", "A", "medium", [2, 4]),
    (12, "函数中的条件嵌套", "A", "medium", [2, 4]),
    (13, "循环与函数结合", "A", "medium", [3, 4]),
    (14, "函数中调用循环", "A", "medium", [3, 4]),
    (15, "递归基础：函数自调用", "A", "medium", [4, 5]),
    (16, "递归终止条件设计", "A", "medium", [4, 5]),
    # 困难 4 道（三知识点，综合递归：K2→K4→K5、K3→K4→K5、K1→K3→K4）
    (17, "递归中的条件与循环", "A", "hard", [2, 4, 5]),
    (18, "递归计算阶乘", "A", "hard", [3, 4, 5]),
    (19, "递归与循环混合实现", "A", "hard", [3, 4, 5]),
    (20, "变量与递归综合", "A", "hard", [1, 3, 4]),
]

q_matrix_records = []
for qid, stem, ans, diff, kp_ids in questions_data:
    cursor.execute(
        "INSERT INTO questions (id, stem, correct_answer, difficulty) VALUES (?, ?, ?, ?)",
        (qid, stem, ans, diff),
    )
    for kpid in kp_ids:
        q_matrix_records.append((qid, kpid))
cursor.executemany(
    "INSERT INTO q_matrix (question_id, kp_id) VALUES (?, ?)",
    q_matrix_records,
)

# ---------- 学生 ----------
students = [(i, f"学生{i}") for i in range(1, 11)]
cursor.executemany(
    "INSERT INTO students (id, name) VALUES (?, ?)",
    students,
)

# ---------- X 矩阵（按学生水平 × 题目难度生成）----------
# 优秀 3 人、中等 4 人、薄弱 3 人
levels = {
    1: {"easy": 0.95, "medium": 0.85, "hard": 0.70},  # 优秀
    2: {"easy": 0.95, "medium": 0.85, "hard": 0.70},
    3: {"easy": 0.95, "medium": 0.85, "hard": 0.70},
    4: {"easy": 0.85, "medium": 0.60, "hard": 0.35},  # 中等
    5: {"easy": 0.85, "medium": 0.60, "hard": 0.35},
    6: {"easy": 0.85, "medium": 0.60, "hard": 0.35},
    7: {"easy": 0.85, "medium": 0.60, "hard": 0.35},
    8: {"easy": 0.60, "medium": 0.30, "hard": 0.10},  # 薄弱
    9: {"easy": 0.60, "medium": 0.30, "hard": 0.10},
    10: {"easy": 0.60, "medium": 0.30, "hard": 0.10},
}

x_matrix_records = []
for sid in range(1, 11):
    for qid, _, _, diff, _ in questions_data:
        prob = levels[sid][diff]
        is_correct = 1 if random.random() < prob else 0
        x_matrix_records.append((sid, qid, is_correct))
cursor.executemany(
    "INSERT INTO x_matrix (student_id, question_id, is_correct) VALUES (?, ?, ?)",
    x_matrix_records,
)

conn.commit()
conn.close()

q_count = len(q_matrix_records)
x_count = len(x_matrix_records)
print(f"[OK] 种子数据已写入。学生=10, 知识点=5, 题目=20, Q矩阵={q_count} 条, X矩阵={x_count} 条")

# ---------- Q 矩阵统计 ----------
from collections import Counter

kp_counts = Counter(kpid for _, kpid in q_matrix_records)
question_kp_counts = Counter(len(kp_ids) for _, _, _, _, kp_ids in questions_data)

print("\n[Q矩阵统计]")
print("每个 KP 被考察的题目数:", dict(sorted(kp_counts.items())))
print("题目耦合度分布:", dict(sorted(question_kp_counts.items())))
