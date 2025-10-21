@echo off
REM Copyright (c) 2012-2024, EnterpriseDB Corporation.  All rights reserved
echo NOTE: You must start this script as a Administrator
echo       or from the Administrator console.
echo       If you have not started this as a administrator,
echo       then it will not run successfully.


SET PYTHONHOME="@@LP_PYTHON_HOME@@"
SET PYTHONPATH="@@LP_PYTHON_HOME@@"
SET PATH="@@LP_PYTHON_HOME@@";"D:\Dark Web\Postgresql\apache\bin";%PATH%

"D:\Dark Web\Postgresql\apache\bin\httpd.exe" -k stop -n "PEMHTTPD-x64"
"D:\Dark Web\Postgresql\apache\bin\httpd.exe" -k uninstall -n "PEMHTTPD-x64"

