# Variables
db_data_dir = ../impresso-master-db/impresso_db/data
solr_ar_dir = ../impresso-pyindexing/impresso_solr/access_rights
data_release_dir = ../release_prep/impresso-data-release
data_dir = data
solr_manifest ?= $(data_dir)/manifests/solr-text-ingestion_v2-0-0.json
metadata_file_prefix = gsheet_metadata
access_rights_file_prefix = gsheet_access_rights
metadata_gsheet_id = 1jkW6cuINgT7SpuvJE7jVW4lpWiCypVuFiQOhuDZ_o1E
ar_worksheet_name = DSA_access-rights
cheatsheet_worksheet_name = 3-MODELS-AND-PROCESSINGS
additional_arg = 

# access rights gsheet ids
snl_ar_gsheet_id = 1ctskS_dAy1EMmZDY3T-um-IE53ZaNuMbhF3EAOmajko
bnl_ar_gsheet_id = 1nPHaTPDfwkpC91P9b6EnKcmJdzfOrysk1yu9i21geSI
bnf_ar_gsheet_id = 1dNNj2vpIm7xSrW6vMBFWWQV2FbxGP3PCa5RsqG8EKH4
kbr_ar_gsheet_id = 1mufYZ96XdQWfxdR-4c3u-M6PUV3miFJx
kb_ar_gsheet_id = 1D-feGATwlBbxrTRLiDRVhEOGIxgGaa_CMEy_ZlQSbPE
bl_ar_gsheet_id = 1srn9VpUZ9XkaImRxyCDzsLPfGBeUFPPecATsMhIKraU
onb_ar_gsheet_id = 1vvyQ-5ZEoqg7DpiwZC-LoDo59ObjNx3SkQyfv4L_Uh4
sbb_ar_gsheet_id = 1Y4In6tpLVOgZ2DMzklQ42NwicAGaxRiHsGYOyEQAJ5o
sub_ar_gsheet_id = 1nD3CLNHl-zp-u1PM1zzqzxOn-B05fVShwkCxAVQJnyA
ina_ar_gsheet_id = 1P4XAjxIKyZuvaQelQzJFpLhLy_JciJWH5X63Erf5iKU
rts_ar_gsheet_id = 1GSQQJpFOSzdW4YKiQjx1Rn_YUx_4FduCmkekCaVtDUE
bcul_ar_gsheet_id = 1EeMo01iwcLWIuAwWgYN7vwkmsOJM5dA1ipJuaikbBCo
swa_fedgaz_nzz_ar_gsheet_id = 1PC7B90IkXT8arczM8FlV6PN5YbZH1LjHV8ZUno5UW9c
swissinfo_ar_gsheet_id = 1u0Mi12afp7UJ4r-Z7HgqsgxW7SQ9ZdONPMGqiejb3xw
cheatsheet_gsheet_id = 1Z4_w8rnYctjZGk87qKxsEFINVUZFoWvCWtZqKRlC36Y

# Targets
help:
	@echo "Programmatically export the contents of the metadata google spreadsheet to json."
	@echo "Available targets:"
	@echo "  all-metadata   - Export the metadata for all ingestion batches"
	@echo "  impresso1-metadata      - Export the metadata for all Impresso 1 data"
	@echo "  bnf-metadata      - Export the metadata for all BNF media titles"
	@echo "  bnl-metadata      - Export the metadata for all BNL media titles"
	@echo "  bcul-metadata       - Export the metadata for all BCUL media titles"
	@echo "  swa-fedgaz-metadata     - Export the metadata for all SWA and FedGaz media titles"
	@echo "  swissinfo-metadata     - Export the metadata for all SWISSINFO media titles"
	@echo "  bl-metadata     - Export the metadata for all BL media titles"
	@echo "  sub-metadata     - Export the metadata for all SUB media titles"
	@echo "  ina-metadata     - Export the metadata for all INA media titles"
	@echo "  rts-metadata     - Export the metadata for all RTS media titles"
	@echo "  gdrive-metadata-ALL-jsonl  - Combine all data/gdrive_metadata/*.json files into ALL.jsonl"
	@echo "  gdrive-metadata-ALL-ALIAS-jsonl  - Extract alias/title/partner/holder fields from ALL.jsonl into ALL-ALIAS.jsonl"
	@echo "  sync-gdrive-metadata     - Synchronize all or part of the gdrive data folder with the one of the impresso-master-db repository"
	@echo "  sync-api-metadata     - Synchronize all or part of the api data folder with the one of the impresso-master-db repository"
	@echo "  sync-access-rights		- Synchronize all or part of the access rights data folder with the one of the impresso-pyindexing repository"
	@echo "  sync-solr-access-rights		- Synchronize all the access rights data folder with the one of the impresso-master-db repository"
	@echo "  sync-corpus-release-card  additional_arg=<[YYYY-MM]>  release_name=<NAME>	- Synchronize the Corpus Release Card with the corresponding release in the impresso-data-release repository"
	@echo "  all-access-rights     - Export the access rights for all partners"
	@echo "  snl-access-rights     - Export the access rights for all SNL partners (01)"
	@echo "  bnl-access-rights     - Export the access rights for BNL (02)"
	@echo "  bnf-access-rights     - Export the access rights for BNF (03)"
	@echo "  kbr-access-rights     - Export the access rights for KBR (04)"
	@echo "  kb-access-rights     - Export the access rights for KB (05)"
	@echo "  bl-access-rights     - Export the access rights for BL (06)"
	@echo "  onb-access-rights     - Export the access rights for ONB (07)"
	@echo "  sbb-access-rights     - Export the access rights for SBB (08)"
	@echo "  sub-access-rights     - Export the access rights for SUB (09)"
	@echo "  ina-access-rights     - Export the access rights for INA (12)"
	@echo "  rts-access-rights     - Export the access rights for RTS (13)"
	@echo "  bcul-access-rights     - Export the access rights for BCUL (22)"
	@echo "  swa-fedgaz-nzz-access-rights     - Export the access rights for SWA, FedGaz and NZZ (35)"
	@echo "  swissinfo-access-rights     - Export the access rights for SWISSINFO (40)"
	@echo "  corpus-access-catalogue	- Generate full and release catalogues (override solr_manifest=PATH)"
	@echo "  corpus-release-card  additional_arg=<[YYYY-MM]>  release_name=<NAME>  - Generare the Impresso Corpus Release Card for a given version"
	@echo "  help      - Display this help message"


### Fetching metadata ###
all-metadata: impresso1-metadata bnf-metadata ina-metadata bcul-metadata swa-fedgaz-metadata swissinfo-metadata bl-metadata sub-metadata rts-metadata

impresso1-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="impresso1-collection" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).impresso1.json" \
	--gsheet_type="metadata"

bnf-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="BNF" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).bnf.json" \
	--gsheet_type="metadata"

bnl-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="BNL" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).bnl.json" \
	--gsheet_type="metadata"

ina-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="INA" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).ina.json" \
	--gsheet_type="metadata"

rts-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="RTS" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).rts.json" \
	--gsheet_type="metadata"

bcul-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="BCUL" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).bcul.json" \
	--gsheet_type="metadata"

swa-fedgaz-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="SWA-FedGaz" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).swa_fedgaz.json" \
	--gsheet_type="metadata"

swissinfo-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="SWISSINFO" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).swissinfo.json" \
	--gsheet_type="metadata"

bl-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="BL" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).bl.json" \
	--gsheet_type="metadata"

sub-metadata:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(metadata_gsheet_id) \
	--worksheet_name="SUB" \
	--output_file="$(data_dir)/gdrive_metadata/$(metadata_file_prefix).sub.json" \
	--gsheet_type="metadata"

# rebuilt whenever a gdrive_metadata/*.json file is newer
aggregate-metadata: $(data_dir)/gdrive_metadata/ALL.jsonl $(data_dir)/gdrive_metadata/ALL-ALIAS.jsonl
$(data_dir)/gdrive_metadata/ALL.jsonl: $(wildcard $(data_dir)/gdrive_metadata/*.json)
	python -c "\
import json, glob; \
out = open('$@', 'w'); \
n = sum(out.write(json.dumps(r, ensure_ascii=False) + '\n') and 1 for f in glob.glob('$(data_dir)/gdrive_metadata/*.json') for d in [json.load(open(f))] for r in (d if isinstance(d, list) else [d])); \
print(f'Written {n} records to {out.name}')"

$(data_dir)/gdrive_metadata/ALL-ALIAS.jsonl: $(data_dir)/gdrive_metadata/ALL.jsonl
	python -c "\
import json; \
out = open('$@', 'w'); \
n = sum(out.write(json.dumps({'media_alias': r.get('media_alias'), 'media_title': r.get('title'), 'source_type': r.get('src_type'), 'source_medium': r.get('src_medium'), 'provider_alias': r.get('partner_uid'), 'provider_name': (r.get('resource_holder_names') or [None])[0]}, ensure_ascii=False) + '\n') and 1 for r in map(json.loads, open('$(data_dir)/gdrive_metadata/ALL.jsonl')) if r.get('media_alias')); \
print(f'Written {n} records to {out.name}')"

sync-gdrive-metadata: 
	rsync -r -v "$(data_dir)/gdrive_metadata/$(additional_arg)" "$(db_data_dir)/gdrive_metadata"

sync-api-metadata: 
	rsync -r -v "$(data_dir)/api_metadata/$(additional_arg)" "$(db_data_dir)/api_metadata"

sync-access-rights: 
	rsync -r -v "$(data_dir)/access_rights_masterfiles/$(additional_arg)" "$(db_data_dir)/access_rights"

sync-solr-access-rights:
	rsync -r -v "$(data_dir)/access_rights_masterfiles/" "$(solr_ar_dir)"

sync-corpus-release-card:
	rsync -r -v "$(data_dir)/corpus_release_card/corpus_release_card.json" "$(data_release_dir)/data-release-$(additional_arg)"

### Fetching access-rights ###
debug-access-rights: # the gsheet id is going to change with each provider
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id="1cLgvhFTPaqjnxTByDejMrwxBM0-o0j1U2Oz-o4oTabs" \
	--worksheet_name="v6" \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).debug.json" 

	python harvesters/access_rights_masterfile.py --partner="debug" --data-dir=$(data_dir)


all-access-rights: snl-access-rights bnl-access-rights bnf-access-rights ina-access-rights bcul-access-rights swa-fedgaz-nzz-access-rights swissinfo-access-rights bl-access-rights sub-access-rights #rts-access-rights
# todo add the rest once their access rights are filled in

# 01 - SNL
snl-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(snl_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).snl.json" 

	python harvesters/access_rights_masterfile.py --partner="snl" --data-dir=$(data_dir)

# 02 - BNL
bnl-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(bnl_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).bnl.json" 

	python harvesters/access_rights_masterfile.py --partner="bnl" --data-dir=$(data_dir)

# 03 - BNF
bnf-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(bnf_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).bnf.json" 

	python harvesters/access_rights_masterfile.py --partner="bnf" --data-dir=$(data_dir)

# 04 - KBR
kbr-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(kbr_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).kbr.json" 

	python harvesters/access_rights_masterfile.py --partner="kbr" --data-dir=$(data_dir)

# 05 - KB
kb-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(kb_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).kb.json" 

	python harvesters/access_rights_masterfile.py --partner="kb" --data-dir=$(data_dir)

# 06 - BL
bl-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(bl_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).bl.json" 

	python harvesters/access_rights_masterfile.py --partner="bl" --data-dir=$(data_dir)

# 07 - ONB
onb-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(onb_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).onb.json" 

	python harvesters/access_rights_masterfile.py --partner="onb" --data-dir=$(data_dir)

# 08 - SBB
sbb-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(sbb_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).sbb.json" 

	python harvesters/access_rights_masterfile.py --partner="sbb" --data-dir=$(data_dir)

# 09 - SUB
sub-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(sub_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).sub.json" 

	python harvesters/access_rights_masterfile.py --partner="sub" --data-dir=$(data_dir)

# 12 - INA
ina-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(ina_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).ina.json" 

	python harvesters/access_rights_masterfile.py --partner="ina" --data-dir=$(data_dir)

# 13 - RTS
rts-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(rts_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).rts.json" 

	python harvesters/access_rights_masterfile.py --partner="rts" --data-dir=$(data_dir)

# 22 - BCUL
bcul-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(bcul_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).bcul.json" 

	python harvesters/access_rights_masterfile.py --partner="bcul" --data-dir=$(data_dir)

# 35 - SWA - FedGaz - NZZ
swa-fedgaz-nzz-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(swa_fedgaz_nzz_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).swa_fedgaz_nzz.json" 

	python harvesters/access_rights_masterfile.py --partner="swa_fedgaz_nzz" --data-dir=$(data_dir)

# 40 - SWISSINFO
swissinfo-access-rights:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(swissinfo_ar_gsheet_id) \
	--worksheet_name=$(ar_worksheet_name) \
	--output_file="$(data_dir)/gdrive_access_rights/$(access_rights_file_prefix).swissinfo.json" 

	python harvesters/access_rights_masterfile.py --partner="swissinfo" --data-dir=$(data_dir)

.PHONY: corpus-access-catalogue
corpus-access-catalogue:
	python3 -m harvesters.generate_corpus_access_catalogue --manifest_path "$(solr_manifest)"

### Generating the Impresso Corpus & Enrichments Release Card ###
corpus-release-card:
	python harvesters/fetch_from_gdrive.py \
	--spreadsheet_id=$(cheatsheet_gsheet_id) \
	--worksheet_name=$(cheatsheet_worksheet_name) \
	--output_file="$(data_dir)/corpus_release_card/gdrive_processings_cheatsheet.json" \
	--gsheet_type="cheatsheet"

	python harvesters/generate_corpus_release_card.py --release_version=$(additional_arg) --release_name=$(release_name)
