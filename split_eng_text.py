import math
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

input_dir = Path("eng_text")
output_dir = Path("eng_split")
output_dir.mkdir(exist_ok=True)

MAX_CHARS = 5000

for txt_file in input_dir.glob("*.txt"):
    print(f"Processing: {txt_file.name}")

    text = txt_file.read_text(encoding="utf-8")

    total_chars = len(text)
    num_parts = math.ceil(total_chars / MAX_CHARS) + 2
    print(f"  Total chars: {total_chars}, Split into: {num_parts} parts")

    prompt = (
        """
"The following text is a transcript of a two-person dialogue in podcast format, where two speakers discuss and analyze a news topic together. Your task is to rewrite this content as a clear, engaging news explanation delivered by a single narrator for use as a video narration script read by an AI voice synthesis system.

Requirements:
- Write in first-person singular or neutral third-person narrator voice (not a dialogue)
- Preserve all key facts, arguments, and analytical insights from the original
- Eliminate conversational filler words (e.g., 'uh', 'you know', 'right', 'exactly', 'yeah')
- Remove back-and-forth exchanges and merge the content into a coherent, flowing monologue
- Maintain the logical structure and depth of analysis from the original
- Write in a clear, informative tone suitable for a news or documentary narration
- Do not add any new information or opinions not present in the original
- Begin with the most compelling conclusion or striking insight from the story, using an attention-grabbing opening line that immediately hooks the audience and draws interest in international news
- Include all information present in the original input without omission
- Keep sentences concise and easy to understand — avoid redundancy and repetition of the same content or ideas
- Write in a persuasive, conversational storytelling style that speaks directly to the audience
- Match the tone and energy of a popular news website aimed at younger audiences — punchy, accessible, and engaging
- Output the rewritten narration text only, without any additional commentary or headings"
        """
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt + text],
    )

    parts = [p.strip() for p in response.text.split("---SPLIT---") if p.strip()]

    for i, part in enumerate(parts, start=1):
        output_path = output_dir / f"{txt_file.stem}_part{i:02d}.txt"
        output_path.write_text(part, encoding="utf-8")
        print(f"  -> {output_path} ({len(part)} chars)")