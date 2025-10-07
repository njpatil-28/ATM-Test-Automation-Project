@echo off
:: ATM Test Automation - One-Click Setup and Run for New Laptop
:: Just double-click this file!

title ATM Test Automation - Quick Start

echo.
echo ================================================================
echo           ATM Test Automation - One-Click Setup
echo ================================================================
echo.
echo This will automatically:
echo   - Install Python packages
echo   - Check Firefox browser
echo   - Run ATM tests
echo   - Generate HTML report
echo.
echo This may take 3-5 minutes on first run...
echo.
pause

echo.
echo [1/3] Installing Python packages...
python -m pip install selenium pytest pytest-html webdriver-manager --quiet
if %errorlevel% neq 0 (
    echo WARNING: Some packages may have failed to install
    echo Continuing anyway...
)

echo.
echo [2/3] Running setup and verification...
python quick_start.py

echo.
echo [3/3] Opening test report (if available)...
if exist "ATM_Quick_Start_Report.html" (
    echo Opening test report in browser...
    start ATM_Quick_Start_Report.html
) else (
    echo No report found. Tests may not have run.
)

echo.
echo ================================================================
echo                        SETUP COMPLETE!
echo ================================================================
echo.
echo Your ATM test automation is ready to use!
echo.
echo To run tests again:
echo   - Double-click: run_tests.bat
echo   - Or command: python run_tests.py --all
echo.
echo Check the HTML report for detailed test results.
echo.
pause
exit