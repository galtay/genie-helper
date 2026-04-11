# genie-helper

A Python package for downloading [AACR Project GENIE](https://www.aacr.org/professionals/research/aacr-project-genie/) data from [Synapse](https://www.synapse.org/).

Supports two datasets:
- **GENIE** — genomic data (mutations, CNA, structural variants, TMB)
- **GENIE BPC** — Biopharma Collaborative with detailed clinical data by cancer type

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

Data is organized as:
```
$GENIE_DATA_DIR/
  genie/
    19.0-public/
  genie-bpc/
    NSCLC/
      2.0-public/
    CRC/
      2.0-public/
```

## Usage

### GENIE

```python
from genie_helper.client import get_synapse_client, genie_list_releases, genie_list_release_files, genie_download_release

# List available releases (no auth needed)
releases = genie_list_releases()

# List files in a release
syn = get_synapse_client()
files = genie_list_release_files(syn, "19.0-public")
print(f"Found {len(files)} files")

# Download a release
genie_download_release(syn, "19.0-public")

# Force re-download
genie_download_release(syn, "19.0-public", ifcollision="overwrite.local")
```

### GENIE BPC

```python
from genie_helper.client import get_synapse_client, genie_bpc_list_releases, genie_bpc_list_release_files, genie_bpc_download_release

# List available releases by cancer type (no auth needed)
releases = genie_bpc_list_releases()
# {'BrCa': ['1.0-public'], 'CRC': ['2.0-public'], 'NSCLC': ['2.0-public'], ...}

# List files in a release
syn = get_synapse_client()
files = genie_bpc_list_release_files(syn, "NSCLC", "2.0-public")
print(f"Found {len(files)} files")

# Download a release
genie_bpc_download_release(syn, "NSCLC", "2.0-public")
```

## Updating the release lists

Release metadata is stored in JSON config files. To refresh from Synapse:

```bash
uv run python scripts/update_genie_releases.py
uv run python scripts/update_genie_bpc_releases.py
```
