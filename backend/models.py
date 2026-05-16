from pydantic import BaseModel, Field


class StudentOut(BaseModel):
    id: int
    name: str


class StudentListOut(BaseModel):
    students: list[StudentOut]


class MasteryItem(BaseModel):
    kp_id: int
    kp_name: str
    probability: float = Field(..., ge=0.0, le=1.0)


class GraphNode(BaseModel):
    id: int
    name: str
    probability: float = Field(..., ge=0.0, le=1.0)


class GraphEdge(BaseModel):
    source: int
    target: int


class GraphData(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class DiagnoseOut(BaseModel):
    student_id: int
    student_name: str
    mastery: list[MasteryItem]
    graph: GraphData


class AdviceOut(BaseModel):
    student_id: int
    advice: str
