export interface StudentOut {
  id: number;
  name: string;
}

export interface StudentListOut {
  students: StudentOut[];
}

export interface MasteryItem {
  kp_id: number;
  kp_name: string;
  probability: number;
}

export interface GraphNode {
  id: number;
  name: string;
  probability: number;
}

export interface GraphEdge {
  source: number;
  target: number;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface DiagnoseOut {
  student_id: number;
  student_name: string;
  mastery: MasteryItem[];
  graph: GraphData;
}

export interface AdviceOut {
  student_id: number;
  advice: string;
}
