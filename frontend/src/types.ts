export interface Metrics {
  lines: number
  functions: number
  classes: number
  imports: number
}

export interface GraphNode {
  id: string
  name: string
  path: string
  module: string
  metrics: Metrics
  dependencies: string[]
  dependents: string[]
  impact: string[]
}

export interface GraphEdge {
  source: string
  target: string
  type: string
  imports: string[]
  circular: boolean
}

export interface FunctionNode {
  id: string
  name: string
  file: string
  class_name: string | null
  lineno: number
  end_lineno: number | null
}

export interface FunctionEdge {
  source: string
  target: string
}

export interface ClassNode {
  id: string
  name: string
  file: string
  bases: string[]
}

export interface InheritanceEdge {
  source: string
  target: string
}

export interface Analysis {
  summary: {
    project_name: string
    files: number
    edges: number
    folders: number
    cycles: number
  }
  nodes: GraphNode[]
  edges: GraphEdge[]
  cycles: string[][]
  functions: FunctionNode[]
  function_edges: FunctionEdge[]
  classes: ClassNode[]
  inheritance_edges: InheritanceEdge[]
}

export type FileTreeNode = {
  name: string;
  path: string;
  type: "file" | "folder";
  children?: FileTreeNode[];
};