import os
from pathlib import Path
from moviepy import AudioFileClip

input_dir = Path("mp4")
output_dir = Path("mp3")
output_dir.mkdir(exist_ok=True)

for mp4_file in input_dir.glob("*.mp4"):
    output_path = output_dir / (mp4_file.stem + ".mp3")
    audio = AudioFileClip(str(mp4_file))
    audio.write_audiofile(str(output_path))
    audio.close()
