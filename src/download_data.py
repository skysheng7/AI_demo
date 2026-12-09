"""Download raw data files for the analysis."""

import hashlib
import io
import zipfile
from pathlib import Path

import requests


def download_file(url, output_path, sha256=None, zip_member=None, timeout=120):
    """Download a file from the web and save it to disk.

    Parameters
    ----------
    url : str
        Address of the file to download.
    output_path : str or pathlib.Path
        Where to save the file. Missing parent folders are created.
    sha256 : str, optional
        Expected SHA-256 checksum of the downloaded bytes. If it doesn't
        match, nothing is saved and a ValueError is raised. This tells you
        when the file on the server has changed since the analysis was written.
    zip_member : str, optional
        If the download is a zip archive, the name of the one file inside it
        to save. If None, the download is saved as it is.
    timeout : float, default 120
        Seconds to wait for the server before giving up.

    Returns
    -------
    pathlib.Path
        The path of the saved file.

    Raises
    ------
    requests.HTTPError
        If the server answers with an error status, for example 404.
    ValueError
        If the checksum doesn't match, or `zip_member` is not in the archive.

    Examples
    --------
    >>> download_file("https://example.com/data.csv", "data/raw/data.csv")
    PosixPath('data/raw/data.csv')
    """
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    content = response.content

    if sha256 is not None:
        actual = hashlib.sha256(content).hexdigest()
        if actual != sha256.lower():
            raise ValueError(
                f"Checksum mismatch for {url}: expected {sha256}, got {actual}. "
                "The file on the server may have changed."
            )

    if zip_member is not None:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            if zip_member not in archive.namelist():
                raise ValueError(
                    f"{zip_member!r} is not in the zip archive, "
                    f"which contains {archive.namelist()}"
                )
            content = archive.read(zip_member)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(content)
    return output_path
