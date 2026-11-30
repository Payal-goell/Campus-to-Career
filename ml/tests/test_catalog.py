from catalog import MILESTONES, SKILLS, _load_raw, validate_catalog


def test_catalog_validates():
    validate_catalog(_load_raw())


def test_unique_ids_and_skills():
    ids = [m["id"] for m in MILESTONES]
    assert len(ids) == len(set(ids))
    for m in MILESTONES:
        if m["skill"] is not None:
            assert m["skill"] in SKILLS
        for pre in m["prereqs"]:
            assert pre in ids


def test_gap_milestones_present():
    ids = {m["id"] for m in MILESTONES}
    # New catalog uses different step IDs
    for mid in (
        "coding_contests",
        "proj_mini",
        "git_basics",
        "web_js",
        "proj_major",
    ):
        assert mid in ids
