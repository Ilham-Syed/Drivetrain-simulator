# Defining Engine specs, gear ratios, vehicle mass

'''
class VehicleConfig {
        <<dataclass>>
        +dict ENGINE_TORQUE_CURVE
        +float IDLE_RPM
        +float MAX_RPM
        +list GEAR_RATIOS
        +float FINAL_DRIVE_RATIO
        +float WHEEL_RADIUS_M
        +float VEHICLE_MASS_KG
        +float DRAG_COEFFICIENT
        +float FRONTAL_AREA_M2
    }
'''

from dataclasses import dataclass, field


@dataclass
class VechicleConfig:
    ENGINE_TORQUE_CURVE: dict = field(
        default_factory=lambda: {0: 0.0, 1000: 100.0, 4000: 250.0, 7000: 200.0}
    )
    IDLE_RPM: float = 800.0
    MAX_RPM: float = 7000.0
    GEAR_RATIOS: list = field(
        default_factory=lambda: [3.5, 2.1, 1.4, 1.0, 0.8]
    )
    FINAL_DRIVE_RATIO: float = 3.42
    WHEEL_RADIUS_M: float = 0.3
    VEHICLE_MASS_KG: float = 1500.0
    DRAG_COEFFICIENT: float = 0.32
    FRONTAL_AREA_M2: float = 2.2