# Impresso Corpus Metadata

This repository contains scripts and resources related to the management of the **Impresso Corpus** state and metadata.

- [Overall Workflow for the Inclusion of a New Collection](#overall-workflow-for-the-inclusion-of-a-new-collection)
- [Scripts and Resources](#scripts-and-resources)
  - [Initial Setup and Use](#initial-setup-and-use)
  - [Metadata Harvesters](#metadata-harvesters)
  - [Access Rights Harvesters](#access-rights-harvesters)
  - [Access rights aggregator](#access-rights-aggregator)
- [About Impresso](#about-impresso)

---

## Overall Workflow for the Inclusion of a New Collection

**1. Source Selection & Exploratory List**  
- The institution completes the collection overview questionnaire.  
- Initial discussion on objectives, collections, legal, and technical aspects.  
- Creation of an **Exploratory Media List** in *media-source-inventory*, identifying potentially relevant media items.  
- A small data sample is shared in the institution’s shared folder.  
- Final selection of items for inclusion in the Exploratory List.  

**2. Data Sharing Agreement (DSA)**  
- Discussion and validation of DSA terms and conditions, with adjustments if needed.  
- Creation of the **DSA Media List**, refining the Exploratory List based on legal constraints.
- DSA signature and document archiving.  
- If possible, transfer of public domain data before the signature.  

**3. Data Transfer**  
Handling of logistics, including:  
- Agreement on transfer mode and file structure.  
- Potential shipment of hard disks.  
- Verification of available storage space (NAS).  
- Physical data copy.  

**4. Collection Preparation**  
- Update of **Central Media Source**: `00_Impresso-MediaSources.xlsx`.  
- Generation of access rights file.  
- Update of **Impresso corpus catalogue JSON**.  
- Metadata harvesting from partner API or provided data.  
- Metadata update in **central media list**.  
- Update of **IIIF phonebook**, if required.  

At this stage, initial data preparation begins:  
- Creation of **canonical files**.  
- If applicable, image conversion and **IIIF setup** for facsimiles.

---
## Scripts and resources

- **Metadata Harvesters**  
   Tools to fetch metadata from:  
   - **Manually Edited Spreadsheets**: Located in the project's GDrive and serialized as JSON in `data/gdrive_metadata`.  
   - **Institutional APIs**: Fetching metadata from partnering institutions in formats such as Marc21, Intermarc, or JSON, and stored in `data/api_metadata`.  

- **Access Rights Harvesters**  
   Tools to gather access rights and copyright information from the project's GDrive, used to generate:  
   - **Access Rights Master Files**: Created for each institution.  
   - **Corpus Access Catalogue**: Aggregating access rights information across the corpus.

Also refer to the [metadata-collection-organisation](https://docs.google.com/drawings/d/1v_8mgdCgWaxduIpHEE_6UsPuTtsvgPRPzU7AGZYHQdw/edit?pli=1) schema for an overview of the process.

### Initial setup and use

#### Environment

```bash
# For pipenv users 
pyenv local 3.12.2
pipenv install

# For conda users
conda create -n [env_name] python=3.12.2
pip install requirements.txt
```

#### Google service account

We use a service account to programmatically access documents on the project's Gdrive and fetch information from them.

The process requires:
- The creation of a service account requires an email address and at least one public/private key pair. See more information on [google identity service account](https://developers.google.com/identity/protocols/OAuth2ServiceAccount#creatinganaccount).
- The generation of service account [credentials](https://console.developers.google.com/apis/credentials?project=impresso-199313) in the Google APi Console. Pick a good service account name and download the JSON credential file.
- The sharing of the (private) documents to be accessed with the service account email address.

A service account for the project already exists, **ask us for the credentials**.

### Metadata harvesters

#### About metadata

- The [00_Impresso-MediaSources](https://docs.google.com/spreadsheets/d/1jkW6cuINgT7SpuvJE7jVW4lpWiCypVuFiQOhuDZ_o1E/edit?gid=1371128556#gid=1371128556) preadsheet serves as the central repository for all Impresso media titles, along with their manually collected metadata, organized into one tab per institution.
- In addition, we collect further metadata from the institutions' APIs. 

While these two sources of metadata may overlap, both are essential. Not all institutions provide the same level of metadata, and our goal is to establish a baseline common to all titles. The central spreadsheet should ideally capture information not available in the API metadata and/or values that apply uniformly across the entire collection (e.g., institution links or OCR formats).

#### 1. Fetching metadata from Gsheets 

This is done with the `fetch_from_gdrive.py` module.

**For a single institution or tab**

```bash
python harvesters/fetch_from_gdrive.py \
  --spreadsheet_id="1jkW6cuINgT7SpuvJE7jVW4lpWiCypVuFiQOhuDZ_o1E" \
  --worksheet_name="[name of tab to ingest]" \
  --output_file="data/gdrive_metadata/gsheet_metadata.[name of tab].json"
```

**For several institutions at once**

To streamline metadata fetching, a `Makefile` includes targets for all tabs in the central metadata spreadsheet. To update the metadata, simply run the corresponding target. The updated files will be saved in the `data/gdrive_metadata` directory, named `gsheet_metadata.[tab_name/corpus].json`.

```bash
# Fetch metadata for specific corpora or all at once:
make impresso1-metadata  # Impresso 1 corpus  
make bnf-metadata        # BNF corpus  
make bcul-metadata       # BCUL corpus  
make swa-fedgaz-metadata # SWA and FedGaz corpora  
make all-metadata        # All corpora  
```

#### 2. Harvesting metadata from institutions' APIs 

Some institutions provide metadata via APIs, allowing us to supplement the information for each media title. Data formats and retrieval methods vary by institution.

Some institutions provide metadata via APIs, allowing us to supplement the information for each media title. Data formats and retrieval methods vary by institution.

- **BNF**  
  The BnF [provides metadata](https://api.bnf.fr/api-sru-catalogue-general) primarily in two formats: IntermarcXchange and Dublin Core. We harvest metadata in [IntermarcXchange](https://www.bnf.fr/fr/intermarc-bibliographique-de-diffusion#bnf-zones-fixes) format because of its similarity to the MARC21 format used for SNL data, minimizing the modifications needed for ingestion.

  Using this API, metadata can be retrieved for any media title by providing its corresponding ARK ID.

  The script for this process is located at `harvesters/metadata_api/bnf_metadata.py` and can be executed as follows:

  ```bash
  python harvesters/metadata_api/bnf_metadata.py --config="harvesters/config/api_config.bnf.json" --data_dir="data/api_metadata"
  ```

  The configuration file lists the ARK IDs of the media titles in the collection.

  The harvested records are then saved to disk in an XML file named `intermarc_metadata.bnf.xml`.

- **BCUL**  
  The BCUL provides an OAI-PMH API that requires a `username` and `API key` to generate a session key.

  Unlike other systems, metadata records can only be fetched issue by issue rather than for an entire newspaper title. This process is currently handled in the `harvesters/metadata_apis/bcul_metadata.ipynb` notebook, which is planned for conversion into a standalone script.

  During harvesting, requests are made for each issue in the ingested collection, and the resulting data is saved to `data/api_metadata/fetched_issue_metadata.bcul.json`. This unprocessed file is retained to avoid re-fetching metadata unnecessarily during subsequent steps.

  The fetched metadata is then aggregated by newspaper title into `api_metadata.bcul.json`. This file contains the relevant metadata in a format optimized for easy ingestion.

#### 3. Copying metadata files to the impresso-master-db repository 

Collected metadata is ingested into **MySQL** and needs to be copied to the `impresso-master-db` repository

To facilitate this process, metadata files from the **impresso-corpus-metadata** repository need to be copied to the [**impresso-master-db**](https://github.com/impresso/impresso-master-db) repository. These copies are handled locally using predefined `Makefile` commands. The commands assume that all repositories are stored under the same parent directory, as illustrated below:

```
parent_directory
├── impresso-master-db
├── impresso-corpus-metadata
```

Ensure this directory structure is in place before running the `Makefile` commands. Below are examples of the commands you can use:

```bash
# Copy metadata files to impresso-master-db:
make sync-gdrive-metadata                # All files from gdrive_metadata  
make sync-gdrive-metadata additional_arg=<filename>  # Specific file from gdrive_metadata  
make sync-apis-metadata                  # All files from api_metadata  
make sync-apis-metadata additional_arg=<filename>    # Specific file from api_metadata  
```

### Access rights harvesters

#### 1. Fetching access rights gsheets per institution

The process for harvesting **access rights** is similar to that of metadata harvesting. Each institution's access rights are stored in individual Google Sheets in a standardized format, always located in the worksheet named **`DSA_access-rights`**.

Two processes are required:

1. **Fetching the Gsheet Content**  
     The script `harvesters/fetch_from_gdrive.py` retrieves the contents of the Gsheet.

2. **Converting to Masterfile JSON**  
   The script `harvesters/access_rights_masterfile.py` processes the resulting JSON, converting it into the corresponding **access-rights masterfile JSON** for the institution. This includes adding **content bitmaps** and **access rights statements**. The final JSON files is in the directory `data/access_rights_master_files`. The output files follow the naming convention: `access_rights.[institution].json`. The mapping of bitmap keys to institution is described in this [spreadsheet](https://docs.google.com/spreadsheets/d/1_lyhWptAMU_9UQ8a3UPLORIULSrN5N838G9xdosg_9A/edit?pli=1&gid=0#gid=0) and reported at the top of the `access_rights_masterfile.py`(the latter is used in this code).

Predefined `Makefile` targets for each institution allow to run both scripts sequentially:

```bash
# Fetch and create access rights:
make all-access-rights                    # For all institutions  
make <institution>-access-rights          # For a specific corpus, e.g., snl, bnl, bnf, kbr, kb, bl, onb, sbb, sub, ina, bcul, swa-fedgaz-nzz  
```

#### 2. Copying access right files to downstream repositories

Information from access right JSON files is ingested into both **MySQL** and **Solr**. As for the metadata files, they are copied between local repositories.

```bash
# Copy access rights to impresso-master-db:
make sync-access-rights                           # All files  
make sync-access-rights additional_arg=<filename>  # Specific file, e.g., access_rights.bcul.json  

# Copy access rights to Solr:
make sync-solr-access-rights
```

#### Access rights aggregator

Generate the catalogues **after indexing**, using the access rights masterfiles
used for that release and the corresponding Solr text ingestion manifest.
The masterfiles determine permissions. The manifest determines which titles
and years appear in the published catalogue. It cannot verify permissions in
the live index. If the masterfiles have changed since indexing, compare them
with the indexing inputs before publishing.

From the repository root, run the following command with Python 3.12 or later.
It uses only local files and the Python standard library.

```bash
make corpus-access-catalogue
```

The Makefile selects `data/manifests/solr-text-ingestion_v2-0-0.json`.
For a new release, update the default or supply a local file explicitly.

```bash
make corpus-access-catalogue solr_manifest=/path/to/solr-text-ingestion.json
```

Review manifest provenance fields for internal infrastructure details before
committing a manifest. The generator only needs `mft_version`, `media_list`
and `overall_statistics`.

The generator reads `access_rights.<partner>.json` in
`data/access_rights_masterfiles/`, ignoring backups and previous outputs.
It writes three files in the same directory.

- `corpus_access_catalogue_full.json` retains all rights periods, including
  titles awaiting indexing.
- `corpus_access_catalogue.json` is the Datalab and Web App input. It retains
  periods containing indexed years and trims each to the first and last such
  year. Ranges may contain gaps. Each row keeps its copyright status, permitted
  use and minimum plans for exploration, transcript export and illustration export.
- `corpus_access_catalogue_report.json` records input SHA-256 checksums, manifest
  version, title counts, period counts and validated title-years.

Both catalogues preserve the following masterfile fields for access indicators.

- `rights_holder_id` identifies the archive whose membership applies. For example,
  ArcInfo is the rights holder for L’Express while SNL is the data partner.
  In this case `additional_bitmap_index` identifies ArcInfo and `partner_bitmap_index` identifies SNL.
- `explore_req_status`, `get_transcript_req_status` and `get_facsimile_req_status`
  describe the three actions. Use these requirements to display membership
  conditions that the legacy minimum plan fields cannot express.
- `content_bitmaps` contains `explore`, `get_tr` and `get_img` as 64-character
  binary strings. Position zero is the leftmost character. Compare each action
  with the account permissions for display only. Exports still require sign-in.
  Radio records retain `radio_channel` when supplied and the original `get_img`
  value even though illustration export is inapplicable.

Generation stops before writing if a bitmap is missing, malformed or inconsistent
with its declared requirement. For public-domain material, blank or unrestricted
actions use the public bit. Explicit restrictions still apply independently.
For example, BnF public-domain newspapers require academic access for both exports.
Use the corrected BnF masterfile when regenerating these catalogues.

The generator checks Solr title and item totals and requires exactly one rights
period per indexed title-year. Invalid coverage stops generation before any
output is replaced. Review the report and catalogue changes before refreshing
the Datalab copy with `npm run update-datasets` in `impresso-datalab`.

### Corpus and Enrichment Release Card Generation

Once the preparation of the data for a given release is finished, after going through all the steps of the Impresso processing pipeline, it is to be released.
This is done through a protocol described [here](https://github.com/impresso/impresso-data-release/blob/staging/release_protocol.md).

Among the steps of the release protocol is the generation of the _Corpus and Enrichment Release Card_ which is a JSON file describing in detail the contents of the released data, as well as the processes and models used to obtain it.
The generation of this card is based on the internal [impresso-cheasheet](https://docs.google.com/spreadsheets/d/1Z4_w8rnYctjZGk87qKxsEFINVUZFoWvCWtZqKRlC36Y/edit?gid=232976706#gid=232976706), which documents all the models used to generate the data of a given release, as well as where the corresponding manifests can be found.
Just like for the metadata, this repository allows to fetch the contents of this Gsheet document using the script `harvesters/fetch_from_gdrive.py`.
Then, the script `harvesters/generate_corpus_release_card.py` aggregates this information into the release card.

To generate the Corpus Release Card for a given release (versioned through a `[year]-[month]` pair):
```bash
# Generate the Corpus Release Card:
make corpus-release-card additional_arg=<[YYYY-MM]>  # version the release

# Copy the generated JSON file to the corresponding data-release directory in local copy of the impresso-data-release GitHub directory
make sync-corpus-release-card additional_arg=<[YYYY-MM]>
```

**Note!** : the declared value of `data_release_dir` inside `Makefile` should be modified if not correct for the user calling it.

## About Impresso

### Impresso project

[Impresso - Media Monitoring of the Past](https://impresso-project.ch) is an interdisciplinary research project that aims to develop and consolidate tools for processing and exploring large collections of media archives across modalities, time, languages and national borders. The first project (2017-2021) was funded by the Swiss National Science Foundation under grant No. [CRSII5_173719](http://p3.snf.ch/project-173719) and the second project (2023-2027) by the SNSF under grant No. [CRSII5_213585](https://data.snf.ch/grants/grant/213585) and the Luxembourg National Research Fund under grant No. 17498891.

### Copyright

Copyright (C) 2024 The Impresso team.

### License

This program is provided as open source under the [GNU Affero General Public License](https://github.com/impresso/impresso-pyindexation/blob/master/LICENSE) v3 or later.

---

<p align="center">
  <img src="https://github.com/impresso/impresso.github.io/blob/master/assets/images/3x1--Yellow-Impresso-Black-on-White--transparent.png?raw=true" width="350" alt="Impresso Project Logo"/>
</p>