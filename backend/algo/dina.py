import itertools
import sqlite3
from pathlib import Path

import numpy as np


def _resolve_db_path(db_path: str) -> Path:
    """Resolve database path relative to project root or CWD."""
    path = Path(db_path)
    if path.exists():
        return path
    # dina.py is at backend/algo/dina.py -> project root is 3 levels up
    project_root = Path(__file__).resolve().parent.parent.parent
    alt = project_root / path
    if alt.exists():
        return alt
    # Fallback: try just the filename in current directory (e.g. running from backend/)
    alt2 = Path(path.name)
    if alt2.exists():
        return alt2
    return alt  # Return project-root relative path for clear error message


def eta(alpha: np.ndarray, q: np.ndarray) -> int:
    """理想反应函数 η(alpha, q) = ∏ alpha_k^{q_k}。

    当学生掌握题目考察的全部知识点时返回 1，否则返回 0。
    """
    return int(np.prod(np.power(alpha, q)))


def observation_prob(eta_val: int, s: float = 0.1, g: float = 0.1) -> float:
    """观测概率 P(X=1 | η) = (1-s)^η · g^(1-η)。"""
    return (1.0 - s) ** eta_val * g ** (1 - eta_val)


def estimate_mastery(
    Q: np.ndarray, X: np.ndarray, s: float = 0.1, g: float = 0.1
) -> np.ndarray:
    """估计每个学生对每个知识点的掌握概率。

    对每个学生枚举全部 2^K 种掌握向量，计算似然后取后验加权平均，
    返回形状为 (I, K) 的概率矩阵 P。
    """
    I, J = X.shape
    J2, K = Q.shape
    if J != J2:
        raise ValueError(f"Q and X dimensions mismatch: Q has {J2} questions, X has {J}")

    # 枚举所有 2^K 种掌握向量，形状 (2^K, K)
    all_alphas = np.array(list(itertools.product([0, 1], repeat=K)), dtype=int)

    # 计算每种掌握向量在每道题上的理想反应 η，形状 (2^K, J)
    # all_alphas[:, None, :]  -> (2^K, 1, K)
    # Q[None, :, :]           -> (1, J, K)
    eta_matrix = np.prod(
        np.power(all_alphas[:, None, :], Q[None, :, :]), axis=2
    )

    # 计算每种掌握向量在每道题上的观测概率，形状 (2^K, J)
    prob = observation_prob(eta_matrix, s, g)

    # 数值稳定性：在 log 空间计算似然
    eps = 1e-15
    log_prob = np.log(prob + eps)
    log_one_minus_prob = np.log(1.0 - prob + eps)

    # X[:, None, :]        -> (I, 1, J)
    # log_prob[None, :, :] -> (1, 2^K, J)
    log_L = np.sum(
        X[:, None, :] * log_prob[None, :, :]
        + (1 - X[:, None, :]) * log_one_minus_prob[None, :, :],
        axis=2,
    )  # 形状 (I, 2^K)

    # 减去每行的最大值防止指数下溢
    log_L = log_L - np.max(log_L, axis=1, keepdims=True)
    L = np.exp(log_L)  # 形状 (I, 2^K)

    # 后验加权平均：P_ik = Σ_α [α_k · L(i,α)] / Σ_α L(i,α)
    numerator = L @ all_alphas  # (I, 2^K) @ (2^K, K) -> (I, K)
    denominator = np.sum(L, axis=1, keepdims=True)  # (I, 1)

    P = numerator / denominator
    return P


def load_q_matrix(db_path: str) -> np.ndarray:
    """从 SQLite 数据库读取 Q 矩阵，返回形状 (J, K) 的 numpy 数组。"""
    resolved = _resolve_db_path(db_path)
    conn = sqlite3.connect(str(resolved))
    cursor = conn.cursor()
    cursor.execute("SELECT question_id, kp_id FROM q_matrix ORDER BY question_id, kp_id")
    rows = cursor.fetchall()
    conn.close()

    max_question = max(r[0] for r in rows)
    max_kp = max(r[1] for r in rows)

    Q = np.zeros((max_question, max_kp), dtype=int)
    for q_id, kp_id in rows:
        Q[q_id - 1, kp_id - 1] = 1
    return Q


def load_x_matrix(db_path: str) -> np.ndarray:
    """从 SQLite 数据库读取 X 矩阵，返回形状 (I, J) 的 numpy 数组。"""
    resolved = _resolve_db_path(db_path)
    conn = sqlite3.connect(str(resolved))
    cursor = conn.cursor()
    cursor.execute(
        "SELECT student_id, question_id, is_correct FROM x_matrix ORDER BY student_id, question_id"
    )
    rows = cursor.fetchall()
    conn.close()

    max_student = max(r[0] for r in rows)
    max_question = max(r[1] for r in rows)

    X = np.zeros((max_student, max_question), dtype=int)
    for s_id, q_id, is_correct in rows:
        X[s_id - 1, q_id - 1] = is_correct
    return X
