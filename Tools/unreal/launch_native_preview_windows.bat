@echo off
setlocal EnableExtensions
for %%I in ("%~dp0..\..") do set "PROJECT_ROOT=%%~fI"

rem Unreal Engine 5.8 is required. Override for a custom installation path.
if not defined ACCRA_UE_ROOT set "ACCRA_UE_ROOT=C:\Program Files\Epic Games\UE_5.8"
set "UE_ROOT=%ACCRA_UE_ROOT%"
set "EDITOR=%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe"
set "BUILD=%UE_ROOT%\Engine\Build\BatchFiles\Build.bat"
set "LOG_DIR=%PROJECT_ROOT%\Saved\Logs"
set "SETUP_SCRIPT=%PROJECT_ROOT%\Tools\unreal\create_native_preview_map.py"

if not exist "%EDITOR%" (
  echo [Accra Streets] Unreal Engine 5.8 was not found:
  echo %EDITOR%
  echo Set ACCRA_UE_ROOT to the UE_5.8 installation folder.
  pause
  exit /b 1
)
if not exist "%PROJECT_ROOT%\AccraStreets.uproject" (
  echo [Accra Streets] AccraStreets.uproject is missing from %PROJECT_ROOT%
  pause
  exit /b 1
)
if not exist "%SETUP_SCRIPT%" (
  echo [Accra Streets] Native map setup script is missing:
  echo %SETUP_SCRIPT%
  pause
  exit /b 1
)

if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"
pushd "%PROJECT_ROOT%"
echo [Accra Streets] Building the Unreal Engine 5.8 editor target...
call "%BUILD%" AccraStreetsEditor Win64 Development "%PROJECT_ROOT%\AccraStreets.uproject" -WaitMutex
if errorlevel 1 (
  echo [Accra Streets] C++ build failed. See the compiler output above.
  popd
  pause
  exit /b 1
)

echo [Accra Streets] Launching Unreal Editor and generating the native preview map...
echo [Accra Streets] Setup log: %LOG_DIR%\AccraStreetsNativePreview.log
"%EDITOR%" "%PROJECT_ROOT%\AccraStreets.uproject" -log -stdout -FullStdOutLogOutput -abslog="%LOG_DIR%\AccraStreetsNativePreview.log" -ExecutePythonScript="%SETUP_SCRIPT%"
set "EDITOR_EXIT=%ERRORLEVEL%"
if not "%EDITOR_EXIT%"=="0" (
  echo [Accra Streets] Unreal Editor exited with code %EDITOR_EXIT%.
  echo Check %LOG_DIR%\AccraStreetsNativePreview.log for the exact error.
  popd
  pause
  exit /b %EDITOR_EXIT%
)
popd
endlocal
