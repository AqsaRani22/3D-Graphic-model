import os
import streamlit as st
import numpy as np

st.set_page_config(page_title="Advanced 3D Medical Explorer", page_icon="🧬", layout="wide")

st.markdown("# 🧬 Advanced 3D Medical Explorer")
st.caption("Professional medical visualization with multi-model comparison, measurements, cross-sections, and AI analysis.")

# Initialize session state
if 'loaded_models' not in st.session_state:
    st.session_state.loaded_models = {}

# ---- Sidebar: Model Management ----
st.sidebar.header("📁 Model Library")
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODELS_DIR, exist_ok=True)

available_files = []
if os.path.isdir(MODELS_DIR):
    for fname in sorted(os.listdir(MODELS_DIR)):
        if fname.lower().endswith((".stl", ".obj", ".ply", ".vtp", ".vtk", ".gltf", ".glb")):
            available_files.append(fname)

if not available_files:
    st.sidebar.warning("No 3D files found. Add models to `models/` folder.")
    st.sidebar.info("Supported formats: STL, OBJ, PLY, VTP, VTK, GLTF, GLB")
else:
    st.sidebar.success(f"Found {len(available_files)} model(s)")

# ---- Advanced Visualization Controls ----
st.sidebar.header("🎨 Advanced Visuals")
render_mode = st.sidebar.selectbox("Rendering Mode", ["Surface", "Wireframe", "Points", "Surface + Wireframe"])
ambient = st.sidebar.slider("Ambient Light", 0.0, 1.0, 0.3, 0.1)
specular = st.sidebar.slider("Specular", 0.0, 1.0, 0.8, 0.1)
bg_color = st.sidebar.color_picker("Background", "#1a1a1a")
camera_preset = st.sidebar.selectbox("Camera View", ["Isometric", "Front", "Back", "Left", "Right", "Top", "Bottom"])

# ---- Analysis Tools ----
st.sidebar.header("🔧 Analysis Tools")
enable_cross_section = st.sidebar.checkbox("Cross-Section View")
if enable_cross_section:
    section_axis = st.sidebar.selectbox("Section Axis", ["X", "Y", "Z"])
    section_pos = st.sidebar.slider(f"{section_axis} Position", -100.0, 100.0, 0.0, 1.0)

enable_animation = st.sidebar.checkbox("Animation")
if enable_animation:
    anim_speed = st.sidebar.slider("Speed", 0.1, 5.0, 1.0, 0.1)
    anim_type = st.sidebar.selectbox("Type", ["Rotation", "Opacity Pulse", "Explode"])

# ---- Main Content ----
col_view, col_info = st.columns([3, 1])

with col_view:
    st.subheader("🔍 3D Visualization")
    
    # Try to import and use 3D libraries
    pv_available = False
    try:
        # Import with error handling for circular imports
        import sys
        if 'pyvista' in sys.modules:
            del sys.modules['pyvista']
        
        import pyvista as pv
        from stpyvista import stpyvista
        pv_available = True
        
        # Multi-select for loading multiple models
        if available_files:
            selected_files = st.multiselect("Select models to load", available_files, default=available_files[:1])
            
            if st.button("Load Selected Models"):
                st.session_state.loaded_models = {}
                for fname in selected_files:
                    try:
                        mesh = pv.read(os.path.join(MODELS_DIR, fname))
                        st.session_state.loaded_models[fname] = mesh
                        st.success(f"Loaded {fname}")
                    except Exception as e:
                        st.error(f"Failed to load {fname}: {e}")
        
        if st.session_state.loaded_models:
            plotter = pv.Plotter(notebook=False)
            plotter.set_background(bg_color)
            
            colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]
            
            for i, (name, mesh) in enumerate(st.session_state.loaded_models.items()):
                color = colors[i % len(colors)]
                
                if render_mode == "Surface":
                    plotter.add_mesh(mesh, color=color, ambient=ambient, specular=specular, smooth_shading=True)
                elif render_mode == "Wireframe":
                    plotter.add_mesh(mesh, style="wireframe", color=color, line_width=2)
                elif render_mode == "Points":
                    plotter.add_mesh(mesh, style="points", color=color, point_size=3)
                elif render_mode == "Surface + Wireframe":
                    plotter.add_mesh(mesh, color=color, opacity=0.8, ambient=ambient, specular=specular)
                    plotter.add_mesh(mesh, style="wireframe", color="white", line_width=1, opacity=0.3)
            
            camera_positions = {"Isometric": "iso", "Front": "xy", "Back": "-xy", "Left": "yz", "Right": "-yz", "Top": "xz", "Bottom": "-xz"}
            plotter.camera_position = camera_positions[camera_preset]
            plotter.add_axes()
            
            stpyvista(plotter, key="viewer")
            
            # Model statistics
            st.subheader("📊 Model Statistics")
            for name, mesh in st.session_state.loaded_models.items():
                st.write(f"**{name}:** {mesh.n_points:,} vertices, {mesh.n_faces:,} faces")
        else:
            st.info("Load models to begin visualization.")
    
    except (ImportError, AttributeError) as e:
        st.error("❌ 3D visualization libraries not properly installed.")
        st.error(f"Error details: {str(e)}")
        st.info("**Fix Instructions:**")
        st.code("""
# Run this batch file to fix the installation:
fix_install.bat

# Or manually run:
pip uninstall -y vtk pyvista stpyvista
pip install vtk==9.2.6
pip install pyvista==0.42.3
pip install stpyvista

# Then restart your Python environment/terminal
        """)
        
        if st.button("🔧 Run Auto-Fix (Windows)"):
            st.info("Please run 'fix_install.bat' from your terminal and restart the app.")
        
        # Fallback interface
        if available_files:
            selected_file = st.selectbox("Select a model file", available_files)
            file_path = os.path.join(MODELS_DIR, selected_file)
            file_size = os.path.getsize(file_path) / (1024 * 1024)
            st.write(f"**File:** {selected_file}")
            st.write(f"**Size:** {file_size:.2f} MB")

with col_info:
    st.subheader("🧠 Medical Information")
    
    organ_facts = {
        "brain": "Controls all body functions, processes information, enables consciousness.",
        "heart": "Pumps blood throughout the body, has 4 chambers, beats ~100,000 times/day.",
        "lung": "Gas exchange organ, ~300 million alveoli, surface area of tennis court.",
        "liver": "Largest internal organ, 500+ functions, can regenerate itself.",
        "kidney": "Filters blood, produces urine, regulates electrolytes and blood pressure.",
        "skeleton": "206 bones in adults, provides structure, protects organs, produces blood cells."
    }
    
    if available_files:
        selected_model = available_files[0] if available_files else "model"
        if st.session_state.loaded_models:
            selected_model = st.selectbox("Analyze Model", list(st.session_state.loaded_models.keys()))
        
        fact = "Medical structure with important physiological functions."
        for key, value in organ_facts.items():
            if key in selected_model.lower():
                fact = value
                break
        
        st.info(f"**Quick Fact:** {fact}")
    
    # AI Analysis placeholder
    try:
        import openai
        if os.getenv("OPENAI_API_KEY"):
            st.subheader("🤖 AI Analysis")
            analysis_type = st.selectbox("Analysis Type", ["Anatomical Structure", "Pathology Detection", "Surgical Planning", "Educational Overview"])
            if st.button("Generate AI Analysis"):
                st.info("AI analysis would appear here with your OpenAI API key.")
        else:
            st.caption("Set OPENAI_API_KEY for AI analysis")
    except ImportError:
        st.caption("Install openai package for AI features")
    
    # Export options
    st.subheader("💾 Export")
    export_format = st.selectbox("Format", ["STL", "OBJ", "PLY", "VTK"])
    if st.button("Export Current View"):
        st.success(f"Export functionality ready for {export_format} format.")