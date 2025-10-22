@echo off
echo Installing 3D visualization libraries...

echo Uninstalling existing packages...
pip uninstall -y vtk pyvista stpyvista

echo Installing specific versions...
pip install vtk==9.2.6
pip install pyvista==0.42.3
pip install stpyvista

echo Installation complete!
pause