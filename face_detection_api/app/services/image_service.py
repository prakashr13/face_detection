from PIL import Image
from app.utils.image_utils import get_image_from_input

class ImageService:
    @staticmethod
    def process_image_input(data, key: str) -> Image.Image:
        """Process image input from base64 or URL."""
        return get_image_from_input(data, key)

image_service = ImageService()