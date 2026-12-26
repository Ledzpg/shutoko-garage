@echo off
rem Abre o Shutoko Garage (garagem e editor de save do Tokyo Xtreme Racer 2025).
rem Procura um Python que ja tenha as bibliotecas do programa; se nenhum tiver, instala.
cd /d "%~dp0"

for %%P in ("py -3.13" "py -3" "python") do (
    %%~P -c "import customtkinter, PIL, reportlab, fontTools" >nul 2>&1 && (
        %%~P gui.py
        goto :fim
    )
)

echo Installing the missing libraries / Instalando as bibliotecas que faltam: customtkinter, pillow, reportlab, fonttools
py -3 -m pip install customtkinter pillow reportlab fonttools 2>nul || python -m pip install customtkinter pillow reportlab fonttools
for %%P in ("py -3" "python") do (
    %%~P -c "import customtkinter, PIL, reportlab, fontTools" >nul 2>&1 && (
        %%~P gui.py
        goto :fim
    )
)
echo.
echo Could not start. Install Python 3 from python.org and run:  pip install customtkinter pillow reportlab fonttools
echo Nao foi possivel iniciar. Instale o Python 3 de python.org e rode o comando acima.
pause
goto :eof

:fim
if errorlevel 1 (
    echo.
    echo The program ended with an error. See the message above.
    echo O programa terminou com erro. Veja a mensagem acima.
    pause
)
