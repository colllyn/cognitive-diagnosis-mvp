# REST API 契约

## 概述

本文档定义智能化认知诊断 MVP 的后端 API 契约，供前后端对接使用。

- **Base URL**: `http://localhost:8000`
- **数据格式**: JSON
- **规范标准**: OpenAPI 3.0.3

---

## OpenAPI 定义

```yaml
openapi: 3.0.3
info:
  title: 智能化认知诊断 API
  description: 基于 DINA 模型的编程基础知识认知诊断系统
  version: 1.0.0

paths:
  /api/students:
    get:
      summary: 获取学生列表
      description: 返回所有学生的 ID 与姓名，供前端下拉框选择使用。
      operationId: listStudents
      responses:
        '200':
          description: 学生列表
          content:
            application/json:
              schema:
                type: object
                properties:
                  students:
                    type: array
                    items:
                      $ref: '#/components/schemas/Student'
              example:
                students:
                  - id: 1
                    name: "学生1"
                  - id: 2
                    name: "学生2"
        '500':
          description: 服务器内部错误
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Error'
              example:
                detail: "Internal Server Error"

  /api/diagnose/{student_id}:
    get:
      summary: 获取学生诊断结果
      description: |
        返回指定学生在 5 个知识点上的 DINA 模型推断掌握概率，
        以及知识图谱的节点与边数据。
      operationId: diagnoseStudent
      parameters:
        - name: student_id
          in: path
          required: true
          description: 学生唯一标识
          schema:
            type: integer
            example: 1
      responses:
        '200':
          description: 诊断结果与知识图谱
          content:
            application/json:
              schema:
                type: object
                properties:
                  student_id:
                    type: integer
                  student_name:
                    type: string
                  mastery:
                    type: array
                    description: 5 个知识点的掌握概率
                    items:
                      $ref: '#/components/schemas/MasteryItem'
                  graph:
                    type: object
                    properties:
                      nodes:
                        type: array
                        description: 知识点节点，附带掌握概率
                        items:
                          $ref: '#/components/schemas/GraphNode'
                      edges:
                        type: array
                        description: 前序依赖有向边
                        items:
                          $ref: '#/components/schemas/GraphEdge'
              example:
                student_id: 1
                student_name: "学生1"
                mastery:
                  - kp_id: 1
                    kp_name: "变量与赋值"
                    probability: 0.92
                  - kp_id: 2
                    kp_name: "条件判断"
                    probability: 0.85
                  - kp_id: 3
                    kp_name: "循环"
                    probability: 0.78
                  - kp_id: 4
                    kp_name: "函数"
                    probability: 0.65
                  - kp_id: 5
                    kp_name: "递归"
                    probability: 0.40
                graph:
                  nodes:
                    - id: 1
                      name: "变量与赋值"
                      probability: 0.92
                    - id: 2
                      name: "条件判断"
                      probability: 0.85
                    - id: 3
                      name: "循环"
                      probability: 0.78
                    - id: 4
                      name: "函数"
                      probability: 0.65
                    - id: 5
                      name: "递归"
                      probability: 0.40
                  edges:
                    - source: 1
                      target: 2
                    - source: 1
                      target: 3
                    - source: 2
                      target: 4
                    - source: 3
                      target: 4
                    - source: 4
                      target: 5
        '404':
          description: 学生不存在
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Error'
              example:
                detail: "Student not found"
        '500':
          description: 服务器内部错误
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Error'

  /api/advice/{student_id}:
    get:
      summary: 获取个性化学习建议
      description: |
        基于学生的诊断结果，调用 LLM（Kimi）生成个性化的学习建议文本。
      operationId: getAdvice
      parameters:
        - name: student_id
          in: path
          required: true
          description: 学生唯一标识
          schema:
            type: integer
            example: 1
      responses:
        '200':
          description: 个性化学习建议
          content:
            application/json:
              schema:
                type: object
                properties:
                  student_id:
                    type: integer
                  advice:
                    type: string
                    description: LLM 生成的自然语言学习建议
              example:
                student_id: 1
                advice: "该学生在变量与赋值方面掌握较好，但递归概念薄弱。建议先巩固函数基础，再通过经典递归题目（如阶乘、斐波那契）逐步建立递归思维。"
        '404':
          description: 学生不存在
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Error'
              example:
                detail: "Student not found"
        '500':
          description: 服务器内部错误
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Error'

components:
  schemas:
    Student:
      type: object
      properties:
        id:
          type: integer
          description: 学生唯一标识
        name:
          type: string
          description: 学生姓名
      required: [id, name]

    MasteryItem:
      type: object
      properties:
        kp_id:
          type: integer
          description: 知识点 ID
        kp_name:
          type: string
          description: 知识点名称
        probability:
          type: number
          format: float
          minimum: 0.0
          maximum: 1.0
          description: DINA 模型推断的掌握概率
      required: [kp_id, kp_name, probability]

    GraphNode:
      type: object
      properties:
        id:
          type: integer
          description: 知识点 ID
        name:
          type: string
          description: 知识点名称
        probability:
          type: number
          format: float
          minimum: 0.0
          maximum: 1.0
          description: 该知识点的掌握概率（与 mastery 对应）
      required: [id, name, probability]

    GraphEdge:
      type: object
      properties:
        source:
          type: integer
          description: 前序知识点 ID
        target:
          type: integer
          description: 后继知识点 ID
      required: [source, target]

    Error:
      type: object
      properties:
        detail:
          type: string
          description: 错误描述信息
      required: [detail]
```

---

## 前端调用时序

```mermaid
sequenceDiagram
    participant F as 前端(React)
    participant B as 后端(FastAPI)

    F->>B: GET /api/students
    B-->>F: { students: [{ id, name }, ...] }

    Note over F: 用户选择某位学生

    F->>B: GET /api/diagnose/{student_id}
    B-->>F: { student_id, student_name, mastery, graph }
    F->>B: GET /api/advice/{student_id}
    B-->>F: { student_id, advice }

    Note over F: 页面渲染雷达图 + 知识图谱 + 学习建议
```

**时序说明：**
1. 页面加载时先拉取学生列表，填充下拉框；
2. 用户选定学生后，并行或串行调用 `/api/diagnose/{student_id}` 与 `/api/advice/{student_id}`；
3. 拿到数据后，前端渲染雷达图（mastery）、知识图谱（graph.nodes + graph.edges）与学习建议文本（advice）。
