$ErrorActionPreference = "Stop"

$rootDir = Split-Path -Parent $PSScriptRoot
$env:ELECTRON_RUN_AS_NODE = $null
$electronArgs = @("--filter", "electron", "dev")
$pythonArgs = @("run", "uvicorn", "app.main:app", "--reload", "--port", "8787")

$electron = $null
$python = $null

try {
  $electron = Start-Process -FilePath "pnpm" -ArgumentList $electronArgs -WorkingDirectory $rootDir -NoNewWindow -PassThru
  $pythonDir = Join-Path $rootDir "python"
  $python = Start-Process -FilePath "poetry" -ArgumentList $pythonArgs -WorkingDirectory $pythonDir -NoNewWindow -PassThru

  Wait-Process -Id $electron.Id, $python.Id
} finally {
  if ($python -and -not $python.HasExited) {
    Stop-Process -Id $python.Id -Force
  }
  if ($electron -and -not $electron.HasExited) {
    Stop-Process -Id $electron.Id -Force
  }
}
