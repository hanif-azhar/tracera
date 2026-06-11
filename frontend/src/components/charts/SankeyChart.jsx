import { useMemo } from "react";
import { sankey, sankeyLinkHorizontal } from "d3-sankey";

// D3 Sankey flow diagram: System → Stage → Material → CO2e.
// The backend supplies { nodes, links } in the shape this expects
// (lca_engine.build_sankey), mirroring the lca-visualizer flow structure.
const COLORS = ["#0891b2", "#0e7490", "#155e75", "#22d3ee", "#06b6d4", "#67e8f9", "#a5f3fc"];

export default function SankeyChart({ data, height = 340 }) {
  const width = 640;

  const graph = useMemo(() => {
    if (!data?.nodes?.length || !data?.links?.length) return null;
    try {
      const layout = sankey()
        .nodeWidth(14)
        .nodePadding(14)
        .extent([
          [1, 1],
          [width - 1, height - 6],
        ]);
      // d3-sankey mutates its input — clone first.
      return layout({
        nodes: data.nodes.map((d) => ({ ...d })),
        links: data.links.map((d) => ({ ...d })),
      });
    } catch (_) {
      return null;
    }
  }, [data, height]);

  if (!graph) {
    return (
      <p className="py-12 text-center text-sm text-muted-foreground">
        Add stages and calculate to see the material flow.
      </p>
    );
  }

  return (
    <div className="w-full overflow-x-auto">
      <svg width={width} height={height} className="mx-auto">
        <g>
          {graph.links.map((link, i) => (
            <path
              key={i}
              d={sankeyLinkHorizontal()(link)}
              fill="none"
              stroke={COLORS[link.source.index % COLORS.length]}
              strokeOpacity={0.35}
              strokeWidth={Math.max(1, link.width)}
            />
          ))}
        </g>
        <g>
          {graph.nodes.map((node, i) => (
            <g key={i}>
              <rect
                x={node.x0}
                y={node.y0}
                width={node.x1 - node.x0}
                height={Math.max(1, node.y1 - node.y0)}
                fill={COLORS[i % COLORS.length]}
                rx={2}
              />
              <text
                x={node.x0 < width / 2 ? node.x1 + 6 : node.x0 - 6}
                y={(node.y1 + node.y0) / 2}
                dy="0.35em"
                textAnchor={node.x0 < width / 2 ? "start" : "end"}
                className="fill-foreground text-[10px]"
              >
                {node.name}
              </text>
            </g>
          ))}
        </g>
      </svg>
    </div>
  );
}
