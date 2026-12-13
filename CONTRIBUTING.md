# Contributing to Awesome Training-Free Diffusion Acceleration

Thank you for helping keep this repository accurate and up to date!

## Inclusion Boundary

We strictly curate **training-free** inference acceleration methods for continuous diffusion and flow-matching models:
- Backbone parameters remain frozen with **zero backpropagation**.
- Forward-only calibration or offline profiling (e.g., activation outlier profiling, Hessian/SVD projections, forward-only schedule search) is included.
- Methods that retrain/distill the backbone, perform gradient-based PTQ weight reconstruction, or train auxiliary modules via backpropagation are excluded.

## How to Add or Update a Paper

1. Edit [`data/papers.json`](data/papers.json) and add a new entry under `"papers"` using one of the 13 categories listed in `"categories"`:
   - `Diffusion Solvers`
   - `Timestep Scheduling`
   - `Parallel-in-Time Sampling`
   - `Feature Caching`
   - `Token Reduction`
   - `Sparse Attention`
   - `Guidance Acceleration`
   - `Model Cascading`
   - `Quantization`
   - `Pruning`
   - `Kernel and Operator Optimization`
   - `Distributed Inference`
   - `Memory and Serving Optimization`
2. Provide `"key"`, `"category"`, `"short_name"` (optional), `"title"`, `"year"`, `"date"` (`YYYY-MM-DD` for sorting), `"arxiv_id"` / `"paper_url"`, optional `"website_url"` and `"code_url"`, and `"bibtex"`.
3. Regenerate `README.md` and `bibtex/<key>.bib`:
   ```bash
   python3 scripts/generate_readme.py
   ```
4. Submit a pull request describing the paper and verifying it fits the zero-backpropagation scope.
