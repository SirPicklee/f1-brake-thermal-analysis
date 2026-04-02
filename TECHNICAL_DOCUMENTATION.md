# F1 Brake Disc Thermal Analysis System
## Technical Documentation

### Table of Contents
1. [Overview](#overview)
2. [Mathematical Model](#mathematical-model)
3. [Physical Principles](#physical-principles)
4. [Numerical Methods](#numerical-methods)
5. [Assumptions & Simplifications](#assumptions--simplifications)
6. [Validation Approach](#validation-approach)
7. [Known Limitations](#known-limitations)

---

## 1. Overview

This system provides comprehensive thermal analysis of Formula 1 brake discs using physics-based simulation. The solver implements Finite Element Method (FEM) for transient heat conduction with realistic boundary conditions.

**Key Capabilities:**
- 1D and 2D transient thermal analysis
- Material fade modeling (temperature-dependent friction)
- Thermal stress analysis (Von Mises criterion)
- Pad wear prediction
- Multi-lap degradation tracking
- Race strategy optimization
- AI-powered configuration recommendations

---

## 2. Mathematical Model

### 2.1 Heat Conduction Equation

The governing equation for transient heat conduction in the brake disc:
```
ρ·cp·(∂T/∂t) = k·∇²T + Q_gen - Q_conv - Q_rad
```

Where:
- **ρ** = Material density (kg/m³)
- **cp** = Specific heat capacity (J/kg·K)
- **T** = Temperature (K)
- **t** = Time (s)
- **k** = Thermal conductivity (W/m·K)
- **Q_gen** = Heat generation from braking (W/m³)
- **Q_conv** = Convective cooling (W/m³)
- **Q_rad** = Radiative cooling (W/m³)

### 2.2 Heat Generation

Braking power converted to thermal energy:
```
Q_gen = P_brake / V_disc
```

Where:
- **P_brake** = Braking power (W) = Force × Velocity
- **V_disc** = Disc volume (m³)

### 2.3 Convective Cooling

Newton's law of cooling:
```
Q_conv = h·A/V·(T - T_ambient)
```

Where:
- **h** = Convection coefficient (W/m²·K) - function of velocity and geometry
- **A/V** = Surface area to volume ratio
- **T_ambient** = Ambient temperature (typically 20°C)

### 2.4 Radiative Cooling

Stefan-Boltzmann law:
```
Q_rad = ε·σ·A/V·(T⁴ - T_ambient⁴)
```

Where:
- **ε** = Material emissivity (0.85 for carbon-carbon)
- **σ** = Stefan-Boltzmann constant (5.67×10⁻⁸ W/m²·K⁴)

### 2.5 Thermal Stress

Von Mises equivalent stress:
```
σ_vm = √((σ_r - σ_θ)² + σ_r² + σ_θ²) / √2
```

Where:
- **σ_r** = Radial thermal stress
- **σ_θ** = Circumferential thermal stress

Thermal stresses arise from:
```
σ = E·α·ΔT / (1 - ν)
```

Where:
- **E** = Young's modulus (Pa)
- **α** = Thermal expansion coefficient (1/K)
- **ΔT** = Temperature difference (K)
- **ν** = Poisson's ratio

---

## 3. Physical Principles

### 3.1 Energy Balance

The system validates energy conservation:
```
E_input = E_stored + E_dissipated
```

Where:
- **E_input** = ∫ P_brake dt (total braking energy)
- **E_stored** = m·cp·ΔT (energy stored as heat)
- **E_dissipated** = ∫ (Q_conv + Q_rad) dt (cooled energy)

### 3.2 Material Fade

Brake pad friction coefficient degrades with temperature:
```
μ(T) = μ₀ · fade_factor(T)
```

Typical fade curve:
- **T < 300°C**: μ = 1.0 (100% efficiency)
- **300°C < T < 500°C**: Linear degradation
- **T > 500°C**: μ = 0.6-0.7 (40% fade)

### 3.3 Pad Wear

Cumulative wear based on Archard's wear equation (simplified):
```
Wear = k_wear · ∫ (P_brake · dt) / (A_contact · H)
```

Where:
- **k_wear** = Wear coefficient (compound-dependent)
- **A_contact** = Contact area (m²)
- **H** = Material hardness

---

## 4. Numerical Methods

### 4.1 Finite Element Method (FEM)

**1D Solver:**
- Radial discretization: 30-50 nodes
- Semi-implicit time integration
- Tridiagonal matrix solver

**2D Solver:**
- Radial × Angular grid: 20×24 nodes
- Explicit time integration with stability limits
- Temperature clamping for numerical stability

### 4.2 Time Integration

**Timestep Selection:**
- 1D: dt = 0.1s (accurate)
- 2D: dt = 0.01-0.02s (stability-limited)

**Stability Criterion (2D):**
```
dt < (Δr² · Δθ²) / (2α · (Δr² + Δθ²))
```

### 4.3 Disc Rotation (2D)

Temperature field rotation to simulate disc spinning:
```
ω = v / r_eff
θ_shift = ω · dt
```

Field shifted by `np.roll(T, n_shift, axis=angular)`

---

## 5. Assumptions & Simplifications

### 5.1 Geometry
- **Assumption**: Axisymmetric disc (simplified from actual vented design)
- **Justification**: Captures primary thermal behavior; venting modeled via effective convection coefficient

### 5.2 Material Properties
- **Assumption**: Temperature-independent thermal properties
- **Reality**: k, cp vary with T for carbon-carbon
- **Impact**: ~5-10% error in peak temperature predictions

### 5.3 Boundary Conditions
- **Assumption**: Uniform convection coefficient
- **Reality**: Highly non-uniform airflow (wheel rotation, ducting)
- **Mitigation**: User-adjustable cooling efficiency parameter

### 5.4 Heat Generation
- **Assumption**: Uniform heat flux across pad contact area
- **Reality**: Non-uniform pressure distribution
- **Impact**: Minor - peak temperatures still captured

### 5.5 Pad-Disc Contact
- **1D**: Single point contact
- **2D**: Stationary pad, rotating disc
- **Reality**: Complex contact mechanics
- **Limitation**: Cannot capture trailing edge effects

---

## 6. Validation Approach

### 6.1 Energy Balance Validation

System tracks:
1. **Total energy input** (∫ P dt)
2. **Stored energy** (m·cp·ΔT)
3. **Dissipated energy** (∫ Q_cooling dt)

**Acceptance criterion**: Energy balance error < 5%

### 6.2 Physical Limits

Sanity checks:
- Temperature ≤ material melting point
- Pad wear ≤ initial thickness
- Thermal stress ≤ material strength

### 6.3 Benchmark Comparisons

**Qualitative validation** against published F1 data:
- Peak temperatures: 800-1000°C (matches literature)
- Cooling rates: ~200°C/s during straight (reasonable)
- Pad wear: 0.03-0.05 mm/lap (typical range)

**Note**: Direct validation with F1 telemetry not possible (proprietary data)

### 6.4 Sensitivity Analysis

Parameter variations tested:
- ±20% convection coefficient → ±50°C peak temperature
- ±10% braking power → ±100°C peak temperature
- Material selection → 200-400°C difference

---

## 7. Known Limitations

### 7.1 Model Limitations

1. **No Fluid Dynamics**: Airflow around disc not computed (CFD would be required)
2. **Simplified Geometry**: Actual F1 discs have complex internal venting
3. **Static Material Properties**: Temperature dependence neglected
4. **No Mechanical Deformation**: Thermal expansion computed but not fed back to geometry

### 7.2 Numerical Limitations

1. **2D Stability**: Explicit scheme requires small timesteps (slow)
2. **Temperature Clamping**: Limits peak to 2000°C (artificial ceiling)
3. **Grid Resolution**: Trade-off between accuracy and computation time

### 7.3 Data Limitations

1. **No Real Telemetry**: Cannot validate against actual F1 data
2. **Material Properties**: Literature values may differ from actual F1 spec
3. **Track Profiles**: Simplified braking zones (real tracks more complex)

### 7.4 Scope Limitations

1. **Single Disc Analysis**: Front/rear interaction not modeled
2. **No Hydraulic System**: Brake pressure/modulation not simulated
3. **No Driver-in-Loop**: Predefined braking profiles

---

## 8. Future Improvements

### 8.1 Physics Enhancements
- Temperature-dependent material properties
- CFD coupling for realistic airflow
- Mechanical-thermal coupling (warping feedback)

### 8.2 Numerical Improvements
- Implicit 2D solver (larger timesteps)
- Adaptive mesh refinement
- Higher-order schemes

### 8.3 Validation
- Collaboration with racing teams for real data
- Experimental validation with instrumented discs
- Comparison with commercial FEA tools (ANSYS, COMSOL)

---

## 9. References

1. **Heat Transfer**: Incropera & DeWitt, "Fundamentals of Heat and Mass Transfer"
2. **FEM**: Zienkiewicz & Taylor, "The Finite Element Method"
3. **Brake Systems**: Limpert, "Brake Design and Safety"
4. **F1 Technical**: Various SAE papers on racing brake systems
5. **Material Data**: MatWeb, CES EduPack databases

**Document Version**: 1.0  
**Last Updated**: April 2026 