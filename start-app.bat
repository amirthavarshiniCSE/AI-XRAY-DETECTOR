@echo off
rem Starts the database, backend and website, then opens the app.
rem Anything that is already running is left alone.
setlocal
set "MONGOD=C:\Program Files\MongoDB\Server\8.3\bin\mongod.exe"
set "DATA=%USERPROFILE%\cxr-mongo-data"
if not exist "%DATA%" mkdir "%DATA%"

netstat -ano | findstr /R /C:":27017 .*LISTENING" >nul || start "Database - keep open" "%MONGOD%" --dbpath "%DATA%" --bind_ip 127.0.0.1 --quiet
netstat -ano | findstr /R /C:":8000 .*LISTENING" >nul || start "Backend - keep open" /D "%~dp0backend" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --port 8000 --no-access-log"
netstat -ano | findstr /R /C:":5173 .*LISTENING" >nul || start "Website - keep open" /D "%~dp0frontend" cmd /k "npm run dev"

echo Starting the app. This takes about half a minute...
ping -n 31 127.0.0.1 >nul
start "" http://localhost:5173
