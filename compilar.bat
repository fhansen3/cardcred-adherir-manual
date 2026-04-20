@echo off
echo Compilando CardCred - Adherir Cliente Manual para Windows...
echo.
echo Instalando dependencias (si es necesario)...
call npm install
echo.
echo Compilando aplicacion...
call npm run build-win
echo.
echo Compilacion completada! Revisa la carpeta 'dist' para el instalador.
pause