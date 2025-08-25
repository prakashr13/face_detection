from PIL import Image
from app.services.model_service import model_service
from app.utils.validation_utils import is_valid

class VerificationService:
    @staticmethod
    def verify_national_id(image: Image.Image) -> tuple[bool, str]:
        """Verify if image is a national ID."""
        prompt = "Is this a national ID photo? Answer with only yes or no."
        answer = model_service.generate_text_from_image(image, prompt)
        is_valid_id = is_valid(answer, ["yes", "national", "id", "document", "card"])
        return is_valid_id, answer

    @staticmethod
    def verify_selfie(image: Image.Image) -> tuple[bool, str]:
        """Verify if image is a selfie."""
        prompt = "Is this a selfie photo? Answer with only yes or no."
        answer = model_service.generate_text_from_image(image, prompt)
        is_valid_selfie = is_valid(answer)
        return is_valid_selfie, answer

    @staticmethod
    def verify_match(id_image: Image.Image, selfie_image: Image.Image) -> tuple[bool, str]:
        """Verify if ID and selfie images match."""
        prompt = "Do these two photos show the same person? Look carefully at facial features. Answer with only yes or no."
        answer = model_service.generate_text_from_image([id_image, selfie_image], prompt)
        is_match = is_valid(answer, ["yes", "same", "match", "identical", "similar person"])
        return is_match, answer

verification_service = VerificationService()