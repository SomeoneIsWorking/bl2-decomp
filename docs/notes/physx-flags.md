# PhysX types and flags

Values the exe and PhysX 2.8.4 exchange, read with the [layouts](../../config/layouts/physxcore.txt).

| Type (32 bits) | Values, from 0 |
|---|---|
| shape type | plane, sphere, box, capsule, wheel, convex, mesh, height field |
| joint type | prismatic, revolute, cylindrical, spherical, point on line, point in plane, distance, pulley, fixed, d6 |
| combine | average, min, multiply, max |
| force mode | force, impulse, velocity change, smooth impulse, smooth velocity change, acceleration |
| motion | locked, limited, free |

| Flag or value | | |
|---|---|---|
| field cartesian | `0` |  |
| field spherical | `1` |  |
| field no interaction | `4` |  |
| actor no collision | `0x1` |  |
| actor no response | `0x2` |  |
| body no gravity | `0x1` |  |
| body frozen | `0x7e` | positions x, y, z, then rotations x, y, z |
| body kinematic | `0x80` |  |
| body energy sleep | `0x800` | rests by its energy, not its velocities |
| shape trigger | `0x7` |  |
| shape no collision | `0x10` |  |
| shape no response | `0x1000` |  |
| pair ignore | `0x1` |  |
| pair start touch | `0x2` |  |
| pair touch | `0x8` |  |
| pair start threshold | `0x100` |  |
| pair touch threshold | `0x400` |  |
| joint collides | `0x1` |  |
| drive position type | `0x1` |  |
| drive velocity type | `0x2` |  |
| d6 slerp drive | `0x1` |  |
| fluid no gravity | `0x2` |  |
| fluid priority | `0x20` |  |
| fluid no interaction | `2` | the simulation method; the others are SPH and mixed |
| fluid meets static | `0x1` |  |
| particle touches static | `0x1` |  |
| particle delete | `0x1` | in an update |
| cloth static | `0x2` |  |
| cloth no collision | `0x4` |  |
| cloth gravity | `0x20` |  |
| cloth bending | `0xc0` | by distance, or by angle |
| cloth damping | `0x100` |  |
| cloth tearable | `0x1000` |  |
| positions dirty | `0x1` |  |
| normals dirty | `0x2` |  |
| indices dirty | `0x4` |  |
| parents dirty | `0x8` |  |
| device cpu | `0xffff0000` |  |
