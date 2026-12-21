@echo off
setlocal
set "PROJECT_ROOT=%~dp0..\.."
set "UE_ROOT=C:\Program Files\Epic Games\UE_5.6"
if not exist "%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe" (
  echo Unreal Engine 5.6 was not found at:
  echo %UE_ROOT%
  echo Edit UE_ROOT in this script to match your installation.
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
