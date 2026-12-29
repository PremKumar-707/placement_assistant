import { useEffect, useMemo, useState } from 'react';
import {
  ArrowRight,
  BookOpen,
  BookOpenCheck,
  Calculator,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Lightbulb,
  RefreshCw,
  RotateCcw,
  Search,
  Trophy,
} from 'lucide-react';
import { fetchSyllabusOverview } from '../api/syllabus';
import type { SyllabusOverview, SyllabusTopicSummary } from '../api/syllabus';
import SyllabusMockTest from './SyllabusMockTest';
import SyllabusTopicView from './SyllabusTopicView';

type ModuleView = 'syllabus' | 'topic' | 'mock';

const CATEGORY_STYLES: Record<
  string,
  { color: string; soft: string; ring: string; icon: typeof Calculator }
> = {
  'Quantitative Aptitude': {
    color: '#4f46e5',
    soft: '#eef2ff',
    ring: 'rgba(79, 70, 229, 0.14)',
    icon: Calculator,
  },
  'Logical Reasoning': {
    color: '#059669',
    soft: '#ecfdf5',
    ring: 'rgba(5, 150, 105, 0.14)',
    icon: Lightbulb,
  },
  'Verbal Ability': {
    color: '#7c3aed',
    soft: '#f5f3ff',
    ring: 'rgba(124, 58, 237, 0.14)',
    icon: BookOpenCheck,
  },
};

function diffBadge(level: string): string {
  if (level === 'Easy') return 'badge badge-easy';
  if (level === 'Hard') return 'badge badge-hard';
  return 'badge badge-medium';
}

export default function AptitudeSyllabusModule() {
  const [view, setView] = useState<ModuleView>('syllabus');
  const [selectedSlug, setSelectedSlug] = useState<string | null>(null);
  const [overview, setOverview] = useState<SyllabusOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Search & filter state
  const [search, setSearch] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [statusFilter, setStatusFilter] = useState('all');
  const [difficultyFilter, setDifficultyFilter] = useState('All');

  async function loadOverview(silent = false) {
    if (!silent) setLoading(true);
    setError('');
    try {
      const data = await fetchSyllabusOverview();
      setOverview(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load aptitude syllabus.');
    } finally {
      if (!silent) setLoading(false);
    }
  }

  useEffect(() => {
    loadOverview();
  }, []);

  const allTopics = useMemo<SyllabusTopicSummary[]>(() => {
    if (!overview) return [];
    return overview.categories.flatMap((c) => c.topics);
  }, [overview]);

  const filteredCategories = useMemo(() => {
    if (!overview) return [];
    const term = search.trim().toLowerCase();

    return overview.categories
      .filter((cat) => selectedCategory === 'All' || cat.name === selectedCategory)
      .map((cat) => {
        const topics = cat.topics.filter((t) => {
          if (statusFilter !== 'all' && t.status !== statusFilter) return false;
          if (difficultyFilter !== 'All' && t.difficulty_level !== difficultyFilter) return false;
          if (term) {
            const haystack = [
              t.title,
              t.description,
              t.category,
              ...t.key_concepts,
            ]
              .join(' ')
              .toLowerCase();
            if (!haystack.includes(term)) return false;
          }
          return true;
        });
        return { ...cat, filteredTopics: topics };
      })
      .filter((cat) => cat.filteredTopics.length > 0);
  }, [overview, search, selectedCategory, statusFilter, difficultyFilter]);

  const totalMatches = filteredCategories.reduce((sum, c) => sum + c.filteredTopics.length, 0);
  const hasFilters =
    search.trim() !== '' ||
    selectedCategory !== 'All' ||
    statusFilter !== 'all' ||
    difficultyFilter !== 'All';

  function resetFilters() {
    setSearch('');
    setSelectedCategory('All');
    setStatusFilter('all');
    setDifficultyFilter('All');
  }

  function openTopic(slug: string) {
    setSelectedSlug(slug);
    setView('topic');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  if (loading && !overview) {
    return (
      <div className="empty-state">
        <div className="spinner-dark" style={{ margin: '0 auto 12px' }} />
        Loading Aptitude Study Syllabus...
      </div>
    );
  }

  if (error && !overview) {
    return (
      <div className="card">
        <div className="alert alert-error">{error}</div>
        <button type="button" className="btn btn-secondary" onClick={() => loadOverview()}>
          <RefreshCw size={15} /> Retry
        </button>
      </div>
    );
  }

  return (
    <div>
      {/* Header */}
      <div className="page-header">
        <div>
          <h1>Aptitude Study Syllabus</h1>
          <p>
            Structured notes, formulas, topic-wise MCQs, progress tracking, and timed mock tests across all 26 core topics.
          </p>
        </div>

        <div className="tab-bar">
          <button
            type="button"
            className={`tab-btn ${view === 'syllabus' || view === 'topic' ? 'active' : ''}`}
            onClick={() => setView('syllabus')}
          >
            <BookOpen size={14} style={{ verticalAlign: '-2px', marginRight: 6 }} />
            Syllabus
          </button>
          <button
            type="button"
            className={`tab-btn ${view === 'mock' ? 'active' : ''}`}
            onClick={() => setView('mock')}
          >
            <ClipboardCheck size={14} style={{ verticalAlign: '-2px', marginRight: 6 }} />
            Mock Tests
          </button>
        </div>
      </div>

      {view === 'topic' && selectedSlug ? (
        <SyllabusTopicView
          slug={selectedSlug}
          allTopics={allTopics}
          onBack={() => setView('syllabus')}
          onNavigateTopic={openTopic}
          onProgressChanged={() => loadOverview(true)}
        />
      ) : view === 'mock' ? (
        <SyllabusMockTest
          onOpenTopic={openTopic}
          onProgressChanged={() => loadOverview(true)}
        />
      ) : (
        overview && (
          <div className="syl-animate">
            {/* Hero Progress Banner */}
            <section className="syl-hero">
              <div className="syl-hero-top">
                <div>
                  <h2>Your Aptitude Preparation Roadmap</h2>
                  <p>
                    Master Quantitative Aptitude, Logical Reasoning, and Verbal Ability topic by topic. Mark each topic completed as you finish its study guide and MCQs.
                  </p>
                </div>
                <button
                  type="button"
                  className="btn"
                  style={{
                    background: '#fff',
                    color: '#312e81',
                    fontWeight: 700,
                  }}
                  onClick={() => setView('mock')}
                >
                  <Trophy size={16} /> Take Mock Test
                </button>
              </div>

              <div className="syl-hero-stats">
                <div className="syl-hero-stat">
                  <div className="syl-hero-stat-label">Topics Completed</div>
                  <div className="syl-hero-stat-val">
                    {overview.stats.completed_topics}
                    <span style={{ fontSize: '0.9rem', fontWeight: 600, opacity: 0.72 }}>
                      /{overview.stats.total_topics}
                    </span>
                  </div>
                </div>
                <div className="syl-hero-stat">
                  <div className="syl-hero-stat-label">MCQ Accuracy</div>
                  <div className="syl-hero-stat-val">{overview.stats.mcq_accuracy}%</div>
                </div>
                <div className="syl-hero-stat">
                  <div className="syl-hero-stat-label">MCQs Practiced</div>
                  <div className="syl-hero-stat-val">{overview.stats.mcqs_attempted}</div>
                </div>
                <div className="syl-hero-stat">
                  <div className="syl-hero-stat-label">Avg Mock Score</div>
                  <div className="syl-hero-stat-val">
                    {overview.stats.mock_tests_taken > 0
                      ? `${overview.stats.avg_mock_score}%`
                      : '—'}
                  </div>
                </div>
              </div>

              <div className="syl-hero-progress">
                <div className="flex-between text-sm" style={{ color: '#e0e7ff', fontWeight: 600 }}>
                  <span>Overall Syllabus Progress</span>
                  <span>{overview.stats.completion_percent}% Complete</span>
                </div>
                <div className="syl-hero-track">
                  <div
                    className="syl-hero-fill"
                    style={{ width: `${overview.stats.completion_percent}%` }}
                  />
                </div>
              </div>
            </section>

            {/* 3 Attractive Category Cards */}
            <div className="grid-3 mb-3">
              {overview.categories.map((cat) => {
                const style = CATEGORY_STYLES[cat.name] || CATEGORY_STYLES['Quantitative Aptitude'];
                const Icon = style.icon;
                const isSelected = selectedCategory === cat.name;
                return (
                  <div
                    key={cat.name}
                    className={`syl-cat-card ${isSelected ? 'selected' : ''}`}
                    style={
                      {
                        '--cat-color': style.color,
                        '--cat-soft': style.soft,
                        '--cat-ring': style.ring,
                      } as React.CSSProperties
                    }
                    role="button"
                    tabIndex={0}
                    onClick={() =>
                      setSelectedCategory((prev) => (prev === cat.name ? 'All' : cat.name))
                    }
                    onKeyDown={(e) =>
                      e.key === 'Enter' &&
                      setSelectedCategory((prev) => (prev === cat.name ? 'All' : cat.name))
                    }
                  >
                    <div className="flex-between">
                      <span className="syl-cat-icon">
                        <Icon size={22} />
                      </span>
                      <span className="badge badge-neutral">
                        {cat.completed_topics}/{cat.total_topics} done
                      </span>
                    </div>

                    <div>
                      <div className="syl-cat-title">{cat.name}</div>
                      <p className="text-muted text-sm mt-1">{cat.description}</p>
                    </div>

                    <div>
                      <div className="flex-between text-sm mb-2">
                        <span style={{ fontWeight: 700, color: style.color }}>
                          {cat.progress_percent}% completed
                        </span>
                        <span className="text-muted">
                          {cat.mcqs_attempted > 0 ? `${cat.accuracy}% acc` : `${cat.total_questions} MCQs`}
                        </span>
                      </div>
                      <div className="progress-track">
                        <div
                          className="progress-fill"
                          style={{
                            width: `${cat.progress_percent}%`,
                            background: style.color,
                          }}
                        />
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Search & Filter Toolbar */}
            <div className="syl-filter-bar">
              <div className="syl-search-wrap">
                <Search size={16} className="syl-search-icon" />
                <input
                  type="text"
                  className="syl-search-input"
                  placeholder="Search topics, concepts, or formulas (e.g. Probability, Syllogism)..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>

              <select
                className="select"
                style={{ width: 'auto', minWidth: 165 }}
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                aria-label="Filter by category"
              >
                <option value="All">All Categories</option>
                {overview.categories.map((c) => (
                  <option key={c.name} value={c.name}>
                    {c.name}
                  </option>
                ))}
              </select>

              <select
                className="select"
                style={{ width: 'auto', minWidth: 140 }}
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                aria-label="Filter by completion status"
              >
                <option value="all">All Status</option>
                <option value="completed">Completed</option>
                <option value="in_progress">In Progress</option>
                <option value="not_started">Not Started</option>
              </select>

              <select
                className="select"
                style={{ width: 'auto', minWidth: 130 }}
                value={difficultyFilter}
                onChange={(e) => setDifficultyFilter(e.target.value)}
                aria-label="Filter by difficulty"
              >
                <option value="All">All Levels</option>
                <option value="Easy">Easy</option>
                <option value="Medium">Medium</option>
                <option value="Hard">Hard</option>
              </select>

              {hasFilters && (
                <button type="button" className="btn btn-ghost btn-sm" onClick={resetFilters}>
                  <RotateCcw size={14} /> Reset
                </button>
              )}
            </div>

            {hasFilters && (
              <div className="text-muted text-sm mb-2">
                Showing <strong>{totalMatches}</strong> matching topic{totalMatches === 1 ? '' : 's'}
              </div>
            )}

            {/* Category-wise Topic Grids */}
            {filteredCategories.length === 0 ? (
              <div className="card empty-state">
                <p>No syllabus topics match your current search and filter criteria.</p>
                <button type="button" className="btn btn-secondary btn-sm mt-2" onClick={resetFilters}>
                  Clear Filters
                </button>
              </div>
            ) : (
              filteredCategories.map((cat) => {
                const style = CATEGORY_STYLES[cat.name] || CATEGORY_STYLES['Quantitative Aptitude'];
                const Icon = style.icon;
                return (
                  <section key={cat.name}>
                    <div className="syl-section-header">
                      <h3>
                        <span
                          style={{
                            width: 30,
                            height: 30,
                            borderRadius: 8,
                            background: style.soft,
                            color: style.color,
                            display: 'inline-flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                          }}
                        >
                          <Icon size={16} />
                        </span>
                        {cat.name}
                      </h3>
                      <span className="text-muted text-sm">
                        {cat.completed_topics} of {cat.total_topics} completed
                      </span>
                    </div>

                    <div className="syl-topic-grid">
                      {cat.filteredTopics.map((topic) => (
                        <button
                          key={topic.slug}
                          type="button"
                          className={`syl-topic-card ${topic.is_completed ? 'completed' : ''}`}
                          onClick={() => openTopic(topic.slug)}
                        >
                          <div className="flex-between" style={{ width: '100%' }}>
                            <span className={diffBadge(topic.difficulty_level)}>
                              {topic.difficulty_level}
                            </span>
                            {topic.is_completed ? (
                              <span className="badge badge-success">
                                <CheckCircle2 size={12} /> Completed
                              </span>
                            ) : topic.status === 'in_progress' ? (
                              <span className="badge badge-primary">In Progress</span>
                            ) : (
                              <span className="badge badge-neutral">Not Started</span>
                            )}
                          </div>

                          <div className="syl-topic-title">{topic.title}</div>
                          <div className="syl-topic-desc">{topic.description}</div>

                          <div style={{ width: '100%', marginTop: 2 }}>
                            <div className="progress-track" style={{ height: 6 }}>
                              <div
                                className="progress-fill"
                                style={{
                                  width: topic.is_completed
                                    ? '100%'
                                    : topic.mcqs_attempted > 0
                                    ? `${Math.max(15, Math.min(95, topic.accuracy))}%`
                                    : '0%',
                                  background: topic.is_completed ? 'var(--success)' : style.color,
                                }}
                              />
                            </div>
                          </div>

                          <div className="syl-topic-meta" style={{ width: '100%' }}>
                            <span className="flex-row" style={{ gap: 10 }}>
                              <span className="flex-row" style={{ gap: 4 }}>
                                <Clock size={12} /> {topic.estimated_minutes}m
                              </span>
                              <span>{topic.question_count} MCQs</span>
                              {topic.mcqs_attempted > 0 && (
                                <span style={{ fontWeight: 600, color: style.color }}>
                                  {topic.accuracy}% acc
                                </span>
                              )}
                            </span>
                            <span
                              style={{
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: 3,
                                color: style.color,
                                fontWeight: 700,
                              }}
                            >
                              Study <ArrowRight size={13} />
                            </span>
                          </div>
                        </button>
                      ))}
                    </div>
                  </section>
                );
              })
            )}
          </div>
        )
      )}
    </div>
  );
}
