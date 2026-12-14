# Why the certificate excludes every real Bloch vector

The statement concerns normalized angular frequency, not squared frequency.
The positive constructions use the unit simple-cubic lattice. Each coordinate
axis is reflected about its midpoint. In each half there are equally spaced
core intervals and equally spaced outer intervals. Each brick is split into
the tetrahedron of its four even checkerboard corners and the four remaining
corner tetrahedra, with parity measured from the cell centre. Shared faces
have the same diagonal, including after periodic translation. Phase B fills
the core except for the specified edge cuts. A cut of one means that on
every vertex of a B tetrahedron the two largest absolute grid offsets from
the centre sum to at most twice the core count minus one. All other
tetrahedra are A. The rational partition itself defines the solid.

Write U for the physical quasiperiodic displacement. For constant s=1
(the smaller normalized shear modulus here), integration by parts on each
Bloch space gives the equivalent energy

    b(U) = ∫ s |∇U|² + (λ+s)|div U|² + 2(μ−s)|sym ∇U|².

The identity holds globally, not separately on the two phases. The restricted
space with zero boundary trace is contained in every quasiperiodic space,
which in turn is contained in unrestricted H¹. The corresponding min–max
comparisons do not require tracking eigenvectors through crossings.

For the submitted lower endpoint a, the checker integrates six rational
zero-trace P1 fields exactly and proves negativity of the stiffness Gram
matrix minus a² times the mass Gram matrix. Hence ω₆(k) < a for all k.

For the upper endpoint b, use the unrestricted modified form, not the
physical traction-free form. Crouzeix–Raviart face interpolation gives the
element mean gradient, so its error is orthogonal in the broken energy.
The face-mean Poincaré estimate in the official cell-bracket proof gives

    C² = (11/100) max_T ρ_T diam(T)² / s,
    λ₇(free) ≥ λ₇(CR)/(1 + C² λ₇(CR)).

The verifier checks C²b² < 1 and assembles the exact matrix
H = A_CR − b² M_CR/(1 − C²b²). Its native calculation bounds the error
of its own LDLᵀ factorization of H minus a positive shift. Error below
the shift implies H ≥ LDLᵀ, so six negative pivots bound the negative
index of H from above. Consequently ω₇(k) ≥ b for every k. Together these
inequalities exclude all polarizations throughout the open interval. The
three translations at zero wave vector remain in the ordering.

See `docs/cell-bracket.md` and `docs/verification.md` in the pinned task for
the interpolation and floating-point bounds. No sampled Bloch spectrum,
mesh convergence assumption or global optimality claim enters this proof.
