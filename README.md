# Space Mission & Orbital Mechanics Simulator

An offline civilian spaceflight simulation project for students, educators, and
anyone experimenting with orbital mechanics. This first milestone propagates
synthetic circular and elliptic orbits and measures numerical error against
analytical predictions.

## Run Locally

Use Python 3.10 or later. The simulator uses the Python standard library and runs
directly from the repository root.

```sh
python3 -m space_mission_simulator
python3 -m space_mission_simulator elliptic --steps 4096
python3 -m space_mission_simulator --help
```

Each run advances one analytical period using 2,048 fixed steps by default.
It prints the final state, the distance from the expected final position, and
the peak absolute deviations in specific energy and specific angular momentum
at the integration steps. Increase `--steps` to compare numerical error.

## Build Check and Tests

The source runs without a build or package installation. From the repository
root, run the syntax check and test suite with:

```sh
python3 -m compileall -q space_mission_simulator tests
python3 -m unittest discover -s tests -v
```

The tests check inverse-square acceleration, circular states after a quarter
and full period, elliptic apoapsis, energy and angular momentum conservation,
and second-order convergence when halving the time step. They also check input
validation and the CLI.

## Scientific Model

The kernel uses double-precision floating-point arithmetic in a non-rotating
Cartesian frame. Position and velocity are relative to a synthetic point:

- The normalized gravitational parameter is `μ = 1`. The acceleration is
  `−μ r / |r|³`, specific energy is `|v|² / 2 − μ / |r|`, and specific
  angular momentum is `r × v`.
- Both examples use a semimajor axis of 1 and start at periapsis. Their
  analytical period is `2π`. The circular example has eccentricity 0 and
  the elliptic example has eccentricity 0.5.
- The fixed-step velocity Verlet integrator advances velocity by a half
  step, position by a full step, and velocity by a second half step using the
  new position. Accuracy depends on the step size. Energy can drift from the
  analytical value even when angular momentum stays near roundoff.

[MIT OpenCourseWare, Central Force Motion](https://ocw.mit.edu/courses/16-07-dynamics-fall-2009/0bb19205a6316ba88f88284bf7257ec6_MIT16_07F09_Lec16.pdf)
covers the analytical period and invariants.

## Architecture and Scope

`space_mission_simulator/kernel.py` owns the model and numerical integration.
`space_mission_simulator/__main__.py` selects scenarios and reports results.
`tests/` checks the kernel against independent analytical expectations and
exercises the headless entry point.

The current model is limited to normalized point-mass gravity. Its force law
is singular at the origin. It has no collision model, perturbations, or
adaptive step sizing. Future milestones can add time and frame management,
multi-body simulation, synthetic mission and resource models, replay, and
visualization around the headless kernel. The project scope is local,
conventional physics for synthetic civilian scientific scenarios.

Licensed under the [MIT License](LICENSE).
