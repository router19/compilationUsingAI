import os
import shutil
import subprocess
import platform

def main():
    # Verify we're on Windows
    if platform.system().lower() != 'windows':
        print("This script must be run on Windows!")
        return

    # Create directories
    if not os.path.exists('dist'):
        os.makedirs('dist')
    if not os.path.exists('build'):
        os.makedirs('build')

    # Build executable using PyInstaller
    print("Building Windows executable...")
    subprocess.run(['pyinstaller', '--onefile', 'dissolution_tool.py', '--name', 'pdf_to_csv'])

    # Create distribution directory structure
    dist_dir = 'dissolution_tool'
    if os.path.exists(dist_dir):
        shutil.rmtree(dist_dir)
    os.makedirs(dist_dir)
    os.makedirs(os.path.join(dist_dir, 'input'))
    os.makedirs(os.path.join(dist_dir, 'output'))
    os.makedirs(os.path.join(dist_dir, 'template'))

    # Copy files
    print("\nCopying files to distribution folder...")
    shutil.copy('dist/pdf_to_csv.exe', dist_dir)
    shutil.copy('template/template.json', os.path.join(dist_dir, 'template'))
    
    # Copy additional Python scripts
    shutil.copy('pdf_to_tables.py', dist_dir)
    shutil.copy('process_tables.py', dist_dir)

    # Create README
    readme_content = """Dissolution Data Extraction Tool (Windows)
====================================

This tool extracts dissolution data from PDF files and saves it to CSV format.

Contents:
---------
1. pdf_to_csv.exe: Main executable tool
2. template/template.json: Template file defining data points
3. input/: Place your PDF files here
4. output/: CSV files will be generated here

Usage:
------
1. Place your PDF files in the 'input' directory
2. Double-click pdf_to_csv.exe
   Or from Command Prompt:
   ```
   pdf_to_csv.exe --input_dir input --output_file output/result.csv --template_file template/template.json
   ```

Output:
-------
The tool will create a CSV file with the following data for each batch:
- Mean values for all time points
- Minimum values for all time points
- Maximum values for all time points
- Batch information (name, strength, apparatus details, etc.)

Notes:
------
- Make sure the PDF files contain dissolution data in the expected format
- The tool requires read/write permissions in its directory
"""

    with open(os.path.join(dist_dir, 'README.txt'), 'w') as f:
        f.write(readme_content)

    # Create zip file
    print("Creating zip archive...")
    shutil.make_archive('dissolution_tool_windows', 'zip', '.', dist_dir)

    print("\nWindows distribution package created successfully!")
    print("The package is available as: dissolution_tool_windows.zip")

if __name__ == "__main__":
    main()
