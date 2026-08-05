from pydantic import BaseModel, Field


class FileMetrics(BaseModel):
    lines: int
    functions: int
    classes: int
    imports: int


class GraphNode(BaseModel):
    id: str
    name: str
    path: str
    module: str
    metrics: FileMetrics
    dependencies: list[str] = Field(default_factory=list)
    dependents: list[str] = Field(default_factory=list)
    impact: list[str] = Field(default_factory=list)


class GraphEdge(BaseModel):
    source: str
    target: str
    type: str = "import"
    imports: list[str] = Field(default_factory=list)
    circular: bool = False


class FunctionNode(BaseModel):
    id: str
    name: str
    file: str
    class_name: str | None = None
    lineno: int
    end_lineno: int | None = None
    length: int

class FunctionEdge(BaseModel):
    source: str
    target: str


class ClassNode(BaseModel):
    id: str
    name: str
    file: str
    bases: list[str] = Field(default_factory=list)
    method_ids: list[str] = Field(default_factory=list)


class InheritanceEdge(BaseModel):
    source: str
    target: str


class AnalysisSummary(BaseModel):
    project_name: str
    files: int
    edges: int
    folders: int
    cycles: int


class Suggestion(BaseModel):
    target: str
    priority: str
    title: str
    description: str

    related: list[str] = Field(default_factory=list)
    proposed_files: list[str] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    summary: AnalysisSummary
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    cycles: list[list[str]]
    functions: list[FunctionNode] = Field(default_factory=list)
    function_edges: list[FunctionEdge] = Field(default_factory=list)
    classes: list[ClassNode] = Field(default_factory=list)
    inheritance_edges: list[InheritanceEdge] = Field(default_factory=list)
    entry_points: list[str] = Field(default_factory=list)
    suggestions: list[Suggestion] = Field(default_factory=list)

class Suggestion(BaseModel):
    target: str
    priority: str
    title: str
    description: str

    related: list[str] = Field(default_factory=list)

    proposed_files: list[str] = Field(default_factory=list)
