@echo off
echo Instalando dependencias (si es necesario)...
pip install -r requirements.txt
echo.
echo Ejecutando CardCred en modo desarrollo...
python main.py
pause