"""Reuse the exported standard-library suite as project regression coverage."""

from saferev.model_runtime.isu_bundle.selftest import BundleTests as TestISUBundle

__all__ = ["TestISUBundle"]
