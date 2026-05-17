from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3

from algo.dina import load_q_matrix, load_x_matrix, estimate_mastery
from models import (
    StudentOut,
    StudentListOut,
    MasteryItem,
    GraphNode,
    GraphEdge,
    GraphData,
    DiagnoseOut,
    AdviceOut,
)

app = FastAPI(title="Cognitive Diagnosis API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = "cognitive.db"


def _get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _get_student_name(student_id: int) -> str:
    conn = _get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM students WHERE id = ?", (student_id,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return row["name"]


def _get_knowledge_points() -> list[dict]:
    conn = _get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM knowledge_points ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r["id"], "name": r["name"]} for r in rows]


def _get_kp_graph_edges() -> list[dict]:
    conn = _get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT prerequisite_id, successor_id FROM kp_graph")
    rows = cursor.fetchall()
    conn.close()
    return [
        {"source": r["prerequisite_id"], "target": r["successor_id"]} for r in rows
    ]


def _compute_mastery(student_id: int) -> list[MasteryItem]:
    Q = load_q_matrix(DB_PATH)
    X = load_x_matrix(DB_PATH)
    P = estimate_mastery(Q, X)

    student_idx = student_id - 1
    if student_idx < 0 or student_idx >= P.shape[0]:
        raise HTTPException(status_code=404, detail="Student not found")

    kps = _get_knowledge_points()
    mastery = []
    for kp in kps:
        prob = float(P[student_idx, kp["id"] - 1])
        mastery.append(
            MasteryItem(kp_id=kp["id"], kp_name=kp["name"], probability=prob)
        )
    return mastery


@app.get("/api/students", response_model=StudentListOut)
def list_students():
    """返回所有学生列表。"""
    conn = _get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM students ORDER BY id")
    rows = cursor.fetchall()
    conn.close()

    students = [StudentOut(id=r["id"], name=r["name"]) for r in rows]
    return StudentListOut(students=students)


@app.get("/api/diagnose/{student_id}", response_model=DiagnoseOut)
def diagnose_student(student_id: int):
    """返回该学生在 5 个知识点上的掌握概率 + 知识图谱。"""
    student_name = _get_student_name(student_id)
    mastery = _compute_mastery(student_id)

    nodes = [
        GraphNode(id=item.kp_id, name=item.kp_name, probability=item.probability)
        for item in mastery
    ]
    edges = [GraphEdge(**e) for e in _get_kp_graph_edges()]
    graph = GraphData(nodes=nodes, edges=edges)

    return DiagnoseOut(
        student_id=student_id,
        student_name=student_name,
        mastery=mastery,
        graph=graph,
    )


@app.get("/api/advice/{student_id}", response_model=AdviceOut)
def get_advice(student_id: int):
    """基于诊断结果生成学习建议（MVP 阶段使用规则生成）。"""
    _get_student_name(student_id)
    mastery = _compute_mastery(student_id)

    weak_kps = [m.kp_name for m in mastery if m.probability < 0.4]
    strong_kps = [m.kp_name for m in mastery if m.probability >= 0.7]

    if weak_kps and strong_kps:
        advice = (
            f"你在{'、'.join(strong_kps)}方面掌握较好，"
            f"但{'、'.join(weak_kps)}仍较薄弱。建议重点巩固薄弱知识点，"
            f"同时保持优势领域的练习。"
        )
    elif weak_kps:
        advice = (
            f"你在{'、'.join(weak_kps)}方面掌握较薄弱，建议从这些基础知识点入手，"
            f"逐步建立编程思维。"
        )
    elif strong_kps:
        advice = (
            f"你在{'、'.join(strong_kps)}方面掌握扎实，建议挑战更高难度的综合题目，"
            f"进一步提升编程能力。"
        )
    else:
        advice = "你的各知识点掌握程度中等，建议均衡发展，查漏补缺。"

    return AdviceOut(student_id=student_id, advice=advice)
