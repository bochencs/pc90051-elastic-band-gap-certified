# Experiment record

## Numerical exploration (untrusted)

Python 3.10.19, NumPy 2.2.6, SciPy 1.15.3 and PyTorch 2.9.0 with CUDA 12.8.
One A800 GPU; at most 32 CPU cores. Search scripts assume the package root
as working directory and the pinned task at `official`.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=32
python3 research/search.py epoxy-wc high-contrast auxetic near-incompressible
python3 research/bloch.py epoxy-wc high-contrast auxetic near-incompressible
```

The CPU search used 12 workers and 336 octant calculations. Reflection
parities reduce the free CR and fixed P1 pencils to four inequivalent
sectors with multiplicities 1,3,3,1. The objective compares the sixth
fixed frequency to the interpolation-corrected seventh free frequency.
Core half-counts 5–7, side parameters 60–84 in steps of four percent,
one or two matrix layers per side and zero or one edge cut were tried.
The proposals below use the full mesh, not a symmetry assumption in the
proof. Eigensolver starting vectors use seeds 71 and 17. The finite search
did not produce positive brackets for auxetic or near-incompressible.

Separately, 288 GPU screens used complex Bloch identification, consistent
mass, 27 wave vectors, a 5³ periodic nodal grid, SC/FCC/BCC primitive cells,
eight shape scores and three nominal fractions. These inspect adjacent
bands 1–18 and are exploratory only. None of the GPU metrics is evidence
for a continuum gap. Only the SC bracket search supplied certificates.

To regenerate numerical proposals, use the following arguments. Eigenspace
bases can vary with solver builds; use the archived fields for exact replay.

```sh
python3 research/propose.py epoxy-wc 6 80 1 1 4.55 6.03 1/100000 small
python3 research/propose.py epoxy-wc 6 76 2 1 4.14 5.86 1/100000 main
python3 research/propose.py high-contrast 6 80 2 0 4.61 6.55 1/20000 strong3
```

## Independent checks

The checker was built with its supplied build script and Rust 1.97.1.
Accepted host commands returned 0 with empty stderr. Times are measured
elapsed seconds, including startup. The default small run took 103.377 s
and 5,903,817,343 work units. The main expanded replay took 168.486 s and
12,615,091,299 units. Its certificate and geometry are 1,712,049 and
600,671 bytes respectively. The identical control took 0.169 s and 24 units.
The official identical-material example is reused unchanged.

`main.json` and `strong.json` in the receipt directory record work-limit
stops (112.227 and 110.763 s). `main-long.json` is the accepted replay.
`strong-long.json` missed the backward-error shift after 170.861 s.
`large.json` records another insufficient shift for the finer epoxy/WC
mesh after 286.835 s. These are inconclusive, not physical exclusions.
No interval is inferred from any unsuccessful run.

Three further high-contrast checks used the same geometry and fields but
different high endpoints and verification shifts. `strong2.json` (169.456 s)
and `strong4.json` (170.625 s) failed the shift test. `strong3.json` passed
in 169.557 s with 12,615,111,179 work units. The certificate is 1,720,737
bytes and the geometry is 585,932 bytes. The high-contrast cube has B
fraction 64/125; the clipped main epoxy/WC inclusion has 521284/1265625.

The selector was run twice per case under Python 3.15.1 on one CPU, with
no seed, comparing output bytes to the independently checked assets.
The suite log includes elapsed generation times, output hashes and both
abstentions. Instances retain the official parameters. This is a local
replay, not an isolated fresh-material experiment or a uniform theorem.
