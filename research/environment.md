# Research Environment Snapshot

Date: 2026-07-04  
Workspace: `/Users/samkwak/Desktop/1. CATS lab`

## Local Environment

| Item | Value |
|---|---|
| OS/platform | macOS-26.4-arm64-arm-64bit |
| Machine | arm64 |
| Python | 3.9.6 |
| OpenCV | 4.13.0 |
| NumPy | 1.26.4 |
| Workspace Git state | current workspace directory is not a Git repository |

## Reproducibility Notes

- Redirect Python bytecode cache during syntax checks:

```bash
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache python3 -m py_compile <scripts>
```

- Keep large datasets and cloned external repos outside committed research notes unless explicitly needed.
- Record external repo commit hashes once repos are cloned.
- For every major command, write a manifest with `scripts/record_run_manifest.py`.

## Required Per-Repo Environment Fields

When attempting GeoCalib, AnyCalib, Perspective Fields, deep_vp, SOFI, CTRL-C, or another external repo, record:

| Field | Required |
|---|---|
| repo URL | yes |
| commit hash or release tag | yes |
| clone date | yes |
| Python version | yes |
| CUDA/GPU state | yes, even if CPU-only |
| package install command | yes |
| model/checkpoint URL | yes, if used |
| checkpoint hash | yes, if downloaded |
| exact inference command | yes |
| input frame paths | yes |
| output paths | yes |
| failure or success state | yes |
