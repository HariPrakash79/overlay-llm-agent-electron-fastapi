const { spawn } = require('node:child_process')
const path = require('node:path')

const rootDir = path.resolve(__dirname, '..')
const isWindows = process.platform === 'win32'

const command = isWindows ? 'powershell.exe' : 'bash'
const args = isWindows
  ? ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path.join(__dirname, 'dev.ps1')]
  : [path.join(__dirname, 'dev.sh')]

const child = spawn(command, args, {
  cwd: rootDir,
  stdio: 'inherit',
  shell: false,
})

const forwardSignal = (signal) => {
  if (!child.killed) {
    child.kill(signal)
  }
}

process.on('SIGINT', () => forwardSignal('SIGINT'))
process.on('SIGTERM', () => forwardSignal('SIGTERM'))

child.on('exit', (code) => {
  process.exit(code ?? 0)
})
