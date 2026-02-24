@echo off
@REM ── Maven Wrapper for Antigravity Anime Tracker ──
if "%OS%"=="Windows_NT" setlocal

@REM Auto-detect JAVA_HOME if not set
if not defined JAVA_HOME (
    if exist "C:\Program Files\Java\jdk-17" (
        set "JAVA_HOME=C:\Program Files\Java\jdk-17"
    )
)

set "MAVEN_HOME=%USERPROFILE%\.m2\wrapper\dists\apache-maven-3.9.6"
if exist "%MAVEN_HOME%\bin\mvn.cmd" (
    "%MAVEN_HOME%\bin\mvn.cmd" %*
) else (
    echo ERROR: Maven not found at %MAVEN_HOME%.
    echo Please run: powershell -File download-maven.ps1
)

if "%OS%"=="Windows_NT" endlocal
