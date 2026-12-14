# PC-90051 · Edge-clipped simple-cubic elastic crystals

The unmodified checker certifies the open normalized angular-frequency
interval **(207/50, 293/50)** after band 6 on epoxy/WC, with **g = 43/125**.
This is 17.2 times the reference certificate's relative width. It is not
an estimate of the full physical gap or a claim of optimality.

| Asset | Material input | Certified interval | Relative gap | Budget |
|---|---|---|---|---|
| main | epoxy-wc | (207/50, 293/50) | 43/125 | expanded |
| small | epoxy-wc | (91/20, 603/100) | 148/529 | default |
| strong3 | high-contrast | (461/100, 131/20) | 97/279 | expanded |
| identical | identical | no positive gap | 0 | default |

The second epoxy/WC construction fits the default work limit. The first
uses the official configurable CLI budgets. Both use the continuous all-k
cell bracket, not a finite set of propagation directions. `Proof.md` gives
the argument. Geometry and trial fields are under `method/assets/`.

The high-contrast design uses an uncut cube. All positive results are after
band 6. The auxetic and near-incompressible inputs remain unresolved; the
method does not claim that these materials cannot support a gap.

## Independent replay

Use `tasks/phononic-complete-gap` from `yuema137/physics-commons-tasks`,
commit `72cc036833ae527e36522fdf96b76ab95e1f81d4`. In the following commands
`official` denotes that unmodified directory, not the repository root.
Build from trusted source with Rust 1.97.1. No Python packages are required
for verification.

```sh
python3 official/tools/build_native.py
python3 verify.py official small
python3 verify.py official main
python3 verify.py official
```

The last invocation checks all accepted constructions. The wrapper checks
source digests, invokes the official CLI with external instances, rejects
stderr and compares the mathematical claims and canonical input hashes.
The equivalent direct command for the primary construction is:

```sh
python3 official/verifier/check.py method/assets/main --instance official/instances/epoxy-wc.json --seconds 300 --work 40000000000
```

The default limits are 120 seconds, 10 billion work units and 16 MiB per
file. The expanded runs retain the same byte limit. Timing varies by host.
For offline container replay with the pinned base images already present:

```sh
docker build --network=none -t elastic-check official
docker run --rm --network=none --read-only --memory=2g --cpus=2 -v "$PWD/method/assets/main:/submission:ro" elastic-check /submission --instance instances/epoxy-wc.json --seconds 300 --work 40000000000
```

The recorded runs used the native host CLI. No Docker daemon was available;
the container command and isolated method protocol have not been tested.
`receipts/` contains raw checker stdout, including inconclusive trials.
`cases.json` maps accepted assets to receipts and budgets. `suite.json`
records two local deterministic generations per review input. See `log.md`
for costs, failures and search details. Check integrity with
`shasum -a 256 -c SHA256SUMS` from this directory.
