import os
import shutil
import subprocess

def build_package():
    # Create distribution directory
    dist_dir = "dissolution_tool"
    if os.path.exists(dist_dir):
        shutil.rmtree(dist_dir)
    os.makedirs(dist_dir)
    
    # Build executable using PyInstaller
    print("Building executable...")
    subprocess.run([
        "pyinstaller",
        "--onefile",
        "--clean",
        "--name=dissolution_tool",
        "dissolution_tool.py"
    ], check=True)
    
    # Create package structure
    print("\nCreating package structure...")
    os.makedirs(os.path.join(dist_dir, "input"))
    os.makedirs(os.path.join(dist_dir, "output"))
    
    # Copy files to package
    shutil.copy("dist/dissolution_tool", dist_dir)
    shutil.copy("README.md", dist_dir)
    
    # Create zip file
    print("\nCreating zip package...")
    shutil.make_archive("dissolution_tool", "zip", base_dir=dist_dir)
    
    print("\nPackage created successfully: dissolution_tool.zip")

if __name__ == "__main__":
    build_package()
