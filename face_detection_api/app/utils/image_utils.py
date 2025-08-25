import base64
from io import BytesIO
from PIL import Image
import requests

def decode_base64_image(base64_str: str) -> Image.Image:
    """Decode base64 string to PIL Image."""
    try:
        if base64_str.startswith('data:image'):
            image_bytes = base64.b64decode(base64_str.split(",")[-1])
        else:
            image_bytes = base64.b64decode(base64_str)
        
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
        return image
    except Exception as e:
        raise ValueError(f"Invalid base64 image: {e}")

def download_image_from_url(url: str) -> Image.Image:
    """Download image from URL and convert to PIL Image."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        image = Image.open(BytesIO(response.content)).convert("RGB")
        return image
    except Exception as e:
        raise ValueError(f"Failed to download image from URL: {e}")

def get_image_from_input(data, key: str) -> Image.Image:
    """Get PIL Image from either base64 string or URL."""
    image_data = getattr(data, key)
    input_type = getattr(data, f"{key}_type")
    
    if input_type == "base64":
        return decode_base64_image(image_data)
    elif input_type == "url":
        return download_image_from_url(image_data)
    else:
        raise ValueError(f"Unsupported input_type: {input_type}. Use 'base64' or 'url'")