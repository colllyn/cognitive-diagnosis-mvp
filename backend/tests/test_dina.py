"""
TDD 红灯阶段：DINA 算法测试用例

本文件在 backend/algo/dina.py 尚未实现时编写，
所有测试预期导入失败或断言失败（红灯），驱动后续实现。
"""

import pytest
import numpy as np
from backend.algo.dina import (
    eta,
    observation_prob,
    estimate_mastery,
    load_q_matrix,
    load_x_matrix,
)


class TestEtaFunction:
    """测试理想反应函数 η(alpha, q) = ∏ alpha_k^{q_k}"""

    def test_eta_when_question_requires_no_kp_returns_1(self):
        """题目不考察任何知识点时，空乘积应返回 1。"""
        alpha = np.array([0, 0, 0, 0, 0])
        q = np.array([0, 0, 0, 0, 0])
        assert eta(alpha, q) == 1

    def test_eta_when_all_required_kp_mastered_returns_1(self):
        """学生掌握了题目考察的全部知识点时，η 应返回 1。"""
        alpha = np.array([1, 0, 1, 0, 0])
        q = np.array([1, 0, 1, 0, 0])
        assert eta(alpha, q) == 1

    def test_eta_when_one_required_kp_not_mastered_returns_0(self):
        """学生缺少至少一个被考察的知识点时，η 应返回 0。"""
        alpha = np.array([1, 0, 1, 0, 0])
        q = np.array([1, 1, 0, 0, 0])
        assert eta(alpha, q) == 0

    def test_eta_irrelevant_kp_does_not_affect(self):
        """未被考察的知识点掌握状态不应影响 η 值。"""
        alpha = np.array([1, 0, 0, 0, 0])
        q = np.array([1, 0, 0, 0, 0])
        assert eta(alpha, q) == 1


class TestObservationProb:
    """测试观测概率 P(X=1 | η)。"""

    def test_observation_prob_mastered_returns_1_minus_s(self):
        """η=1 时，答对概率应等于 1-s（约 0.9）。"""
        result = observation_prob(eta_val=1, s=0.1, g=0.1)
        assert result == pytest.approx(0.9, rel=1e-6)

    def test_observation_prob_not_mastered_returns_g(self):
        """η=0 时，答对概率应等于 g（约 0.1）。"""
        result = observation_prob(eta_val=0, s=0.1, g=0.1)
        assert result == pytest.approx(0.1, rel=1e-6)


class TestEstimateMastery:
    """测试端到端掌握概率估计 estimate_mastery。"""

    def test_perfect_student_high_mastery_on_all_kp(self):
        """全对学生应在所有知识点上获得高掌握概率（>0.7）。"""
        Q = np.array(
            [
                [1, 0, 0],
                [0, 1, 0],
                [0, 0, 1],
            ]
        )
        X = np.array([[1, 1, 1]])
        P = estimate_mastery(Q, X)
        assert P.shape == (1, 3)
        assert np.all(P > 0.7)

    def test_failing_student_low_mastery_on_all_kp(self):
        """全错学生应在所有知识点上获得低掌握概率（<0.3）。"""
        Q = np.array(
            [
                [1, 0, 0],
                [0, 1, 0],
                [0, 0, 1],
            ]
        )
        X = np.array([[0, 0, 0]])
        P = estimate_mastery(Q, X)
        assert P.shape == (1, 3)
        assert np.all(P < 0.3)

    def test_kp_specific_correctness_boosts_only_that_kp(self):
        """只在特定知识点对应题目上答对，应仅提升该知识点的概率。"""
        Q = np.array(
            [
                [1, 0, 0],
                [0, 1, 0],
                [0, 0, 1],
            ]
        )
        X = np.array([[1, 0, 0]])
        P = estimate_mastery(Q, X)
        assert P[0, 0] > P[0, 1]  # K1 概率应高于 K2
        assert P[0, 0] > P[0, 2]  # K1 概率应高于 K3

    def test_output_shape_and_range(self):
        """输出形状应为 (I, K)，且所有值落在 [0, 1] 区间。"""
        Q = np.array(
            [
                [1, 0],
                [0, 1],
                [1, 1],
                [0, 1],
                [1, 0],
            ]
        )
        X = np.array(
            [
                [1, 0, 1, 0, 1],
                [0, 1, 0, 1, 0],
            ]
        )
        P = estimate_mastery(Q, X)
        assert P.shape == (2, 2)
        assert np.all(P >= 0.0)
        assert np.all(P <= 1.0)


class TestDataIO:
    """测试从 SQLite 读取 Q/X 矩阵。"""

    def test_load_q_matrix_from_db_returns_correct_shape(self):
        """从 cognitive.db 读取的 Q 矩阵应为 20 题 × 5 知识点。"""
        Q = load_q_matrix("backend/cognitive.db")
        assert Q.shape == (20, 5)

    def test_load_x_matrix_from_db_returns_correct_shape(self):
        """从 cognitive.db 读取的 X 矩阵应为 10 学生 × 20 题。"""
        X = load_x_matrix("backend/cognitive.db")
        assert X.shape == (10, 20)
