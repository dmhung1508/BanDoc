"""
Helper functions for Grok Imagine API (x.ai image generation)
"""

import aiohttp
import os
from lightrag.utils import logger


async def generate_image_with_grok(
    prompt: str, api_key: str = None, n: int = 1, timeout: int = 120
) -> dict:
    """
    Generate image using Grok Imagine API.

    Args:
        prompt: Image generation prompt
        api_key: xAI API key (uses XAI_API_KEY env var if None)
        n: Number of images to generate (default 1)
        timeout: Request timeout in seconds

    Returns:
        dict with keys:
            - image_url: URL of generated image
            - model: Model used
            - prompt: Original prompt

    Raises:
        Exception: If API call fails
    """
    if api_key is None:
        api_key = os.getenv("XAI_API_KEY")

    if not api_key:
        raise ValueError("XAI_API_KEY not found in environment variables")

    async with aiohttp.ClientSession() as session:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "grok-imagine-image",
            "prompt": prompt,
            "n": n,
        }

        logger.info(f"Calling Grok Imagine API with prompt: {prompt[:100]}...")

        async with session.post(
            "https://api.x.ai/v1/images/generations",
            headers=headers,
            json=payload,
            timeout=aiohttp.ClientTimeout(total=timeout),
        ) as response:
            if response.status != 200:
                error_text = await response.text()
                logger.error(
                    f"Grok Imagine API error (status {response.status}): {error_text}"
                )
                raise Exception(
                    f"Grok Imagine API error (status {response.status}): {error_text}"
                )

            result_json = await response.json()

            # Grok API response format:
            # {
            #   "data": [
            #     {
            #       "url": "https://...",
            #       "b64_json": null
            #     }
            #   ],
            #   "created": 1234567890
            # }

            if "data" not in result_json or len(result_json["data"]) == 0:
                raise Exception(f"Unexpected Grok API response: {result_json}")

            image_url = result_json["data"][0]["url"]

            logger.info(f"Grok Imagine generated image: {image_url[:100]}...")

            return {
                "image_url": image_url,
                "model": "grok-imagine-image",
                "prompt": prompt,
            }


async def generate_avatar_with_grok(
    character_name: str, avatar_prompt: str, api_key: str = None, timeout: int = 120
) -> str:
    """
    Generate character avatar using Grok Imagine API.

    Args:
        character_name: Name of character
        avatar_prompt: Prompt for avatar generation
        api_key: xAI API key (optional)
        timeout: Request timeout in seconds

    Returns:
        str: URL of generated avatar image

    Raises:
        Exception: If generation fails
    """
    logger.info(f"Generating avatar for '{character_name}' using Grok Imagine...")

    result = await generate_image_with_grok(
        prompt=avatar_prompt, api_key=api_key, n=1, timeout=timeout
    )

    return result["image_url"]
