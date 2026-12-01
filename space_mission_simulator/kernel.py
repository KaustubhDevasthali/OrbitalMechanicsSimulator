from dataclasses import dataclass
from math import hypot, isfinite

GRAVITATIONAL_PARAMETER = 1.0


@dataclass(frozen=True, slots=True)
class Vector3:
    x: float
    y: float
    z: float

    def norm(self) -> float:
        return hypot(self.x, self.y, self.z)

    def cross(self, other: "Vector3") -> "Vector3":
        return Vector3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    def __add__(self, other: "Vector3") -> "Vector3":
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: "Vector3") -> "Vector3":
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar: float) -> "Vector3":
        return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)

    def __truediv__(self, scalar: float) -> "Vector3":
        return Vector3(self.x / scalar, self.y / scalar, self.z / scalar)


@dataclass(frozen=True, slots=True)
class OrbitState:
    position: Vector3
    velocity: Vector3


def acceleration(position: Vector3) -> Vector3:
    radius = _radius(position)
    scale = -GRAVITATIONAL_PARAMETER / radius / radius
    if not isfinite(scale) or scale == 0:
        raise ValueError("acceleration is outside the representable range")
    return (position / radius) * scale


def step(state: OrbitState, step_size: float) -> OrbitState:
    if not isfinite(step_size) or step_size <= 0:
        raise ValueError("step size must be finite and positive")
    if not isfinite(state.velocity.norm()):
        raise ValueError("speed must be finite")

    half_step = step_size / 2
    half_velocity = state.velocity + acceleration(state.position) * half_step
    position = state.position + half_velocity * step_size
    velocity = half_velocity + acceleration(position) * half_step
    if not isfinite(velocity.norm()):
        raise ValueError("integration produced a non-finite speed")
    return OrbitState(position, velocity)


def specific_energy(state: OrbitState) -> float:
    radius = _radius(state.position)
    speed = state.velocity.norm()
    return (speed / 2) * speed - GRAVITATIONAL_PARAMETER / radius


def specific_angular_momentum(state: OrbitState) -> Vector3:
    return state.position.cross(state.velocity)


def _radius(position: Vector3) -> float:
    radius = position.norm()
    if not isfinite(radius) or radius == 0:
        raise ValueError("radius must be finite and nonzero")
    return radius
