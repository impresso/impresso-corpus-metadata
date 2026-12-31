import json

import pytest

from harvesters.generate_corpus_access_catalogue import (
    filter_catalogue_by_manifest,
    load_indexed_title_years,
    main,
    remap_keys_and_values,
)


def manifest():
    return {
        "mft_version": "test",
        "media_list": [{
            "media_title": "A-B",
            "media_statistics": [
                {
                    "stage": "solr-text-ingestion",
                    "granularity": "year",
                    "element": f"A-B-{year}",
                    "media_stats": {"content_items_out": 1},
                }
                for year in [1901, 1903, 1904]
            ],
        }],
        "overall_statistics": [{
            "stage": "solr-text-ingestion",
            "granularity": "corpus",
            "media_stats": {"titles": 1, "content_items_out": 3},
        }],
    }


def test_period_selection():
    indexed = load_indexed_title_years(manifest())
    assert indexed == {"A-B": {1901, 1903, 1904}}
    rows = [
        {"media_alias": "C", "time_period": "1901-1904"},
        {"media_alias": "A-B", "time_period": "1902-1902"},
        {"media_alias": "A-B", "time_period": "1899-1903", "permitted_use": "Research"},
        {"media_alias": "A-B", "time_period": "1904-1910"},
    ]
    filtered, adjusted = filter_catalogue_by_manifest(rows, indexed)
    assert filtered == [
        {**rows[2], "time_period": "1901-1903"},
        {**rows[3], "time_period": "1904-1904"},
    ]
    assert adjusted == 2
    assert rows[2]["time_period"] == "1899-1903"


@pytest.mark.parametrize("periods, count", [([], 0), (["1900-1901", "1901-1902"], 2)])
def test_requires_unique_coverage(periods, count):
    rows = [{"media_alias": "A", "time_period": p} for p in periods]
    with pytest.raises(ValueError, match=rf"A-1901 .*{count} matching periods"):
        filter_catalogue_by_manifest(rows, {"A": {1901}})


def test_manifest_checks():
    data = manifest()
    stats = data["media_list"][0]["media_statistics"]
    stats.pop()
    with pytest.raises(ValueError, match="totals"):
        load_indexed_title_years(data)
    stats.append(stats[0])
    with pytest.raises(ValueError, match="Duplicate title-year"):
        load_indexed_title_years(data)
    stats.clear()
    with pytest.raises(ValueError, match="No indexed years"):
        load_indexed_title_years(data)


def test_invalid_coverage_preserves_previous_outputs(tmp_path):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest()))
    output = tmp_path / "corpus_access_catalogue.json"
    output.write_text("previous")
    with pytest.raises(ValueError, match="Invalid coverage"):
        main(path, tmp_path)
    assert output.read_text() == "previous"
    assert not (tmp_path / "corpus_access_catalogue_full.json").exists()


def bitmap(*positions):
    return "".join("1" if i in positions else "0" for i in range(64))


@pytest.fixture
def rights():
    return {
        "rights_holder_id": "BL",
        "title_alias": "A-B",
        "full_title": "Example",
        "start_year": 1890,
        "end_year": 1910,
        "media_type": "Newspaper",
        "medium": "print",
        "copyright_status": "Public Domain",
        "allowed_use_archive_only": "",
        "explore_req_status": "",
        "get_transcript_req_status": "",
        "get_facsimile_req_status": "",
        "rights_statement_explore": "Public Domain",
        "rights_statement_get_tr": "Public Domain",
        "rights_statement_get_img": "Public Domain",
        "content_and_metadata": "",
        "content_bitmaps": {"explore": bitmap(0), "get_tr": bitmap(0), "get_img": bitmap(0)},
    }


def test_release_regeneration(tmp_path, rights):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest()))
    (tmp_path / "access_rights.bl.json").write_text(json.dumps({"A-B": {"period": rights}}))
    (tmp_path / "access_rights.bl.json.bak").write_text("not JSON")
    (tmp_path / "access_rights.bl.debug.json").write_text("not JSON")
    main(path, tmp_path)
    published = tmp_path / "corpus_access_catalogue.json"
    full = tmp_path / "corpus_access_catalogue_full.json"
    report = tmp_path / "corpus_access_catalogue_report.json"
    assert json.loads(full.read_text())[0]["time_period"] == "1890-1910"
    assert json.loads(published.read_text())[0]["time_period"] == "1901-1904"
    for output in (full, published):
        row = json.loads(output.read_text())[0]
        assert row["content_bitmaps"] == rights["content_bitmaps"]
        assert row["rights_holder_id"] == row["data_partner_institution"] == "BL"
        assert row["explore_req_status"] == ""
        assert row["minimum_user_plan_required_to_export_transcripts"] == "Basic User Plan"
    assert json.loads(report.read_text())["validated_title_years"] == 3
    outputs = [published, full, report]
    before = [p.read_bytes() for p in outputs]
    main(path, tmp_path)
    assert before == [p.read_bytes() for p in outputs]


def test_public_domain_restricted_exports(rights):
    rights.update(
        rights_holder_id="BNF",
        explore_req_status="No restriction (all registered users allowed)",
        get_transcript_req_status="Academic users at least",
        get_facsimile_req_status="Academic users at least",
        content_bitmaps={"explore": bitmap(0), "get_tr": bitmap(3), "get_img": bitmap(3)},
    )
    row = remap_keys_and_values(rights)
    for field in ("get_transcript_req_status", "get_facsimile_req_status"):
        assert row[field] == "Academic users at least"
    assert row["minimum_user_plan_required_to_explore_in_the_webapp"] == "Guest User Plan"
    assert row["minimum_user_plan_required_to_export_transcripts"] == "Academic User Plan"
    assert row["minimum_user_plan_required_to_export_illustration"] == "Academic User Plan"


@pytest.mark.parametrize("holder, index", [("ArcInfo", 39), ("RTS", 17)])
def test_archive_membership(rights, holder, index):
    rights.update(
        rights_holder_id=holder,
        copyright_status="Protected Domain: In copyright",
        explore_req_status="No restriction (all registered users allowed)",
        get_transcript_req_status="Only Archive members",
        get_facsimile_req_status="Only Archive members",
        content_bitmaps={"explore": bitmap(1), "get_tr": bitmap(index), "get_img": bitmap(index)},
    )
    if holder == "RTS":
        rights.update(media_type="Radio Broadcast", medium="audio record", radio_channel="Radio Sottens")
    row = remap_keys_and_values(rights)
    assert row["rights_holder_id"] == holder
    assert row["content_bitmaps"] == rights["content_bitmaps"]
    assert row["get_transcript_req_status"] == "Only Archive members"
    if holder == "RTS":
        assert row["radio_channel"] == "Radio Sottens"
        assert row["partner_bitmap_index"] == index
    else:
        assert row["data_partner_institution"] == "SNL"
        assert row["partner_bitmap_index"] == 5
        assert row["additional_bitmap_index"] == index


def test_alternative_membership_and_forbidden_export(rights):
    rights.update(
        copyright_status="Protected Domain: In copyright",
        explore_req_status="Academic users at least OR Archive members",
        get_transcript_req_status="Forbidden",
        get_facsimile_req_status="Forbidden",
        content_bitmaps={"explore": bitmap(3, 10), "get_tr": bitmap(), "get_img": bitmap()},
    )
    row = remap_keys_and_values(rights)
    assert row["explore_req_status"] == rights["explore_req_status"]
    assert row["minimum_user_plan_required_to_export_transcripts"] == "Not Possible"


@pytest.mark.parametrize("invalid", [None, 1, "0" * 63, "x" * 64, bitmap(0)])
def test_invalid_export_preserves_catalogues(tmp_path, rights, invalid):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest()))
    rights["get_transcript_req_status"] = "Academic users at least"
    rights["content_bitmaps"]["get_tr"] = invalid
    (tmp_path / "access_rights.bl.json").write_text(json.dumps({"A-B": {"period": rights}}))
    output = tmp_path / "corpus_access_catalogue.json"
    output.write_text("previous")
    with pytest.raises(ValueError, match=r"A-B .*get_tr"):
        main(path, tmp_path)
    assert output.read_text() == "previous"
    assert not (tmp_path / "corpus_access_catalogue_full.json").exists()
    assert not (tmp_path / "corpus_access_catalogue_report.json").exists()
