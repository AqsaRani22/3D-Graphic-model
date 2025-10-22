@echo off
echo Fixing PyVista installation...

echo Step 1: Complete cleanup...
pip uninstall -y vtk pyvista stpyvista matplotlib pillow

echo Step 2: Installing VTK first...
pip install vtk==9.2.6

echo Step 3: Installing PyVista...
pip install pyvista==0.42.3

echo Step 4: Installing stpyvista...
pip install stpyvista

echo Step 5: Installing supporting packages...
pip install matplotlib pillow

echo Installation complete! Please restart your Python environment.
pause