"""Fetch current public GENIE releases from Synapse and update genie_releases.json."""

import json
from pathlib import Path

from synapseclient.models import Folder

from genie_helper.client import get_synapse_client


DATA_RELEASES_FOLDER_ID = "syn7844529"
RELEASES_JSON = Path(__file__).resolve().parent.parent / "src" / "genie_helper" / "genie_releases.json"


def main():
    syn = get_synapse_client()

    releases = {}
    for dirpath, dirs, _files in Folder(id=DATA_RELEASES_FOLDER_ID).walk(synapse_client=syn):
        for d in dirs:
            if "public" in d.name.lower():
                releases[d.name] = d.id
        break  # only top level

    data = {
        "data_releases_folder_id": DATA_RELEASES_FOLDER_ID,
        "releases": dict(sorted(releases.items())),
    }

    RELEASES_JSON.write_text(json.dumps(data, indent=2) + "\n")
    print(f"Updated {RELEASES_JSON} with {len(releases)} public releases")


if __name__ == "__main__":
    main()
