import ReactECharts from "echarts-for-react";
import type { MasteryItem } from "../types";
import { getNodeColor } from "../utils/colorByMastery";
import styles from "./RadarChart.module.css";

interface Props {
  mastery: MasteryItem[];
}

export default function RadarChart({ mastery }: Props) {
  if (mastery.length === 0) {
    return <div className={styles.skeleton} />;
  }

  const indicator = mastery.map((item) => ({
    name: item.kp_name,
    max: 1,
    color: getNodeColor(item.probability),
  }));

  const values = mastery.map((item) => item.probability);

  const option = {
    radar: {
      indicator,
      shape: "polygon" as const,
      radius: "65%",
      center: ["50%", "55%"],
      axisName: {
        color: "#64748B",
        fontSize: 12,
      },
      splitArea: {
        areaStyle: {
          color: ["#F8FAFC", "#FFFFFF"],
        },
      },
      axisLine: {
        lineStyle: {
          color: "#E2E8F0",
          type: "dashed" as const,
        },
      },
      splitLine: {
        lineStyle: {
          color: "#E2E8F0",
        },
      },
    },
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
        return `${params.name}: ${Number(params.value).toFixed(2)}`;
      },
    },
    series: [
      {
        type: "radar" as const,
        data: [
          {
            value: values,
            name: "掌握概率",
            areaStyle: {
              color: "rgba(37, 99, 235, 0.4)",
            },
            lineStyle: {
              color: "#2563EB",
              width: 2,
            },
            itemStyle: {
              color: "#2563EB",
              borderColor: "#FFFFFF",
              borderWidth: 2,
            },
            symbol: "circle",
            symbolSize: 8,
          },
        ],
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
