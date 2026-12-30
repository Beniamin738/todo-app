@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Tylko litery ASCII: polskie napisy pokazuje komputer.ps1
title Drugie Zycie
for /f "tokens=2 delims=:." %%a in ('chcp') do set "DZ_CP=%%a"
chcp 65001 >nul
set "DZ_PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not exist "%~dp0narzedzia\komputer.ps1" goto brak
if not exist "%DZ_PS%" goto brakps
"%DZ_PS%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0narzedzia\komputer.ps1" -Raport
set "DZ_KOD=%ERRORLEVEL%"
goto koniec

:brak
echo.
echo Nie widze folderu "narzedzia" obok tego pliku.
echo Jesli gra jest w archiwum zip, najpierw wypakuj cale archiwum.
set "DZ_KOD=2"
goto koniec

:brakps
echo Nie ma Windows PowerShell 5.1: %DZ_PS%
set "DZ_KOD=2"

:koniec
if defined DZ_CP chcp %DZ_CP% >nul
echo.
pause
exit /b %DZ_KOD%
