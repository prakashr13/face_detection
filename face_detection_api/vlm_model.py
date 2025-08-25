import torch
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageTextToText

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {DEVICE}")
dtype = torch.bfloat16 if DEVICE == "cuda" else torch.float32

MODEL_NAME = "HuggingFaceTB/SmolVLM-256M-Instruct"
processor = AutoProcessor.from_pretrained(MODEL_NAME)
model = AutoModelForImageTextToText.from_pretrained(
    MODEL_NAME, torch_dtype=dtype
).to(DEVICE)
model.eval()

def load_image_from_bytes(file_bytes):
    """Load PIL image from uploaded bytes."""
    return Image.open(file_bytes).convert("RGB")

def generate_text_from_image(images, question):
    """
    Generates text from image(s) using the VLM model.
    `images` can be a single PIL image or a list of PIL images.
    """
    if not isinstance(images, list):
        images = [images]
    
    # Create the appropriate number of image tokens in the prompt
    image_tokens = [{"type": "image"} for _ in range(len(images))]
    
    messages = [
        {
            "role": "user",
            "content": [
                *image_tokens,
                {"type": "text", "text": question}
            ]
        }
    ]
    
    try:
        prompt = processor.apply_chat_template(messages, add_generation_prompt=True)
        inputs = processor(text=prompt, images=images, return_tensors="pt")
        inputs = {k: v.to(DEVICE) for k, v in inputs.items()}
        
        with torch.no_grad():
            generated_ids = model.generate(**inputs, max_new_tokens=200)
        
        generated_texts = processor.batch_decode(generated_ids, skip_special_tokens=True)
        return generated_texts[0]
    
    except Exception as e:
        # Fallback: process images one by one if batch processing fails
        if len(images) > 1:
            print(f"Batch processing failed: {e}. Falling back to sequential processing.")
            return process_images_sequentially(images, question)
        else:
            raise e

def process_images_sequentially(images, question):
    """Process multiple images sequentially and combine results."""
    all_responses = []
    
    for i, image in enumerate(images):
        single_question = question
        if len(images) > 1:
            single_question = f"For image {i+1}: {question}"
        
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image"},
                    {"type": "text", "text": single_question}
                ]
            }
        ]
        
        prompt = processor.apply_chat_template(messages, add_generation_prompt=True)
        inputs = processor(text=prompt, images=[image], return_tensors="pt")
        inputs = {k: v.to(DEVICE) for k, v in inputs.items()}
        
        with torch.no_grad():
            generated_ids = model.generate(**inputs, max_new_tokens=100)
        
        generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        all_responses.append(generated_text)
    
    # Combine responses for multiple images
    if len(all_responses) == 1:
        return all_responses[0]
    else:
        return " ".join(all_responses)