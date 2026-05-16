"""
Generate license plate ideas from a topic using OpenAI.
"""

import json
from json import JSONDecodeError
from typing import List, Optional
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os
from .config import MIN_PLATE_LENGTH, MAX_PLATE_LENGTH, OPENAI_MODEL, OPENAI_PROMPT_TEMPLATE


async def generate_plates_from_topic(topic: str, num_plates: int) -> List[str]:
    """
    Generate a list of potential license plates based on a given topic using OpenAI.

    Args:
        topic (str): The topic to base the license plates on (e.g., "animals").
        num_plates (int): Number of plates to generate, defaults to 10.

    Returns:
        List[str]: A list of generated plate candidates filtered by length.
    """
    # Load environment variables from .env file.
    load_dotenv()
    api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in .env file.")

    # Initialize OpenAI client.
    client = AsyncOpenAI(api_key=api_key)

    # Define the prompt for OpenAI using the template from config
    prompt = OPENAI_PROMPT_TEMPLATE.format(
        num_plates=num_plates,
        topic=topic,
    )
    try:
        response = await client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        data = json.loads(content)
        if "plates" not in data:
            raise ValueError("OpenAI response JSON must include a 'plates' array.")
        plates = data["plates"]
        if not isinstance(plates, list):
            raise ValueError("OpenAI response JSON must include a 'plates' array.")

        valid_plates = [
            p.strip().lower() for p in plates
            if isinstance(p, str) and MIN_PLATE_LENGTH <= len(p.strip()) <= MAX_PLATE_LENGTH and p.strip().isalnum()
        ]
        print(f"\nGenerated {len(valid_plates)} valid plates for topic '{topic}': {valid_plates}\n")
        return valid_plates
    except JSONDecodeError as e:
        print(f"OpenAI returned malformed JSON: {str(e)}")
        return []
    except ValueError as e:
        print(f"OpenAI returned an invalid plate response: {str(e)}")
        return []

    except Exception as e:
        print(f"Failed to generate plates with OpenAI: {str(e)}")
        return [] 
