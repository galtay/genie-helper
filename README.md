# genie-helper

A Python package for downloading [AACR Project GENIE](https://www.aacr.org/professionals/research/aacr-project-genie/) data from [Synapse](https://www.synapse.org/).

## Setup

### 1. Install

```bash
uv sync
```

### 2. Get a Synapse personal access token

1. Create an account at https://www.synapse.org/
2. Navigate to the [GENIE project](https://www.synapse.org/Synapse:syn3380222) and accept the data use conditions
3. Generate a personal access token at https://www.synapse.org/#!PersonalAccessTokens: with `view` and `download` scopes

### 3. Configure environment

Create a `.env` file in the project root:

```
SYNAPSE_TOKEN=your_token_here
GENIE_DATA_DIR=$HOME/data/genie
```

`GENIE_DATA_DIR` is where downloaded data will be stored. Shell variables like `$HOME` are expanded automatically.

## Usage

### List available releases

```python
from genie_helper.client import list_releases

releases = list_releases()
print(releases)
```

### List files in a release

```python
from genie_helper.client import get_synapse_client, list_release_files

syn = get_synapse_client()
files = list_release_files(syn, "19.0-public")
print(f"Found {len(files)} files")
```

### Download a release

Downloads all files for a release into `<GENIE_DATA_DIR>/<release_name>/`. Already-downloaded files are skipped by default.

```python
from genie_helper.client import get_synapse_client, download_release

syn = get_synapse_client()
download_release(syn, "19.0-public")
```

To force re-download of existing files:

```python
download_release(syn, "19.0-public", ifcollision="overwrite.local")
```

## Updating the release list

The available releases are stored in `src/genie_helper/releases.json`. To refresh this list from Synapse:

```bash
uv run python scripts/update_releases.py
```
