import type { GuiAgentLogEvent } from '../services/guiAgentClient'

export function formatGuiAgentLog(event: GuiAgentLogEvent): string | null {
  const type = event.type ?? 'log'
  if (type === 'step') {
    const detail = describeStepAction((event.message ?? '').toString())
    return `- ${detail}`
  }
  if (type === 'error') {
    const detail = (event.message ?? '').toString().trim() || 'Error during execution'
    return `- Execution failed: ${detail}`
  }
  return null
}

function describeStepAction(rawMessage: string): string {
  const message = rawMessage.trim()
  const normalized = message.toLowerCase()
  if (!message) {
    return 'Execute automation step'
  }

  if (normalized === 'done') {
    return 'Task completed'
  }

  const pasteText = extractPasteText(message)
  if (pasteText.found) {
    const text = pasteText.text ? truncateText(pasteText.text) : ''
    return text ? `Typing: ${text}` : 'Typing'
  }

  const clickMatch = message.match(/pyautogui\.(doubleclick|click)\(([^)]*)\)/i)
  if (clickMatch) {
    const action = clickMatch[1].toLowerCase() === 'doubleclick' ? 'double-click' : 'click'
    const coords = formatCoords(clickMatch[2])
    return coords ? `Attempting to ${action} screen (${coords})` : `Attempting to ${action} screen`
  }

  const moveMatch = message.match(/pyautogui\.move(To|Rel)\(([^)]*)\)/i)
  if (moveMatch) {
    const coords = formatCoords(moveMatch[2])
    return coords ? `Moving mouse to (${coords})` : 'Moving mouse'
  }

  const dragMatch = message.match(/pyautogui\.drag(To|Rel)\(([^)]*)\)/i)
  if (dragMatch) {
    const coords = formatCoords(dragMatch[2])
    return coords ? `Dragging mouse to (${coords})` : 'Dragging mouse'
  }

  if (normalized.includes('pyautogui.scroll')) {
    const amount = extractArgs(message)
    return amount ? `Scrolling screen (${amount})` : 'Scrolling screen'
  }

  if (normalized.includes('pyautogui.hotkey')) {
    const keys = extractQuotedList(message)
    return keys.length ? `Pressing hotkey ${keys.join(' + ')}` : 'Pressing hotkey'
  }

  const pressMatch = message.match(/pyautogui\.(press|keyDown|keyUp)\(([^)]*)\)/i)
  if (pressMatch) {
    const keys = extractQuotedList(pressMatch[2])
    const keyLabel = keys[0] ? translateKey(keys[0]) : 'key'
    const action = pressMatch[1].toLowerCase()
    if (action === 'keydown') {
      return `Pressing ${keyLabel}`
    }
    if (action === 'keyup') {
      return `Releasing ${keyLabel}`
    }
    return `Pressing ${keyLabel}`
  }

  const textMatch = message.match(/pyautogui\.(write|typewrite)\(([^)]*)\)/i)
  if (textMatch) {
    const text = truncateText(extractFirstQuoted(textMatch[2]))
    return text ? `Typing content: ${text}` : 'Typing content'
  }

  return `Executing: ${message}`
}

function extractPasteText(rawMessage: string): { found: boolean; text?: string } {
  const assignmentMatch = rawMessage.match(/text_to_type\s*=\s*(['"])([\s\S]*?)\1/)
  if (assignmentMatch) {
    const decoded = decodeEscapedUnicode(assignmentMatch[2].trim())
    return { found: true, text: decoded }
  }

  const clipMatch = rawMessage.match(/pyperclip\.copy\(([^)]*)\)/i)
  if (clipMatch) {
    const text = extractFirstQuoted(clipMatch[1])
    const decoded = decodeEscapedUnicode(text)
    return { found: true, text: decoded }
  }

  const hasPasteHotkey =
    rawMessage.toLowerCase().includes('pyautogui.hotkey') &&
    rawMessage.toLowerCase().includes('command') &&
    rawMessage.toLowerCase().includes('v')
  if (rawMessage.includes('pyperclip.copy') && hasPasteHotkey) {
    return { found: true }
  }
  return { found: false }
}

function formatCoords(raw: string | undefined): string | null {
  if (!raw) return null
  const parts = raw
    .split(',')
    .map((part) => part.trim())
    .filter(Boolean)
  if (!parts.length) {
    return null
  }
  return parts.join(', ')
}

function extractArgs(raw: string): string {
  const match = raw.match(/\(([^)]*)\)/)
  return match?.[1]?.trim() ?? ''
}

function extractQuotedList(raw: string): string[] {
  const matches = [...raw.matchAll(/['"]([^'"]+)['"]/g)]
  return matches.map((match) => match[1])
}

function extractFirstQuoted(raw: string): string {
  const match = raw.match(/['"]([^'"]+)['"]/)
  return match ? match[1] : ''
}

function truncateText(text: string): string {
  if (!text) return ''
  return text.length > 24 ? `${text.slice(0, 24)}...` : text
}

function decodeEscapedUnicode(text: string): string {
  if (!text) return ''
  const needsDecode = /\\(u[0-9a-fA-F]{4}|n|r|t|b|f)/.test(text)
  if (!needsDecode) return text

  // Normalize control characters so JSON.parse can handle them.
  const normalized = text
    .replace(/\r/g, '\\r')
    .replace(/\n/g, '\\n')
    .replace(/\t/g, '\\t')
  try {
    return JSON.parse(`"${normalized.replace(/"/g, '\\"')}"`)
  } catch {
    return normalized
      .replace(/\\u[0-9a-fA-F]{4}/g, (match) => {
        try {
          return String.fromCharCode(parseInt(match.slice(2), 16))
        } catch {
          return match
        }
      })
      .replace(/\\n/g, '\n')
      .replace(/\\r/g, '\r')
      .replace(/\\t/g, '\t')
      .replace(/\\b/g, '\b')
      .replace(/\\f/g, '\f')
  }
}

function translateKey(key: string): string {
  const normalized = key.toLowerCase()
  switch (normalized) {
    case 'return':
    case 'enter':
      return 'Enter key'
    case 'space':
      return 'Space key'
    case 'esc':
      return 'Esc key'
    case 'tab':
      return 'Tab key'
    default:
      return key
  }
}
