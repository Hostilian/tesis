"""The static API must not keep per-anomaly folders that the index no longer lists.

All records here are synthetic test fixtures.
"""

from __future__ import annotations

import json
from pathlib import Path

from pipeline.src.exporter import GeospatialExporter, remove_stale_anomaly_dirs


def _write_record(anoms_dir: Path, anom_id: str) -> None:
    folder = anoms_dir / anom_id
    folder.mkdir(parents=True)
    (folder / "index.json").write_text(json.dumps({"id": anom_id}), encoding="utf-8")


def test_export_removes_unlisted_anomaly_folders(tmp_path: Path) -> None:
    data_dir = tmp_path / "docs" / "data"
    anoms_dir = tmp_path / "docs" / "api" / "v1" / "anomalies"
    _write_record(anoms_dir, "anomaly_ntl_13")  # stale: not in the new index
    _write_record(anoms_dir, "anomaly_mining_1")  # still listed

    exporter = GeospatialExporter(output_dir=str(data_dir))
    exporter.export_api_endpoints(
        [{"id": "anomaly_mining_1"}, {"id": "anomaly_ntl_18"}]
    )

    assert sorted(p.name for p in anoms_dir.iterdir() if p.is_dir()) == [
        "anomaly_mining_1",
        "anomaly_ntl_18",
    ]
    listed = json.loads((anoms_dir / "index.json").read_text(encoding="utf-8"))
    assert [a["id"] for a in listed] == ["anomaly_mining_1", "anomaly_ntl_18"]


def test_cleanup_leaves_other_folders_and_files_alone(tmp_path: Path) -> None:
    anoms_dir = tmp_path / "anomalies"
    _write_record(anoms_dir, "anomaly_lithium_9")  # stale, matches pattern
    _write_record(anoms_dir, "notes")  # does not match the id pattern
    _write_record(anoms_dir, "anomaly_mining_7")  # stale but holds an extra file
    (anoms_dir / "anomaly_mining_7" / "keep.txt").write_text("x", encoding="utf-8")
    (anoms_dir / "anomaly_ntl_5").write_text("a file, not a folder", encoding="utf-8")
    (anoms_dir / "index.json").write_text("[]", encoding="utf-8")

    removed = remove_stale_anomaly_dirs(str(anoms_dir), set())

    assert removed == ["anomaly_lithium_9"]
    assert not (anoms_dir / "anomaly_lithium_9").exists()
    assert (anoms_dir / "notes" / "index.json").is_file()
    assert (anoms_dir / "anomaly_mining_7" / "keep.txt").is_file()
    assert (anoms_dir / "anomaly_ntl_5").is_file()
    assert (anoms_dir / "index.json").is_file()


def test_cleanup_on_missing_folder_is_a_no_op(tmp_path: Path) -> None:
    assert remove_stale_anomaly_dirs(str(tmp_path / "absent"), set()) == []
