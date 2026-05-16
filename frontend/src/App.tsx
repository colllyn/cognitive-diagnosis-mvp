import { useState, useEffect } from "react";
import StudentSelector from "./components/StudentSelector";
import RadarChart from "./components/RadarChart";
import KnowledgeGraph from "./components/KnowledgeGraph";
import AdviceCard from "./components/AdviceCard";
import { getStudents, getDiagnose, getAdvice } from "./api/client";
import type { StudentOut, DiagnoseOut } from "./types";
import styles from "./App.module.css";

function App() {
  const [students, setStudents] = useState<StudentOut[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [diagnose, setDiagnose] = useState<DiagnoseOut | null>(null);
  const [advice, setAdvice] = useState<string | null>(null);
  const [loadingDiagnose, setLoadingDiagnose] = useState(false);
  const [loadingAdvice, setLoadingAdvice] = useState(false);

  useEffect(() => {
    getStudents()
      .then((data) => setStudents(data.students))
      .catch((err) => {
        alert("加载学生列表失败");
        console.error(err);
      });
  }, []);

  const handleSelectStudent = (id: number) => {
    setSelectedId(id);
    setDiagnose(null);
    setAdvice(null);
    setLoadingDiagnose(true);
    setLoadingAdvice(true);

    getDiagnose(id)
      .then((data) => {
        setDiagnose(data);
        setLoadingDiagnose(false);
      })
      .catch((err) => {
        alert("诊断数据加载失败");
        setLoadingDiagnose(false);
        console.error(err);
      });

    getAdvice(id)
      .then((data) => {
        setAdvice(data.advice);
        setLoadingAdvice(false);
      })
      .catch((err) => {
        alert("建议加载失败");
        setLoadingAdvice(false);
        console.error(err);
      });
  };

  return (
    <div className={styles.page}>
      <div className={styles.container}>
        <header className={styles.header}>
          <h1 className={styles.title}>智能化认知诊断</h1>
          <StudentSelector
            students={students}
            selectedId={selectedId}
            onChange={handleSelectStudent}
          />
        </header>

        <main className={styles.main}>
          <div className={styles.card}>
            <h2 className={styles.cardTitle}>认知雷达图</h2>
            <div className={styles.chartWrapper}>
              <RadarChart mastery={diagnose?.mastery ?? []} />
            </div>
          </div>

          <div className={styles.card}>
            <h2 className={styles.cardTitle}>知识图谱</h2>
            <div className={styles.chartWrapper}>
              <KnowledgeGraph
                graph={diagnose?.graph ?? { nodes: [], edges: [] }}
              />
            </div>
          </div>
        </main>

        <div className={styles.bottom}>
          <AdviceCard advice={advice} loading={loadingAdvice} />
        </div>
      </div>
    </div>
  );
}

export default App;
