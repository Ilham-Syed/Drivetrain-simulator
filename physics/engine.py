"""Engine model for the drivetrain.

Implements a simple engine model matching the class diagram:

- Attributes:
  - current_rpm: float
  - idle_rpm: float
  - max_rpm: float
  - torque_curve: dict-like (rpm -> torque)
  - throttle_position: float (0..1)

- Methods:
  - __init__(config)
  - update(dt, wheel_rpm, gear_ratio) -> torque (float)
  - get_torque_at_rpm(rpm) -> float
  - set_throttle(position)
  - get_current_rpm() -> float
  - apply_rev_limiter()

The torque curve is interpreted as a piecewise-linear mapping and
is linearly interpolated between points.
"""
from __future__ import annotations

from typing import Dict, Iterable, List, Tuple, Union


Number = Union[int, float]


class Engine:
	"""Simple engine model.

	Parameters:
	- config: object with attributes `idle_rpm`, `max_rpm`, and `torque_curve`.
	"""

	def __init__(self, config: Union[Dict, object]):
		cfg = config
		# allow dict-like or object-like access
		def _get(name, default):
			if isinstance(cfg, dict):
				return cfg.get(name, default)
			return getattr(cfg, name, default)

		self.idle_rpm: float = float(_get("idle_rpm", 800.0))
		self.max_rpm: float = float(_get("max_rpm", 7000.0))
		self.torque_curve_raw = _get("torque_curve", {0: 0.0, 1000: 100.0, 4000: 250.0, 7000: 200.0})
		self.torque_curve: List[Tuple[float, float]] = self._prepare_curve(self.torque_curve_raw)

		self.current_rpm: float = float(_get("current_rpm", self.idle_rpm))
		self.throttle_position: float = float(_get("throttle_position", 0.0))

	@staticmethod
	def _prepare_curve(curve: Union[Dict[Number, Number], Iterable[Tuple[Number, Number]]]) -> List[Tuple[float, float]]:
		if isinstance(curve, dict):
			items = sorted((float(k), float(v)) for k, v in curve.items())
		else:
			items = sorted((float(k), float(v)) for k, v in curve)
		if not items:
			return [(0.0, 0.0)]
		return items

	def update(self, dt: float, wheel_rpm: float, gear_ratio: float) -> float:
		"""Update the engine state.

		- `dt`: timestep in seconds
		- `wheel_rpm`: wheel rotational speed in RPM
		- `gear_ratio`: transmission ratio (engine_rpm = wheel_rpm * gear_ratio)

		Returns the torque (Nm) the engine is producing at the crank given current throttle.
		"""
		# Estimate instantaneous engine RPM from wheels and gear ratio
		engine_rpm_from_wheels = abs(wheel_rpm) * abs(gear_ratio)

		if gear_ratio == 0:
			# No connection to wheels; engine will float around idle/max depending on throttle
			target_rpm = self.idle_rpm + self.throttle_position * (self.max_rpm - self.idle_rpm)
		else:
			target_rpm = max(self.idle_rpm, min(self.max_rpm, engine_rpm_from_wheels))

		# Simple first-order smoothing towards the target rpm
		rate = 5.0  # responsiveness (1/s)
		blend = min(1.0, dt * rate)
		self.current_rpm += (target_rpm - self.current_rpm) * blend

		# compute torque and apply rev-limiter if necessary
		torque_at_rpm = self.get_torque_at_rpm(self.current_rpm)
		produced_torque = torque_at_rpm * max(0.0, min(1.0, self.throttle_position))

		self.apply_rev_limiter()

		return produced_torque

	def get_torque_at_rpm(self, rpm: float) -> float:
		"""Return the torque (Nm) for a given rpm using linear interpolation."""
		curve = self.torque_curve
		if rpm <= curve[0][0]:
			return curve[0][1]
		if rpm >= curve[-1][0]:
			return curve[-1][1]

		# find segment
		for i in range(1, len(curve)):
			r0, t0 = curve[i - 1]
			r1, t1 = curve[i]
			if r0 <= rpm <= r1:
				if r1 == r0:
					return t0
				frac = (rpm - r0) / (r1 - r0)
				return t0 + frac * (t1 - t0)

		return curve[-1][1]

	def set_throttle(self, position: float) -> None:
		"""Set throttle position between 0.0 and 1.0."""
		self.throttle_position = max(0.0, min(1.0, float(position)))

	def get_current_rpm(self) -> float:
		return float(self.current_rpm)

	def apply_rev_limiter(self) -> None:
		"""Apply a simple rev limiter: cut throttle if above max RPM and clamp RPM."""
		if self.current_rpm > self.max_rpm:
			self.current_rpm = float(self.max_rpm)
			# simple torque cut
			self.throttle_position = 0.0


if __name__ == "__main__":
	# quick smoke test
	cfg = {
		"idle_rpm": 800,
		"max_rpm": 7000,
		"torque_curve": {0: 0, 1000: 100, 4000: 250, 7000: 200},
	}
	e = Engine(cfg)
	e.set_throttle(0.5)
	torque = e.update(0.016, wheel_rpm=10.0, gear_ratio=4.0)
	print(f"current_rpm={e.get_current_rpm():.1f}, torque={torque:.1f}")
