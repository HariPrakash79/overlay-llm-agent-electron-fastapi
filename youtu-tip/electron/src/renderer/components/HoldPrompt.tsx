import { useMemo } from 'react'
import { useOverlayStore } from '../state/overlayStore'
import { HOLD_SHORTCUT_LABEL } from '@shared/constants'
import clsx from 'clsx'

export function HoldPrompt() {
  const mode = useOverlayStore((state) => state.mode)
  const message = useMemo(() => {
    if (mode === 'intent' || mode === 'chat') return ''
    if (mode === 'selecting') return 'Drag to select an area'
    if (mode === 'primed') return 'Select any area'
    return `Hold ${HOLD_SHORTCUT_LABEL} to activate vision mode`
  }, [mode])

  if (!message) return null

  return (
    <div className="pointer-events-none relative z-20 flex w-full justify-center">
      <div
        className={clsx(
          'rounded-full px-6 py-3 text-sm font-medium text-white shadow-lg backdrop-blur-xl transition-all duration-200',
          mode === 'primed' ? 'bg-black/55' : 'bg-black/35',
        )}
      >
        {message}
      </div>
    </div>
  )
}
