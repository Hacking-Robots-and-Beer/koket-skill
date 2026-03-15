# local/ — bundled Python packages

This directory holds the pip-installed Python packages required by the koket skill (`requests`, `beautifulsoup4` and their dependencies).

## Purpose

When running inside a Kubernetes pod there is no pip available at runtime. Packages must already exist in the service user's `~/.local` directory. This folder is the portable, repo-tracked copy of those packages.

Python automatically finds packages installed here because `~/.local/lib/python*/site-packages` is on the default user site-packages path.

## Populating this directory

```bash
pip install --target skills/koket/local/lib/python3/site-packages requests beautifulsoup4
```

## Deploying to the pod

```bash
kubectl cp skills/koket/local openclaw-pod:/root/.local -n openclaw
```

## Persistence across pod restarts

`~/.local` **must** be backed by a Kubernetes PersistentVolume (PVC) so packages survive pod restarts.
