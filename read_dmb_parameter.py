import re
from pathlib import Path


BATCH_FOLDER = Path(
    r"C:\Data\2026-07-28\A\generated_batches_multi"
)


PARAMETERS = [
    "reference_frame",
    "n_frames",
    "frame_strip_ncc_threshold",
    "frame_strip_lines_per_strip",
    "frame_strip_lines_between_strips_start",
    "frame_strip_ncc_n_rows_to_ignore",
    "frame_strip_ncc_n_columns_to_ignore",
    "strip_max_displacement_threshold",
    "strip_DCT_terms_retained_percentage",
    "min_overlap_for_cropping_strip_image",
    "user_defined_suffix",
]


def read_parameter(raw_data: bytes, parameter_name: str):
    name = re.escape(parameter_name.encode("ascii"))

    pattern = re.compile(
        rb"S'" + name + rb"'\r?\n"
        rb"p\d+\r?\n"
        rb"([IFLV])([^\r\n]*)\r?\n"
    )

    match = pattern.search(raw_data)

    if match is None:
        return "<not found>"

    data_type = match.group(1)
    value = match.group(2).decode("latin1")

    if data_type == b"I":
        return int(value)

    if data_type == b"F":
        return float(value)

    if data_type == b"L":
        return int(value.rstrip("L"))

    return value


def print_parameters(batch_file: Path):
    raw_data = batch_file.read_bytes()

    print("\n" + "=" * 60)
    print("Batch file:", batch_file.name)
    print("=" * 60)

    for parameter in PARAMETERS:
        value = read_parameter(raw_data, parameter)
        print(f"{parameter}: {value}")


def main():
    batch_files = sorted(BATCH_FOLDER.glob("*.dmb"))

    if not batch_files:
        print("No .dmb files found in:")
        print(BATCH_FOLDER)
        return

    for batch_file in batch_files:
        print_parameters(batch_file)


if __name__ == "__main__":
    main()