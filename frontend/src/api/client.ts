import axios from "axios";
import type { StudentListOut, DiagnoseOut, AdviceOut } from "../types";
import { mockStudents, mockDiagnose, mockAdvice } from "../mocks/mockData";

const USE_MOCK = false;
const baseURL = "http://localhost:8000";

const api = axios.create({
  baseURL,
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

export async function getStudents(): Promise<StudentListOut> {
  if (USE_MOCK) {
    return Promise.resolve({ students: mockStudents });
  }
  const res = await api.get<StudentListOut>("/api/students");
  return res.data;
}

export async function getDiagnose(studentId: number): Promise<DiagnoseOut> {
  if (USE_MOCK) {
    return Promise.resolve(mockDiagnose(studentId));
  }
  const res = await api.get<DiagnoseOut>(`/api/diagnose/${studentId}`);
  return res.data;
}

export async function getAdvice(studentId: number): Promise<AdviceOut> {
  if (USE_MOCK) {
    return Promise.resolve(mockAdvice(studentId));
  }
  const res = await api.get<AdviceOut>(`/api/advice/${studentId}`);
  return res.data;
}
