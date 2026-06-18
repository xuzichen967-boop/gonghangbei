@echo off
chcp 65001 >nul
python greenrisk_gnn.py --count 500 --out output
echo.
echo Demo finished. Open output\report.html to view the report.
pause
