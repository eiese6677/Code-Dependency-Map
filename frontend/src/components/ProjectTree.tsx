import { FileCode2, Folder, Search } from "lucide-react";
import { buildFileTree } from "../utils/tree";
import type { FileTreeNode } from "../types";
import { useAppStore } from "../store";
import { useRef, useEffect } from "react";

type FunctionTreeNode = {
  name: string;
  type: "class" | "function";
  id?: string;
  children?: FunctionTreeNode[];
};

function buildFunctionTree(functions: any[]): FunctionTreeNode[] {
  const groups = new Map<string, FunctionTreeNode>();

  for (const fn of functions) {
    const className = fn.class_name ?? "global";

    if (!groups.has(className)) {
      groups.set(className, {
        name: className,
        type: "class",
        children: [],
      });
    }

    groups.get(className)!.children!.push({
      name: fn.name,
      type: "function",
      id: fn.id,
    });
  }

  return Array.from(groups.values());
}

function TreeItem({
  node,
  selectedId,
  select,
}: {
  node: FileTreeNode;
  selectedId: string | null;
  select: (id: string) => void;
}) {
  if (node.type === "folder") {
    return (
      <div>
        <div className="file-row folder-row">
          <Folder size={15} />
          <span>{node.name}</span>
        </div>

        <div className="tree-children">
          {node.children?.map((child) => (
            <TreeItem
              key={child.path}
              node={child}
              selectedId={selectedId}
              select={select}
            />
          ))}
        </div>
      </div>
    );
  }

  return (
    <button
      className={`file-row ${node.path === selectedId ? "selected" : ""}`}
      onClick={() => select(node.path)}
    >
      <FileCode2 size={15} />
      <span>{node.name}</span>
    </button>
  );
}

function FunctionTreeItem({
  node,
  selectedId,
  select,
}: {
  node: FunctionTreeNode;
  selectedId: string | null;
  select: (id: string) => void;
}) {
  if (node.type === "class") {
    return (
      <div>
        <div className="file-row folder-row">
          <Folder size={15} />
          <span>{node.name}</span>
        </div>

        <div className="tree-children">
          {node.children?.map((child) => (
            <FunctionTreeItem
              key={child.id}
              node={child}
              selectedId={selectedId}
              select={select}
            />
          ))}
        </div>
      </div>
    );
  }

  return (
    <button
      className={`file-row function-row ${
        node.id === selectedId ? "selected" : ""
      }`}
      onClick={() => select(node.id!)}
    >
      <FileCode2 size={15} />
      <span>{node.name}</span>
    </button>
  );
}

export function ProjectTree() {
  const sidebarRef = useRef<HTMLElement>(null);
  const { analysis, selectedId, select, query, setQuery, viewMode } =
    useAppStore();
  if (!analysis) return null;
  const nodes = analysis.nodes.filter((node) =>
    node.path.toLowerCase().includes(query.toLowerCase()),
  );
  const tree = buildFileTree(nodes.map((node) => node.path));
  const functions = analysis.functions.filter(
    (fn) =>
      fn.name.toLowerCase().includes(query.toLowerCase()) ||
      fn.file.toLowerCase().includes(query.toLowerCase()),
  );
  const functionTree = buildFunctionTree(functions);
  useEffect(() => {
    const resizer = document.querySelector(".sidebar-resizer");
    if (!resizer) return;

    const mouseMove = (e: MouseEvent) => {
      document.documentElement.style.setProperty(
        "--sidebar-width",
        `${e.clientX}px`,
      );
    };

    const mouseUp = () => {
      window.removeEventListener("mousemove", mouseMove);
      window.removeEventListener("mouseup", mouseUp);
    };

    const mouseDown = () => {
      window.addEventListener("mousemove", mouseMove);
      window.addEventListener("mouseup", mouseUp);
    };

    resizer.addEventListener("mousedown", mouseDown);

    return () => {
      resizer.removeEventListener("mousedown", mouseDown);
    };
  }, []);

  return (
    <aside ref={sidebarRef} className="sidebar">
      <div className="sidebar-resizer" />
      <div className="panel-title">프로젝트 탐색기</div>
      <label className="side-search">
        <Search size={15} />
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder={viewMode === "file" ? "파일 검색…" : "함수 검색…"}
        />
      </label>
      <div className="root-row">
        <Folder size={16} /> {analysis.summary.project_name}
      </div>
      <div className="file-list">
        {viewMode === "file"
          ? tree.map((node) => (
              <TreeItem
                key={node.path}
                node={node}
                selectedId={selectedId}
                select={select}
              />
            ))
          : functionTree.map((node) => (
              <FunctionTreeItem
                key={node.name}
                node={node}
                selectedId={selectedId}
                select={select}
              />
            ))}
      </div>
      <div className="project-summary">
        <strong>프로젝트 정보</strong>
        <dl>
          <div>
            <dt>Python 파일</dt>
            <dd>{analysis.summary.files}</dd>
          </div>
          <div>
            <dt>폴더</dt>
            <dd>{analysis.summary.folders}</dd>
          </div>
          <div>
            <dt>함수</dt>
            <dd>{analysis.functions.length}</dd>
          </div>
          <div>
            <dt>의존 관계</dt>
            <dd>{analysis.summary.edges}</dd>
          </div>
          <div>
            <dt>순환 참조</dt>
            <dd className={analysis.summary.cycles ? "warning" : ""}>
              {analysis.summary.cycles}
            </dd>
          </div>
        </dl>
        <div className="complete">
          <span /> 분석 완료
        </div>
      </div>
    </aside>
  );
}
