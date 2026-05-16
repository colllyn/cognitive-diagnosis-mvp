import type { StudentOut, DiagnoseOut, AdviceOut } from "../types";

export const mockStudents: StudentOut[] = [
  { id: 1, name: "学生1" },
  { id: 2, name: "学生2" },
  { id: 3, name: "学生3" },
  { id: 4, name: "学生4" },
  { id: 5, name: "学生5" },
  { id: 6, name: "学生6" },
  { id: 7, name: "学生7" },
  { id: 8, name: "学生8" },
  { id: 9, name: "学生9" },
  { id: 10, name: "学生10" },
];

const knowledgePoints = [
  { id: 1, name: "变量与赋值" },
  { id: 2, name: "条件判断" },
  { id: 3, name: "循环" },
  { id: 4, name: "函数" },
  { id: 5, name: "递归" },
];

const graphEdges = [
  { source: 1, target: 2 },
  { source: 1, target: 3 },
  { source: 2, target: 4 },
  { source: 3, target: 4 },
  { source: 4, target: 5 },
];

const masteryProfiles: Record<number, number[]> = {
  // 优秀 (0.7–0.95)
  1: [0.92, 0.88, 0.85, 0.78, 0.72],
  2: [0.95, 0.9, 0.87, 0.8, 0.75],
  3: [0.93, 0.89, 0.86, 0.79, 0.73],
  // 中等 (0.4–0.7)
  4: [0.68, 0.65, 0.6, 0.55, 0.48],
  5: [0.7, 0.62, 0.58, 0.52, 0.45],
  6: [0.65, 0.6, 0.55, 0.5, 0.42],
  7: [0.67, 0.63, 0.59, 0.54, 0.46],
  // 薄弱 (0.1–0.4)
  8: [0.4, 0.35, 0.28, 0.2, 0.15],
  9: [0.38, 0.32, 0.25, 0.18, 0.12],
  10: [0.42, 0.36, 0.3, 0.22, 0.18],
};

export function mockDiagnose(studentId: number): DiagnoseOut {
  const student = mockStudents.find((s) => s.id === studentId);
  const probs = masteryProfiles[studentId] || [0.5, 0.5, 0.5, 0.5, 0.5];

  const mastery = knowledgePoints.map((kp, idx) => ({
    kp_id: kp.id,
    kp_name: kp.name,
    probability: probs[idx],
  }));

  const nodes = knowledgePoints.map((kp, idx) => ({
    id: kp.id,
    name: kp.name,
    probability: probs[idx],
  }));

  return {
    student_id: studentId,
    student_name: student?.name ?? `学生${studentId}`,
    mastery,
    graph: {
      nodes,
      edges: graphEdges,
    },
  };
}

export function mockAdvice(studentId: number): AdviceOut {
  const student = mockStudents.find((s) => s.id === studentId);
  const name = student?.name ?? `学生${studentId}`;

  let advice: string;
  if (studentId <= 3) {
    advice = `${name}在变量与赋值、条件判断等基础知识点上掌握扎实，建议保持当前学习节奏，可适当挑战递归等高级内容以拓展能力边界。`;
  } else if (studentId <= 7) {
    advice = `${name}的基础概念已有一定理解，但函数与递归等进阶内容掌握不够稳固。建议重点复习中等难度题目，加强对函数调用与循环嵌套的综合运用。`;
  } else {
    advice = `${name}在多个知识点上存在明显薄弱环节，建议从变量与赋值、条件判断等最基础概念重新开始系统学习，优先完成简单难度题目建立信心，再逐步推进。`;
  }

  return {
    student_id: studentId,
    advice,
  };
}
