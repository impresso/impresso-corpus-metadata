import json

import pytest

from harvesters.generate_corpus_access_catalogue import (
    filter_catalogue_by_manifest,
    load_indexed_title_years,
    main,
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


def test_release_regeneration(tmp_path):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest()))
    rights = {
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
        "content_bitmaps": {},
    }
    (tmp_path / "access_rights.bl.json").write_text(json.dumps({"A-B": {"period": rights}}))
    (tmp_path / "access_rights.bl.json.bak").write_text("not JSON")
    (tmp_path / "access_rights.bl.debug.json").write_text("not JSON")
    main(path, tmp_path)
    published = tmp_path / "corpus_access_catalogue.json"
    full = tmp_path / "corpus_access_catalogue_full.json"
    report = tmp_path / "corpus_access_catalogue_report.json"
    assert json.loads(full.read_text())[0]["time_period"] == "1890-1910"
    assert json.loads(published.read_text())[0]["time_period"] == "1901-1904"
    assert json.loads(report.read_text())["validated_title_years"] == 3
    outputs = [published, full, report]
    before = [p.read_bytes() for p in outputs]
    main(path, tmp_path)
    assert before == [p.read_bytes() for p in outputs]
