@echo off
title AI-Trailer Generator
color 0A

:menu
cls
echo ========================================
echo   AI-TRAILER GENERATOR
echo ========================================
echo.
echo 1. Start Web Interface (Flask App)
echo 2. Generate Trailer (Command Line)
echo 3. Test TTS Narration
echo 4. Check Copyright Safety
echo 5. Test Overlays
echo 6. Clear Cache
echo 7. Exit
echo.
echo ========================================
set /p choice="Select option (1-7): "

if "%choice%"=="1" goto web
if "%choice%"=="2" goto cli
if "%choice%"=="3" goto tts
if "%choice%"=="4" goto copyright
if "%choice%"=="5" goto test
if "%choice%"=="6" goto cache
if "%choice%"=="7" goto end
echo Invalid choice. Please try again.
timeout /t 2 >nul
goto menu

:web
cls
echo Starting Web Interface...
echo Opening http://localhost:5001 in your browser...
start http://localhost:5001
py -3 app.py
goto menu

:cli
cls
echo Starting Command Line Trailer Generator...
python make_trailer.py
pause
goto menu

:tts
cls
echo ========================================
echo   TTS NARRATION TEST
echo ========================================
echo.
echo Testing TTS engine...
python tts_utils.py
echo.
echo TTS test complete!
echo Generated audio saved to: cache\tts\test_en.mp3
echo.
pause
goto menu

:copyright
cls
echo ========================================
echo   COPYRIGHT SAFETY CHECK
echo ========================================
echo.
python copyright_mitigation.py
echo.
pause
goto menu

:test
cls
echo ========================================
echo   OVERLAY GENERATION TEST
echo ========================================
echo.
python test_overlays.py
echo.
pause
goto menu

:cache
cls
echo ========================================
echo   CLEAR CACHE
echo ========================================
echo.
echo Clearing overlay cache...
python -c "import cache_utils; cache_utils.clear_overlay_cache(); print('Cache cleared successfully!')"
echo.
pause
goto menu

:end
cls
echo.
echo Thank you for using AI-Trailer Generator!
echo.
timeout /t 2 >nul
exit
