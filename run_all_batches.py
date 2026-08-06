import subprocess
from pathlib import Path


BATCH_FOLDER = Path(
    r"C:\Data\2026-07-28\A\generated_batches_multi"
)

PYTHON27 = Path(
    r"C:\Python27\pythonw.exe"
)

PROCESSOR = Path(
    r"C:\DubraLab\Applications\DeMotion - Copy"
    r"\LaunchGPUBatchProcessor.pyw"
)


def main():
    batch_files = sorted(BATCH_FOLDER.glob("*.dmb"))

    if not batch_files:
        raise FileNotFoundError(
            f"No .dmb files found in:\n{BATCH_FOLDER}"
        )

    print(f"Found {len(batch_files)} batch files:")

    for batch_file in batch_files:
        print(batch_file.name)

    command = [
        str(PYTHON27),
        str(PROCESSOR),
        *[str(batch_file) for batch_file in batch_files],
    ]

    subprocess.Popen(
        command,
        cwd=str(PROCESSOR.parent),
    )

    print("\nBatch processor launched.")


if __name__ == "__main__":
    main()