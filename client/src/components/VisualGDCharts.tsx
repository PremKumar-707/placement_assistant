interface RadarMetric {
  label: string;
  value: number;
  max: number;
}

export function VisualGDRadarChart({ metrics }: { metrics: RadarMetric[] }) {
  const size = 280;
  const cx = size / 2;
  const cy = size / 2;
  const radius = 92;
  const levels = [0.25, 0.5, 0.75, 1];
  const n = metrics.length;

  function point(index: number, ratio: number): [number, number] {
    const angle = (Math.PI * 2 * index) / n - Math.PI / 2;
    return [cx + Math.cos(angle) * radius * ratio, cy + Math.sin(angle) * radius * ratio];
  }

  const dataPoints = metrics.map((m, i) => point(i, m.max > 0 ? Math.min(1, m.value / m.max) : 0));
  const dataPath = dataPoints.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ') + ' Z';

  return (
    <svg viewBox={`0 0 ${size} ${size}`} className="vgd-svg-chart" role="img" aria-label="GD Performance Radar Chart">
      {levels.map((lv) => {
        const pts = metrics.map((_, i) => point(i, lv));
        const d = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ') + ' Z';
        return <path key={lv} d={d} fill="none" stroke="rgba(148,163,184,0.22)" strokeWidth="1" />;
      })}
      {metrics.map((_, i) => {
        const [x, y] = point(i, 1);
        return <line key={i} x1={cx} y1={cy} x2={x} y2={y} stroke="rgba(148,163,184,0.22)" strokeWidth="1" />;
      })}

      <path d={dataPath} fill="rgba(99,102,241,0.28)" stroke="#818cf8" strokeWidth="2.4" />
      {dataPoints.map(([x, y], i) => (
        <circle key={i} cx={x} cy={y} r="4.2" fill="#a5b4fc" stroke="#0f172a" strokeWidth="1.5" />
      ))}

      {metrics.map((m, i) => {
        const [lx, ly] = point(i, 1.24);
        const pct = m.max > 0 ? Math.round((m.value / m.max) * 100) : 0;
        return (
          <text
            key={m.label}
            x={lx}
            y={ly}
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#cbd5e1"
            fontSize="10.5"
            fontWeight="600"
          >
            <tspan x={lx} dy="-5">{m.label}</tspan>
            <tspan x={lx} dy="13" fill="#818cf8" fontSize="9.5">{pct}%</tspan>
          </text>
        );
      })}
    </svg>
  );
}

export function VisualGDBarChart({ metrics }: { metrics: RadarMetric[] }) {
  return (
    <div className="vgd-bar-chart">
      {metrics.map((m) => {
        const pct = m.max > 0 ? Math.min(100, Math.round((m.value / m.max) * 100)) : 0;
        const color = pct >= 78 ? '#10b981' : pct >= 58 ? '#6366f1' : '#f59e0b';
        return (
          <div key={m.label} className="vgd-bar-row">
            <div className="vgd-bar-meta">
              <span className="vgd-bar-label">{m.label}</span>
              <span className="vgd-bar-val">
                {m.value} <span className="vgd-bar-max">/ {m.max}</span>
              </span>
            </div>
            <div className="vgd-bar-track">
              <div className="vgd-bar-fill" style={{ width: `${pct}%`, background: color }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}

export function VisualGDTrendChart({
  points,
}: {
  points: { id: number; label: string; score: number; date: string }[];
}) {
  if (points.length === 0) {
    return (
      <div className="vgd-empty-box" style={{ padding: '28px 16px' }}>
        Complete 2+ evaluated sessions to unlock your score progression trend.
      </div>
    );
  }
  return (
    <div className="vgd-trend-bars">
      {points.map((pt) => {
        const h = Math.max(12, Math.min(100, pt.score));
        const color = pt.score >= 78 ? '#10b981' : pt.score >= 58 ? '#6366f1' : '#f59e0b';
        return (
          <div key={pt.id} className="vgd-trend-col" title={`${pt.label}: ${pt.score}/100`}>
            <span className="vgd-trend-score">{pt.score}</span>
            <div className="vgd-trend-bar-wrap">
              <div className="vgd-trend-bar" style={{ height: `${h}%`, background: color }} />
            </div>
            <span className="vgd-trend-date">{pt.date || pt.label.slice(0, 6)}</span>
          </div>
        );
      })}
    </div>
  );
}
