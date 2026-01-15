import { useEffect, useMemo, useState } from 'react'
import type { ReportLaunchPayload } from '@shared/types'

interface SubmitState {
  status: 'idle' | 'submitting' | 'success' | 'error'
  message?: string
}

export function ReportApp() {
  const [payload, setPayload] = useState<ReportLaunchPayload | null>(null)
  const [issue, setIssue] = useState('')
  const [submitState, setSubmitState] = useState<SubmitState>({ status: 'idle' })

  useEffect(() => {
    let active = true
    const bootstrap = async () => {
      try {
        const data = await window.tipReport?.getBootstrap?.()
        if (active) {
          setPayload(data ?? null)
        }
      } catch (error) {
        setSubmitState({
          status: 'error',
          message: (error as Error)?.message || 'Unable to load report context.',
        })
      }
    }
    void bootstrap()
    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    if (submitState.status === 'success') {
      const timer = window.setTimeout(() => {
        window.close()
      }, 1500)
      return () => window.clearTimeout(timer)
    }
    return undefined
  }, [submitState.status])

  const canSubmit = useMemo(() => {
    return Boolean(payload?.sessionId) && issue.trim().length > 0 && submitState.status !== 'submitting'
  }, [issue, payload, submitState.status])

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault()
    if (!payload?.sessionId) {
      setSubmitState({ status: 'error', message: 'Session not ready. Unable to submit.' })
      return
    }
    if (!issue.trim()) {
      return
    }
    try {
      setSubmitState({ status: 'submitting' })
      const result = await window.tipReport?.submit?.({ issue: issue.trim() })
      setSubmitState({
        status: 'success',
        message: result?.path ? `Saved: ${result.path}` : 'Issue log saved',
      })
    } catch (error) {
      setSubmitState({
        status: 'error',
        message: (error as Error)?.message || 'Submit failed. Please try again later.',
      })
    }
  }

  const selectedIntent = payload?.selectedIntent || payload?.draftIntent || '(not selected)'

  return (
    <div className="flex min-h-screen w-screen items-center justify-center bg-transparent p-4 text-slate-900">
      <form
        className="flex w-full max-w-xl flex-col gap-3 rounded-2xl border border-tip-highlight-to/70 bg-white/95 p-6 text-[13px] text-slate-800 backdrop-blur"
        onSubmit={handleSubmit}
      >
        {/* <div>
          <p className="text-[15px] font-semibold text-slate-900">Report issue</p>
          <p className="text-[12px] text-slate-500">Help us debug this session</p>
        </div> */}

        <div className="rounded-2xl border border-slate-100 bg-slate-50/70 px-4 py-3 text-[12px] leading-relaxed text-slate-600">
          <p className="mb-1">
            <span className="font-medium text-slate-700">Session:</span> {payload?.sessionId ?? '...'}
          </p>
          <p>
            <span className="font-medium text-slate-700">Intent:</span> {selectedIntent}
          </p>
          {payload?.textSelection?.truncated && (
            <p className="mt-1 text-slate-600">
              <span className="font-medium text-slate-700">Selected text:</span> {payload.textSelection.truncated}
            </p>
          )}
        </div>

        <label className="flex flex-col gap-2 text-[12px] text-slate-600">
          Issue description
          <textarea
            className="h-28 resize-none rounded-xl border border-slate-200 bg-white/70 px-3 py-2 text-[13px] text-slate-800 placeholder:text-slate-400 focus:border-purple-300 focus:outline-none"
            placeholder="Please describe the issue in detail..."
            value={issue}
            onChange={(event) => setIssue(event.target.value)}
            disabled={submitState.status === 'submitting'}
          />
        </label>

        {submitState.message && (
          <p
            className={
              submitState.status === 'error' ? 'text-[12px] text-red-500' : 'text-[12px] text-green-600'
            }
          >
            {submitState.message}
          </p>
        )}

        <div className="flex justify-end gap-2">
          <button
            type="button"
            className="inline-flex h-9 items-center justify-center rounded-full border border-slate-200 px-4 text-[13px] text-slate-600 hover:border-slate-400"
            onClick={() => window.close()}
            disabled={submitState.status === 'submitting'}
          >
            Cancel
          </button>
          <button
            type="submit"
            className="inline-flex h-9 items-center justify-center rounded-full bg-slate-900 px-5 text-[13px] font-semibold text-white transition-opacity disabled:cursor-not-allowed disabled:opacity-40"
            disabled={!canSubmit}
          >
            {submitState.status === 'submitting' ? 'Submitting...' : 'Submit'}
          </button>
        </div>
      </form>
    </div>
  )
}
