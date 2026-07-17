import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import {
  useAnalyzeHomework,
  useGeneratePractice,
  useHomeworkDetail,
  useRunOcr,
  useSubmitPracticeAttempt,
} from '../../hooks/useHomework'
import { useGenerateStory } from '../../hooks/useStory'
import type { DifficultyLevel, PracticeQuestion } from '../../types/api'

function PracticeCard({ question, childId }: { question: PracticeQuestion; childId: string }) {
  const [answer, setAnswer] = useState('')
  const [visibleHints, setVisibleHints] = useState(0)
  const submit = useSubmitPracticeAttempt()
  const [submitted, setSubmitted] = useState(false)

  return (
    <Card>
      <div className="flex items-center justify-between">
        <span className="rounded-full bg-brand-100 px-2.5 py-1 text-xs font-medium text-brand-700 capitalize">
          {question.difficulty}
        </span>
      </div>
      <p className="mt-3 font-medium text-slate-900">{question.question_text}</p>

      {visibleHints > 0 && (
        <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-600">
          {question.hints.slice(0, visibleHints).map((hint, i) => (
            <li key={i}>{hint}</li>
          ))}
        </ul>
      )}
      {visibleHints < question.hints.length && (
        <button
          onClick={() => setVisibleHints((v) => v + 1)}
          className="mt-2 text-sm font-semibold text-brand-600 hover:underline"
        >
          Show a hint ({visibleHints}/{question.hints.length})
        </button>
      )}

      <textarea
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        placeholder="Type your answer or working here..."
        rows={2}
        className="mt-3 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
      />
      <Button
        className="mt-3"
        variant="secondary"
        isLoading={submit.isPending}
        onClick={async () => {
          await submit.mutateAsync({ questionId: question.id, childId, answerText: answer })
          setSubmitted(true)
        }}
      >
        Submit answer
      </Button>
      {submitted && <p className="mt-2 text-xs text-green-700">Saved — nice work practicing!</p>}
    </Card>
  )
}

export function HomeworkDetail() {
  const { homeworkId } = useParams<{ homeworkId: string }>()
  const navigate = useNavigate()
  const { data: homework, isLoading } = useHomeworkDetail(homeworkId)
  const runOcr = useRunOcr()
  const analyze = useAnalyzeHomework()
  const generatePractice = useGeneratePractice()
  const generateStory = useGenerateStory()
  const [difficulty, setDifficulty] = useState<DifficultyLevel>('medium')
  const [practiceQuestions, setPracticeQuestions] = useState<PracticeQuestion[]>([])
  const [actionError, setActionError] = useState<string | null>(null)

  if (isLoading || !homework) {
    return <div className="flex flex-1 items-center justify-center py-24 text-slate-500">Loading...</div>
  }

  async function handleRunOcr() {
    setActionError(null)
    try {
      await runOcr.mutateAsync(homework!.id)
    } catch {
      setActionError('OCR failed. The OCR provider may not be configured on the server.')
    }
  }

  async function handleAnalyze() {
    setActionError(null)
    try {
      await analyze.mutateAsync(homework!.id)
    } catch {
      setActionError('Analysis failed. The AI provider may not be configured on the server.')
    }
  }

  async function handleGeneratePractice() {
    setActionError(null)
    try {
      const questions = await generatePractice.mutateAsync({
        homeworkId: homework!.id,
        difficulty,
      })
      setPracticeQuestions(questions)
    } catch {
      setActionError('Could not generate practice questions yet.')
    }
  }

  async function handleGenerateStory() {
    setActionError(null)
    try {
      const story = await generateStory.mutateAsync(homework!.id)
      navigate(`/dashboard/story/${story.id}`)
    } catch {
      setActionError('Could not start the adventure yet - make sure the homework is analyzed first.')
    }
  }

  return (
    <div className="mx-auto max-w-3xl flex-1 px-6 py-12">
      <h1 className="mb-2 text-3xl font-bold text-slate-900">Homework detail</h1>
      <p className="mb-6 text-sm text-slate-500">
        Status: <span className="font-medium capitalize">{homework.status.replace('_', ' ')}</span>
      </p>

      <Card className="mb-6">
        <h2 className="mb-3 font-semibold text-slate-900">Files</h2>
        <ul className="space-y-1 text-sm text-slate-600">
          {homework.files.map((file) => (
            <li key={file.id}>
              {file.original_filename} ({Math.round(file.size_bytes / 1024)} KB)
            </li>
          ))}
        </ul>
        <div className="mt-4 flex flex-wrap gap-3">
          <Button variant="secondary" onClick={handleRunOcr} isLoading={runOcr.isPending}>
            Run OCR
          </Button>
          <Button variant="secondary" onClick={handleAnalyze} isLoading={analyze.isPending}>
            Analyze homework
          </Button>
        </div>
        {actionError && <p className="mt-3 text-sm text-red-600">{actionError}</p>}
      </Card>

      {homework.analysis && (
        <Card className="mb-6">
          <h2 className="mb-3 font-semibold text-slate-900">AI analysis</h2>
          <dl className="grid grid-cols-2 gap-3 text-sm">
            <div>
              <dt className="text-slate-500">Subject</dt>
              <dd className="font-medium text-slate-900">{homework.analysis.subject}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Topic</dt>
              <dd className="font-medium text-slate-900">{homework.analysis.topic}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Difficulty</dt>
              <dd className="font-medium capitalize text-slate-900">{homework.analysis.difficulty}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Estimated grade</dt>
              <dd className="font-medium text-slate-900">{homework.analysis.estimated_grade}</dd>
            </div>
          </dl>
          {homework.analysis.learning_objectives.length > 0 && (
            <div className="mt-3">
              <p className="text-sm text-slate-500">Learning objectives</p>
              <ul className="list-disc pl-5 text-sm text-slate-700">
                {homework.analysis.learning_objectives.map((objective) => (
                  <li key={objective}>{objective}</li>
                ))}
              </ul>
            </div>
          )}
          {homework.analysis.summary && (
            <p className="mt-3 text-sm text-slate-600">{homework.analysis.summary}</p>
          )}
          <Button
            className="mt-4"
            onClick={handleGenerateStory}
            isLoading={generateStory.isPending}
          >
            🚀 Turn into an adventure
          </Button>
        </Card>
      )}

      <Card className="mb-6">
        <h2 className="mb-3 font-semibold text-slate-900">Practice questions</h2>
        <div className="flex flex-wrap items-center gap-3">
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value as DifficultyLevel)}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
          <Button onClick={handleGeneratePractice} isLoading={generatePractice.isPending}>
            Generate practice
          </Button>
        </div>
      </Card>

      {practiceQuestions.length > 0 && (
        <div className="grid gap-4">
          {practiceQuestions.map((question) => (
            <PracticeCard key={question.id} question={question} childId={homework.child_id} />
          ))}
        </div>
      )}
    </div>
  )
}
