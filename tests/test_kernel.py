import unittest
from math import inf, nan, sqrt, tau

from space_mission_simulator.kernel import (
    OrbitState,
    Vector3,
    acceleration,
    specific_angular_momentum,
    specific_energy,
    step,
)

CIRCULAR_INITIAL = OrbitState(Vector3(1, 0, 0), Vector3(0, 1, 0))


def propagate(initial: OrbitState, duration: float, steps: int) -> OrbitState:
    state = initial
    step_size = duration / steps
    for _ in range(steps):
        state = step(state, step_size)
    return state


class TwoBodyTests(unittest.TestCase):
    def test_inverse_square_acceleration_points_inward(self) -> None:
        self.assertEqual(acceleration(Vector3(0, 0, -2)), Vector3(0, 0, 0.25))

    def test_circular_quarter_period(self) -> None:
        final = propagate(CIRCULAR_INITIAL, tau / 4, 512)
        self.assertLess((final.position - Vector3(0, 1, 0)).norm(), 1e-5)
        self.assertLess((final.velocity - Vector3(-1, 0, 0)).norm(), 1e-5)

    def test_circular_full_period(self) -> None:
        final = propagate(CIRCULAR_INITIAL, tau, 2048)
        self.assertLess((final.position - CIRCULAR_INITIAL.position).norm(), 3e-5)
        self.assertLess((final.velocity - CIRCULAR_INITIAL.velocity).norm(), 3e-5)

    def test_elliptic_apoapsis_and_invariants(self) -> None:
        state = OrbitState(Vector3(0.5, 0, 0), Vector3(0, 0, sqrt(3)))
        expected_momentum = Vector3(0, -sqrt(3) / 2, 0)
        steps = 4096
        step_size = tau / steps
        for _ in range(steps // 2):
            state = step(state, step_size)
            self.assertLess(abs(specific_energy(state) + 0.5), 1e-5)
            momentum_error = (specific_angular_momentum(state) - expected_momentum).norm()
            self.assertLess(momentum_error, 1e-12)

        self.assertLess((state.position - Vector3(-1.5, 0, 0)).norm(), 1e-4)
        self.assertLess((state.velocity - Vector3(0, 0, -1 / sqrt(3))).norm(), 1e-4)

    def test_halving_step_reduces_position_error_by_about_four(self) -> None:
        coarse = propagate(CIRCULAR_INITIAL, tau, 128)
        fine = propagate(CIRCULAR_INITIAL, tau, 256)
        coarse_error = (coarse.position - CIRCULAR_INITIAL.position).norm()
        fine_error = (fine.position - CIRCULAR_INITIAL.position).norm()
        self.assertGreater(coarse_error, 3.8 * fine_error)
        self.assertLess(coarse_error, 4.2 * fine_error)

    def test_rejects_singular_and_non_finite_inputs(self) -> None:
        for position in (Vector3(0, 0, 0), Vector3(inf, 0, 0), Vector3(nan, 0, 0)):
            with self.subTest(position=position), self.assertRaises(ValueError):
                acceleration(position)
        for step_size in (0, -1, inf, nan):
            with self.subTest(step_size=step_size), self.assertRaises(ValueError):
                step(CIRCULAR_INITIAL, step_size)
        with self.assertRaises(ValueError):
            step(OrbitState(CIRCULAR_INITIAL.position, Vector3(0, inf, 0)), 0.01)
