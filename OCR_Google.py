# conda install -c conda-forge google-generativeai

import google.generativeai as genai
from google.generativeai import HarmCategory, HArmBlockThreshold
import os

API_KEY = os.getenv("GOOGLE_API_KEY")

genai.configure(api_key=API_KEY)

def ocr_image(image_path):
    #upload the file and print the confirmation
    sample_file = genai.upload_file(path=image_path, display_name="Diagram Image")
    print(f"File uploaded: {sample_file.display_name} with ID: {sample_file.id}")
    file = genai.get_file(file_id=sample_file.name)
    print(f"File retrieved: {file.display_name} with ID: {file.id}")
    return sample_file

def extact_text_from_image(image_path, prompt):
    #gemini version
    model = genai.get_model("gemini-2.5-pro")

    # prompt the model to extract text from the previously uploaded image
    response = model.generate_content([image_path, prompt],
    safety_settings={
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HArmBlockThreshold.BLOCK,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HArmBlockThreshold.BLOCK,
        HarmCategory.HARM_CATEGORY_HARASSMENT: HArmBlockThreshold.BLOCK,
        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HArmBlockThreshold.BLOCK,
    }
    )

    return response.text

sample_file = ocr_image("sample_image.png")
text = extract_text_from_image(sample_file, "Extract text from the image")
if text:
    print("Extracted Text:")
    print(text)
else:
    print("No text extracted.")



