# Core Physics 
For a realistic drivetrain simulation, you need these key concepts:

- Engine torque curve - How much torque the engine produces at different RPMs
- Gear ratios - How each gear multiplies torque and reduces speed
- Final drive ratio - Additional gear reduction
- Wheel radius - Converts rotational to linear speed
- Vehicle mass & drag - For acceleration/deceleration
- Engine braking - RPM drops when you lift throttle


# Drivetrain Simulator - System Design Documentation

## Overview
This document explains the architecture and design of the physics-based drivetrain simulator.
---

## 1. System Architecture Diagram
**File:** `drivetrain_system_diagram.mermaid`

This high-level diagram shows:
- **User Input Layer**: How keyboard inputs are captured
- **Control Layer**: Throttle and gear shift controllers
- **Physics Engine**: The core simulation components
- **Data Models**: Configuration and vehicle parameters
- **Rendering Layer**: Dashboard and gauge visualization
- **Game Loop**: The 60 FPS update cycle

### Key Flow:
1. User presses keys → Input Handler
2. Input Handler updates Throttle/Gear controllers
3. Controllers feed into Physics Engine (Engine → Transmission → Wheels → Vehicle)
4. Physics calculates speed and RPM
5. Dashboard renders gauges with current values
6. Loop repeats 60 times per second

---

## 2. Physics Calculation Flow
**File:** `physics_flow_diagram.mermaid`

This shows the **step-by-step physics calculations** each frame:

### Forward Path (Throttle → Speed):
1. **Engine**: Look up torque from curve at current RPM
2. **Apply Throttle**: Multiply torque by throttle percentage
3. **Transmission**: Multiply by gear ratio (e.g., 1st gear = 3.5:1)
4. **Final Drive**: Multiply by final drive ratio (e.g., 4.1:1)
5. **Wheels**: Convert torque to force: `F = Torque / Wheel_Radius`
6. **Vehicle**: Calculate acceleration: `a = (F - Drag) / Mass`
7. **Integration**: Update speed: `v = v + a × dt`

### Feedback Path (Speed → RPM):
8. **Wheel RPM**: Calculate from speed: `wheel_rpm = v × 60 / (2π × r)`
9. **Back through gears**: Multiply by ratios in reverse
10. **Engine RPM**: Update engine speed based on wheel speed

### Key Formulas:
```
Engine Torque = f(RPM)  // from torque curve
Wheel Force = Total_Torque / Wheel_Radius
Acceleration = (Force - Drag) / Mass
Speed += Acceleration × dt
Engine_RPM = Wheel_RPM × Gear_Ratio × Final_Drive_Ratio
```

---

## 3. Component Interaction Diagram
**File:** `component_interaction_diagram.mermaid`

Shows how different Python modules communicate:

### Data Structures:
- **EngineState**: current_rpm, torque_output, throttle_position
- **TransmissionState**: current_gear, gear_ratios, output_rpm
- **VehicleState**: speed_mps, acceleration, distance

### Component Communication:
```
main.py
  ├─ Creates Engine, Transmission, Vehicle, Dashboard objects
  ├─ Reads vehicle_config.py for parameters
  └─ Runs game loop:
       1. Process Input → update Engine & Transmission
       2. Update Physics → Engine → Transmission → Vehicle
       3. Render → Dashboard draws gauges
```

### Key Methods per Component:
- **Engine**: `update()`, `get_torque_at_rpm()`, `set_throttle()`
- **Transmission**: `shift_up()`, `shift_down()`, `get_current_ratio()`
- **Vehicle**: `update()`, `calculate_wheel_rpm()`, `get_speed_kmh()`

---

## 4. Class Diagram
**File:** `class_diagram.mermaid`

Object-oriented design showing classes and their relationships:

### Core Classes:

#### `Engine`
- Manages RPM, throttle, torque calculations
- Has a torque curve (dict mapping RPM → Nm)
- Implements rev limiter

#### `Transmission`
- Stores gear ratios (e.g., [3.5, 2.5, 1.8, 1.3, 1.0])
- Handles shifting logic with validation
- Prevents over-revving on downshifts

#### `Vehicle`
- Tracks speed, acceleration, distance
- Applies drag forces
- Integrates motion using physics

#### `Dashboard`
- Renders tachometer (0-7000 RPM)
- Renders speedometer (0-200 km/h)
- Shows current gear and throttle position

#### `InputHandler`
- Captures keyboard events
- Manages throttle input (↑/↓ keys)
- Handles gear shifts (W/S keys)

#### `VehicleConfig`
- Centralized configuration
- Engine torque curve, gear ratios, vehicle mass, etc.
- Easy to modify for different vehicles

#### `GameSimulator`
- Main orchestrator
- Creates all objects
- Runs the game loop

---

## Implementation Guide

### Step 1: Start with Configuration
Create `config/vehicle_config.py` with realistic values:
```python
ENGINE_TORQUE_CURVE = {
    1000: 150,  # RPM: Torque (Nm)
    2000: 200,
    3000: 250,
    4000: 280,
    5000: 270,
    6000: 240,
    7000: 200
}

GEAR_RATIOS = [3.5, 2.5, 1.8, 1.3, 1.0, 0.8]  # 1st to 6th
FINAL_DRIVE_RATIO = 4.1
WHEEL_RADIUS_M = 0.33
VEHICLE_MASS_KG = 1500
```

### Step 2: Implement Physics Classes
Build in this order:
1. `Engine` - Simplest, just torque lookup
2. `Transmission` - Gear multiplication
3. `Vehicle` - Integration of forces
4. Test physics without UI first!

### Step 3: Create Simple Dashboard
Start with basic text display, then add:
1. Circular gauges with needles
2. Color coding (green/yellow/red zones)
3. Smooth needle animation

### Step 4: Add Input Handling
- Up/Down arrows: Throttle
- W/S: Shift up/down
- Space: Quick throttle release (clutch simulation)

### Step 5: Tune and Refine
- Adjust torque curve for realistic feel
- Tweak drag coefficient
- Add engine braking
- Polish UI

---

## Physics Validation Checklist

To ensure your physics is correct:

✓ **RPM should drop when shifting up** (spreading power over higher speed)
✓ **RPM should rise when shifting down** (gear ratio increases)
✓ **Cannot downshift if it would over-rev** (e.g., at 180 km/h, can't go 1st gear)
✓ **Speed increases faster in lower gears** (more torque multiplication)
✓ **Top speed is limited by drag** (reaches terminal velocity)
✓ **Lifting throttle reduces speed gradually** (engine braking + drag)
✓ **Rev limiter prevents engine damage** (cuts power at max RPM)

---


## Visualization Tips

All `.mermaid` files can be viewed:
1. On GitHub (automatic rendering)
2. In VS Code with "Markdown Preview Mermaid Support" extension
3. Online at https://mermaid.live/

---

## Next Steps

1. Review all 4 diagrams to understand the architecture
2. Set up the folder structure
3. Start coding `vehicle_config.py`
4. Implementing `Engine` class with unit tests

