import os
import csv
import re
import json
from dotenv import load_dotenv
import google.generativeai as genai

# -------------------------
# Load API Key
# -------------------------
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise ValueError("[ERROR] GOOGLE_API_KEY not found in .env file")
genai.configure(api_key=API_KEY)

# -------------------------
# Upload Image
# -------------------------
def upload_image(image_path: str):
    sample_file = genai.upload_file(path=image_path, display_name=os.path.basename(image_path))
    print(f"[INFO] Uploaded file: {sample_file.display_name} with Name (ID): {sample_file.name}")
    return sample_file

# -------------------------
# Extract Text from Image
# -------------------------
def extract_text_from_image(file, prompt: str):
    model = genai.GenerativeModel("gemini-2.5-pro")
    response = model.generate_content([file, prompt])
    return response.text if response and hasattr(response, "text") else ""

# -------------------------
# Parse Lottery Text (supports JSON or plain text)
# -------------------------
def parse_lottery_text(text: str):
    lottery_name, draw_no, draw_date = None, None, None
    tickets = []

    # -------------- Try JSON parsing first --------------
    try:
        data = json.loads(text)
        lottery_name_raw = data.get("Lottery", "")
        # Remove unwanted prefix (like DLB) from name
        lottery_name = " ".join([w for w in lottery_name_raw.split() if not re.match(r'^[A-Z]{1,3}$', w)])
        draw_no = data.get("Draw No", "")
        draw_date = data.get("Draw Date", "")
        tickets_raw = data.get("Tickets", [])

        for t in tickets_raw:
            serial = t.get("Serial")
            letter = t.get("Letter")
            numbers = t.get("Numbers", "").split()
            special = t.get("Special", "")
            special_list = special.split() if special else []
            zodiac = t.get("Zodiac")
            if serial:
                tickets.append({
                    "serial_number": serial,
                    "english_letter": letter,
                    "numbers": numbers,
                    "special_no": special_list,
                    "zodiac": zodiac,
                })
        return lottery_name, draw_no, draw_date, tickets
    except json.JSONDecodeError:
        # Fallback to old line-based parsing
        lines = text.splitlines()
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if line.lower().startswith("lottery:"):
                raw_name = line.split(":", 1)[1].strip()
                lottery_name = " ".join([w for w in raw_name.split() if not re.match(r'^[A-Z]{1,3}$', w)])
            elif line.lower().startswith("draw no:"):
                draw_no = line.split(":", 1)[1].strip()
            elif line.lower().startswith("draw date:"):
                draw_date = line.split(":", 1)[1].strip()
            elif line.startswith("- Serial") or line.lower().startswith("serial:"):
                if line.startswith("- "):
                    line = line[2:]
                parts = [p.strip() for p in line.split(",")]
                serial = None
                letter = None
                numbers = []
                special = []
                zodiac = None
                for p in parts:
                    key_value = p.split(":", 1)
                    if len(key_value) != 2:
                        continue
                    key, value = key_value
                    key = key.strip().lower()
                    value = value.strip()
                    if key == "serial":
                        serial = value
                    elif key == "letter":
                        letter = value
                    elif key == "numbers":
                        numbers = value.split()
                    elif key.startswith("special"):
                        special = value.split()
                    elif key.startswith("zodiac"):
                        zodiac = value
                if serial:
                    tickets.append({
                        "serial_number": serial,
                        "english_letter": letter,
                        "numbers": numbers,
                        "special_no": special,
                        "zodiac": zodiac,
                    })
        return lottery_name, draw_no, draw_date, tickets

# -------------------------
# Make Safe Filename
# -------------------------
def safe_filename(s: str):
    return re.sub(r'[\\/*?:"<>|]', "-", s)

# -------------------------
# Write CSV
# -------------------------
def write_to_csv(lottery_name, draw_no, draw_date, tickets):
    if not tickets:
        print("[ERROR] No tickets found!")
        return

    initials = "".join([w[0].upper() for w in lottery_name.split()]) if lottery_name else "LOTTERY"
    draw_date_safe = safe_filename(draw_date) if draw_date else "unknown_date"
    filename = f"{initials}_{draw_no}_{draw_date_safe}.csv"

    # Determine max numbers and max special numbers
    max_numbers = max(len(t["numbers"]) for t in tickets)
    max_special = max(len(t["special_no"]) for t in tickets)

    # Dynamic headers for numbers and special numbers
    headers = ["serial_number", "english_letter"] + \
              [f"no {i+1}" for i in range(max_numbers)] + \
              [f"special_no {i+1}" for i in range(max_special)] + \
              ["zodiac"]

    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()

        for t in tickets:
            row = {
                "serial_number": t["serial_number"],
                "english_letter": t["english_letter"],
                "zodiac": t["zodiac"],
            }
            for i, n in enumerate(t["numbers"]):
                row[f"no {i+1}"] = n
            for i, s in enumerate(t["special_no"]):
                row[f"special_no {i+1}"] = s
            writer.writerow(row)

    print(f"[SUCCESS] CSV file created: {filename}")

# -------------------------
# Main
# -------------------------
if __name__ == "__main__":
    IMAGE_PATH = "waimg1.png"  # change to your image path

    # Upload and process image
    sample_file = upload_image(IMAGE_PATH)

    prompt = """You are an OCR model for lottery tickets.
Extract in this format:
Lottery: <Lottery Name>
Draw No: <Draw No>
Draw Date: <Draw Date>
Tickets:
  - Serial: <16-digit>, Letter: <A/B/C>, Numbers: <n1 n2 n3 ...>, Special: <if any>, Zodiac: <if any>
"""
    extracted_text = extract_text_from_image(sample_file, prompt)

    print("\n[RAW OCR TEXT]")
    print(extracted_text)

    lottery_name, draw_no, draw_date, tickets = parse_lottery_text(extracted_text)
    write_to_csv(lottery_name, draw_no, draw_date, tickets)
