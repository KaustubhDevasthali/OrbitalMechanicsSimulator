import argparse
from math import sqrt, tau

from .kernel import (
    GRAVITATIONAL_PARAMETER,
    OrbitState,
    Vector3,
    specific_angular_momentum,
    specific_energy,
    step,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="python3 -m space_mission_simulator",
        description="Simulate one period of a normalized synthetic orbit.",
    )
    parser.add_argument("scenario", nargs="?", choices=("circular", "elliptic"), default="circular")
    parser.add_argument("--steps", type=int, default=2048, help="fixed steps per orbit (64–1000000)")
    args = parser.parse_args()
    if not 64 <= args.steps <= 1_000_000:
        parser.error("--steps must be between 64 and 1000000")

    eccentricity = 0.0 if args.scenario == "circular" else 0.5
    periapsis = 1.0 - eccentricity
    periapsis_speed = sqrt(GRAVITATIONAL_PARAMETER * (1 + eccentricity) / periapsis)
    initial = OrbitState(Vector3(periapsis, 0, 0), Vector3(0, periapsis_speed, 0))
    initial_energy = specific_energy(initial)
    initial_momentum = specific_angular_momentum(initial)
    period = tau / sqrt(GRAVITATIONAL_PARAMETER)
    step_size = period / args.steps
    peak_energy_error = 0.0
    peak_momentum_error = 0.0
    state = initial

    for _ in range(args.steps):
        state = step(state, step_size)
        energy_error = abs(specific_energy(state) - initial_energy)
        momentum_error = (specific_angular_momentum(state) - initial_momentum).norm()
        peak_energy_error = max(peak_energy_error, energy_error)
        peak_momentum_error = max(peak_momentum_error, momentum_error)

    print(f"Synthetic {args.scenario} orbit (normalized units)")
    print(f"Elapsed time: {period:.17g} ({args.steps} fixed steps)")
    print("Final position:", _format_vector(state.position))
    print("Final velocity:", _format_vector(state.velocity))
    print(f"Position error after one analytical period: {(state.position - initial.position).norm():.6e}")
    print(f"Peak absolute specific energy error: {peak_energy_error:.6e}")
    print(f"Peak absolute specific angular momentum error: {peak_momentum_error:.6e}")


def _format_vector(vector: Vector3) -> str:
    return f"({vector.x:.17g}, {vector.y:.17g}, {vector.z:.17g})"


if __name__ == "__main__":
    main()
