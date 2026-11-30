@echo off
rem Project 1300 - starts the local site and opens it in your browser.
cd /d "%~dp0"
where py >nul 2>nul && (py -3 serve.py & goto :eof)
where python >nul 2>nul && (python serve.py & goto :eof)
where node >nul 2>nul && (node serve.mjs & goto :eof)
echo.
echo Neither Python nor Node.js was found.
echo Install Python from https://www.python.org/downloads/ (tick "Add to PATH"), then run start.bat again.
pause
