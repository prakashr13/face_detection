from PIL import Image
from vlm_model import generate_text_from_image

class ModelService:
    @staticmethod
    def generate_text_from_image(image, prompt: str) -> str:
        """Generate text from image using the VLM model."""
        return generate_text_from_image(image, prompt)

model_service = ModelService()