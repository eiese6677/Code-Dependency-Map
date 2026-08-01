import { forwardRef, useEffect, useImperativeHandle, useRef } from "react";
import * as d3 from "d3";
import { useAppStore } from "../store";
import type { GraphNode } from "../types";

type SimNode = GraphNode &
  d3.SimulationNodeDatum & {
    className?: string;
    isClass?: boolean;
    isFunction?: boolean;
  };

type SimLink = d3.SimulationLinkDatum<SimNode> & {
  source: string | SimNode;
  target: string | SimNode;
  circular: boolean;
  inheritance?: boolean;
};

export type GraphHandle = { fit: () => void };

export const DependencyGraph = forwardRef<GraphHandle>(
  function DependencyGraph(_, ref) {
    const svgRef = useRef<SVGSVGElement>(null);
    const fitRef = useRef<() => void>(() => undefined);
    const { analysis, selectedId, select, query, cycleHighlight, viewMode } =
      useAppStore();
    useImperativeHandle(ref, () => ({ fit: () => fitRef.current() }));

    useEffect(() => {
      if (!analysis || !svgRef.current) return;
      const element = svgRef.current;
      const width = element.clientWidth;
      const height = element.clientHeight;
      const svg = d3.select(element);
      svg.selectAll("*").remove();

      const defs = svg.append("defs");
      for (const [id, color] of [
        ["arrow", "#7b8798"],
        ["arrow-cycle", "#dc3545"],
      ]) {
        defs
          .append("marker")
          .attr("id", id)
          .attr("viewBox", "0 -5 10 10")
          .attr("refX", 27)
          .attr("refY", 0)
          .attr("markerWidth", 7)
          .attr("markerHeight", 7)
          .attr("orient", "auto")
          .append("path")
          .attr("d", "M0,-5L10,0L0,5")
          .attr("fill", color);
      }
      const root = svg.append("g");
      const zoom = d3
        .zoom<SVGSVGElement, unknown>()
        .scaleExtent([0.25, 3])
        .on("zoom", (event) => {
          root.attr("transform", event.transform);
        });
      svg.call(zoom);

      const nodes: SimNode[] =
        viewMode === "file"
          ? analysis.nodes.map((node) => ({ ...node }))
          : [
              // 클래스 노드
              ...analysis.classes.map(
                (cls) =>
                  ({
                    id: cls.id,
                    name: cls.name,
                    path: cls.file,
                    module: cls.name,
                    metrics: {
                      lines: 0,
                      functions: 0,
                      classes: 1,
                      imports: 0,
                    },
                    dependencies: [],
                    dependents: [],
                    impact: [],
                    isClass: true,
                    className: cls.name,
                  }) as SimNode,
              ),

              // 함수 노드
              ...analysis.functions.map(
                (fn) =>
                  ({
                    id: fn.id,
                    name: fn.name,
                    path: fn.file,
                    module: fn.class_name ?? "global",
                    metrics: {
                      lines: fn.end_lineno ? fn.end_lineno - fn.lineno + 1 : 0,
                      functions: 0,
                      classes: 0,
                      imports: 0,
                    },
                    dependencies: [],
                    dependents: [],
                    impact: [],
                    isFunction: true,
                    className: fn.class_name ?? "global",
                  }) as SimNode,
              ),
            ];

      const links: SimLink[] =
        viewMode === "file"
          ? analysis.edges.map((edge) => ({
              source: edge.source,
              target: edge.target,
              circular: (edge as any).circular || false,
            }))
          : analysis.function_edges.map((edge) => ({
              source: edge.source,
              target: edge.target,
              circular: false,
            }));

      const classGroups =
        viewMode === "function"
          ? Array.from(d3.group(nodes, (n) => n.className ?? "global"))
          : [];

      const classInheritanceLinks =
        viewMode === "function"
          ? analysis.inheritance_edges.map((edge) => {
              const child = analysis.classes.find((c) => c.id === edge.source);

              const parent = analysis.classes.find((c) => c.id === edge.target);

              return {
                source: child?.name ?? "",
                target: parent?.name ?? "",
                inheritance: true,
                circular: false,
              };
            })
          : [];

      if (classGroups.length > 0) {
        const classDistance = 180;
        const functionDistance = 50;

        classGroups.forEach(([_, items], classIndex) => {
          const classAngle = classIndex * ((Math.PI * 2) / classGroups.length);

          const classX = width / 2 + Math.cos(classAngle) * classDistance;

          const classY = height / 2 + Math.sin(classAngle) * classDistance;

          items.forEach((node, index) => {
            const functionAngle = index * ((Math.PI * 2) / items.length);

            node.x = classX + Math.cos(functionAngle) * functionDistance;

            node.y = classY + Math.sin(functionAngle) * functionDistance;
          });
        });
      }

      const classLayer = root.append("g").attr("class", "class-layer");

      const classBoxes = classLayer
        .selectAll("rect")
        .data(classGroups)
        .join("rect")
        .attr("class", "class-box")
        .attr("rx", 20);

      const inheritanceLayer = root
        .append("g")
        .attr("class", "inheritance-layer");

      const inheritanceLines = inheritanceLayer
        .selectAll("line")
        .data(classInheritanceLinks)
        .join("line")
        .attr("class", "inheritance-link");

      const classLabels = classLayer
        .selectAll("text")
        .data(classGroups)
        .join("text")
        .attr("class", "class-label")
        .text(([name]) => name);

      const link = root
        .append("g")
        .selectAll("line")
        .data(links)
        .join("line")
        .attr("class", (item) =>
          item.inheritance
            ? "graph-link inheritance"
            : item.circular && cycleHighlight
              ? "graph-link circular"
              : "graph-link",
        )
        .attr("marker-end", (item) =>
          item.circular && cycleHighlight ? "url(#arrow-cycle)" : "url(#arrow)",
        );

      const node = root
        .append("g")
        .selectAll<SVGGElement, SimNode>("g")
        .data(nodes)
        .join("g")
        // .attr("class", (item) => {
        //   const isFn = (item as any).isFunction;
        //   const matchName =
        //     query && item.name.toLowerCase().includes(query.toLowerCase());
        //   const matchPath =
        //     query && item.path.toLowerCase().includes(query.toLowerCase());
        //   const match = matchName || matchPath;
        //   return `graph-node ${item.id === selectedId ? "selected" : ""} ${match ? "match" : ""} ${isFn ? "function" : ""}`;
        // })
        .attr("class", "graph-node")
        .on("click", (_, item) => select(item.id));
        
      node.append("circle").attr("r", 23);
      node
        .append("text")
        .attr("class", "node-symbol")
        .attr("text-anchor", "middle")
        .attr("dy", 5)
        .text((item) => (item.isClass ? "Cls" : item.isFunction ? "Fn" : "Py"));
      node
        .append("text")
        .attr("class", "node-name")
        .attr("text-anchor", "middle")
        .attr("y", 42)
        .text((item) => item.name);
      node
        .append("text")
        .attr("class", "node-path")
        .attr("text-anchor", "middle")
        .attr("y", 58)
        .text((item) => {
          if ((item as any).isFunction) {
            return item.path.split("/").pop() || item.path;
          }
          return item.path === item.name
            ? "root"
            : item.path.replace(`/${item.name}`, "");
        });

      const simulation = d3
        .forceSimulation(nodes)
        .force(
          "link",
          d3
            .forceLink<SimNode, SimLink>(links)
            .id((item) => item.id)
            .distance(viewMode === "file" ? 145 : 180)
            .strength(0),
        )
        .force(
          "charge",
          d3.forceManyBody().strength(viewMode === "file" ? -430 : -10),
        )
        .force("center", d3.forceCenter(width / 2, height / 2))
        .force("collision", d3.forceCollide(70))
        .on("tick", () => {
          link
            .attr("x1", (item) => (item.source as SimNode).x ?? 0)
            .attr("y1", (item) => (item.source as SimNode).y ?? 0)
            .attr("x2", (item) => (item.target as SimNode).x ?? 0)
            .attr("y2", (item) => (item.target as SimNode).y ?? 0);

          node.attr(
            "transform",
            (item) => `translate(${item.x ?? 0},${item.y ?? 0})`,
          );

          const classRects: {
            name: string;
            x: number;
            y: number;
            width: number;
            height: number;
          }[] = [];

          classBoxes.each(function ([name, items]) {
            const xs = items.map((n) => n.x ?? 0);
            const ys = items.map((n) => n.y ?? 0);

            const rect = {
              name,
              x: Math.min(...xs) - 100,
              y: Math.min(...ys) - 100,
              width: Math.max(Math.max(...xs) - Math.min(...xs) + 200, 260),
              height: Math.max(Math.max(...ys) - Math.min(...ys) + 200, 220),
            };

            classRects.push(rect);

            d3.select(this)
              .attr("x", rect.x)
              .attr("y", rect.y)
              .attr("width", rect.width)
              .attr("height", rect.height);
          });

          for (let i = 0; i < classRects.length; i++) {
            for (let j = i + 1; j < classRects.length; j++) {
              const a = classRects[i];
              const b = classRects[j];

              const overlapX =
                Math.min(a.x + a.width, b.x + b.width) - Math.max(a.x, b.x);

              const overlapY =
                Math.min(a.y + a.height, b.y + b.height) - Math.max(a.y, b.y);

              if (overlapX > 0 && overlapY > 0) {
                const pushX = overlapX / 2 + 20;
                const pushY = overlapY / 2 + 20;

                if (a.x < b.x) {
                  a.x -= pushX;
                  b.x += pushX;
                } else {
                  a.x += pushX;
                  b.x -= pushX;
                }

                if (a.y < b.y) {
                  a.y -= pushY;
                  b.y += pushY;
                } else {
                  a.y += pushY;
                  b.y -= pushY;
                }
              }
            }
          }

          classLabels.each(function ([name, items]) {
            const x = d3.mean(items, (n) => n.x ?? 0) ?? 0;
            const y = d3.min(items, (n) => n.y ?? 0) ?? 0;

            d3.select(this)
              .attr("x", x)
              .attr("y", y - 80)
              .attr("text-anchor", "middle");
          });

          inheritanceLines
            .attr("x1", (d) => {
              const box = classGroups.find(([name]) => name === d.source);

              if (!box) return 0;

              return d3.mean(box[1], (n) => n.x ?? 0) ?? 0;
            })
            .attr("y1", (d) => {
              const box = classGroups.find(([name]) => name === d.source);

              if (!box) return 0;

              return d3.mean(box[1], (n) => n.y ?? 0) ?? 0;
            })
            .attr("x2", (d) => {
              const box = classGroups.find(([name]) => name === d.target);

              if (!box) return 0;

              return d3.mean(box[1], (n) => n.x ?? 0) ?? 0;
            })
            .attr("y2", (d) => {
              const box = classGroups.find(([name]) => name === d.target);

              if (!box) return 0;

              return d3.mean(box[1], (n) => n.y ?? 0) ?? 0;
            });
        });

      node.call(
        d3
          .drag<SVGGElement, SimNode>()
          .on("start", (event, item) => {
            if (!event.active) {
              simulation.alphaTarget(0.25).restart();
            }

            item.fx = item.x;
            item.fy = item.y;
          })

          .on("drag", (event, item) => {
            item.fx = event.x;
            item.fy = event.y;
          })

          .on("end", (event, item) => {
            if (!event.active) {
              simulation.alphaTarget(0);
            }

            item.fx = null;
            item.fy = null;
          }),
      );

      fitRef.current = () => {
        const bounds = (root.node() as SVGGElement).getBBox();
        if (!bounds.width || !bounds.height) return;
        const currentWidth = element.clientWidth;
        const currentHeight = element.clientHeight;
        const scale = Math.min(
          1.25,
          0.85 /
            Math.max(
              bounds.width / currentWidth,
              bounds.height / currentHeight,
            ),
        );
        const x = currentWidth / 2 - scale * (bounds.x + bounds.width / 2);
        const y = currentHeight / 2 - scale * (bounds.y + bounds.height / 2);
        svg
          .transition()
          .duration(450)
          .call(zoom.transform, d3.zoomIdentity.translate(x, y).scale(scale));
      };
      const resizeObserver = new ResizeObserver(() => {
        const currentWidth = element.clientWidth;
        const currentHeight = element.clientHeight;
        simulation.force(
          "center",
          d3.forceCenter(currentWidth / 2, currentHeight / 2),
        );
        simulation.alpha(0.15).restart();
        window.setTimeout(() => fitRef.current(), 180);
      });
      resizeObserver.observe(element);
      const timer = window.setTimeout(() => fitRef.current(), 800);
      return () => {
        window.clearTimeout(timer);
        resizeObserver.disconnect();
        simulation.stop();
      };
    }, [analysis, select, viewMode]);

    return (
      <div className="graph-wrap">
        <svg ref={svgRef} aria-label="파일 의존성 그래프" />
        <div className="legend">
          <span>
            <i /> Import
          </span>
          <span>
            <i className="cycle-line" /> 순환 참조
          </span>
        </div>
      </div>
    );
  },
);
