# Current gear
# Shift up/down with validation
# Calculate output RPM and torque
from typing import Dict, Iterable, List, Tuple, Union
'''
class Transmission {
        -int current_gear
        -list gear_ratios
        -float final_drive_ratio
        -float input_rpm
        -float output_rpm
        +__init__(config)
        +shift_up() bool
        +shift_down() bool
        +get_current_ratio() float
        +get_total_ratio() float
        +calculate_output_rpm(engine_rpm) float
        +can_shift_to(gear, engine_rpm) bool
    }
'''

class Transmission:
    def __init__(self,config):
        self.current_gear=1
        self.gear_ratios=config.get('gear_ratios',[3.5,2.1,1.4,1.0,0.8])
        self.final_drive_ratio=config.get('final_drive_ratio',3.42)
        self.input_rpm=0.0
        self.output_rpm=0.0

    def shift_up(self) -> bool:
        if self.current_gear < len(self.gear_ratios):
            self.current_gear += 1
            return True
        return False
    
    def shift_down(self) -> bool:
        if self.current_gear > 1:
            self.current_gear -= 1
            return True
        return False
    
    def get_current_ratio(self) -> float:
        return self.gear_ratios[self.current_gear - 1]
    
    def get_total_ratio(self) -> float:
        return self.get_current_ratio() * self.final_drive_ratio
    
    def calculate_output_rpm(self, engine_rpm: float) -> float:
        total_ratio = self.get_total_ratio()
        self.input_rpm = engine_rpm
        self.output_rpm = engine_rpm / total_ratio
        return self.output_rpm
    
    def can_shift_to(self, gear: int, engine_rpm: float) -> bool:
        if 1 <= gear <= len(self.gear_ratios):
            # Allow shifting if RPM is within a reasonable range
            if 1000 <= engine_rpm <= 6000:
                return True
        return False

