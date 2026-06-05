import { useEffect, useState } from 'react'
import { api } from '../api'
import type { CardState, DKTStatus, TrainOut } from '../types'
import './Dashboard.css'

function stateTag(state: string) {
  const cls =
    state === 'new' ? 'tag tag-new'
    : state === 'learning' || state === 'relearning' ? 'tag tag-learning'
    : 'tag tag-review'
  return <span className={cls}>{state}</span>
}

function stabilityBar(stability: number | null) {
  if (stability === null) return <span className="db-bar-empty">—</span>
  const pct = Math.min(100, (stability / 30) * 100)
  return (
    <div className="db-bar-wrap" title={`${stability.toFixed(1)} days`}>
      <div className="db-bar" style={{ width: `${pct}%` }} />
      <span className="db-bar-label">{stability.toFixed(1)}d</span>
    </div>
  )
}

function formatDue(due: string | null) {
  if (!due) return <span className="muted">—</span>
  const d = new Date(due)
  const now = new Date()
  const diffMs = d.getTime() - now.getTime()
  const diffH = diffMs / 3_600_000
  if (diffH < 0) return <span className="overdue">overdue</span>
  if (diffH < 24) return <span className="due-soon">{diffH.toFixed(1)}h</span>
  return <span className="muted">{Math.ceil(diffH / 24)}d</span>
}

export default function Dashboard() {
  const [states, setStates] = useState<CardState[]>([])
  const [dkt, setDkt] = useState<DKTStatus | null>(null)
  const [training, setTraining] = useState(false)
  const [trainResult, setTrainResult] = useState<TrainOut | null>(null)
  const [loading, setLoading] = useState(true)
  const [sortKey, setSortKey] = useState<'state' | 'stability' | 'due' | 'reps'>('due')

  const refresh = async () => {
    setLoading(true)
    try {
      const [{ states: s }, d] = await Promise.all([api.getState(), api.getDKTStatus()])
      setStates(s)
      setDkt(d)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { void refresh() }, [])

  const handleTrain = async () => {
    setTraining(true)
    setTrainResult(null)
    try {
      const result = await api.train()
      setTrainResult(result)
      await refresh()
    } finally {
      setTraining(false)
    }
  }

  const sorted = [...states].sort((a, b) => {
    if (sortKey === 'stability') return (b.stability ?? -1) - (a.stability ?? -1)
    if (sortKey === 'reps') return b.reps - a.reps
    if (sortKey === 'due') {
      if (!a.due && !b.due) return 0
      if (!a.due) return 1
      if (!b.due) return -1
      return new Date(a.due).getTime() - new Date(b.due).getTime()
    }
    // state: overdue/learning first
    const order = { relearning: 0, learning: 1, new: 2, review: 3 }
    return (order[a.state as keyof typeof order] ?? 9) - (order[b.state as keyof typeof order] ?? 9)
  })

  const totalAnswered = dkt?.n_interactions ?? 0
  const gateTarget = dkt?.dkt_min_interactions ?? 300
  const gateProgress = Math.min(100, (totalAnswered / gateTarget) * 100)

  return (
    <div className="db-wrap">
      {/* DKT Status */}
      <section className="db-section">
        <h2 className="db-heading">DKT Status</h2>
        {loading ? <div className="muted">Loading…</div> : dkt && (
          <div className="db-dkt">
            <div className="db-dkt-row">
              <span className="db-dkt-label">Active</span>
              <span className={dkt.dkt_active ? 'chip-green' : 'chip-muted'}>
                {dkt.dkt_active ? 'yes' : 'no'}
              </span>
            </div>
            <div className="db-dkt-row">
              <span className="db-dkt-label">Interactions</span>
              <span>{totalAnswered} / {gateTarget}</span>
            </div>
            <div className="db-gate-bar-wrap">
              <div className="db-gate-bar" style={{ width: `${gateProgress}%` }} />
            </div>
            {dkt.checkpoint && (
              <div className="db-dkt-row">
                <span className="db-dkt-label">Best val-AUC</span>
                <span>{dkt.checkpoint.val_auc.toFixed(3)} (epoch {dkt.checkpoint.epoch})</span>
              </div>
            )}
            <div className="db-dkt-row">
              <span className="db-dkt-label">AUC gate</span>
              <span className="muted">≥ {dkt.dkt_min_auc}</span>
            </div>
            <div className="db-train-row">
              <button
                className="btn-ghost"
                onClick={handleTrain}
                disabled={training}
              >
                {training ? 'Training…' : 'Train DKT'}
              </button>
              {trainResult && (
                <span className="db-train-result">
                  {trainResult.error
                    ? <span className="overdue">{trainResult.error}</span>
                    : <>AUC {trainResult.val_auc?.toFixed(3)} · epoch {trainResult.best_epoch}</>
                  }
                </span>
              )}
            </div>
          </div>
        )}
      </section>

      {/* Concept States */}
      <section className="db-section">
        <div className="db-section-header">
          <h2 className="db-heading">Concepts ({states.length})</h2>
          <select
            className="db-sort"
            value={sortKey}
            onChange={(e) => setSortKey(e.target.value as typeof sortKey)}
          >
            <option value="due">Sort: due</option>
            <option value="state">Sort: state</option>
            <option value="stability">Sort: stability</option>
            <option value="reps">Sort: reps</option>
          </select>
        </div>

        {loading ? (
          <div className="muted">Loading…</div>
        ) : (
          <div className="db-table-wrap">
            <table className="db-table">
              <thead>
                <tr>
                  <th>Concept</th>
                  <th>State</th>
                  <th>Reps</th>
                  <th>Lapses</th>
                  <th>Stability</th>
                  <th>Due in</th>
                </tr>
              </thead>
              <tbody>
                {sorted.map((s) => (
                  <tr key={s.concept_id}>
                    <td className="db-concept-name">{s.concept_name}</td>
                    <td>{stateTag(s.state)}</td>
                    <td className="mono">{s.reps}</td>
                    <td className="mono">{s.lapses > 0 ? <span className="overdue">{s.lapses}</span> : 0}</td>
                    <td>{stabilityBar(s.stability)}</td>
                    <td>{formatDue(s.due)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}
