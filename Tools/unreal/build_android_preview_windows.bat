@echo off
setlocal EnableExtensions
for %%I in ("%~dp0..\..") do set "PROJECT_ROOT=%%~fI"

rem Unreal Engine 5.8 and its matching Android SDK/NDK/JDK are required.
if not defined ACCRA_UE_ROOT set "ACCRA_UE_ROOT=C:\Program Files\Epic Games\UE_5.8"
set "UE_ROOT=%ACCRA_UE_ROOT%"
set "EDITOR=%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
set "BUILD=%UE_ROOT%\Engine\Build\BatchFiles\Build.bat"
set "UAT=%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat"
set "SETUP_SCRIPT=%PROJECT_ROOT%\Tools\unreal\create_native_preview_map.py"
set "OUTPUT=%PROJECT_ROOT%\Build\Android"

if not exist "%EDITOR%" (
  echo [Accra Streets] Unreal Engine 5.8 commandlet was not found:
  echo %EDITOR%
  echo Install UE 5.8 and set ACCRA_UE_ROOT if it is installed elsewhere.
  pause
  exit /b 1
)
if not exist "%UAT%" (
  echo [Accra Streets] Unreal Automation Tool is missing: %UAT%
  pause
  exit /b 1
)
if not exist "%PROJECT_ROOT%\AccraStreets.uproject" (
  echo [Accra Streets] AccraStreets.uproject is missing.
  pause
  exit /b 1
)

pushd "%PROJECT_ROOT%"
echo [Accra Streets] Checking the Unreal 5.8 Android SDK, NDK and JDK with Turnkey...
call "%UAT%" Turnkey -command=VerifySdk -platform=Android -utf8output
if errorlevel 1 (
  echo [Accra Streets] Android toolchain verification failed.
  echo Open Unreal Engine 5.8, then Platforms ^> Android ^> SDK and install the engine-supported SDK, NDK and JDK.
  echo Re-run this script after Turnkey reports the Android SDK as valid.
  popd
  pause
  exit /b 1
)

echo [Accra Streets] Building UE 5.8 editor target before generating the Android map...
call "%BUILD%" AccraStreetsEditor Win64 Development "%PROJECT_ROOT%\AccraStreets.uproject" -WaitMutex
if errorlevel 1 (
  echo [Accra Streets] Editor C++ build failed. Resolve the compiler error before packaging Android.
  popd
  pause
  exit /b 1
)

echo [Accra Streets] Generating and saving the native coastal preview map...
"%EDITOR%" "%PROJECT_ROOT%\AccraStreets.uproject" -unattended -nop4 -nosplash -ExecutePythonScript="%SETUP_SCRIPT%"
if errorlevel 1 (
  echo [Accra Streets] Unreal map generation failed. Check the commandlet output above.
  popd
  pause
  exit /b 1
)

if not exist "%OUTPUT%" mkdir "%OUTPUT%"
echo [Accra Streets] Cooking and packaging Android ARM64 Development build...
call "%UAT%" BuildCookRun -project="%PROJECT_ROOT%\AccraStreets.uproject" -noP4 -platform=Android -clientconfig=Development -cook -build -stage -pak -package -archive -archivedirectory="%OUTPUT%" -map=/Game/Accra/Maps/L_AccraCoastalPreview -utf8output
if errorlevel 1 (
  echo [Accra Streets] Android packaging failed. Check the SDK/NDK/JDK setup in Unreal Project Settings ^> Platforms ^> Android.
  popd
  pause
  exit /b 1
)

echo.
echo [Accra Streets] Android package output:
echo %OUTPUT%
echo Copy the generated APK to your Android phone to install it.
popd
endlocal
