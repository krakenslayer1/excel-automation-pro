"""Server-side validation for uploaded spreadsheet files."""
from pathlib import Path

ALLOWED_EXTENSIONS = {".xlsx", ".xls", ".csv"}
XLSX_SIGNATURE = b"PK"
XLS_SIGNATURE = bytes.fromhex("D0CF11E0A1B11AE1")


def validate_uploads(uploads, *, max_files=10, max_file_bytes=200 * 1024 * 1024):
    """Validate a batch of Streamlit-like uploads before writing them to disk.

    Each item must expose a filename and getvalue() method. MIME types are
    intentionally ignored because browser-provided content types are untrusted.
    Returns a list of (upload, normalized_suffix) pairs.
    """
    if not uploads:
        raise ValueError("Upload at least one Excel or CSV file.")
    if len(uploads) > max_files:
        raise ValueError(f"Upload no more than {max_files} files at a time.")

    validated = []
    for upload in uploads:
        name = getattr(upload, "name", "")
        suffix = Path(str(name)).suffix.lower()
        if suffix not in ALLOWED_EXTENSIONS:
            raise ValueError(f"Unsupported file extension for {name!r}. Use XLSX, XLS or CSV.")

        data = upload.getvalue()
        if not isinstance(data, (bytes, bytearray)) or not data:
            raise ValueError(f"{name!r} is empty or could not be read.")
        if len(data) > max_file_bytes:
            limit_mb = max_file_bytes // (1024 * 1024)
            raise ValueError(f"{name!r} exceeds the {limit_mb} MB per-file limit.")

        if suffix == ".xlsx" and not data.startswith(XLSX_SIGNATURE):
            raise ValueError(f"{name!r} does not look like a valid XLSX file.")
        if suffix == ".xls" and not data.startswith(XLS_SIGNATURE):
            raise ValueError(f"{name!r} does not look like a valid XLS file.")
        if suffix == ".csv":
            sample = bytes(data[:8192])
            if b"\x00" in sample:
                raise ValueError(f"{name!r} contains binary data and is not accepted as CSV.")

        validated.append((upload, suffix))
    return validated
