# Calculate acceleration from wheel torque
# Update speed
# Apply drag/friction

'''
class Vehicle {
        -float speed_mps
        -float mass_kg
        -float wheel_radius
        -float drag_coefficient
        -float frontal_area
        -float distance_traveled
        +__init__(config)
        +update(dt, wheel_torque)
        +calculate_wheel_rpm() float
        +apply_drag_force(speed) float
        +get_speed_kmh() float
        +reset()
    }
'''

class Vehicle:
    def __init__(self,config):
        self.speed_mps=0.0
        self.mass_kg=config.get('mass_kg',1500.0)
        self.wheel_radius=config.get('wheel_radius',0.3)
        self.drag_coefficient=config.get('drag_coefficient',0.32)
        self.frontal_area=config.get('frontal_area',2.2)
        self.distance_traveled=0.0
        self.air_density=1.225  # kg/m^3 at sea level

    def update(self,dt,wheel_torque):
        wheel_rpm=self.calculate_wheel_rpm()
        wheel_angular_velocity=(wheel_rpm*2.0*3.14159265)/60.0
        wheel_force=wheel_torque/self.wheel_radius
        drag_force=self.apply_drag_force(self.speed_mps)
        net_force=wheel_force-drag_force
        acceleration=net_force/self.mass_kg
        self.speed_mps+=acceleration*dt
        if self.speed_mps<0.0:
            self.speed_mps=0.0
        self.distance_traveled+=self.speed_mps*dt

    def calculate_wheel_rpm(self) -> float:
        if self.wheel_radius<=0.0:
            return 0.0
        wheel_circumference=2.0*3.14159265*self.wheel_radius
        wheel_rps=self.speed_mps/wheel_circumference
        wheel_rpm=wheel_rps*60.0
        return wheel_rpm
    
    def apply_drag_force(self,speed: float) -> float:
        drag_force=0.5*self.air_density*self.drag_coefficient*self.frontal_area*speed*speed
        return drag_force
    
    def get_speed_kmh(self) -> float:
        return self.speed_mps*3.6
    
    def reset(self):
        self.speed_mps=0.0
        self.distance_traveled=0.0

    
