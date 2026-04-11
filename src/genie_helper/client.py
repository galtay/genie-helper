"""Client for interacting with GENIE data on Synapse."""

import json
import os
from importlib.resources import files
from pathlib import Path

import synapseclient
import synapseutils
from dotenv import load_dotenv
from synapseclient.models import Folder


def _load_genie_releases() -> dict:
    """Load GENIE release name -> Synapse ID mapping from genie_releases.json."""
    releases_file = files("genie_helper").joinpath("genie_releases.json")
    return json.loads(releases_file.read_text())


def _load_genie_bpc_releases() -> dict:
    """Load GENIE BPC release mappings from genie_bpc_releases.json."""
    releases_file = files("genie_helper").joinpath("genie_bpc_releases.json")
    return json.loads(releases_file.read_text())


def get_data_dir() -> Path:
    """Get the GENIE data directory from GENIE_DATA_DIR env var (or .env file)."""
    load_dotenv()
    raw = os.environ.get("GENIE_DATA_DIR")
    if not raw:
        raise ValueError(
            "GENIE_DATA_DIR not set. Set it in your environment or .env file."
        )
    return Path(os.path.expandvars(raw)).expanduser()


def get_synapse_client(auth_token: str | None = None) -> synapseclient.Synapse:
    """Create and authenticate a Synapse client.

    Args:
        auth_token: Synapse personal access token. If not provided,
            reads from SYNAPSE_TOKEN environment variable (or .env file).
    """
    if auth_token is None:
        load_dotenv()
        auth_token = os.environ.get("SYNAPSE_TOKEN")
        if not auth_token:
            raise ValueError(
                "No auth token provided. Set SYNAPSE_TOKEN in your environment or .env file."
            )

    syn = synapseclient.Synapse()
    syn.login(authToken=auth_token)
    return syn


# ---------------------------------------------------------------------------
# GENIE
# ---------------------------------------------------------------------------

def genie_list_releases() -> list[str]:
    """List available GENIE public release names."""
    data = _load_genie_releases()
    return list(data["releases"].keys())


def genie_list_release_files(
    syn: synapseclient.Synapse,
    release_name: str,
) -> list[dict]:
    """List all files in a specific GENIE release.

    Args:
        syn: Authenticated Synapse client.
        release_name: Release version name (e.g. "19.0-public").

    Returns:
        List of dicts with file metadata (name, id, folder).
    """
    folder_id = _genie_get_release_folder_id(release_name)
    files = []
    for dirpath, _dirs, file_entities in Folder(id=folder_id).walk(synapse_client=syn):
        folder_name = dirpath[0]
        for f in file_entities:
            files.append({"name": f.name, "id": f.id, "folder": folder_name})
    return files


def genie_download_release(
    syn: synapseclient.Synapse,
    release_name: str,
    download_dir: str | Path | None = None,
    ifcollision: str = "keep.local",
    manifest: str = "all",
) -> list:
    """Download all files for a specific GENIE release.

    Uses synapseutils.syncFromSynapse for efficient bulk downloading.
    Only downloads files that aren't already present locally.

    Args:
        syn: Authenticated Synapse client.
        release_name: Release version name (e.g. "19.0-public").
        download_dir: Directory to download files into. If None, uses GENIE_DATA_DIR/genie/.
        ifcollision: How to handle existing files ("keep.local", "overwrite.local", "keep.both").
        manifest: Whether to create a manifest file ("all", "root", "suppress").

    Returns:
        List of downloaded file entities.
    """
    if download_dir is None:
        download_dir = get_data_dir() / "genie"
    dir_name = release_name.removeprefix("Release ").strip()
    download_dir = Path(download_dir) / dir_name
    download_dir.mkdir(parents=True, exist_ok=True)

    folder_id = _genie_get_release_folder_id(release_name)
    return synapseutils.syncFromSynapse(
        syn,
        entity=folder_id,
        path=str(download_dir),
        ifcollision=ifcollision,
        manifest=manifest,
    )


def _genie_get_release_folder_id(release_name: str) -> str:
    """Get the Synapse folder ID for a GENIE release name."""
    data = _load_genie_releases()
    releases = data["releases"]

    # Accept "19.0-public" or "Release 19.0-public"
    if release_name in releases:
        return releases[release_name]

    full_name = f"Release {release_name}"
    if full_name in releases:
        return releases[full_name]

    available = list(releases.keys())
    raise ValueError(
        f"Release '{release_name}' not found. Available releases: {available}"
    )


# ---------------------------------------------------------------------------
# GENIE BPC
# ---------------------------------------------------------------------------

def genie_bpc_list_releases() -> dict[str, list[str]]:
    """List available GENIE BPC releases by cancer type.

    Returns:
        Dict mapping cancer type to list of version names.
    """
    data = _load_genie_bpc_releases()
    return {cancer: list(versions.keys()) for cancer, versions in data["releases"].items()}


def genie_bpc_list_release_files(
    syn: synapseclient.Synapse,
    cancer_type: str,
    version: str,
) -> list[dict]:
    """List all files in a specific GENIE BPC release.

    Args:
        syn: Authenticated Synapse client.
        cancer_type: Cancer type (e.g. "NSCLC", "CRC", "BrCa").
        version: Version name (e.g. "2.0-public").

    Returns:
        List of dicts with file metadata (name, id, folder).
    """
    folder_id = _genie_bpc_get_release_folder_id(cancer_type, version)
    files = []
    for dirpath, _dirs, file_entities in Folder(id=folder_id).walk(synapse_client=syn):
        folder_name = dirpath[0]
        for f in file_entities:
            files.append({"name": f.name, "id": f.id, "folder": folder_name})
    return files


def genie_bpc_download_release(
    syn: synapseclient.Synapse,
    cancer_type: str,
    version: str,
    download_dir: str | Path | None = None,
    ifcollision: str = "keep.local",
    manifest: str = "all",
) -> list:
    """Download all files for a specific GENIE BPC release.

    Uses synapseutils.syncFromSynapse for efficient bulk downloading.
    Only downloads files that aren't already present locally.

    Args:
        syn: Authenticated Synapse client.
        cancer_type: Cancer type (e.g. "NSCLC", "CRC", "BrCa").
        version: Version name (e.g. "2.0-public").
        download_dir: Directory to download files into. If None, uses GENIE_DATA_DIR/genie-bpc/.
        ifcollision: How to handle existing files ("keep.local", "overwrite.local", "keep.both").
        manifest: Whether to create a manifest file ("all", "root", "suppress").

    Returns:
        List of downloaded file entities.
    """
    if download_dir is None:
        download_dir = get_data_dir() / "genie-bpc"
    download_dir = Path(download_dir) / cancer_type / version
    download_dir.mkdir(parents=True, exist_ok=True)

    folder_id = _genie_bpc_get_release_folder_id(cancer_type, version)
    return synapseutils.syncFromSynapse(
        syn,
        entity=folder_id,
        path=str(download_dir),
        ifcollision=ifcollision,
        manifest=manifest,
    )


def _genie_bpc_get_release_folder_id(cancer_type: str, version: str) -> str:
    """Get the Synapse folder ID for a GENIE BPC release."""
    data = _load_genie_bpc_releases()
    releases = data["releases"]

    if cancer_type not in releases:
        available = list(releases.keys())
        raise ValueError(
            f"Cancer type '{cancer_type}' not found. Available: {available}"
        )

    versions = releases[cancer_type]
    if version not in versions:
        available = list(versions.keys())
        raise ValueError(
            f"Version '{version}' not found for {cancer_type}. Available: {available}"
        )

    return versions[version]
