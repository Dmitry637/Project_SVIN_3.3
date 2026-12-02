@echo off
python tests\build_binary.py tests\examples\copy_array.hex copy_array.bin
if errorlevel 1 exit /b 1
python main.py --program copy_array.bin --dump memory.json --start 128 --end 172
