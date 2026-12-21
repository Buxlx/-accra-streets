@echo off
setlocal
set "PROJECT_ROOT=%~dp0..\.."

rem Default to the project's required Unreal Engine 5.8 installation.
rem Override ACCRA_UE_ROOT if Unreal is installed in a custom location.
if not defined ACCRA_UE_ROOT set "ACCRA_UE_ROOT=C:\Program Files\Epic Games\UE_5.8"
set "UE_ROOT=%ACCRA_UE_ROOT%"

if not exist "%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe" (
  echo Unreal Engine 5.8 was not found at:
  echo %UE_ROOT%
  echo Set ACCRA_UE_ROOT to your Unreal Engine 5.8 installation folder.
  exit /b 1
)
pushd "%PROJECT_ROOT%"
call "%UE_ROOT%\Engine\Build\BatchFiles\Build.bat" AccraStreetsEditor Win64 Development "%PROJECT_ROOT%\AccraStreets.uproject" -WaitMutex
if errorlevel 1 (
  echo Native Accra Streets editor build failed. Check the compiler output above.
  popd
  exit /b 1
)
start "" "%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe" "%PROJECT_ROOT%\AccraStreets.uproject" -ExecutePythonScript="%PROJECT_ROOT%\Tools\unreal\create_native_preview_map.py"
popd
endlocal
