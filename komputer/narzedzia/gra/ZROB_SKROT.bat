@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Skrot do gry na pulpicie. Tylko litery ASCII: polskie napisy pokazuje skrot.ps1
title Drugie Zycie
for /f "tokens=2 delims=:." %%a in ('chcp') do set "DZ_CP=%%a"
chcp 65001 >nul
set "DZ_PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not exist "%~dp0narzedzia\skrot.ps1" goto brak
"%DZ_PS%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0narzedzia\skrot.ps1" -Gracz
set "DZ_KOD=%ERRORLEVEL%"
goto koniec

:brak
echo.
echo Nie widze calej gry obok tego pliku.
echo Skopiuj caly folder z gra. Jesli jest w archiwum zip, najpierw wypakuj cale archiwum.
set "DZ_KOD=2"

:koniec
if defined DZ_CP chcp %DZ_CP% >nul
echo.
pause
exit /b %DZ_KOD%
