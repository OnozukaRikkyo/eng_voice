import io
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

input_dir = Path("eng_mp3")
output_dir = Path("eng_text")
output_dir.mkdir(exist_ok=True)

for mp3_file in input_dir.glob("*.mp3"):
    print(f"処理中: {mp3_file.name}")

    buf = io.BytesIO(mp3_file.read_bytes())
    buf.name = "upload.mp3"
    uploaded = client.files.upload(file=buf, config={"mime_type": "audio/mp3"})

    while uploaded.state.name == "PROCESSING":
        time.sleep(5)
        uploaded = client.files.get(name=uploaded.name)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            uploaded,
            "This audio is in English. Please transcribe it in English. Output the text only.",
        ],
    )

    output_path = output_dir / (mp3_file.stem + ".txt")
    output_path.write_text(response.text, encoding="utf-8")
    print(f"  -> {output_path}")

    client.files.delete(name=uploaded.name)