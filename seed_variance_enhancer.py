"""
Z-Image Seed Variance Enhancer

Adds seed-based noise to Z-Image conditioning to increase variance between seeds.
Based on the ComfyUI SeedVarianceEnhancer concept.

Author: InvokeAI Community
License: MIT
"""

import torch

from invokeai.invocation_api import (
    BaseInvocation,
    Classification,
    InputField,
    InvocationContext,
    invocation,
)
from invokeai.app.invocations.fields import Input, ZImageConditioningField
from invokeai.app.invocations.primitives import ZImageConditioningOutput
from invokeai.backend.stable_diffusion.diffusion.conditioning_data import (
    ConditioningFieldData,
    ZImageConditioningInfo,
)


@invocation(
    "z_image_seed_variance_enhancer",
    title="Seed Variance Enhancer - Z-Image",
    tags=["conditioning", "z-image", "variance", "seed"],
    category="conditioning",
    version="1.0.0",
    classification=Classification.Prototype,
)
class ZImageSeedVarianceEnhancerInvocation(BaseInvocation):
    """Adds seed-based noise to Z-Image conditioning to increase variance between seeds.

    Z-Image-Turbo can produce relatively similar images with different seeds. This node
    addresses that by adding reproducible noise to the text embeddings, creating more
    variation while maintaining the ability to reproduce results with the same seed.

    Set strength to 0 to disable. The strength value is a multiplier of the embedding's
    standard deviation, making it work consistently across different prompts.

    Recommended values:
    - Subtle: strength=0.1, randomize_percent=50
    - Moderate: strength=0.2, randomize_percent=50
    - Strong: strength=0.5, randomize_percent=70
    """

    conditioning: ZImageConditioningField = InputField(
        description="Z-Image conditioning to enhance",
        input=Input.Connection,
    )
    seed: int = InputField(
        default=0,
        description="Seed for reproducible noise generation",
    )
    strength: float = InputField(
        default=0.1,
        ge=0.0,
        le=2.0,
        description="Noise strength as multiplier of embedding std. 0=off, 0.1=subtle, 0.5=strong",
    )
    randomize_percent: float = InputField(
        default=50.0,
        ge=1.0,
        le=100.0,
        description="Percentage of embedding values to add noise to (1-100)",
    )

    @torch.no_grad()
    def invoke(self, context: InvocationContext) -> ZImageConditioningOutput:
        # Load existing conditioning
        cond_data = context.conditioning.load(self.conditioning.conditioning_name)
        assert len(cond_data.conditionings) == 1
        z_image_conditioning = cond_data.conditionings[0]
        assert isinstance(z_image_conditioning, ZImageConditioningInfo)

        # Early return if strength is 0 (disabled)
        if self.strength == 0:
            return ZImageConditioningOutput(conditioning=self.conditioning)

        prompt_embeds = z_image_conditioning.prompt_embeds.clone()

        # Calculate actual noise strength based on embedding statistics
        # This auto-calibrates the noise to work consistently across different prompts
        embed_std = torch.std(prompt_embeds).item()
        actual_strength = self.strength * embed_std

        # Generate seed-based noise (uniform distribution centered at 0)
        generator = torch.Generator(device=prompt_embeds.device).manual_seed(self.seed)
        noise = torch.rand_like(prompt_embeds, generator=generator) * 2 - 1  # [-1, 1]
        noise = noise * actual_strength

        # Create Bernoulli mask (which values receive noise)
        generator = torch.Generator(device=prompt_embeds.device).manual_seed(self.seed + 1)
        noise_mask = torch.bernoulli(
            torch.ones_like(prompt_embeds) * (self.randomize_percent / 100.0),
            generator=generator,
        ).bool()

        # Apply noise only to selected values
        prompt_embeds = prompt_embeds + (noise * noise_mask)

        # Save and return new conditioning
        new_conditioning = ZImageConditioningInfo(prompt_embeds=prompt_embeds)
        conditioning_data = ConditioningFieldData(conditionings=[new_conditioning])
        conditioning_name = context.conditioning.save(conditioning_data)

        return ZImageConditioningOutput(
            conditioning=ZImageConditioningField(
                conditioning_name=conditioning_name,
                mask=self.conditioning.mask,  # Preserve regional mask if present
            )
        )
