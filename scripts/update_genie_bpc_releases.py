"""Fetch current public GENIE BPC releases from Synapse and update genie_bpc_releases.json."""

import json
from pathlib import Path

from synapseclient.models import Folder

from genie_helper.client import get_synapse_client


DATA_RELEASES_FOLDER_ID = "syn27056700"
RELEASES_JSON = Path(__file__).resolve().parent.parent / "src" / "genie_helper" / "genie_bpc_releases.json"


def main():
    syn = get_synapse_client()

    releases = {}
    # Top level has cancer type folders (BrCa, CRC, NSCLC, etc.)
    for dirpath, cancer_dirs, _files in Folder(id=DATA_RELEASES_FOLDER_ID).walk(synapse_client=syn):
        for cancer_dir in cancer_dirs:
            versions = {}
            for _vpath, version_dirs, _vfiles in Folder(id=cancer_dir.id).walk(synapse_client=syn):
                for vd in version_dirs:
                    if "public" in vd.name.lower():
                        versions[vd.name] = vd.id
                break  # only top level of each cancer type
            if versions:
                releases[cancer_dir.name] = dict(sorted(versions.items()))
        break  # only top level

    data = {
        "data_releases_folder_id": DATA_RELEASES_FOLDER_ID,
        "releases": dict(sorted(releases.items())),
    }

    RELEASES_JSON.write_text(json.dumps(data, indent=2) + "\n")
    total = sum(len(v) for v in releases.values())
    print(f"Updated {RELEASES_JSON} with {len(releases)} cancer types, {total} public releases")


if __name__ == "__main__":
    main()
