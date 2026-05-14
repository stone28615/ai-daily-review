@echo on
setlocal

cd /d "%~dp0"

if defined AI_DAILY_REVIEW_PYTHON (
    set "PYTHON_EXE=%AI_DAILY_REVIEW_PYTHON%"
    goto :check_python
)

if exist "%~dp0.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
    goto :check_python
)

set "PYTHON_EXE=python"

:check_python
if /i not "%PYTHON_EXE%"=="python" (
    if not exist "%PYTHON_EXE%" (
        echo Python executable not found: %PYTHON_EXE%
        exit /b 1
    )
)

echo [AI Daily Review] Starting daily review for today...
"%PYTHON_EXE%" -u daily_review.py
set "EXIT_CODE=%ERRORLEVEL%"
echo [AI Daily Review] Finished with exit code %EXIT_CODE%.

exit /b %EXIT_CODE%
