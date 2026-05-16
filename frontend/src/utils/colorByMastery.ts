export function getNodeColor(probability: number): string {
  if (probability >= 0.7) return "#10B981";
  if (probability >= 0.4) return "#F59E0B";
  return "#EF4444";
}

export function getMasteryLevel(probability: number): "high" | "medium" | "low" {
  if (probability >= 0.7) return "high";
  if (probability >= 0.4) return "medium";
  return "low";
}
