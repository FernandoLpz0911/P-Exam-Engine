export interface NextOut {
  item_id: number | null
  concept_id: string | null
  concept_name: string | null
  statement: string | null
  choices: string[] | null
  message: string | null
}

export interface AnswerOut {
  is_correct: boolean | null
  correct_answer: string | null
  note: string | null
  solution_steps: string[]
  next_review_at: string
}

export interface CardState {
  concept_id: string
  concept_name: string
  reps: number
  lapses: number
  stability: number | null
  due: string | null
  state: string
}

export interface DKTStatus {
  n_interactions: number
  dkt_min_interactions: number
  dkt_min_auc: number
  checkpoint: {
    epoch: number
    val_auc: number
    n_concepts: number
  } | null
  dkt_active: boolean
}

export interface TrainOut {
  val_auc: number | null
  best_epoch: number | null
  n_interactions: number
  epochs_run: number
  checkpoint_path: string | null
  dkt_active: boolean
  error: string | null
}
