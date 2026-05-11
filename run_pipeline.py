import subprocess
import sys


scripts = [
    "convert_m4a_to_mp3.py",
    "eng_mp3_to_text.py",
    # "dialogue_to_news.py"
    "split_eng_text.py",
    "minimax_tts.py",
    "concat_split_voice.py",
]

for script in scripts:
    print(f"\n{'='*40}")
    print(f"Running: {script}")
    print('='*40)
    result = subprocess.run([sys.executable, script], check=False)
    if result.returncode != 0:
        print(f"\nError: {script} failed with return code {result.returncode}. Aborting.")
        sys.exit(result.returncode)

print("\nAll steps completed successfully.")