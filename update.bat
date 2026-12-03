@echo off
rem Refresh the dashboard after replacing "1. SALES FILE\Business Performance Report.xlsx" and "1. SALES FILE\Day wise Sales GP Trend.xlsx".
rem Reads the source files, updates data\ and pushes it to GitHub (Pages and Coolify redeploy).
rem A finished month is frozen in data\archive\<YYYY-MM> when the data of the next month comes in, and never changes again.
cd /d "%~dp0"
set "PATH=C:\Program Files\nodejs;C:\Program Files\Git\cmd;%PATH%"

rem keep a copy of the data, so a finished month can be frozen and a failed update undone
python scripts\month_guard.py save || goto :fail
python scripts\extract.py || goto :restore
python scripts\extract_daily.py || goto :restore
python scripts\extract_stores.py || goto :restore
python scripts\extract_outlet_cat.py || goto :restore
rem check the new data; when the month has changed, freeze the previous month
python scripts\month_guard.py finish || goto :restore

git add data
git diff --cached --quiet && (echo No changes in the data. & goto :done)
for /f %%d in ('python -c "import json;print(json.load(open('data/report.json',encoding='utf-8'))['asOf'])"') do set ASOF=%%d
git commit -m "Data update till %ASOF%" || goto :fail
git push || goto :fail
echo.
echo Pushed. GitHub Pages will publish the new numbers in about 2 minutes:
echo https://kaziradin.github.io/SHWAPNO_SALES_REPORT/
echo and Coolify: https://bpr.shwapno.app/
goto :done

:restore
python scripts\month_guard.py restore
:fail
echo.
echo Something went wrong - see the message above.
:done
pause
