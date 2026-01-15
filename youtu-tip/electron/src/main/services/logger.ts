import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'

const LOG_DIR = path.join(os.homedir(), 'Library', 'Logs', 'Tip')
fs.mkdirSync(LOG_DIR, { recursive: true })

export type LogLevel = 'debug' | 'info' | 'warn' | 'error'

function formatLine(level: LogLevel, message: string, meta?: Record<string, unknown>) {
  const timestamp = new Date().toISOString()
  const metaPart = meta ? ` ${JSON.stringify(meta)}` : ''
  return `${timestamp} [${level.toUpperCase()}] ${message}${metaPart}\n`
}

function appendToFile(logId: string, line: string) {
  const filePath = path.join(LOG_DIR, `${logId}.log`)
  fs.appendFile(filePath, line, (error) => {
    if (error) {
      // fallback to stderr if writing fails
      safeConsole('error', '[Tip] failed to write log', { error: String(error) })
    }
  })
}

function safeConsole(level: LogLevel, message: string, meta?: Record<string, unknown>) {
  try {
    const payload = meta ? ` ${JSON.stringify(meta)}` : ''
    const line = `${message}${payload}\n`
    const stream = level === 'error' || level === 'warn' ? process.stderr : process.stdout
    if (stream && stream.writable && !stream.destroyed) {
      stream.write(line)
    }
  } catch {
    // Ignore stdout/stderr errors (EPIPE) when dev process pipes close.
  }
}

function createLogger(logId: string) {
  return {
    debug(message: string, meta?: Record<string, unknown>) {
      appendToFile(logId, formatLine('debug', message, meta))
      safeConsole('debug', message, meta)
    },
    info(message: string, meta?: Record<string, unknown>) {
      appendToFile(logId, formatLine('info', message, meta))
      safeConsole('info', message, meta)
    },
    warn(message: string, meta?: Record<string, unknown>) {
      appendToFile(logId, formatLine('warn', message, meta))
      safeConsole('warn', message, meta)
    },
    error(message: string, meta?: Record<string, unknown>) {
      appendToFile(logId, formatLine('error', message, meta))
      safeConsole('error', message, meta)
    },
  }
}

export const mainLogger = createLogger('main')
export const rendererLogger = createLogger('renderer')
