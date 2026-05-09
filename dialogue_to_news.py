import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

input_dir = Path("eng_text")
output_dir = Path("regen_text")
output_dir.mkdir(exist_ok=True)

PROMPT = (
"""
"The following text is a transcript of a two-person dialogue in podcast format, where two speakers discuss and analyze a news topic together. Your task is to rewrite this content as a clear, engaging news explanation delivered by a single narrator for use as a video narration script read by an AI voice synthesis system.\n
\n
Requirements:\n
- Write in first-person singular or neutral third-person narrator voice (not a dialogue)\n
- Preserve all key facts, arguments, and analytical insights from the original\n
- Eliminate conversational filler words (e.g., 'uh', 'you know', 'right', 'exactly', 'yeah')\n
- Remove back-and-forth exchanges and merge the content into a coherent, flowing monologue\n
- Maintain the logical structure and depth of analysis from the original\n
- Write in a clear, informative tone suitable for a news or documentary narration\n
- Do not add any new information or opinions not present in the original\n
- Begin with the most compelling conclusion or striking insight from the story, using an attention-grabbing opening line that immediately hooks the audience and draws interest in international news\n
- Include all information present in the original input without omission\n
- Keep sentences concise and easy to understand — avoid redundancy and repetition of the same content or ideas\n
- Write in a persuasive, conversational storytelling style that speaks directly to the audience\n
- Match the tone and energy of a popular news website aimed at younger audiences — punchy, accessible, and engaging\n
- Output the rewritten narration text only, without any additional commentary or headings"\n

"""
)

for txt_file in input_dir.glob("*.txt"):
    print(f"Processing: {txt_file.name}")

    text = txt_file.read_text(encoding="utf-8")

    response = client.models.generate_content(
        model="gemini-3.1-pro-preview",
        contents=[PROMPT + text],
    )

    output_path = output_dir / txt_file.name
    output_path.write_text(response.text, encoding="utf-8")
    print(f"  -> {output_path}")
