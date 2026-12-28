@echo off
setlocal
if not exist "%~dp0output\Madao.blend" (
    echo Download Madao.blend from Releases into the output folder.
    pause
    exit /b 1
)
if defined BLENDER_EXE if exist "%BLENDER_EXE%" goto run
set "BLENDER_EXE=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
if exist "%BLENDER_EXE%" goto run
for %%I in (blender.exe) do set "BLENDER_EXE=%%~$PATH:I"
if defined BLENDER_EXE goto run
echo Select the Blender 4.5 executable or set BLENDER_EXE.
for /f "usebackq delims=" %%I in (`powershell.exe -NoProfile -STA -Command "Add-Type -AssemblyName System.Windows.Forms; $f=New-Object System.Windows.Forms.OpenFileDialog; $f.Filter='Blender executable|blender.exe'; if($f.ShowDialog() -eq 'OK'){$f.FileName}"`) do set "BLENDER_EXE=%%I"
if not defined BLENDER_EXE exit /b 1
:run
start "" "%BLENDER_EXE%" --disable-autoexec "%~dp0output\Madao.blend" --python "%~dp0src\views.py"
