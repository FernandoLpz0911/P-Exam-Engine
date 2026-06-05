import { useCallback, useEffect, useRef, useState } from 'react'
import katex from 'katex'
import { api } from '../api'
import type { AnswerOut, NextOut } from '../types'
import './StudySession.css'

/** Render KaTeX math in text. Display ($$) runs before inline ($) to avoid partial matches. */
function renderMath(text: string): string {
  let out = text.replace(/\$\$([^$]+)\$\$/g, (_m, expr: string) => {
    try {
      return katex.renderToString(expr, { throwOnError: false, displayMode: true })
    } catch { return expr }
  })
  // inline math $...$
  out = out.replace(/\$([^$\n]+)\$/g, (_m, expr: string) => {
    try {
      return katex.renderToString(expr, { throwOnError: false })
    } catch { return expr }
  })
  return out
}

/**
 * Hand-rolled Markdown → HTML converter. A dedicated lib is avoided so KaTeX
 * can run on each cell/line before the HTML is assembled.
 */
function renderTheory(md: string): string {
  const lines = md.split('\n')
  const html: string[] = []
  let inTable = false

  for (let i = 0; i < lines.length; i++) {
    const raw = lines[i]
    const line = raw.trim()

    if (line === '') {
      if (inTable) { html.push('</tbody></table>'); inTable = false }
      html.push('<br/>')
      continue
    }

    // headings ## and ###
    if (line.startsWith('### ')) {
      html.push(`<h4 class="theory-h theory-h4">${inlineMd(line.slice(4))}</h4>`)
      continue
    }
    if (line.startsWith('## ')) {
      html.push(`<h3 class="theory-h">${inlineMd(line.slice(3))}</h3>`)
      continue
    }

    // table row |...|
    if (line.startsWith('|')) {
      const cells = line.split('|').slice(1, -1).map(c => c.trim())
      // separator row (---|---)
      if (cells.every(c => /^[-: ]+$/.test(c))) {
        if (!inTable) { html.push('<table class="theory-table"><tbody>') ; inTable = true }
        continue
      }
      if (!inTable) { html.push('<table class="theory-table"><tbody>'); inTable = true }
      const tag = (i === 0 || lines[i - 1].trim() === '') ? 'th' : 'td'
      html.push(`<tr>${cells.map(c => `<${tag}>${inlineMd(c)}</${tag}>`).join('')}</tr>`)
      continue
    }

    if (inTable) { html.push('</tbody></table>'); inTable = false }

    // list item -
    if (line.startsWith('- ')) {
      html.push(`<li>${inlineMd(line.slice(2))}</li>`)
      continue
    }

    html.push(`<p>${inlineMd(line)}</p>`)
  }

  if (inTable) html.push('</tbody></table>')
  return html.join('')
}

/** Apply math then bold/code. Order matters: bold regex would corrupt KaTeX output if run first. */
function inlineMd(text: string): string {
  let out = renderMath(text)
  out = out.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  out = out.replace(/`([^`]+)`/g, '<code>$1</code>')
  return out
}

type Phase = 'loading' | 'question' | 'answered' | 'done' | 'error'

export default function StudySession() {
  const [sessionId, setSessionId] = useState<number | null>(null)
  const [phase, setPhase] = useState<Phase>('loading')
  const [problem, setProblem] = useState<NextOut | null>(null)
  const [selected, setSelected] = useState<string | null>(null)
  const [feedback, setFeedback] = useState<AnswerOut | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [theoryMd, setTheoryMd] = useState<string | null>(null)
  const shownAt = useRef<number>(Date.now())
  const sessionClosedRef = useRef(false)

  const doCloseSession = useCallback((sid: number) => {
    if (sessionClosedRef.current) return
    sessionClosedRef.current = true
    api.closeSession(sid).catch(() => {})
  }, [])

  const loadNext = useCallback(async (sid: number) => {
    setPhase('loading')
    setSelected(null)
    setFeedback(null)
    setTheoryMd(null)
    try {
      const next = await api.getNext(sid)
      if (next.item_id === null) {
        setPhase('done')
        setProblem(null)
      } else {
        setProblem(next)
        shownAt.current = Date.now()
        setPhase('question')
        // fetch theory in background — don't block problem display
        if (next.concept_id) {
          api.getConcept(next.concept_id)
            .then(c => setTheoryMd(c.theory_md))
            .catch(() => { /* theory is optional */ })
        }
      }
    } catch (e) {
      setError(String(e))
      setPhase('error')
    }
  }, [])

  useEffect(() => {
    api.createSession()
      .then(({ session_id }) => {
        setSessionId(session_id)
        return loadNext(session_id)
      })
      .catch((e) => {
        setError(String(e))
        setPhase('error')
      })
  }, [loadNext])

  const handleChoice = (choice: string) => {
    if (phase !== 'question') return
    setSelected(choice)
  }

  const handleSubmit = useCallback(async () => {
    if (!problem?.item_id || selected === null || sessionId === null) return
    const elapsed = Date.now() - shownAt.current
    try {
      const result = await api.postAnswer(problem.item_id, selected, elapsed)
      setFeedback(result)
      setPhase('answered')
    } catch (e) {
      setError(String(e))
      setPhase('error')
    }
  }, [problem, selected, sessionId])

  const handleNext = useCallback(() => {
    if (sessionId !== null) loadNext(sessionId)
  }, [sessionId, loadNext])

  // Close session when all items are done
  useEffect(() => {
    if (phase === 'done' && sessionId !== null) doCloseSession(sessionId)
  }, [phase, sessionId, doCloseSession])

  // Close session if user navigates away mid-session
  useEffect(() => {
    return () => { if (sessionId !== null) doCloseSession(sessionId) }
  }, [sessionId, doCloseSession])

  // Keyboard shortcuts: A/B/C/D to pick a choice, Enter to submit or advance
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (phase === 'question' && problem?.choices) {
        const idx = ['a', 'b', 'c', 'd'].indexOf(e.key.toLowerCase())
        if (idx !== -1 && idx < problem.choices.length) {
          setSelected(problem.choices[idx])
          return
        }
        if (e.key === 'Enter' && selected !== null) {
          void handleSubmit()
          return
        }
      }
      if (phase === 'answered' && e.key === 'Enter') handleNext()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [phase, problem, selected, handleSubmit, handleNext])

  if (phase === 'error') {
    return (
      <div className="ss-error">
        <strong>Error connecting to engine.</strong>
        <p>{error}</p>
        <p className="ss-hint">
          Make sure <code>uvicorn engine.main:app</code> is running on port 8000.
        </p>
      </div>
    )
  }

  if (phase === 'loading') {
    return <div className="ss-loading">Loading…</div>
  }

  if (phase === 'done') {
    return (
      <div className="ss-done">
        <h2>All caught up!</h2>
        <p>No concepts due right now. Check back later.</p>
        <button className="btn-primary" onClick={handleNext}>Check again</button>
      </div>
    )
  }

  if (!problem) return null

  const correct = feedback?.correct_answer ?? null

  const choiceClass = (c: string) => {
    if (phase !== 'answered') return selected === c ? 'btn-choice selected' : 'btn-choice'
    if (c === correct) return 'btn-choice correct'
    if (c === selected && feedback?.is_correct === false) return 'btn-choice wrong'
    return 'btn-choice'
  }

  return (
    <div className="ss-wrap">
      <div className="ss-meta">
        <span className="ss-concept">{problem.concept_name}</span>
      </div>

      {/* Theory accordion — open first time, collapsed on repeat visits */}
      {theoryMd && (
        <details
          className="ss-theory"
          open={!localStorage.getItem(`theory-seen:${problem.concept_id}`)}
          onToggle={(e) => {
            if ((e.currentTarget as HTMLDetailsElement).open) return
            if (problem.concept_id)
              localStorage.setItem(`theory-seen:${problem.concept_id}`, '1')
          }}
        >
          <summary className="ss-theory-summary">
            📖 Learn: {problem.concept_name}
          </summary>
          <div
            className="ss-theory-body"
            dangerouslySetInnerHTML={{ __html: renderTheory(theoryMd) }}
          />
        </details>
      )}

      <div
        className="ss-statement"
        dangerouslySetInnerHTML={{ __html: renderMath(problem.statement ?? '') }}
      />

      {problem.choices ? (
        <div className="ss-choices">
          {problem.choices.map((c) => (
            <button
              key={c}
              className={choiceClass(c)}
              onClick={() => handleChoice(c)}
              disabled={phase === 'answered'}
            >
              {c}
            </button>
          ))}
        </div>
      ) : (
        <p className="ss-hint">No choices — review concept, then continue.</p>
      )}

      {phase === 'question' && problem.choices && (
        <div className="ss-submit-row">
          <button
            className="btn-primary ss-submit"
            onClick={handleSubmit}
            disabled={selected === null}
          >
            Submit
          </button>
          <span className="ss-kbd-hint">A B C D to pick · Enter to submit / advance</span>
        </div>
      )}

      {phase === 'answered' && feedback && (
        <div className="ss-feedback">
          <div className={`ss-verdict ${feedback.is_correct ? 'correct' : feedback.is_correct === false ? 'wrong' : 'neutral'}`}>
            {feedback.is_correct === true && '✓ Correct'}
            {feedback.is_correct === false && `✗ Wrong — answer: ${correct}`}
            {feedback.is_correct === null && `Reviewed — answer: ${correct}`}
          </div>

          {feedback.note && (
            <div className="ss-note">
              <strong>Note:</strong> {feedback.note}
            </div>
          )}

          {feedback.solution_steps.length > 0 && (
            <details className="ss-solution">
              <summary>Worked solution ({feedback.solution_steps.length} steps)</summary>
              <ol className="ss-steps">
                {feedback.solution_steps.map((step, i) => (
                  <li
                    key={i}
                    dangerouslySetInnerHTML={{ __html: renderMath(step) }}
                  />
                ))}
              </ol>
            </details>
          )}

          <button className="btn-primary ss-next" onClick={handleNext}>
            Next →
          </button>
        </div>
      )}

      {phase === 'answered' && !problem.choices && (
        <button className="btn-primary ss-next" onClick={handleNext}>
          Next →
        </button>
      )}
    </div>
  )
}
