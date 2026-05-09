import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

input_dir = Path("eng_text")
output_dir = Path("eng_summary")
output_dir.mkdir(exist_ok=True)

for txt_file in input_dir.glob("*.txt"):
    print(f"Processing: {txt_file.name}")

    text = txt_file.read_text(encoding="utf-8")

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            f"Please summarize the following text in English. "
            f"The summary must be under 6000 characters. "
            f"Output the summary text only, without any additional commentary.\n\n{text}"
        ],
    )

    output_path = output_dir / txt_file.name
    output_path.write_text(response.text, encoding="utf-8")
    print(f"  -> {output_path}")