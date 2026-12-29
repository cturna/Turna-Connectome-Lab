# Dataset registry and scientific provenance

The lab uses real **structural connectivity exports**, not a functioning model
of an animal's brain. Five graph profiles from four species were downloaded,
pinned to a Git commit, checked byte-for-byte against their Git blob and
SHA-256, converted and actually simulated. Raw research files are intentionally
not distributed; the reproducible downloader obtains them from their cited
sources. Always check the original terms, cite the publications and respect
any data-use requirements. Our source-code license is not an implicit license
for third-party research data.

## Verified profiles

| Profile | Publication / source | Scope and weight interpretation |
|---|---|---|
| `worm-l1` | [Witvliet et al., Nature 2021](https://doi.org/10.1038/s41586-021-03778-8), [author data](https://github.com/dwitvliet/nature2021) Dataset1 | Participating labels from chemical synapse sites; count each post partner entry, including repeats. 188 labels, 776 directed pairs, 1,297 partner entries. Not a complete worm nervous system; electrical connections excluded. |
| `worm-adult` | Same study, Dataset7 | 227 labels, 2,231 directed pairs, 7,511 post partner entries. Distinct individual and stage; do not infer development solely from these two graphs. |
| `ciona` | [Ryan et al., eLife 2016](https://doi.org/10.7554/eLife.16962), comparative matrix in [Verasztó/Jasek source repository](https://github.com/JekelyLab/Platynereis_3D_connectome_2024) | 205 row labels and 215 column labels; union 222 labels, including non-neuronal labels. 3,105 positive directed matrix entries, binarized; row→column convention in this import. Fractional source weights are **not** called synapse counts. Not the 177-neuron CNS alone. |
| `platynereis` | [Verasztó, Jasek et al., eLife 2025](https://doi.org/10.7554/eLife.97964), same author repository `data/full_connectome_graph.gexf` | 2,675 graph nodes, 14,066 directed pairs, sum 26,881 integer graph weights. Actual published graph export includes potentially neuronal and non-neuronal cells/fragments; it is not the complete >9,000-cell annotation inventory. Layout coordinates are not anatomical. |
| `fly-larva` | [Winding et al., Science 2023](https://doi.org/10.1126/science.add9330), [supplementary data mirror](https://github.com/brain-networks/larval-drosophila-connectome) | `all-all_connectivity_matrix.csv`: 2,952 neuron IDs, 110,677 directed pairs, sum 352,611 structural synapse counts. Article reports 3,016 neurons/about 548,000 synapses in full reconstruction; do not conflate. |

See the exact pinned URLs and hashes in [`benchmark/datasets.json`](../benchmark/datasets.json),
actual graph SHA-256, artificial inputs and run metadata in [`results/summary.json`](../results/summary.json).
For the worm, Ciona and marine worm profiles the input is the 16 (or fewer)
labels with greatest outgoing sum. For the fly it is 16 annotated sensory IDs.
These are artificial drive selections, not comparable biological stimuli.
Model weights are normalized by all incoming weights; spike counts across
species are not a physiological comparison. Every model is unsigned, and lacks
measured conductances, delays, refractory physiology and transmitter signs.

## Larger future datasets (not yet downloaded / validated)

| Resource | Published scope | Plan |
|---|---|---|
| [FlyWire adult female, v783](https://codex.flywire.ai/) | Adult brain connectome; versioned synaptic edge export | Import small circuit, verify version and predicted transmitter fields; later scale. |
| [MaleCNS adult male](https://male-cns.janelia.org/download/) | Brain plus ventral nerve cord, adult male | Import official Feather weights with exact columns `body_pre body_post weight` if matching downloaded schema; respect CC BY attribution. Validate version and file checksum. |
| [Fish1](https://fish1-release.storage.googleapis.com/index.html) | 7-day larval zebrafish imaging volume, 187,053 cell bodies across brain, spinal cord and ganglia | Use official CAVE tooling to export a directed, versioned subset; not all cell bodies are neurons and not all links are proofread. |
| [MICrONS](https://www.microns-explorer.org/) · [Nature 2025](https://doi.org/10.1038/s41586-025-08790-w) | >200,000 cells and ~0.5 billion synapses in mouse visual cortical tissue, not whole mouse brain | Use authorized versioned CAVE connectivity queries; start with bounded circuit rather than an enormous whole volume. |
| [H01 human cortex](https://h01-release.storage.googleapis.com/) · [Science 2024](https://doi.org/10.1126/science.adk4858) | ~57,000 cells / 150 million synapses from 1 mm³ fragment of temporal cortex | Research-data export of a bounded circuit. Respect data terms; not whole human brain. |

These are research links, not completed integrations of all source formats.
The generic edge importer can accept a user-downloaded CSV/gzip CSV, Feather v2
or Parquet containing source ID, target ID and positive count. It requires the
actual column names, an explicit source URL and checksum; no automatic sign or
biological annotation inference. The default limits are 200k nodes/2M pairs;
larger exports must be deliberately bounded and benchmarked. Big biological
EM volumes are never copied into this repository.
