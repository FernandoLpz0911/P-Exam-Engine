import { useCallback, useEffect, useRef, useState } from 'react'
import katex from 'katex'
import { api } from '../api'
import type { AnswerOut, NextOut } from '../types'
import './StudySession.css'

function renderMath(text: string): string {
  // Replace $...$ inline math with rendered KaTeX
  return text.replace(/\$([^$]+)\$/g, (_match, expr: string) => {
    try {
      return katex.renderToString(expr, { throwOnError: false })
    } catch {
      return expr
    }
  })
}

type Phase = 'loading' | 'question' | 'answered' | 'done' | 'error'

export default function StudySession() {
  const [sessionId, setSessionId] = useState<number | null>(null)
  const [phase, setPhase] = useState<Phase>('loading')
  const [problem, setProblem] = useState<NextOut | null>(null)
  const [selected, setSelected] = useState<string | null>(null)
  const [feedback, setFeedback] = useState<AnswerOut | null>(null)
  const [error, setError] = useState<string | null>(null)
  const shownAt = useRef<number>(Date.now())

  const loadNext = useCallback(async (sid: number) => {
    setPhase('loading')
    setSelected(null)
    setFeedback(null)
    try {
      const next = await api.getNext(sid)
      if (next.item_id === null) {
        setPhase('done')
        setProblem(null)
      } else {
        setProblem(next)
        shownAt.current = Date.now()
        setPhase('question')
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

  const handleSubmit = async () => {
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
  }

  const handleNext = () => {
    if (sessionId !== null) loadNext(sessionId)
  }

  if (phase === 'error') {
    return (
      <div className="ss-error">
        <strong>Error connecting to engine.</strong>
        <p>{error}</p>
        <p className="ss-hint">Make sure <code>uvicorn engine.main:app</code> is running on port 8000.</p>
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
        <button
          className="btn-primary ss-submit"
          onClick={handleSubmit}
          disabled={selected === null}
        >
          Submit
        </button>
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
