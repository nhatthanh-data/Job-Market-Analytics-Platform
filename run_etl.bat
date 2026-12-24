@echo off

cd /d D:\Data_Engineer\project_v2

if errorlevel 1 exit /b 1

echo BAT DAU CHAY ETL

docker info >nul 2>&1

if errorlevel 1 (
    echo Docker Engine chua san sang
    exit /b 1
)

echo Khoi dong MySQL...
docker compose up -d mysql

if errorlevel 1 exit /b 1

echo Bat dau ETL...
docker compose up --force-recreate --no-deps etl

set ETL_EXIT_CODE=%ERRORLEVEL%

echo ETL ket thuc voi exit code %ETL_EXIT_CODE%

exit /b %ETL_EXIT_CODE%