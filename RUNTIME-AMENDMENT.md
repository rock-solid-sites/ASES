# Infrastructure-only amendment

Initial run 49976165666: all four jobs verified SHA256SUMS, then failed before model loading because torch 2.8.0 CPU wheel unavailable for runner default Python. Pin Python 3.12 using exact actions/setup-python v5.6.0 commit. Frozen checkpoints, fixture, prompt, scoring, inference code, PyTorch and Transformers pins unchanged. No model outputs inspected from local cohort. Original preregistration preserved at 2a5e20e6ffbbce3056dc786ce7a4af68d6e8474e.
