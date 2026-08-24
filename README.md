# Z-Image Seed Variance Enhancer

[![InvokeAI](https://img.shields.io/badge/InvokeAI-Custom%20Node-blue)](https://invoke.ai/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> [!NOTE]
> **This node now ships with InvokeAI.** It was upstreamed in
> [invoke-ai/InvokeAI#8753](https://github.com/invoke-ai/InvokeAI/pull/8753) and is available out of the
> box as **Seed Variance Enhancer - Z-Image**, with Linear UI controls in the generation settings.
> You only need this repository on InvokeAI versions older than that.

A custom node for [InvokeAI](https://github.com/invoke-ai/InvokeAI) that increases variance between different seeds when using Z-Image-Turbo models.

## Problem

Z-Image-Turbo can produce relatively similar images with different seeds, making it harder to explore variations of a prompt.

## Solution

This node adds reproducible, seed-based noise to the text embeddings, creating more variation while maintaining the ability to reproduce results with the same seed.

## Installation

Clone this repository into your InvokeAI `nodes/` directory:

```bash
cd /path/to/invokeai/nodes
git clone https://github.com/pfannkuchensack/invokeai-z-image-seed-variance-enhancer.git z_image_seed_variance_enhancer
```

Then restart InvokeAI. The node will appear as **"Seed Variance Enhancer - Z-Image"** in the node editor.

## Usage

Connect the node between the Z-Image Text Encoder and Z-Image Denoise:

```
[Prompt] -> [Z-Image Text Encoder] -> [Seed Variance Enhancer - Z-Image] -> [Z-Image Denoise]
```

## Parameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `strength` | 0.1 | 0.0-2.0 | Noise strength (0=off). Auto-calibrated to embedding std. |
| `randomize_percent` | 50.0 | 1-100 | Percentage of embedding values that receive noise |
| `seed` | 0 | 0-max | Seed for reproducible noise generation |

### Recommended Values

| Effect | Strength | Randomize % |
|--------|----------|-------------|
| Subtle | 0.1 | 50 |
| Moderate | 0.2 | 50 |
| Strong | 0.5 | 70 |

## How It Works

1. Loads the text embeddings from the Z-Image Text Encoder
2. Calculates the standard deviation of the embeddings
3. Generates reproducible noise based on the seed
4. Creates a random mask to select which values receive noise
5. Applies scaled noise only to selected values
6. Outputs modified conditioning for the denoiser

The strength is automatically calibrated relative to the embedding's standard deviation, making the same strength values work consistently across different prompts.

## Compatibility

- **InvokeAI**: 6.10.0rc2
- **Models**: Z-Image-Turbo

## Credits

Based on the [ComfyUI SeedVarianceEnhancer](https://github.com/ChangeTheConstants/SeedVarianceEnhancer) concept by ChangeTheConstants.

## License

MIT License - see [LICENSE](LICENSE) for details.
