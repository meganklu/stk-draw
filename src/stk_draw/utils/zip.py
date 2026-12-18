"""
Utilities for zip files
=======================


Bundle several exported files into one zip file to download.
"""

import base64
import io
import zipfile


def zip_files(files: dict[str, bytes | str]) -> bytes:
    """A zip file of ``files``: file name -> contents (text is saved as UTF-8)."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for name, contents in files.items():
            zip_file.writestr(name, contents)
    return buffer.getvalue()


def zip_download(files: dict[str, bytes | str], filename: str) -> dict:
    """``dcc.Download`` data for a zip file of ``files`` (see zip_files)."""
    return dict(
        content=base64.b64encode(zip_files(files)).decode(),
        filename=filename,
        base64=True,
    )
