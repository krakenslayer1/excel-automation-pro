from upload_security import validate_uploads


class FakeUpload:
    def __init__(self, name, data):
        self.name = name
        self._data = data

    def getvalue(self):
        return self._data


def test_accepts_valid_csv_xlsx_and_xls_signatures():
    uploads = [
        FakeUpload("sales.csv", b"date,product\n2025-01-01,Desk"),
        FakeUpload("book.xlsx", b"PK\\x03\\x04fake zip payload"),
        FakeUpload("legacy.xls", bytes.fromhex("D0CF11E0A1B11AE1") + b"payload"),
    ]
    result = validate_uploads(uploads)
    assert [suffix for _, suffix in result] == [".csv", ".xlsx", ".xls"]


def test_rejects_unsupported_extension():
    try:
        validate_uploads([FakeUpload("malware.exe", b"data")])
    except ValueError as exc:
        assert "Unsupported file extension" in str(exc)
    else:
        raise AssertionError("Expected unsupported extension to be rejected")


def test_rejects_empty_file():
    try:
        validate_uploads([FakeUpload("empty.csv", b"")])
    except ValueError as exc:
        assert "empty" in str(exc)
    else:
        raise AssertionError("Expected empty file to be rejected")


def test_rejects_mismatched_spreadsheet_signature():
    try:
        validate_uploads([FakeUpload("fake.xlsx", b"not a zip file")])
    except ValueError as exc:
        assert "valid XLSX" in str(exc)
    else:
        raise AssertionError("Expected invalid XLSX signature to be rejected")


def test_rejects_binary_data_disguised_as_csv():
    try:
        validate_uploads([FakeUpload("fake.csv", b"date,product\n\x00binary")])
    except ValueError as exc:
        assert "binary data" in str(exc)
    else:
        raise AssertionError("Expected binary CSV to be rejected")


def test_enforces_file_count_and_size_limits():
    files = [FakeUpload(f"{i}.csv", b"a,b\n1,2") for i in range(3)]
    try:
        validate_uploads(files, max_files=2)
    except ValueError as exc:
        assert "no more than 2" in str(exc)
    else:
        raise AssertionError("Expected file count limit to be enforced")

    try:
        validate_uploads([FakeUpload("large.csv", b"12345")], max_file_bytes=4)
    except ValueError as exc:
        assert "exceeds" in str(exc)
    else:
        raise AssertionError("Expected file size limit to be enforced")
