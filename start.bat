@echo off
REM Windows start script to run API or bot depending on argument or SERVICE_TYPE

SET SERVICE=%1
IF "%SERVICE%"=="" SET SERVICE=%SERVICE_TYPE%
IF "%PORT%"=="" SET PORT=8000

IF "%SERVICE%"=="api" (
    gunicorn api.index:app -b 0.0.0.0:%PORT%
) ELSE (
    python main.py
)
