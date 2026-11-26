@echo off
rem Windows: de um duplo clique neste arquivo para iniciar o site.
cd /d "%~dp0"
set PY=py -3
where py >nul 2>nul || set PY=python
if not exist .venv\Scripts\python.exe %PY% -m venv .venv || goto erro
.venv\Scripts\python.exe -m pip install -q -r requirements.txt || goto erro
echo Site:   http://127.0.0.1:5000
echo Painel: http://127.0.0.1:5000/admin
.venv\Scripts\python.exe app.py
pause
exit /b
:erro
echo Falha ao preparar o ambiente. Confira se o Python 3.10+ esta instalado.
pause
