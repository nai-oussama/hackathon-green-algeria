import { PolarAngleAxis, PolarGrid, PolarRadiusAxis, Radar, RadarChart, ResponsiveContainer, Tooltip } from "recharts";
import { palette } from "../lib/colors";

/** Radar of the three scores (A, and B in compare mode). Loaded on demand to keep Recharts out of the first download. */
export default function ScoreRadar({ data, showB }) {
  return (
    <ResponsiveContainer width="100%" height="100%">
      <RadarChart data={data} outerRadius="70%" margin={{ top: 10, right: 30, bottom: 10, left: 30 }}>
        <PolarGrid stroke={palette.track} />
        <PolarAngleAxis dataKey="metric" tick={{ fill: palette.textSecondary, fontSize: 11, fontWeight: 600 }} />
        <PolarRadiusAxis angle={90} domain={[0, 100]} tick={false} axisLine={false} />
        {/* Single site: dark outline + gold fill. Compare: A gold, B green (same colours as the map pins and the legend). */}
        <Radar name="A" dataKey="A" stroke={showB ? palette.sun : palette.primary} fill={palette.sun} fillOpacity={showB ? 0.3 : 0.4} strokeWidth={showB ? 2.5 : 2} />
        {showB && <Radar name="B" dataKey="B" stroke={palette.secondary} fill={palette.secondary} fillOpacity={0.3} strokeWidth={2.5} />}
        <Tooltip
          contentStyle={{
            background: palette.surface,
            border: `1px solid ${palette.track}`,
            borderRadius: 12,
            fontSize: 12,
            color: palette.textPrimary,
          }}
          labelStyle={{ color: palette.textSecondary, marginBottom: 4, fontWeight: 600 }}
          itemStyle={{ padding: 0 }}
          formatter={(v, name) => [`${v}%`, name]}
        />
      </RadarChart>
    </ResponsiveContainer>
  );
}
