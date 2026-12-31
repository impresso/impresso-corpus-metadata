import pytest

from harvesters.access_rights_masterfile import ACTION_COLUMNS, entry_to_bitmaps
from harvesters.utils import BITMAP_KEYS

UNRESTRICTED = "No restriction (all registered users allowed)"
ACADEMIC = "Academic users at least"
PUBLIC = "Public Domain"
PROTECTED = "Protected Domain: In copyright"


@pytest.mark.parametrize(
    "copyright_status, explore, transcript, image, expected",
    [
        (PUBLIC, UNRESTRICTED, ACADEMIC, ACADEMIC, (0, 3, 3)),
        (PUBLIC, "", "", "", (0, 0, 0)),
        (PUBLIC, UNRESTRICTED, UNRESTRICTED, UNRESTRICTED, (0, 0, 0)),
        (PUBLIC, "", ACADEMIC, UNRESTRICTED, (0, 3, 0)),
        (PUBLIC, ACADEMIC, "", "Forbidden", (3, 0, None)),
        (PUBLIC, "", "Only Archive members", ACADEMIC, (0, BITMAP_KEYS.index("BNF"), 3)),
        (PROTECTED, UNRESTRICTED, ACADEMIC, "Forbidden", (1, 3, None)),
    ],
)
def test_operation_permissions(copyright_status, explore, transcript, image, expected):
    entry = {
        "rights_holder_id": "BNF",
        "copyright_status": copyright_status,
        "explore_req_status": explore,
        "get_transcript_req_status": transcript,
        "get_facsimile_req_status": image,
    }
    bitmaps = entry_to_bitmaps(entry, BITMAP_KEYS, ACTION_COLUMNS)
    for action, position in zip(("explore", "get_tr", "get_img"), expected, strict=True):
        bits = ["0"] * 64
        if position is not None:
            bits[position] = "1"
        assert bitmaps[action] == "".join(bits)


def test_unknown_public_domain_requirement_fails_generation():
    entry = {
        "rights_holder_id": "BNF",
        "copyright_status": PUBLIC,
        "explore_req_status": "",
        "get_transcript_req_status": "Unexpected restriction",
        "get_facsimile_req_status": "",
    }
    with pytest.raises(ValueError, match="Unexpected restriction"):
        entry_to_bitmaps(entry, BITMAP_KEYS, ACTION_COLUMNS)
