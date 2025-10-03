# OCR Lottery Ticket Extractor

This Python tool uses Google Generative AI (Gemini) to perform OCR on lottery ticket images, extract structured ticket data, and export results to CSV files.

## Features
- Uploads lottery ticket images to Google Generative AI
- Extracts lottery details and ticket numbers using OCR
- Supports both JSON and plain text extraction formats
- Outputs results as CSV files
- Configurable via `.env` file

## Requirements
- Python 3.8+
- `google-generativeai` package
- `python-dotenv` package

## Setup
1. Clone this repository.
2. Install dependencies:
   ```bash
   conda install -c conda-forge google-generativeai python-dotenv
   ```
3. Copy `.env.example` to `.env` and add your Google API key:
   ```
   GOOGLE_API_KEY=your_google_api_key_here
   ```
4. Place your lottery ticket image in the project folder and update the image path in the script if needed.

## Usage
Run the script:
```bash
python OCR_Google_enhanced.py
```
The extracted ticket data will be saved as a CSV file in the project directory.

## License
MIT
