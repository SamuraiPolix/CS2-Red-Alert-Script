@echo off
echo Building CS2 Emergency Disconnect Script...

:: Compile the Python script into a standalone executable
pyinstaller --onefile --uac-admin --hidden-import charset_normalizer advanced.py

:: Move the executable from the dist folder to the current directory
echo Moving executable to the current directory...
move /Y dist\advanced.exe .\

:: Clean up the leftover PyInstaller folders and files
echo Cleaning up temporary build files...
rmdir /S /Q build
rmdir /S /Q dist
del /Q advanced.spec

echo.
echo Build complete! Your .exe is now in the main folder next to your .env file.
pause