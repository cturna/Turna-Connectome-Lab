<p align="center"><img src="assets/connectome-lab-cover.png" alt="Turna Connectome Lab post-apocalyptic science fiction laboratory in metallic purple and acid lime" width="100%"></p>

# 🧠 Turna Connectome Lab

**CT Engineering · Independent Hobby Research**

*Biological networks. GPU research. Curiosity survives the apocalypse.*

![Version](https://img.shields.io/badge/version-v0.1-c6f400?style=flat-square&labelColor=211832) ![Data](https://img.shields.io/badge/real%20graphs-5-bb73ff?style=flat-square&labelColor=211832) ![CPU](https://img.shields.io/badge/CPU-tested-c6f400?style=flat-square&labelColor=211832) ![CUDA](https://img.shields.io/badge/CUDA-source%20ready%20%2F%20GPU%20pending-bb73ff?style=flat-square&labelColor=211832)

This is the separate, multi-species research lab that grew out of [Turna NeuroMiner](https://github.com/cturna/Turna-NeuroMiner). We're electronics engineers and technology enthusiasts who want to learn by building and measuring. We are not claiming to recreate a living mind or invent a biological Bitcoin miner.

> A fly, a worm, a tunicate and two GPUs walk into a lab. The engineer asks: *Where is the benchmark?*

**Concept artwork:** original AI-generated sci-fi lab branding, not a photograph, biological specimen reconstruction or scientific result.

## ⚡ Mission control

- [Offline benchmark dashboard](index.html) — load a measured report, select dataset and independent copy count, compare CPU/GPU runs.
- [Interactive NeuroLab](lab/index.html) — import real locally prepared graphs and inspect nodes, modeled spikes and membrane state.
- [Dataset provenance](docs/DATASETS.md) · [Native benchmark sources](benchmark/) · [Roadmap](docs/ROADMAP.md).

## 🧬 Actual experimental structural data

Five source profiles, four species. We retrieved actual peer-reviewed source data, checked SHA-256 and ran the same fixed-point CPU kernel with 500 steps, one full warmup and five repeats. These numbers represent the specific downloaded/exported graphs, **not the full organism counts**. Some source labels represent non-neuronal cells or fragments.

![Actual adjacency and simulated population spike output for five real graph profiles](assets/connectome-atlas.png)

| Dataset | Graph nodes | Directed pairs | CPU median | Million pair checks/s | Modeled spikes |
|---|---:|---:|---:|---:|---:|
| C. elegans · L1 | 188 | 776 | 0.647 ms | 599.5 | 2,834 |
| C. elegans · adult | 227 | 2,231 | 2.393 ms | 466.1 | 2,717 |
| Ciona · larva | 222 | 3,105 | 5.526 ms | 281.0 | 832 |
| Platynereis · larva | 2,675 | 14,066 | 19.037 ms | 369.4 | 6,773 |
| Drosophila · larva | 2,952 | 110,677 | 72.518 ms | 763.1 | 1,135 |

Hardware: virtualized AMD EPYC 9V74, single CPU thread, g++ 14.2.0, 29 December 2026. Graph pair checks/s are not physiological synapses/s or Bitcoin hash/s. Model inputs are artificial and weights have different source meanings across datasets. **All five native outputs matched an independent SciPy reference exactly.** [Measured reports](results/summary.json) · [verification](results/independent-verification.json).

![Measured CPU throughput and graph size comparison](assets/cpu-comparison.png)

## 🛰️ CPU & CUDA backend

- C++17 native incoming CSR graph, shared fixed-point update for CPU and CUDA. CPU data measured; CUDA code **not compiled or measured on a physical GPU yet**.
- GPU timing uses synchronized wall time; includes kernel launch overhead and final sync, excludes allocation, graph upload, download and reference validation.
- One full warmup; repeated measured runs, median and nearest-rank p95; exact CPU reference comparison. Independent SciPy check for each original graph.
- 1×, 4×, 16× graph load: replicas are independent copies, **not larger animals**. On a two-RTX 3050 server, each GPU has its own 6 GB VRAM; total is not one 12 GB allocation.
- CUDA array memory is a calculated buffer footprint, not measured peak VRAM. No power or energy measurement yet.

### Run on Ubuntu 24.04 / dual RTX 3050

Install a compatible driver and CUDA toolkit with `nvcc` (driver alone is insufficient). Use a supported host GCC/g++; [NVIDIA Linux setup guide](https://docs.nvidia.com/cuda/cuda-installation-guide-linux/). No PyTorch required. On your own machine:

```bash
cd Turna-Connectome-Lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
nvidia-smi
nvcc --version
python benchmark/prepare.py --download
python benchmark/test_lab.py
# CPU only, explicitly:
python benchmark/suite.py --cpu-only
# Real RTX 3050 sequential + concurrent independent jobs:
python benchmark/suite.py --devices cuda:0 cuda:1 --concurrent-gpus
```

CUDA fails explicitly if unavailable; it never falls back to CPU. `sm_86` is the default RTX 3050 CUDA build target. For a stronger baseline add `--cpu-threads 8`, or choose `--copies 1 4 16 64 --steps 200` for greater load. Save separate output directories via `--out`. Use an idle server initially; concurrent Ollama workloads can affect performance.

Results: `benchmark/results-local/summary.json`. Import this file into `index.html` to view your own CPU/GPU measurements. Recreate graphs:

```bash
python benchmark/plots.py --report benchmark/results-local/summary.json --out benchmark/results-local/figures
```

Generate graph files locally with `prepare.py`; open `lab/index.html` and import `benchmark/data/<dataset-id>/viewer.json`. The viewer is a separate simplified browser model, not the native benchmark or anatomical coordinates. The original source files are checksum-pinned and are not bundled. Consult the original source data terms before redistribution. No live animal work is needed.

## 🔬 Research beyond the initial five profiles

| Dataset | Research exists | Status here |
|---|---|---|
| [Adult FlyWire](https://codex.flywire.ai/) / [MaleCNS](https://male-cns.janelia.org/download/) | Adult fruit fly structural connections | Planned, official export |
| [Fish1 zebrafish](https://fish1-release.storage.googleapis.com/index.html) | 187,053 cell bodies across brain/spinal cord/ganglia; not all neurons | Catalogued; versioned circuit export needed |
| [MICrONS mouse visual cortex](https://www.microns-explorer.org/) | ~0.5 billion synapses in reconstructed cortical volume | Catalogued; bounded query needed |
| [H01 human temporal cortex](https://h01-release.storage.googleapis.com/) | ~150 million synapses in a 1 mm³ tissue fragment | Catalogued; bounded export needed |

No unmeasured GPU or vertebrate results are included. Import a locally exported, versioned edge table with explicit mappings:

```bash
# Example mapping for a local MaleCNS Feather file (verify actual headers first)
pip install pyarrow
python benchmark/import_edges.py --edges /path/to/weights.feather \
  --out benchmark/data/my-adult-circuit --dataset 'MaleCNS selected circuit' \
  --source-url https://male-cns.janelia.org/download/ \
  --columns body_pre body_post weight --max-nodes 200000 --max-edges 2000000
python benchmark/run_benchmark.py --graph benchmark/data/my-adult-circuit/network.graph \
  --out benchmark/results-local/custom.json --cpu-only --copies 1
```

CSV/gzip CSV, Feather v2 and Parquet edge imports supported. Supply a bounded circuit when the entire file exceeds limits. No cell-type or excitatory/inhibitory inference is automatic.

## ✅ Validation

- Eight native/importer regression tests passed.
- Five original graph CPU outputs matched a separate SciPy implementation exactly.
- All five generated real viewer subgraphs passed browser-model validation and 100 steps; dashboard and viewer interaction contracts pass under simulated DOM. Full real-browser layout validation remains pending (Chromium executable unavailable).
- CUDA compilation and physical performance remain pending. Source downloads were verified from their published repositories; the downloader validates the same pinned bytes before using them.

## 🎯 What's next? Real electronics applications

1. Compare two RTX 3050s vs CPU on identical graphs; measure actual energy only with known measurement boundaries.
2. Evaluate published signed biological LIF models (e.g. [Shiu et al., Nature 2024](https://www.nature.com/articles/s41586-024-07763-9)) against actual reference sensory or motor signals.
3. Practical, read-only event detection for recorded RC540 Motor Dyno and CNC spindle vibration signals, compared against conventional thresholds. Preserve raw measurements and all independent safety systems.

## 🇹🇷 Türkçe

Hobi, merak ve teknoloji araştırması için ayrı bir proje. Gerçek biyolojik sinir bağlantılarını indirip aynı CPU/CUDA motoruyla karşılaştırıyoruz. Beş profil CPU'da gerçekten çalıştı. CUDA kodu hazır ama gerçek GPU ölçümü henüz yok. Sinek, solucan ve deniz canlılarının grafiklerini ekledik; balık, fare ve insan verilerini sıradaki araştırmalar olarak kaydettik. İki RTX 3050 ile ayrı ayrı ve eşzamanlı ölçüm yapacağız. Kontrol grafikleri, kaynaklar, testler ve benchmark komutları yukarıda.

**Bitcoin bilançosu:** 0 BTC. **Bilimsel merak:** sınırsız. 😄

---

<p align="center"><em>Experiment. Measure. Learn. Survive.</em><br>CT Engineering · Turna Connectome Lab</p>
