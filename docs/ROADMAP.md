# Research roadmap / developer handoff

## v0.1 — shipped evidence

- Four species, five verified data profiles; real published source hashes.
- Common unsigned fixed-point LIF structural CPU/CUDA kernel, CPU measured at
  1×, 4× and 16× independent replicated loads. Exact independent SciPy verification
  for every 1× profile. CUDA source pending actual compilation/device test.
- Offline dashboard, imported bounded topology viewer, real connectivity atlas,
  measured CPU throughput plots, dataset provenance and tests.
- Explicit large-data catalog, generic CSV/Feather/Parquet edge importer.

## v0.2 — RTX 3050 measurement

1. On the Ubuntu 24.04 AI server verify each RTX 3050 6 GB, driver, supported
   nvcc and host compiler. Run the existing suite CPU-only and GPU on cuda:0,
   cuda:1 sequentially, then independent simultaneous jobs. Keep workloads
   otherwise idle for the reference run. Do not assume combined VRAM.
2. Compare median and p95, exact output vectors and digest, CUDA array bytes,
   speedup relative to 1-thread and 8-thread CPU. Record metadata, no fabricated
   values. Run 64× stress for larger device utilization, with memory caps.
3. For power, sample device telemetry at known intervals, record idle and load;
   add calibrated whole-system wall power if available. Distinguish device vs
   system boundary, no J/hash or BTC claims for graph checks.
4. Fix and test CUDA compilation / numerical equality on real hardware before
   claiming GPU performance. Use ordinary graph algorithms as controls.

## v0.3 — adult and vertebrate data

Versioned FlyWire/MaleCNS, then zebrafish, mouse visual cortex and human H01:
use official sources with verified metadata; import small bounded circuits and
record exact provenance. Preserve all original IDs and distinguish cells,
neurons, fragments, connection pairs and synapse counts. Never treat a complete
imaging volume as a complete functional model. Use enough CPU RAM for the
selected graph but avoid unnecessary multi-GB downloads. Seek published signed
LIF circuit reproduction with independent functional data before drawing
biological conclusions.

## v0.4 — practical electronics research

Evaluate event-driven temporal detection on recorded RC540 Motor Dyno / CNC
spindle signals, compare conventional delta thresholds and periodic sampling.
Preserve raw logs, independently annotated events, calibration and hardware
safety mechanisms. Keep all experimental code read-only and outside machine
control, protection and charge systems. Use conventional baselines with equal
sample and compute budgets. If simpler wins, keep it.

## Maintainer instructions

- Update README, provenance, results and this roadmap together after changes.
- Never present synthetic/replicated data as new biological data.
- Add tests before changing model/format; rerun old regressions and independent
  reference. Tag reports with hardware and versions; keep raw data local.
- Preserve the CT Engineering metallic purple / lime / black-carbon visual
  identity; generated images are concept art, never evidence.
- Do not silently substitute CPU for CUDA. Report blocked validation plainly.
- No live mining, wallet, pool, biological hardware or safety-critical actuation.
