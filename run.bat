@echo off
title DOCTOR TOKEN ($DOCTOR) — Founder Ali Ahmed
echo ====================================================================
echo  DOCTOR TOKEN ($DOCTOR) BIO-MINING PLATFORM
echo  Founder: Ali Ahmed ^| Copyright (C) 2026 Doctor Token
echo ====================================================================
echo.
echo Installing / checking requirements...
python -m pip install -r requirements.txt
echo.
echo Seeding genesis data and verified addresses...
python seed_data.py
echo.
echo Starting Flask Application Server...
python app.py
pause

