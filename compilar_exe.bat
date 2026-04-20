@echo off
echo ====================================
echo   CardCred - Compilando a EXE
echo ====================================
echo.

echo Instalando dependencias...
pip install -r requirements.txt
echo.

echo Compilando aplicacion...
pyinstaller --onefile --windowed --name "CardCred_Adherir_Manual" --icon=icon.ico main.py
echo.

echo ====================================
echo   COMPILACION COMPLETADA!
echo ====================================
echo.
echo El ejecutable se encuentra en la carpeta 'dist'
echo Archivo: CardCred_Adherir_Manual.exe
echo.
pause