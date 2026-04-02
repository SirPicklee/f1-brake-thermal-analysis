# 🏎️ F1 Brake Disc Thermal Analysis System

> **Advanced Physics-Based Simulation Platform for Formula 1 Brake Performance Optimization**

A comprehensive full-stack application combining finite element thermal analysis, real-time visualization, and AI-powered optimization for F1 brake disc systems. Built for engineering teams and motorsport professionals.

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-yellow.svg)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![Three.js](https://img.shields.io/badge/Three.js-r128-black.svg)](https://threejs.org/)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

---
## 📸 Screenshots
<img width="707" height="965" alt="Image" src="https://github.com/user-attachments/assets/468f9b32-b6e7-42c0-b823-cf40d11048a6" />

<img width="748" height="897" alt="Image" src="https://github.com/user-attachments/assets/411958cc-c70d-4463-8ff9-745086b7aca7" />

<img width="775" height="862" alt="Image" src="https://github.com/user-attachments/assets/266ad959-a23b-4e84-9bfd-2fbdcf137d90" />

<img width="778" height="980" alt="Image" src="https://github.com/user-attachments/assets/68e577d8-7b06-43b4-ad33-e9460741175d" />

<img width="433" height="866" alt="Image" src="https://github.com/user-attachments/assets/6c862457-2db0-44ce-bbde-a33cbaf4e943" />

<img width="888" height="548" alt="Image" src="https://github.com/user-attachments/assets/f3c9c993-a84c-46c1-97c8-aed2d0bd7b8e" />

<img width="646" height="533" alt="Image" src="https://github.com/user-attachments/assets/7ca82ebe-a798-4789-85df-40db8a011f32" />

<img width="639" height="526" alt="Image" src="https://github.com/user-attachments/assets/7cac934c-c5f3-48fc-8cb5-90a528f24615" />

<img width="625" height="467" alt="Image" src="https://github.com/user-attachments/assets/f6f8a703-dafb-410c-b5bc-6729ec452e19" />

## 🎯 Overview

This project delivers a **production-grade thermal analysis platform** specifically designed for F1 brake disc systems. It combines rigorous physics-based modeling with modern web technologies to provide engineers with actionable insights for:

- 🔥 **Thermal Management** - Real-time temperature distribution analysis
- ⚙️ **Component Optimization** - AI-driven configuration recommendations  
- 📊 **Race Strategy** - Pit stop planning and degradation prediction
- 🎮 **Interactive Visualization** - 3D models, heatmaps, and live telemetry

**Target Users:** F1 Teams, Motorsport Engineers, Racing Simulators, Technical Universities

---

## ✨ Key Features

### 🔬 Core Physics Engine (8 Features)
- **1D/2D Finite Element Method (FEM)** - Transient heat conduction solver
- **Material Fade Analysis** - Temperature-dependent friction modeling
- **Energy Balance Validation** - Thermodynamic consistency checks
- **Rain/Wet Conditions** - Enhanced cooling simulation
- **Disc Warping Risk** - Thermal gradient analysis
- **Internal Cooling Channels** - 4 channel configurations
- **Thermal Stress Analysis** - Von Mises stress calculation
- **Cooling Duct Optimizer** - Automated airflow optimization

### 🚀 Realism & Accuracy (5 Features)
- **Pad Wear Prediction** - Archard wear model with compound selection
- **Brake Balance Optimization** - Front/rear distribution analysis
- **Glazing Risk Assessment** - Surface degradation tracking
- **Compound Selection Advisor** - Soft/Medium/Hard trade-off analysis
- **Tire Temperature Correlation** - Brake-tire thermal interaction

### 🎮 Dynamic Simulation (3 Features)
- **Live Telemetry Dashboard** - F1-style real-time monitoring
- **Driver Input Simulation** - Aggressive/Smooth/Conservative profiles
- **Track Visualization** - Animated circuit maps with brake zones

### 🎯 Advanced Analytics (5 Features)
- **Side-by-Side Comparison** - Dual configuration analysis
- **Multi-Lap Degradation** - Extended stint simulation (10-50 laps)
- **Race Strategy Advisor** - Pit stop timing optimization
- **Predictive Maintenance** - Component life forecasting
- **AI-Powered Optimizer** - Machine learning-based recommendations

### 🎨 Visual Enhancements (4 Features)
- **Wear Progress Animation** - Real-time pad degradation visualization
- **Advanced Performance Charts** - Radar, gauge, and multi-axis plots
- **2D Temperature Heatmap** - Interactive radial distribution
- **3D Brake Disc Model** - WebGL-powered rotating visualization

---

## 🛠️ Tech Stack

### Backend (Python)
- **Flask** - REST API server
- **NumPy/SciPy** - Numerical computing and FEM solver
- **Flask-CORS** - Cross-origin resource sharing

### Frontend (JavaScript)
- **Vanilla JS** - No framework overhead for maximum performance
- **Chart.js** - Professional data visualization
- **Three.js** - 3D graphics rendering
- **Canvas API** - Custom heatmap rendering

### Physics Libraries
- Custom FEM implementation
- Thermal stress analysis module
- AI optimization engine

---

## 🚀 Quick Start

### Prerequisites
```bash
Python 3.9+
Node.js (for package management, optional)
Modern web browser (Chrome/Firefox recommended)
```

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/yourusername/f1-brake-thermal-analysis.git
cd f1-brake-thermal-analysis
```

**2. Set up Python backend**
```bash
cd backend
pip install -r requirements.txt
python api.py
```

Backend will start on `http://localhost:5000`

**3. Launch frontend**
```bash
cd frontend
# Open index.html in your browser
# OR use a simple HTTP server:
python -m http.server 5500
```

Frontend accessible at `http://localhost:5500`

**4. Run a simulation**
- Select track (Monaco, Monza, Spa, Silverstone)
- Choose material (Carbon-Carbon, Carbon-Ceramic, Steel)
- Configure cooling settings
- Click "Run Simulation"

---

## 📊 Usage Examples

### Basic Thermal Analysis
```python
# Example: Run Monaco GP simulation
{
  "track": "monaco",
  "material": "carbon_carbon",
  "laps": 78,
  "cooling": 25.0,
  "weather": "dry"
}
```

### AI Optimization
```python
# Get optimal configuration for Spa in wet conditions
{
  "track": "spa",
  "material": "carbon_ceramic",
  "weather": "wet",
  "laps": 44
}
# Returns: cooling=15.0, channels="basic", confidence=85%
```

### Race Strategy
```python
# Plan pit stops for 70-lap race
{
  "race_laps": 70,
  "pad_compound": "medium",
  "tire_compound": "soft"
}
# Returns: Optimal 2-stop strategy
```

---

### Main Dashboard
![Dashboard](docs/images/dashboard.png)
*Real-time simulation results with temperature graphs and brake zones*

### 3D Interactive Model
![3D Model](docs/images/3d-model.png)
*WebGL-powered disc visualization with temperature coloring*

### 2D Temperature Heatmap
![Heatmap](docs/images/heatmap.png)
*Radial temperature distribution with interactive tooltips*

### Race Strategy Advisor
![Strategy](docs/images/strategy.png)
*Pit stop optimization with tire-brake correlation*

---

## 📖 Documentation

- **[Technical Documentation](TECHNICAL_DOCUMENTATION.md)** - Physics, mathematics, and numerical methods
- **[API Reference](docs/API.md)** - REST endpoint documentation (coming soon)
- **[User Guide](docs/USER_GUIDE.md)** - Detailed usage instructions (coming soon)

---

## 🧪 Validation

### Energy Balance
- Typical error: < 2%
- Validates thermodynamic consistency

### Physical Limits
- Temperatures: 20-1000°C (realistic F1 range)
- Pad wear: 0.03-0.05 mm/lap (industry standard)
- Thermal stress: < 100 MPa (within material limits)

### Qualitative Comparison
Results align with published F1 technical papers and industry reports.

---

## 🎯 Project Structure
```
f1-brake-thermal-analysis/
├── backend/
│   ├── api.py                      # Flask REST API
│   ├── thermal_solver.py           # 1D FEM solver
│   ├── thermal_solver_2d.py        # 2D FEM solver
│   ├── material_lib.py             # Material properties database
│   ├── track_profiles.py           # Circuit definitions
│   ├── ai_optimizer.py             # ML-based optimizer
│   ├── race_strategy.py            # Pit stop planner
│   └── requirements.txt            # Python dependencies
├── frontend/
│   ├── index.html                  # Main UI
│   ├── styles.css                  # F1-themed styling
│   └── app.js                      # Application logic
├── docs/
│   └── images/                     # Screenshots
├── TECHNICAL_DOCUMENTATION.md      # Physics & math details
├── README.md                       # This file
└── LICENSE                         # Apache 2.0
```

---

## 🔬 Technical Highlights

### Finite Element Method
- **1D Solver**: 30-50 nodes, semi-implicit integration
- **2D Solver**: 20×24 grid, explicit scheme with rotation

### Physics Models
- Heat conduction (Fourier's law)
- Convective cooling (Newton's law)
- Radiative cooling (Stefan-Boltzmann)
- Thermal stress (Von Mises criterion)

### Numerical Stability
- Adaptive timestep control
- Temperature clamping (20-2000°C)
- NaN handling and error recovery

---

## 🚧 Known Limitations

- **No CFD**: Airflow modeled with simplified convection coefficients
- **Static Material Properties**: Temperature dependence approximated
- **Simplified Geometry**: Actual F1 discs have complex internal venting
- **No Real Telemetry**: Cannot validate against proprietary F1 data

See [Technical Documentation](TECHNICAL_DOCUMENTATION.md) for detailed discussion.

---

## 🛣️ Roadmap

### Phase 1 (Completed) ✅
- [x] Core thermal solver (1D/2D)
- [x] Multi-feature analysis suite (25 features)
- [x] Interactive web interface
- [x] AI optimizer

### Phase 2 (In Progress) 🚧
- [ ] Mobile-responsive design
- [ ] PDF report generation
- [ ] CSV data export
- [ ] Configuration save/load

### Phase 3 (Planned) 📋
- [ ] CFD integration (basic airflow)
- [ ] Multi-disc simulation (4 wheels)
- [ ] Real-time collaboration mode
- [ ] Cloud deployment

---

## 🤝 Contributing

This is a portfolio project, but suggestions and feedback are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

Copyright © 2026 tufan

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Physics References**: Incropera & DeWitt (Heat Transfer), Limpert (Brake Systems)
- **F1 Technical Insights**: Various SAE papers on racing brake technology
- **Open Source Libraries**: Flask, NumPy, Chart.js, Three.js

---



**⭐ If this project helped you, please consider giving it a star!**

---

## 🏆 Built for

This project was developed as a technical portfolio piece demonstrating:
- Full-stack development capabilities
- Physics-based engineering simulation
- Modern web technologies
- Professional software architecture

**Target Audience**: F1 Teams, Motorsport Engineering Firms, Technical Recruiters

---

*Last Updated: April 2026*
