@echo off
setlocal
pushd "%~dp0" || exit /b 1
where node.exe >nul 2>&1
if errorlevel 1 (
  echo Node.js 18+ required. Download ZIP from GitHub Releases instead.
  pause
  popd
  exit /b 1
)
node.exe update.cjs
pause
popd
