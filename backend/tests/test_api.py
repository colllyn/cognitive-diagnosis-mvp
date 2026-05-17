"""
TDD 红灯阶段：FastAPI 集成测试

本文件在 backend/main.py 尚未实现时编写，
所有测试预期因导入失败或接口不存在而失败（红灯），驱动后续实现。
"""

import os

import pytest
from fastapi.testclient import TestClient
from main import app

# 测试期间禁用 LLM 调用，确保使用规则生成（快速、稳定、可复现）
os.environ["ADVICE_USE_LLM"] = "false"

client = TestClient(app)


class TestGetStudents:
    """测试 GET /api/students"""

    def test_get_students_returns_10_students(self):
        """学生列表应返回 10 个学生，每个元素包含 id 和 name。"""
        response = client.get("/api/students")
        assert response.status_code == 200
        data = response.json()
        assert "students" in data
        assert isinstance(data["students"], list)
        assert len(data["students"]) == 10
        for student in data["students"]:
            assert "id" in student
            assert "name" in student
            assert isinstance(student["id"], int)
            assert isinstance(student["name"], str)

    def test_get_students_response_schema_matches_contract(self):
        """响应结构必须符合 StudentListOut Pydantic 模型约定。"""
        response = client.get("/api/students")
        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"students"}
        for student in data["students"]:
            assert set(student.keys()) == {"id", "name"}


class TestGetDiagnose:
    """测试 GET /api/diagnose/{student_id}"""

    def test_get_diagnose_valid_student_returns_5_kp(self):
        """有效学生应返回 5 个知识点的掌握概率，每个含 kp_id/kp_name/probability。"""
        response = client.get("/api/diagnose/1")
        assert response.status_code == 200
        data = response.json()
        assert "student_id" in data
        assert "student_name" in data
        assert "mastery" in data
        assert "graph" in data
        assert data["student_id"] == 1
        assert isinstance(data["student_name"], str)
        mastery = data["mastery"]
        assert isinstance(mastery, list)
        assert len(mastery) == 5
        for item in mastery:
            assert set(item.keys()) == {"kp_id", "kp_name", "probability"}
            assert isinstance(item["kp_id"], int)
            assert isinstance(item["kp_name"], str)
            assert isinstance(item["probability"], float)

    def test_get_diagnose_probability_in_range_0_to_1(self):
        """所有知识点的掌握概率必须在 [0, 1] 区间内。"""
        response = client.get("/api/diagnose/1")
        assert response.status_code == 200
        data = response.json()
        for item in data["mastery"]:
            prob = item["probability"]
            assert 0.0 <= prob <= 1.0

    def test_get_diagnose_includes_knowledge_graph(self):
        """响应应包含知识图谱：5 个节点 + 至少 5 条前序依赖边。"""
        response = client.get("/api/diagnose/1")
        assert response.status_code == 200
        data = response.json()
        graph = data["graph"]
        assert "nodes" in graph
        assert "edges" in graph
        nodes = graph["nodes"]
        edges = graph["edges"]
        assert isinstance(nodes, list)
        assert isinstance(edges, list)
        assert len(nodes) == 5
        assert len(edges) >= 5
        for node in nodes:
            assert set(node.keys()) == {"id", "name", "probability"}
            assert isinstance(node["id"], int)
            assert isinstance(node["name"], str)
            assert isinstance(node["probability"], float)
            assert 0.0 <= node["probability"] <= 1.0
        for edge in edges:
            assert set(edge.keys()) == {"source", "target"}
            assert isinstance(edge["source"], int)
            assert isinstance(edge["target"], int)

    def test_get_diagnose_invalid_student_returns_404(self):
        """访问不存在的学生 ID 应返回 404。"""
        response = client.get("/api/diagnose/9999")
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data


class TestGetAdvice:
    """测试 GET /api/advice/{student_id}"""

    def test_get_advice_returns_non_empty_string(self):
        """返回的 advice 字段应为非空字符串（长度大于 10）。"""
        response = client.get("/api/advice/1")
        assert response.status_code == 200
        data = response.json()
        assert "student_id" in data
        assert "advice" in data
        assert data["student_id"] == 1
        assert isinstance(data["advice"], str)
        assert len(data["advice"]) > 10

    def test_get_advice_invalid_student_returns_404(self):
        """访问不存在的学生 ID 应返回 404。"""
        response = client.get("/api/advice/9999")
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    def test_get_advice_falls_back_when_no_api_key(self, monkeypatch):
        """当 MOONSHOT_API_KEY 未配置时，应降级到规则生成建议。"""
        monkeypatch.delenv("MOONSHOT_API_KEY", raising=False)
        # 同时确保 ADVICE_USE_LLM 为 true，让代码尝试走 LLM 分支
        monkeypatch.setenv("ADVICE_USE_LLM", "true")
        response = client.get("/api/advice/1")
        assert response.status_code == 200
        data = response.json()
        assert "student_id" in data
        assert "advice" in data
        assert data["student_id"] == 1
        assert isinstance(data["advice"], str)
        assert len(data["advice"]) > 10
