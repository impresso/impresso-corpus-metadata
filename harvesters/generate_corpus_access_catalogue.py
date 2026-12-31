"""Build complete and release-specific catalogues from access rights masterfiles."""

import argparse
import copy
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from harvesters.utils import BITMAP_KEYS, transform_value

MASTER_AR_DIR = "data/access_rights_masterfiles"

CATALOGUE_RULES = {
    "title_alias": {"rename_key_to": "media_alias"},
    "full_title": {"rename_key_to": "media_title"},
    "start_year": {"rename_key_to": "time_period"},
    "end_year": {"copy_value_from_field": "end_year"},
    "media_type": {"rename_key_to": "source_type"},
    "medium": {"rename_key_to": "source_medium"},
    "content_and_metadata": {"remove_key": ""},
    "copyright_status": {"rename_key_to": "copyright_or_copyright_status"},
    "allowed_use_archive_only": {"rename_key_to": "permitted_use"},
    "rights_statement_explore": {"remove_key": ""},
    "rights_statement_get_tr": {"remove_key": ""},
    "rights_statement_get_img": {"remove_key": ""},
}

MIN_PLAN_CAT_KEYS = {
    "explore": "minimum_user_plan_required_to_explore_in_the_webapp",
    "get_tr": "minimum_user_plan_required_to_export_transcripts",
    "get_img": "minimum_user_plan_required_to_export_illustration",
}

REQ_STATUS_AR_KEYS = {
    "explore": "explore_req_status",
    "get_tr": "get_transcript_req_status",
    "get_img": "get_facsimile_req_status",
}

RIGHTS_AR_KEYS = {
    "explore": "rights_statement_explore",
    "get_tr": "rights_statement_get_tr",
    "get_img": "rights_statement_get_img",
}


def min_plan_from_rest(
    action_key: str, ar_dict: dict, req_status_ar_key: str, rights_ar_key: str
) -> str:
    # define the minimum user plan for a given action
    # based on the required status and rights statement
    match ar_dict[req_status_ar_key]:
        case "No restriction (all registered users allowed)":
            if "Public Domain" in ar_dict[rights_ar_key] and action_key == "explore":
                # public domain and no restriction means gests can access it, but only explore
                return "Guest User Plan"
            # to access via the API or if the content is copyrighted, the user must be registered
            return "Basic User Plan"
        case "":
            # This is the same case as above
            if "Public Domain" in ar_dict[rights_ar_key] and action_key == "explore":
                return "Guest User Plan"
            return "Basic User Plan"
        case "Educational users at least":
            return "Student User Plan"
        case "Academic users at least":
            return "Academic User Plan"
        case "Educational users at least OR Archive members":
            # whenever archive members are allowed, we need to consider their allowed status too.
            if "Personal" in ar_dict["allowed_use_archive_only"]:
                # if personal use is allowed for archive members:
                # - basic plan can suffice if user is member of the special archive
                # - if user is not user of special archive, they need the Student Plan at least.
                return "Basic User Plan"
            # otherwise, any user with Student or academic plan are allowed.
            return "Student User Plan"
        case "Academic users at least OR Archive members":
            # same logic as above with one additional restriction level
            if "Personal" in ar_dict["allowed_use_archive_only"]:
                return "Basic User Plan"
            if "Educational" in ar_dict["allowed_use_archive_only"]:
                return "Student User Plan"
            return "Academic User Plan"
        case "Only Archive members":
            # if only archive members are allowed, minimum user plan is defined by the allowed uses.
            if "Personal" in ar_dict["allowed_use_archive_only"]:
                return "Basic User Plan"
            if "Educational" in ar_dict["allowed_use_archive_only"]:
                return "Student User Plan"
            return "Academic User Plan"
        case "Forbidden":
            return "Not Possible"


def validate_content_bitmaps(row: dict) -> None:
    """Check each action against its declared requirement before publishing."""
    holder = BITMAP_KEYS.index(row["rights_holder_id"])
    # Blank or unrestricted public-domain actions use the public bit.
    default = 0 if row["copyright_status"] == "Public Domain" else 1
    expected = {
        "": {default},
        "No restriction (all registered users allowed)": {default},
        "Educational users at least": {2},
        "Academic users at least": {3},
        "Educational users at least OR Archive members": {2, holder},
        "Academic users at least OR Archive members": {3, holder},
        "Only Archive members": {holder},
        "Forbidden": set(),
        "To be defined": set(),
    }
    bitmaps = row.get("content_bitmaps")
    for action, field in REQ_STATUS_AR_KEYS.items():
        label = f"{row['title_alias']} ({row['start_year']}-{row['end_year']}) {action}"
        bits = bitmaps.get(action) if isinstance(bitmaps, dict) else None
        if not isinstance(bits, str) or not re.fullmatch(r"[01]{64}", bits):
            raise ValueError(f"{label}: expected a 64-bit binary string")
        status = row.get(field)
        if status not in expected:
            raise ValueError(f"{label}: unknown requirement {status!r}")
        if {i for i, bit in enumerate(bits) if bit == "1"} != expected[status]:
            raise ValueError(f"{label}: bitmap disagrees with {field}={status!r}")


def remap_keys_and_values(
    ar_dict: dict,
    min_plan_cat_keys: dict[str, str] = MIN_PLAN_CAT_KEYS,
    req_status_ar_keys: dict[str, str] = REQ_STATUS_AR_KEYS,
    rights_ar_keys: dict[str, str] = RIGHTS_AR_KEYS,
) -> dict:
    validate_content_bitmaps(ar_dict)
    catalogue_entry = transform_value(copy.deepcopy(ar_dict), CATALOGUE_RULES)
    catalogue_entry["time_period"] = (
        f"{catalogue_entry['time_period']}-{catalogue_entry['end_year']}"
    )
    del catalogue_entry["end_year"]

    for key, min_plan_catalogue in min_plan_cat_keys.items():
        catalogue_entry[min_plan_catalogue] = min_plan_from_rest(
            key, ar_dict, req_status_ar_keys[key], rights_ar_keys[key]
        )

    if catalogue_entry["permitted_use"] == "":
        if catalogue_entry["minimum_user_plan_required_to_explore_in_the_webapp"] in [
            "Guest User Plan",
            "Basic User Plan",
        ]:
            catalogue_entry["permitted_use"] = "Personal, Research and Educational"
        elif "Student" in catalogue_entry["minimum_user_plan_required_to_explore_in_the_webapp"]:
            catalogue_entry["permitted_use"] = "Research and Educational"
        else:
            catalogue_entry["permitted_use"] = "Research"

    # Membership follows the rights holder even when SNL supplies the data.
    catalogue_entry["data_partner_institution"] = ar_dict["rights_holder_id"]
    catalogue_entry["partner_bitmap_index"] = BITMAP_KEYS.index(ar_dict["rights_holder_id"])
    if catalogue_entry["data_partner_institution"] in [
        "MVS",
        "BCUF",
        "ArcInfo",
        "LCE",
        "LeTemps",
        "Migros",
        "Unia",
        "BVCF",
    ]:
        catalogue_entry["data_partner_institution"] = "SNL"
        catalogue_entry["additional_bitmap_index"] = catalogue_entry["partner_bitmap_index"]
        catalogue_entry["partner_bitmap_index"] = BITMAP_KEYS.index("SNL")

    return catalogue_entry


def load_indexed_title_years(manifest: dict) -> dict[str, set[int]]:
    """Read Solr year records and check their totals against the release summary."""
    indexed = {}
    items = 0
    for media in manifest["media_list"]:
        title = media["media_title"]
        if not title or title in indexed:
            raise ValueError(f"Invalid or duplicate media title: {title!r}")
        years = set()
        for stat in media["media_statistics"]:
            if stat["stage"] != "solr-text-ingestion" or stat["granularity"] != "year":
                continue
            alias, _, year = stat["element"].rpartition("-")
            if alias != title or not re.fullmatch(r"[0-9]{4}", year):
                raise ValueError(f"Invalid year record for {title}: {stat['element']}")
            if int(year) in years:
                raise ValueError(f"Duplicate title-year: {stat['element']}")
            count = stat["media_stats"]["content_items_out"]
            if count <= 0:
                raise ValueError(f"Empty indexed year: {stat['element']}")
            items += count
            years.add(int(year))
        if not years:
            raise ValueError(f"No indexed years for {title}")
        indexed[title] = years

    summaries = [
        s["media_stats"] for s in manifest["overall_statistics"]
        if s["stage"] == "solr-text-ingestion" and s["granularity"] == "corpus"
    ]
    if not indexed or len(summaries) != 1:
        raise ValueError("Expected indexed titles and one Solr corpus summary")
    if len(indexed) != summaries[0]["titles"] or items != summaries[0]["content_items_out"]:
        raise ValueError("Indexed title or item totals disagree with the Solr summary")
    return indexed


def validate_catalogue_coverage(indexed: dict[str, set[int]], coverage: Counter) -> None:
    """Each indexed title-year must have exactly one applicable rights period."""
    errors = []
    for title, years in indexed.items():
        for year in sorted(years):
            count = coverage[title, year]
            if count != 1:
                errors.append(f"{title}-{year} ({count} matching periods)")
    if errors:
        raise ValueError(f"Invalid coverage for {len(errors)} title-years: " + ", ".join(errors[:10]))


def filter_catalogue_by_manifest(
    catalogue: list[dict], indexed: dict[str, set[int]]
) -> tuple[list[dict], int]:
    """Trim each rights period to its first and last indexed years, retaining gaps."""
    filtered = []
    coverage = Counter()
    adjusted = 0
    for entry in catalogue:
        title = entry["media_alias"]
        if title not in indexed:
            continue
        start, end = map(int, entry["time_period"].split("-"))
        if start > end:
            raise ValueError(f"Reversed period for {title}: {entry['time_period']}")
        years = [year for year in indexed[title] if start <= year <= end]
        if not years:
            continue
        coverage.update((title, year) for year in years)
        period = f"{min(years)}-{max(years)}"
        if period != entry["time_period"]:
            adjusted += 1
        filtered.append({**entry, "time_period": period})

    validate_catalogue_coverage(indexed, coverage)
    return filtered, adjusted


def main(manifest_path: str, ar_dir_path: str = MASTER_AR_DIR) -> None:
    directory = Path(ar_dir_path)
    raw_manifest = Path(manifest_path).read_bytes()
    manifest = json.loads(raw_manifest)
    indexed = load_indexed_title_years(manifest)
    full_catalogue = []
    hashes = {}
    for path in sorted(directory.glob("access_rights.*.json")):
        if not re.fullmatch(r"access_rights\.[\w-]+\.json", path.name):
            continue
        raw = path.read_bytes()
        hashes[path.name] = hashlib.sha256(raw).hexdigest()
        for periods in json.loads(raw).values():
            full_catalogue.extend(remap_keys_and_values(row) for row in periods.values())

    published, adjusted = filter_catalogue_by_manifest(full_catalogue, indexed)
    titles = {row["media_alias"] for row in full_catalogue}
    report = {
        "manifest_version": manifest["mft_version"],
        "manifest_sha256": hashlib.sha256(raw_manifest).hexdigest(),
        "masterfile_sha256": hashes,
        "full_titles": len(titles),
        "excluded_titles": len(titles - indexed.keys()),
        "published_titles": len(indexed),
        "full_periods": len(full_catalogue),
        "published_periods": len(published),
        "adjusted_periods": adjusted,
        "validated_title_years": sum(map(len, indexed.values())),
    }
    # Validate both inputs before replacing any catalogue. Write the public file last.
    for name, content in [
        ("corpus_access_catalogue_full.json", full_catalogue),
        ("corpus_access_catalogue_report.json", report),
        ("corpus_access_catalogue.json", published),
    ]:
        (directory / name).write_text(json.dumps(content, indent=4), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest_path", required=True, help="Solr text ingestion manifest")
    parser.add_argument("--ar_dir_path", default=MASTER_AR_DIR)
    main(**vars(parser.parse_args()))
