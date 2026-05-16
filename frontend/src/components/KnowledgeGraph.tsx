import ReactECharts from "echarts-for-react";
import type { GraphData } from "../types";
import { getNodeColor } from "../utils/colorByMastery";
import styles from "./KnowledgeGraph.module.css";

interface Props {
  graph: GraphData;
}

export default function KnowledgeGraph({ graph }: Props) {
  const { nodes, edges } = graph;

  if (nodes.length === 0) {
    return (
      <div className={styles.container}>
        <div className={styles.empty}>请选择学生查看知识图谱</div>
      </div>
    );
  }

  const chartNodes = nodes.map((node) => ({
    id: String(node.id),
    name: node.name,
    value: node.probability,
    symbolSize: 60,
    itemStyle: {
      color: getNodeColor(node.probability),
      borderColor: "#FFFFFF",
      borderWidth: 3,
      shadowBlur: 4,
      shadowColor: "rgba(0, 0, 0, 0.08)",
    },
    label: {
      show: true,
      position: "bottom" as const,
      distance: 8,
      color: "#1E293B",
      fontSize: 12,
    },
  }));

  const chartEdges = edges.map((edge) => ({
    source: String(edge.source),
    target: String(edge.target),
    lineStyle: {
      color: "#94A3B8",
      width: 1.5,
      curveness: 0.2,
    },
    symbol: ["none", "arrow"],
    symbolSize: [0, 8],
  }));

  const option = {
    tooltip: {
      trigger: "item" as const,
      backgroundColor: "rgba(30, 41, 59, 0.95)",
      borderColor: "transparent",
      borderRadius: 6,
      padding: [8, 12],
      textStyle: {
        color: "#FFFFFF",
        fontSize: 12,
      },
      formatter: (params: any) => {
        if (params.dataType === "node") {
          return `${params.name}\n掌握概率: ${Number(params.value).toFixed(2)}`;
        }
        return "";
      },
    },
    series: [
      {
        type: "graph" as const,
        layout: "force",
        data: chartNodes,
        links: chartEdges,
        roam: true,
        animationDuration: 0,
        animationDurationUpdate: 0,
        force: {
          repulsion: 400,
          edgeLength: 150,
          gravity: 0.1,
        },
        emphasis: {
          focus: "adjacency" as const,
          lineStyle: {
            width: 3,
          },
        },
      },
    ],
  };

  return (
    <div className={styles.container}>
      <ReactECharts
        option={option}
        style={{ width: "100%", height: "100%" }}
        opts={{ renderer: "svg" }}
      />
    </div>
  );
}
