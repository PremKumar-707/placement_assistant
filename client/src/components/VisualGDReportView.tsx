import { useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Clock,
  Download,
  MessageSquareText,
  Quote,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
} from 'lucide-react';
import type { VisualGDEvaluation } from '../api/visualGd';
import { VisualGDBarChart, VisualGDRadarChart } from './VisualGDCharts';

interface VisualGDReportViewProps {
  evaluation: VisualGDEvaluation;
  onBack: () => void;
  backLabel?: string;
}

function formatDuration(sec: number): string {
  const s = Math.max(0, Math.round(sec));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return `${m}m ${String(r).padStart(2, '0')}s`;
}

function exportEvaluationPdf(ev: VisualGDEvaluation) {
  const win = window.open('', '_blank', 'width=900,height=720');
  if (!win) {
    window.print();
    return;
  }
  const esc = (s: string) =>
    String(s || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');

  const rubricRows = ev.rubric_breakdown
    .map(
      (r) => `
      <tr>
        <td><strong>${esc(r.category)}</strong></td>
        <td style="text-align:center;">${r.score !== null && r.score !== undefined ? r.score : '—'} / ${r.max_score}</td>
        <td>${esc(r.rationale)}</td>
      </tr>`
    )
    .join('');

  const quotesHtml = ev.evidence_quotes.length
    ? ev.evidence_quotes
        .map(
          (q) =>
            `<div class="quote"><strong>${esc(q.category)}</strong>: "${esc(q.quote)}"<div class="note">${esc(q.note)}</div></div>`
        )
        .join('')
    : '<p style="color:#64748b;">No verbatim transcript quotes recorded.</p>';

  win.document.write(`<!doctype html>
<html>
<head>
  <title>PlaceAI GD Report — ${esc(ev.participant_name)}</title>
  <style>
    body { font-family: Inter, system-ui, -apple-system, sans-serif; color: #0f172a; padding: 36px; line-height: 1.5; max-width: 820px; margin: 0 auto; }
    .header { border-bottom: 3px solid #4f46e5; padding-bottom: 16px; margin-bottom: 22px; display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; }
    h1 { font-size: 22px; margin: 0 0 4px; }
    .sub { color: #475569; font-size: 13px; }
    .score-box { background: #eef2ff; border: 1px solid #c7d2fe; border-radius: 12px; padding: 12px 20px; text-align: center; }
    .score-num { font-size: 32px; font-weight: 800; color: #4f46e5; line-height: 1; }
    .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 18px 0; }
    .stat { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 10px; }
    .stat-l { font-size: 11px; color: #64748b; text-transform: uppercase; font-weight: 600; }
    .stat-v { font-size: 17px; font-weight: 700; margin-top: 2px; }
    table { width: 100%; border-collapse: collapse; margin: 14px 0 20px; font-size: 13px; }
    th, td { border: 1px solid #cbd5e1; padding: 8px 10px; text-align: left; }
    th { background: #f1f5f9; }
    h2 { font-size: 15px; margin: 20px 0 8px; color: #1e293b; border-left: 4px solid #4f46e5; padding-left: 9px; }
    ul { margin: 6px 0 12px; padding-left: 20px; font-size: 13px; }
    .quote { background: #f8fafc; border-left: 3px solid #6366f1; padding: 9px 12px; margin-bottom: 8px; font-size: 13px; }
    .note { color: #64748b; font-size: 12px; margin-top: 3px; }
    .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    .footer { margin-top: 28px; padding-top: 12px; border-top: 1px solid #e2e8f0; font-size: 11px; color: #64748b; }
    @media print { body { padding: 12px; } }
  </style>
</head>
<body>
  <div class="header">
    <div>
      <h1>AI Group Discussion Performance Report</h1>
      <div class="sub"><strong>${esc(ev.participant_name)}</strong> • Mode: ${ev.mode === 'ai_virtual' ? 'AI Virtual GD' : 'Real Human Video GD'}</div>
      <div class="sub">Topic: ${esc(ev.topic_title)}</div>
    </div>
    <div class="score-box">
      <div class="score-num">${ev.has_speech_data && ev.overall_score !== null ? ev.overall_score : 'N/A'}</div>
      <div style="font-size:11px;font-weight:600;color:#312e81;">OUT OF 100</div>
    </div>
  </div>
  <p style="font-size:13.5px;color:#334155;">${esc(ev.summary)}</p>
  <div class="grid">
    <div class="stat"><div class="stat-l">Speaking Time</div><div class="stat-v">${formatDuration(ev.speaking_duration_seconds)}</div></div>
    <div class="stat"><div class="stat-l">Contributions</div><div class="stat-v">${ev.contribution_count}</div></div>
    <div class="stat"><div class="stat-l">Word Count</div><div class="stat-v">${ev.word_count}</div></div>
    <div class="stat"><div class="stat-l">Avg Relevance</div><div class="stat-v">${ev.avg_relevance_score !== null && ev.avg_relevance_score !== undefined ? ev.avg_relevance_score + '%' : '—'}</div></div>
  </div>
  <h2>Transparent 100-Mark Evaluation Rubric</h2>
  <table>
    <thead><tr><th>Criterion</th><th style="width:95px;text-align:center;">Score</th><th>Evidence & Rationale</th></tr></thead>
    <tbody>${rubricRows}</tbody>
  </table>
  <div class="cols">
    <div>
      <h2>Strengths</h2>
      <ul>${ev.strengths.map((s) => `<li>${esc(s)}</li>`).join('') || '<li>None recorded</li>'}</ul>
    </div>
    <div>
      <h2>Areas to Improve</h2>
      <ul>${ev.weaknesses.map((w) => `<li>${esc(w)}</li>`).join('') || '<li>None recorded</li>'}</ul>
    </div>
  </div>
  <h2>Communication Feedback</h2>
  <p style="font-size:13px;color:#334155;">${esc(ev.communication_feedback)}</p>
  <h2>Actionable Suggestions & Recommendations</h2>
  <ul>${[...ev.improvement_suggestions, ...ev.recommendations].map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
  <h2>Supporting Transcript Evidence</h2>
  ${quotesHtml}
  <div class="footer">
    Generated by PlaceAI Visual GD Studio. Evaluation strictly analyzes spoken transcript content, pacing, reasoning, participation, and listening cues. Facial appearance, personality, and intelligence are never scored.
  </div>
  <script>window.onload = function() { window.print(); };</script>
</body>
</html>`);
  win.document.close();
}

export default function VisualGDReportView({
  evaluation,
  onBack,
  backLabel = 'Back',
}: VisualGDReportViewProps) {
  const [showRubric, setShowRubric] = useState(true);

  const metrics = [
    { label: 'Communication', value: evaluation.communication ?? 0, max: 20 },
    { label: 'Content', value: evaluation.content_quality ?? 0, max: 20 },
    { label: 'Fluency', value: evaluation.fluency ?? 0, max: 20 },
    { label: 'Logical', value: evaluation.logical_thinking ?? 0, max: 15 },
    { label: 'Participation', value: evaluation.team_participation ?? 0, max: 15 },
    { label: 'Listening', value: evaluation.listening_skills ?? 0, max: 10 },
  ];

  return (
    <div className="vgd-animate" style={{ display: 'grid', gap: 18 }}>
      <div className="vgd-row-between" style={{ flexWrap: 'wrap', gap: 10 }}>
        <button type="button" className="vgd-btn vgd-btn-ghost" onClick={onBack}>
          <ArrowLeft size={16} /> {backLabel}
        </button>
        <button
          type="button"
          className="vgd-btn vgd-btn-primary"
          onClick={() => exportEvaluationPdf(evaluation)}
        >
          <Download size={15} /> Download PDF Report
        </button>
      </div>

      {/* Header Score Banner */}
      <section className="vgd-report-hero">
        <div style={{ flex: 1, minWidth: 260 }}>
          <div className="vgd-chip-group" style={{ marginBottom: 10 }}>
            <span className="vgd-pill vgd-pill-mod">
              {evaluation.mode === 'ai_virtual' ? 'AI Virtual GD' : 'Real Human Video GD'}
            </span>
            <span className="vgd-pill">
              <ShieldCheck size={12} /> Transcript-Only Fair Rubric
            </span>
          </div>
          <h2>{evaluation.participant_name} — Performance Report</h2>
          <p className="vgd-muted" style={{ marginTop: 4 }}>
            Topic: <strong style={{ color: '#e2e8f0' }}>{evaluation.topic_title}</strong>
          </p>
          <p style={{ marginTop: 10, color: '#cbd5e1', fontSize: '0.92rem', maxWidth: 650 }}>
            {evaluation.summary}
          </p>
        </div>

        <div className="vgd-score-circle">
          {evaluation.has_speech_data && evaluation.overall_score !== null && evaluation.overall_score !== undefined ? (
            <>
              <strong>{evaluation.overall_score}</strong>
              <span>/ 100</span>
            </>
          ) : (
            <>
              <strong style={{ fontSize: '1.35rem' }}>N/A</strong>
              <span>No Speech</span>
            </>
          )}
        </div>
      </section>

      {!evaluation.has_speech_data && (
        <div className="vgd-alert-warn">
          <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <strong>Scores Withheld — Insufficient Speech Data</strong>
            <div style={{ fontSize: '0.86rem', marginTop: 2 }}>
              PlaceAI never fabricates scores when spoken transcript data is missing and never judges personality, intelligence, or confidence from camera appearance.
            </div>
          </div>
        </div>
      )}

      {/* Participation KPIs */}
      <div className="vgd-kpi-grid">
        <div className="vgd-kpi-card">
          <span className="vgd-kpi-label"><Clock size={13} /> Speaking Duration</span>
          <strong className="vgd-kpi-val">{formatDuration(evaluation.speaking_duration_seconds)}</strong>
        </div>
        <div className="vgd-kpi-card">
          <span className="vgd-kpi-label"><MessageSquareText size={13} /> Contributions</span>
          <strong className="vgd-kpi-val">{evaluation.contribution_count}</strong>
        </div>
        <div className="vgd-kpi-card">
          <span className="vgd-kpi-label"><Sparkles size={13} /> Spoken Words</span>
          <strong className="vgd-kpi-val">{evaluation.word_count}</strong>
        </div>
        <div className="vgd-kpi-card">
          <span className="vgd-kpi-label"><Target size={13} /> Avg Relevance</span>
          <strong className="vgd-kpi-val">
            {evaluation.avg_relevance_score !== null && evaluation.avg_relevance_score !== undefined
              ? `${evaluation.avg_relevance_score}%`
              : '—'}
          </strong>
        </div>
      </div>

      {/* Radar + Bar Charts */}
      {evaluation.has_speech_data && (
        <div className="vgd-two-col">
          <div className="vgd-panel">
            <h3 className="vgd-panel-title">
              <TrendingUp size={17} color="#818cf8" /> 6-Dimension Radar Profile
            </h3>
            <div style={{ display: 'flex', justifyContent: 'center' }}>
              <VisualGDRadarChart metrics={metrics} />
            </div>
          </div>

          <div className="vgd-panel">
            <h3 className="vgd-panel-title">
              <Target size={17} color="#34d399" /> Category-Wise Scores (100 Marks)
            </h3>
            <VisualGDBarChart metrics={metrics} />
            <div className="vgd-sub-stats">
              <span>Relevant turns: <strong>{evaluation.relevant_contributions}/{evaluation.contribution_count}</strong></span>
              <span>Repeated arguments: <strong>{evaluation.repeated_arguments}</strong></span>
            </div>
          </div>
        </div>
      )}

      {/* Strengths / Weaknesses */}
      <div className="vgd-two-col">
        <div className="vgd-panel">
          <h3 className="vgd-panel-title" style={{ color: '#34d399' }}>
            <CheckCircle2 size={17} /> Strengths
          </h3>
          {evaluation.strengths.length === 0 ? (
            <p className="vgd-muted">Speak in the discussion to capture measurable strengths.</p>
          ) : (
            <ul className="vgd-bullet-list">
              {evaluation.strengths.map((s, idx) => (
                <li key={idx}>{s}</li>
              ))}
            </ul>
          )}
        </div>

        <div className="vgd-panel">
          <h3 className="vgd-panel-title" style={{ color: '#fbbf24' }}>
            <AlertTriangle size={17} /> Weaknesses &amp; Growth Areas
          </h3>
          <ul className="vgd-bullet-list">
            {evaluation.weaknesses.map((w, idx) => (
              <li key={idx}>{w}</li>
            ))}
          </ul>
        </div>
      </div>

      {/* Communication Feedback + Suggestions */}
      <div className="vgd-two-col">
        <div className="vgd-panel">
          <h3 className="vgd-panel-title">Communication Feedback</h3>
          <p style={{ color: '#cbd5e1', fontSize: '0.9rem', lineHeight: 1.65 }}>
            {evaluation.communication_feedback}
          </p>
          <h4 className="vgd-mini-head">Personalized Recommendations</h4>
          <ul className="vgd-bullet-list">
            {evaluation.recommendations.map((r, i) => (
              <li key={i}>{r}</li>
            ))}
          </ul>
        </div>

        <div className="vgd-panel">
          <h3 className="vgd-panel-title">Improvement Suggestions</h3>
          <ul className="vgd-bullet-list">
            {evaluation.improvement_suggestions.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ul>
        </div>
      </div>

      {/* Supporting Evidence Quotes */}
      {evaluation.evidence_quotes.length > 0 && (
        <div className="vgd-panel">
          <h3 className="vgd-panel-title">
            <Quote size={17} color="#a78bfa" /> Transcript Evidence Supporting This Feedback
          </h3>
          <div style={{ display: 'grid', gap: 10 }}>
            {evaluation.evidence_quotes.map((q, i) => (
              <div key={i} className="vgd-quote-card">
                <div className="vgd-quote-cat">{q.category}</div>
                <p className="vgd-quote-text">&ldquo;{q.quote}&rdquo;</p>
                <div className="vgd-muted" style={{ fontSize: '0.8rem' }}>{q.note}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Transparent Rubric Breakdown */}
      <div className="vgd-panel">
        <button
          type="button"
          className="vgd-accordion-head"
          onClick={() => setShowRubric((v) => !v)}
        >
          <span className="vgd-panel-title" style={{ margin: 0 }}>
            <ShieldCheck size={17} color="#60a5fa" /> Transparent Evaluation Rubric (100 Marks)
          </span>
          {showRubric ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
        </button>
        {showRubric && (
          <div style={{ display: 'grid', gap: 8, marginTop: 12 }}>
            {evaluation.rubric_breakdown.map((item) => (
              <div key={item.category} className="vgd-rubric-row">
                <div>
                  <strong>{item.category}</strong>
                  <div className="vgd-muted" style={{ fontSize: '0.82rem', marginTop: 2 }}>
                    {item.rationale}
                  </div>
                </div>
                <span className="vgd-rubric-score">
                  {item.score !== null && item.score !== undefined ? item.score : '—'} / {item.max_score}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
