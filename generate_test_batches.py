import itertools
import re
from pathlib import Path


TEMPLATE_BATCH = Path(
    r"C:\Data\2026-07-28 - Copy\A\avi\07_28_handpick_interweave_corrected_template.dmb"
)

OUTPUT_DIR = Path(
    r"C:\Data\2026-07-28 - Copy\A\generated_batches_multi_interweave_corrected"
)

# Frame n, reference_frame=[n-1]
REFERENCE_FRAMES = [2]
FULL_FRAME_NCC_LINES_TO_IGNORE = [100, 150, 200]

# LINES_PER_STRIPS = 2 * STRIP_NCC_ROWS_TO_IGNORE
# LINES_BETWEEN_STRIPS = [15, 20, 25]

STRIP_NCC_ROWS_TO_IGNORE = [8, 10, 12]
STRIP_NCC_COLUMNS_TO_IGNORE = [150]

STRIP_NCC_THRESHOLDS = [0.55]

STRIP_MAX_DISPLACEMENTS = [150, 200]
FULL_FRAME_MAX_DISPLACEMENTS = [150, 200]

DCT_PERCENTAGES = [50]

MIN_OVERLAP_STRIP = [3, 4, 5]
MIN_OVERLAP_FULL_FRAME = [5]


def safe_number(value):
    return str(value).replace(".", "p").replace("-", "m")


def replace_parameter(
    raw_data: bytes,
    parameter_name: str,
    opcode: bytes,
    new_value,
) -> bytes:

    name = re.escape(parameter_name.encode("ascii"))

    pattern = re.compile(
        rb"("
        rb"S'" + name + rb"'"
        rb"\r?\n"
        rb"p\d+"
        rb"\r?\n"
        + opcode
        + rb")"
        rb"([^\r\n]*)"
        rb"(\r?\n)"
    )

    matches = list(pattern.finditer(raw_data))

    if len(matches) != 1:
        raise ValueError(
            f"Expected one occurrence of {parameter_name}, "
            f"but found {len(matches)}."
        )

    if opcode == b"I":
        value_bytes = str(int(new_value)).encode("ascii")

    elif opcode == b"F":
        value_bytes = repr(float(new_value)).encode("ascii")

    elif opcode == b"V":
        value_bytes = str(new_value).encode("ascii")

    else:
        raise ValueError(
            f"Unsupported numeric opcode: {opcode}"
        )


    modified_data, count = pattern.subn(
        lambda match: (
            match.group(1)
            + value_bytes
            + match.group(3)
        ),
        raw_data,
        count=1,
    )

    if count != 1:
        raise RuntimeError(
            f"Failed to replace {parameter_name}."
        )

    return modified_data


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    original_data = TEMPLATE_BATCH.read_bytes()

    combinations = itertools.product(
    REFERENCE_FRAMES,
    FULL_FRAME_NCC_LINES_TO_IGNORE,
    STRIP_NCC_ROWS_TO_IGNORE,
    STRIP_NCC_COLUMNS_TO_IGNORE,
    STRIP_NCC_THRESHOLDS,
    STRIP_MAX_DISPLACEMENTS,
    FULL_FRAME_MAX_DISPLACEMENTS,
    DCT_PERCENTAGES,
    MIN_OVERLAP_STRIP,
    MIN_OVERLAP_FULL_FRAME,
    )

    for (
    reference_frame,
    full_frame_ncc_lines,
    strip_ncc_rows,
    strip_ncc_columns,
    strip_ncc_threshold,
    strip_max_displacement,
    full_frame_max_displacement,
    dct_percentage,
    min_overlap_strip,
    min_overlap_full_frame,
    ) in combinations:

        lines_per_strip = 2 * strip_ncc_rows
        lines_between_strips = lines_per_strip

        modified_data = original_data

        modified_data = replace_parameter(
            modified_data,
            "reference_frame",
            b"I",
            reference_frame,
        )

        modified_data = replace_parameter(
            modified_data,
            "full_frame_ncc_n_lines_to_ignore",
            b"I",
            full_frame_ncc_lines,
        )

        modified_data = replace_parameter(
            modified_data,
            "frame_strip_lines_between_strips_start",
            b"I",
            lines_between_strips,
        )

        modified_data = replace_parameter(
            modified_data,
            "frame_strip_lines_per_strip",
            b"I",
            lines_per_strip,
        )

        modified_data = replace_parameter(
            modified_data,
            "frame_strip_ncc_n_rows_to_ignore",
            b"I",
            strip_ncc_rows,
        )

        modified_data = replace_parameter(
            modified_data,
            "frame_strip_ncc_n_columns_to_ignore",
            b"I",
            strip_ncc_columns,
        )

        modified_data = replace_parameter(
            modified_data,
            "frame_strip_ncc_threshold",
            b"F",
            strip_ncc_threshold,
        )

        modified_data = replace_parameter(
            modified_data,
            "strip_max_displacement_threshold",
            b"I",
            strip_max_displacement,
        )

        modified_data = replace_parameter(
            modified_data,
            "full_frame_max_displacement_threshold",
            b"I",
            full_frame_max_displacement,
        )

        modified_data = replace_parameter(
            modified_data,
            "strip_DCT_terms_retained_percentage",
            b"F",
            dct_percentage,
        )

        modified_data = replace_parameter(
            modified_data,
            "min_overlap_for_cropping_strip_image",
            b"I",
            min_overlap_strip,
        )

        modified_data = replace_parameter(
            modified_data,
            "min_overlap_for_cropping_full_frame_image",
            b"I",
            min_overlap_full_frame,
        )


        suffix = (
            f"_ref_{reference_frame}"
            f"_ffncc_{full_frame_ncc_lines}"
            #f"_lbss_{lines_between_strips}"
            f"_rows_{strip_ncc_rows}"
            f"_cols_{strip_ncc_columns}"
            f"_thr_{safe_number(strip_ncc_threshold)}"
            f"_smd_{strip_max_displacement}"
            f"_fmd_{full_frame_max_displacement}"
            f"_dct_{safe_number(dct_percentage)}"
            f"_mos_{min_overlap_strip}"
            f"_mof_{min_overlap_full_frame}"
        )

        modified_data = replace_parameter(
        modified_data,
        "user_defined_suffix",
        b"V",
        suffix,
        )


        output_name = f"test{suffix}.dmb"
        output_path = OUTPUT_DIR / output_name

        if output_path.exists():
            output_path.unlink()

        output_path.write_bytes(modified_data)

        print(
            f"Created: {output_name} | "
            f"user_defined_suffix={suffix} "
        )

if __name__ == "__main__":
    main()