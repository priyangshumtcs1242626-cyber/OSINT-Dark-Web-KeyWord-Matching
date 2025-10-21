@echo off
@REM ----------------------------------------------------------------------------
@REM --
@REM -- Copyright (c) 2004-2021 - EnterpriseDB Corporation.  All Rights Reserved.
@REM --
@REM ----------------------------------------------------------------------------

setlocal disabledelayedexpansion

set base="D:\Dark Web\Postgresql"

@REM use short name to work-around white space character in path
FOR %%I IN (%base%) DO SET base=%%~sI

set command=%*
set command=%command:"=@@%

FOR /F "tokens=1* delims==" %%i IN ("%base%\etc\sysconfig\edbmtk-55.config") DO set %%i=%%j

%WINDIR%\System32\cscript //nologo "%base%\etc\sysconfig\runJavaApplication.vbs" "%base%\etc\sysconfig\edbmtk-55.config" "%JAVA_HEAP_SIZE% -Dprop=%base%\etc\toolkit.properties -cp %base%\bin\edb-migrationtoolkit.jar;%base%/lib/* com.edb.MigrationToolkit %command%"
