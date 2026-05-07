@echo off
set "TEMP=E:\temp_pip"
set "TMP=E:\temp_pip"
if not exist "E:\temp_pip" mkdir "E:\temp_pip"
echo Installing dependencies using E:\temp_pip for temporary files...
pip install --cache-dir="E:\temp_pip\cache" -r requirements.txt
echo Starting Rynox Clone...
python app.py
pause
