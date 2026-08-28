@echo off
setlocal
cd /d %~dp0

echo ==========================================
echo Smile Dental - first time setup
echo ==========================================
where py >nul 2>nul
if %errorlevel%==0 (set PY=py -3) else (set PY=python)
if not exist ".venv\Scripts\python.exe" (
  echo Creating a private Python environment...
  %PY% -m venv .venv
  if errorlevel 1 goto :error
)
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto :error
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
set /p SMILE_ADMIN_PASSWORD=Enter your Smile Dental admin password (min 8 chars): 
set /p SMILE_CLINIC_PASSWORD=Enter the shared clinic password (min 8 chars): 
if "%SMILE_ADMIN_PASSWORD%"=="" set SMILE_ADMIN_PASSWORD=SmileAdmin2026!
if "%SMILE_CLINIC_PASSWORD%"=="" set SMILE_CLINIC_PASSWORD=SmileClinic2026!

.venv\Scripts\python.exe manage.py makemigrations accounts clinic patient_portal admin_portal
if errorlevel 1 goto :error
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 goto :error
set SMILE_ADMIN_PASSWORD=%SMILE_ADMIN_PASSWORD%
set SMILE_CLINIC_PASSWORD=%SMILE_CLINIC_PASSWORD%
.venv\Scripts\python.exe manage.py populatedb
if errorlevel 1 goto :error

>LOGIN_DETAILS.txt echo Smile Dental - local development login details
echo.>>LOGIN_DETAILS.txt
echo Administration: http://127.0.0.1:8000/manage/>>LOGIN_DETAILS.txt
echo Admin name: Paul Kermu>>LOGIN_DETAILS.txt
echo Admin password: %SMILE_ADMIN_PASSWORD%>>LOGIN_DETAILS.txt
echo.>>LOGIN_DETAILS.txt
echo Clinic access links:>>LOGIN_DETAILS.txt
echo Kampala: http://127.0.0.1:8000/clinic/kampala/>>LOGIN_DETAILS.txt
echo Entebbe: http://127.0.0.1:8000/clinic/entebbe/>>LOGIN_DETAILS.txt
echo Jinja: http://127.0.0.1:8000/clinic/jinja/>>LOGIN_DETAILS.txt
echo Mbarara: http://127.0.0.1:8000/clinic/mbarara/>>LOGIN_DETAILS.txt
echo Clinic login name is the exact clinic name shown on that page.>>LOGIN_DETAILS.txt
echo Clinic password: %SMILE_CLINIC_PASSWORD%>>LOGIN_DETAILS.txt
echo.>>LOGIN_DETAILS.txt
echo Patient sign-in: http://127.0.0.1:8000/account/sign-in/>>LOGIN_DETAILS.txt
echo Patients create their own account and password.>>LOGIN_DETAILS.txt
echo Demo patient: mariam.n@sample.ug / PatientDemo2026!>>LOGIN_DETAILS.txt

set SMILE_ADMIN_PASSWORD=
set SMILE_CLINIC_PASSWORD=

echo.
echo Setup complete. Login details were saved to LOGIN_DETAILS.txt
echo Public website: http://127.0.0.1:8000/
echo Administration:    http://127.0.0.1:8000/manage/
echo Patient sign-in:  http://127.0.0.1:8000/account/sign-in/
echo.
echo Run run_windows.bat to start the website.
pause
exit /b 0
:error
echo.
echo Setup failed. Read the error above.
pause
exit /b 1
