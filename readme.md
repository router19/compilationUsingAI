On a Windows machine, create a new directory and copy these files:
dissolution_tool.py
pdf_to_tables.py
process_tables.py
build_package_windows.py
template/template.json


Set up Python environment on Windows:
python -m venv .venv
.venv\Scripts\activate
pip install pdfplumber pyinstaller


Run the Windows build script:
python build_package_windows.py

This will create dissolution_tool_windows.zip containing:

Windows executable (pdf_to_csv.exe)
Template directory with template.json
Input and output directories
Windows-specific README
The Windows users will be able to run the tool by either:

Double-clicking the executable
Running from Command Prompt with arguments
