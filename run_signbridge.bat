@echo off
setlocal
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
pushd "%~dp0"
".venv\Scripts\python.exe" "signbridge.py" %*
set "exit_code=%ERRORLEVEL%"
popd
exit /b %exit_code%
