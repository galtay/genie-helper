We are going to work on creating a python package that will help download data from project GENIE.

Here are some useful tools and resources.

https://docs.synapse.org/synapse-docs/installing-synapse-api-clients

basic example code,

```python
import synapseclient
syn = synapseclient.Synapse()
syn.login(authToken="YOUR_TOKEN_HERE")

dl_list_file_entities = syn.get_download_list()
```

we are interested in data from GENIE version "19.0-public".
it looks like the top level synid for this is syn72382128
it looks like there are 303 files of 5,145 total files available for this project.

we want a programmatic way to confirm this number and download the data.