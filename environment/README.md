# Environment state

Phase I machine observations on 2026-09-14:

- Operating environment: Windows / PowerShell 7.6.5.
- Time zone: Asia/Calcutta (`+05:30`).
- CPU: 11th Gen Intel Core i5-11300H, 4 physical cores / 8 logical processors.
- Addressable memory reported to the analysis process: 7.74 GB; plan as an 8 GB RAM machine.
- Discrete GPU: NVIDIA GeForce MX450 with 2,048 MiB VRAM; integrated Intel Iris Xe is also present.
- Free space on `C:` at audit time: 205.8 GB.
- Git LFS: 3.7.1 available.
- `python`, `py`, Conda, Micromamba, and MATLAB are not available on the default command path.
- Phase II uses the free bundled CPython 3.12.14 interpreter to create a project-local `.venv`; exact packages are pinned in [`requirements-lock.txt`](requirements-lock.txt).

The Phase II environment is free, project-local, and CPU-first. Recreate it with `uv venv .venv --python <Python-3.12-path>` followed by `uv pip install --python .venv/Scripts/python.exe -r environment/requirements-lock.txt`. Prefer maintained open-source implementations of the mathematical procedure over legacy software merely for historical fidelity, and document every deviation from the paper.

The final 2026-09-15 audit-addition run completed in 35.72 seconds from cached
trial arrays and peaked at 308,899,840 bytes. The final cached core run peaked
at 219,852,800 bytes. The complete raw deposit is 2.97 GB and processed caches at
close-out were about 17.1 MB. No GPU, cloud service, or paid API was used.

Resource rules:

- Keep the ordinary analysis working set below 4 GB and the hard observed peak below 6 GB.
- Load or convert one session at a time; do not hold the full 2.97 GB deposit in memory.
- Use float32 for derived arrays where numerical checks show it is adequate.
- Bound and checkpoint bootstrap/surrogate runs so they can run overnight and resume.
- Do not treat the 2 GB GPU as a viable LFADS training device.
