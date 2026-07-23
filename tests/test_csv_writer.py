from datetime import datetime
from pathlib import Path
from polydaq.acquisition.models import Sample
from polydaq.config.default import build_default_config
from polydaq.io.csv_writer import CsvDataWriter

def test_csv_writer_preserves_legacy_heading_and_selected_order(tmp_path: Path) -> None:
    channels = tuple(build_default_config(home=tmp_path).iter_channels())[:2]
    path = tmp_path / "data.csv"
    writer = CsvDataWriter(path, now=lambda: datetime(2026, 7, 21, 13, 5))
    writer.start(channels)
    writer.write(Sample(0.25, (12.5, 13.5)))
    writer.close()
    assert path.read_text() == (
        "PolyDAQ data collection, begun:,07/21/26 at 01:05pm\n"
        "time (s),Thermocouple 1,Thermocouple 2\n"
        "0.25,12.5,13.5\n"
    )

def test_writer_creates_data_directory(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "data.csv"
    channel = next(build_default_config(home=tmp_path).iter_channels())
    writer = CsvDataWriter(path)
    writer.start((channel,))
    writer.close()
    assert path.exists()
