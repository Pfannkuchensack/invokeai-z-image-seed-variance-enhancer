# Z-Image Seed Variance Enhancer
# Custom Node for InvokeAI
#
# Increases variance between different seeds for Z-Image-Turbo models
# by adding reproducible noise to text embeddings.
#
# Installation:
#   Copy this folder to your InvokeAI nodes/ directory and restart InvokeAI.
#
# Usage:
#   [Prompt] -> [Z-Image Text Encoder] -> [Seed Variance Enhancer - Z-Image] -> [Z-Image Denoise]

from .seed_variance_enhancer import ZImageSeedVarianceEnhancerInvocation

__all__ = ["ZImageSeedVarianceEnhancerInvocation"]
