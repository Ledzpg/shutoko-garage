@echo off
rem Abre o Shutoko Garage (garagem e editor de save do Tokyo Xtreme Racer 2025).
rem Procura um Python que ja tenha o customtkinter e o pillow; se nenhum tiver, instala.
cd /d "%~dp0"

for %%P in ("py -3.13" "py -3" "python") do (
    %%~P -c "import customtkinter, PIL" >nul 2>&1 && (
        %%~P gui.py
        goto :fim
    )
)

echo Faltam bibliotecas (customtkinter, pillow). Instalando...
py -3 -m pip install customtkinter pillow 2>nul || python -m pip install customtkinter pillow
for %%P in ("py -3" "python") do (
    %%~P -c "import customtkinter, PIL" >nul 2>&1 && (
        %%~P gui.py
        goto :fim
    )
)
echo.
echo Nao foi possivel iniciar. Instale o Python 3 (python.org) e rode: pip install customtkinter pillow
pause
goto :eof

:fim
if errorlevel 1 (
    echo.
    echo O programa terminou com erro. Veja a mensagem acima.
    pause
)
