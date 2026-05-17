import logging
import os
from collections import defaultdict

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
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

load_dotenv()

DB_PATH = "cognitive.db"

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "你是一位经验丰富的编程教学辅导老师。学生数据如下，请用 80-150 字给出针对性的中文学习建议。"
    "要求：\n"
    "1. 先指出 2-3 个掌握薄弱的知识点\n"
    "2. 结合知识图谱依赖关系，建议先补哪个前序知识点\n"
    "3. 给一个具体的、可执行的学习动作（如做题/看示例/写小练习）\n"
    "4. 语气鼓励、积极，不要批评式\n"
    "5. 不要输出 Markdown 格式，直接纯文本"
)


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


def _build_mastery_text(mastery: list[MasteryItem]) -> str:
    """将掌握概率列表格式化为带分档的文本。"""
    lines = []
    for m in mastery:
        if m.probability >= 0.7:
            level = "高掌握"
        elif m.probability >= 0.4:
            level = "中等"
        else:
            level = "薄弱"
        lines.append(f"- {m.kp_name}: {m.probability:.2f}({level})")
    return "\n".join(lines)


def _build_graph_text(edges: list[dict]) -> str:
    """将知识图谱边格式化为前序依赖文本。"""
    kps = _get_knowledge_points()
    kp_names = {kp["id"]: kp["name"] for kp in kps}

    target_to_sources = defaultdict(list)
    for e in edges:
        target_to_sources[e["target"]].append(e["source"])

    lines = []
    for target_id, source_ids in sorted(target_to_sources.items()):
        target_name = kp_names.get(target_id, f"KP{target_id}")
        source_names = [kp_names.get(sid, f"KP{sid}") for sid in source_ids]
        lines.append(f"- {target_name} ← {', '.join(source_names)}")
    return "\n".join(lines)


def _generate_advice_rule_based(mastery: list[MasteryItem]) -> str:
    """规则生成的建议（降级用）。"""
    weak_kps = [m.kp_name for m in mastery if m.probability < 0.4]
    strong_kps = [m.kp_name for m in mastery if m.probability >= 0.7]

    if weak_kps and strong_kps:
        return (
            f"你在{'、'.join(strong_kps)}方面掌握较好，"
            f"但{'、'.join(weak_kps)}仍较薄弱。建议重点巩固薄弱知识点，"
            f"同时保持优势领域的练习。"
        )
    elif weak_kps:
        return (
            f"你在{'、'.join(weak_kps)}方面掌握较薄弱，建议从这些基础知识点入手，"
            f"逐步建立编程思维。"
        )
    elif strong_kps:
        return (
            f"你在{'、'.join(strong_kps)}方面掌握扎实，建议挑战更高难度的综合题目，"
            f"进一步提升编程能力。"
        )
    else:
        return "你的各知识点掌握程度中等，建议均衡发展，查漏补缺。"


def _generate_advice_with_llm(student_name: str, mastery: list[MasteryItem]) -> str | None:
    """调用 Kimi LLM 生成建议，失败时返回 None 以触发降级。"""
    api_key = os.getenv("MOONSHOT_API_KEY")
    if not api_key:
        return None
    if os.getenv("ADVICE_USE_LLM", "true").lower() == "false":
        return None

    edges = _get_kp_graph_edges()
    mastery_text = _build_mastery_text(mastery)
    graph_text = _build_graph_text(edges)

    user_prompt = (
        f"学生姓名：{student_name}\n"
        f"诊断结果：\n{mastery_text}\n\n"
        f"知识图谱前序依赖：\n{graph_text}\n\n"
        f"请生成学习建议："
    )

    try:
        client = OpenAI(api_key=api_key, base_url="https://api.moonshot.cn/v1")
        response = client.chat.completions.create(
            model="moonshot-v1-8k",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            timeout=10,
        )
        return response.choices[0].message.content
    except Exception as exc:
        logger.warning("LLM advice generation failed: %s", exc)
        return None


@app.get("/api/advice/{student_id}", response_model=AdviceOut)
def get_advice(student_id: int):
    """基于诊断结果生成学习建议（优先 LLM，降级到规则生成）。"""
    student_name = _get_student_name(student_id)
    mastery = _compute_mastery(student_id)

    advice = _generate_advice_with_llm(student_name, mastery)
    if advice is None:
        advice = _generate_advice_rule_based(mastery)

    return AdviceOut(student_id=student_id, advice=advice)
