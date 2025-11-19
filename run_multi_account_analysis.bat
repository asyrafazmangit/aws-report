@echo off
echo Setting up Multi-Account AWS Well-Architected Analysis...

REM Set AWS credentials for master account
REM SET AWS_ACCESS_KEY_ID=YOUR_ACCESS_KEY_HERE
REM SET AWS_SECRET_ACCESS_KEY=YOUR_SECRET_KEY_HERE
REM SET AWS_SESSION_TOKEN=YOUR_SESSION_TOKEN_HERE
SET AWS_DEFAULT_REGION=ap-southeast-1

echo Installing required packages...
python -m pip install -r requirements.txt

echo Starting Multi-Account AWS Well-Architected Analysis...
python multi_account_analyzer.py

echo.
echo Analysis completed! Check the generated Excel report.
pause