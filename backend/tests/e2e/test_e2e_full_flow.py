"""
E2E 端到端测试：启动真实 uvicorn 进程，验证全链路数据流。

覆盖范围:
- 服务启动 / 停止生命周期
- 优秀学生 / 薄弱学生的完整诊断 + 建议链路
- 请求一致性（确定性验证）
- 全量学生诊断可用性
- 性能基线（p95 < 500ms）
- API 响应与 SQLite 底层数据的一致性
"""

import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import httpx
import pytest


def _wait_for_server(url: str, timeout: int = 10):
    """轮询等待后端服务就绪（使用 urllib 避免 httpx Windows localhost 兼容问题）。"""
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url, timeout=1) as resp:
                if resp.status == 200:
                    return
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError(f"Server did not start within {timeout}s at {url}")


@pytest.fixture(scope="module")
def backend_server():
    """启动真实 uvicorn 进程，模块级 fixture，所有 E2E 测试共享。"""
    backend_dir = Path(__file__).parent.parent.parent
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", "8001"],
        cwd=str(backend_dir),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base_url = "http://localhost:8001"
    try:
        _wait_for_server(f"{base_url}/api/students", timeout=15)
        yield base_url
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


@pytest.fixture
def client():
    """httpx 同步客户端（显式 HTTPTransport 避免 Windows localhost 解析问题）。"""
    with httpx.Client(transport=httpx.HTTPTransport()) as c:
        yield c


class TestFullPipeline:
    """全链路端到端测试。"""

    def test_full_pipeline_for_excellent_student(self, backend_server, client):
        """优秀学生（学生 1）的全链路：诊断概率高 + 建议非空。"""
        # 取学生列表
        resp = client.get(f"{backend_server}/api/students")
        assert resp.status_code == 200, (
            f"students failed: {resp.status_code} {resp.text}"
        )
        students = resp.json()["students"]
        assert len(students) >= 1
        sid = students[0]["id"]

        # 诊断
        resp = client.get(f"{backend_server}/api/diagnose/{sid}")
        assert resp.status_code == 200, (
            f"diagnose failed: {resp.status_code} {resp.text}"
        )
        data = resp.json()
        mastery = data["mastery"]
        assert len(mastery) == 5
        for item in mastery:
            assert 0.0 <= item["probability"] <= 1.0
            assert item["probability"] >= 0.7, (
                f"Expected excellent student high mastery, got {item}"
            )

        # 建议
        resp = client.get(f"{backend_server}/api/advice/{sid}")
        assert resp.status_code == 200, (
            f"advice failed: {resp.status_code} {resp.text}"
        )
        advice_data = resp.json()
        assert len(advice_data["advice"]) > 30

    def test_full_pipeline_for_weak_student(self, backend_server, client):
        """薄弱学生（学生 10）的全链路：至少一个知识点薄弱 + 建议含指导性字眼。"""
        sid = 10

        resp = client.get(f"{backend_server}/api/diagnose/{sid}")
        assert resp.status_code == 200, (
            f"diagnose failed: {resp.status_code} {resp.text}"
        )
        data = resp.json()
        mastery = data["mastery"]
        assert len(mastery) == 5

        weak_probs = [m["probability"] for m in mastery if m["probability"] < 0.4]
        assert len(weak_probs) >= 1, (
            f"Expected weak student to have at least one weak KP, got {mastery}"
        )

        resp = client.get(f"{backend_server}/api/advice/{sid}", timeout=30)
        assert resp.status_code == 200, (
            f"advice failed: {resp.status_code} {resp.text}"
        )
        advice = resp.json()["advice"]
        assert len(advice) > 10
        assert any(kw in advice for kw in ["建议", "加强", "巩固"]), (
            f"Advice should contain guidance keywords, got: {advice}"
        )

    def test_diagnose_consistency_across_requests(self, backend_server, client):
        """连续 3 次请求同一学生的诊断，结果应完全相同（确定性验证）。"""
        sid = 1
        results = []
        for _ in range(3):
            resp = client.get(f"{backend_server}/api/diagnose/{sid}")
            assert resp.status_code == 200, (
                f"diagnose failed: {resp.status_code} {resp.text}"
            )
            results.append(resp.json())

        for i in range(1, 3):
            for j in range(5):
                assert (
                    results[0]["mastery"][j]["probability"]
                    == results[i]["mastery"][j]["probability"]
                ), f"Request {i} mastery[{j}] differs from request 0"

    def test_all_students_can_be_diagnosed(self, backend_server, client):
        """遍历全部 10 个学生，每个人都能成功诊断。"""
        resp = client.get(f"{backend_server}/api/students")
        assert resp.status_code == 200
        students = resp.json()["students"]

        for s in students:
            sid = s["id"]
            resp = client.get(f"{backend_server}/api/diagnose/{sid}")
            assert resp.status_code == 200, (
                f"Student {sid} diagnose failed: {resp.status_code} {resp.text}"
            )
            data = resp.json()
            assert len(data["mastery"]) == 5
            for item in data["mastery"]:
                assert 0.0 <= item["probability"] <= 1.0

    def test_api_response_time_under_500ms(self, backend_server, client):
        """/api/diagnose 的 p95 响应时间应 < 500ms。"""
        sid = 1
        times = []
        for _ in range(5):
            start = time.time()
            resp = client.get(f"{backend_server}/api/diagnose/{sid}")
            elapsed = time.time() - start
            assert resp.status_code == 200
            times.append(elapsed)

        times_ms = [t * 1000 for t in times]
        times_ms.sort()
        p95 = times_ms[int(len(times_ms) * 0.95)]
        assert p95 < 500, (
            f"Diagnose p95 response time {p95:.1f}ms >= 500ms, all: {times_ms}"
        )

    def test_invalid_student_returns_404(self, backend_server, client):
        """访问不存在的学生应返回 404。"""
        resp = client.get(f"{backend_server}/api/diagnose/9999")
        assert resp.status_code == 404
        assert "detail" in resp.json()


class TestDataConsistency:
    """数据一致性测试：API 响应与 SQLite 底层数据的一致性验证。"""

    def _db_path(self):
        return Path(__file__).parent.parent.parent / "cognitive.db"

    def test_graph_edges_match_kp_graph_table(self, backend_server, client):
        """API 返回的 graph.edges 数量应与 kp_graph 表记录数一致。"""
        resp = client.get(f"{backend_server}/api/diagnose/1")
        assert resp.status_code == 200
        edges = resp.json()["graph"]["edges"]

        conn = sqlite3.connect(str(self._db_path()))
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM kp_graph")
        db_count = cursor.fetchone()[0]
        conn.close()

        assert len(edges) == db_count, (
            f"API edges {len(edges)} != db kp_graph count {db_count}"
        )

    def test_mastery_kp_ids_match_knowledge_points_table(self, backend_server, client):
        """API 返回的 mastery 数组的 kp_id 应与 knowledge_points 表一致。"""
        resp = client.get(f"{backend_server}/api/diagnose/1")
        assert resp.status_code == 200
        mastery = resp.json()["mastery"]
        api_kp_ids = [m["kp_id"] for m in mastery]

        conn = sqlite3.connect(str(self._db_path()))
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM knowledge_points ORDER BY id")
        db_kp_ids = [r[0] for r in cursor.fetchall()]
        conn.close()

        assert api_kp_ids == db_kp_ids, (
            f"API kp_ids {api_kp_ids} != db knowledge_points {db_kp_ids}"
        )
