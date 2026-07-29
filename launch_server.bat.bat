@echo off
title Anime Dashboard Server
:: 1. Navigate to your dedicated database project folder
cd "C:\Users\aaron\Desktop\Anime-database"

:: 2. Initialize and activate your default Anaconda environment branch
call "C:\Users\aaron\anaconda3\Scripts\activate.bat"

:: 3. Start the Streamlit application engine in the background
start /b streamlit run anime_ranking.py --server.port 8501 --server.headless true

:: 4. Pause briefly to allow the web worker to bind to port 8501
timeout /t 5 >nul

:: 5. Launch the high-speed global Ngrok network tunnel proxy
"%USERPROFILE%\Downloads\ngrok.exe" http 8501
