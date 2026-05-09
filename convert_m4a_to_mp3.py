import subprocess
from pathlib import Path


def convert_m4a_to_mp3(input_path: str, output_path: str = None) -> str:
    input_file = Path(input_path)
    if not input_file.exists():
        raise FileNotFoundError(f"File not found: {input_path}")
    if input_file.suffix.lower() != ".m4a":
        raise ValueError(f"Input file must be .m4a: {input_path}")

    if output_path is None:
        output_path = str(input_file.with_suffix(".mp3"))

    subprocess.run(
        ["ffmpeg", "-i", str(input_file), "-codec:a", "libmp3lame", "-q:a", "2", output_path],
        check=True,
    )
    return output_path


def convert_directory(directory: str) -> list[str]:
    dir_path = Path(directory)
    m4a_files = list(dir_path.glob("*.m4a"))
    if not m4a_files:
        print(f"No .m4a files found in {directory}")
        return []

    converted = []
    for m4a_file in m4a_files:
        print(f"Converting: {m4a_file.name}")
        output = convert_m4a_to_mp3(str(m4a_file))
        print(f"  -> {output}")
        converted.append(output)

    return converted


if __name__ == "__main__":
    input_dir = Path("m4a")
    output_dir = Path("eng_mp3")
    output_dir.mkdir(exist_ok=True)

    for m4a_file in input_dir.glob("*.m4a"):
        print(f"Converting: {m4a_file.name}")
        output_path = str(output_dir / (m4a_file.stem + ".mp3"))
        convert_m4a_to_mp3(str(m4a_file), output_path)
        print(f"  -> {output_path}")