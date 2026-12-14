# Deterministic material selector

Run `python3 method/design.py --instance instances/epoxy-wc.json --output new-output`
from the package root, using an empty output directory and Python 3.10 or
later. No third-party libraries, seed, network or accelerator are needed.
The assets and anchor table are part of the method. Only the generated
structure and certificate go to the independent checker. A standalone
`outcome.json` means abstention, not zero width.

Normalize shear and density by phase A. For each anchor, compute the minimum
and maximum ratios of new to old shear and bulk moduli over both phases,
and the analogous density extrema. Increase the low edge by the square
root of maximum stiffness ratio over minimum density ratio, and scale the
high edge by the square root of minimum stiffness ratio over maximum density
ratio. Round the former factor up and the latter down at eight decimal
places. Choose the largest remaining endpoint ratio above one. This uses
the isotropic deviatoric/volumetric energy comparison and min–max, not
material names. Identical phases instead select the official zero control.

The finite library targets heavy, stiff inclusions: inertia suppresses the
low rigid-like motions while rigidity raises internal deformation frequencies.
Clipping edges changes the matrix ligaments and the rotational trial cost.
Low density contrast and large changes in bulk modulus can exhaust the
comparison margin; the library then abstains. Even when a physical comparison
transfers, the new discrete proof and its numerical shift must pass separately.
The method is not a universal solver or a uniform-domain certificate.
