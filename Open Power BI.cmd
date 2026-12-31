@echo off
cd /d "%~dp0"
if exist "%~dp0powerbi\Product.pbix" (
    start "" "%~dp0powerbi\Product.pbix"
) else (
    start "" "%~dp0powerbi\Product.pbip"
)
