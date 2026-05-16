import csv
import asyncio
import pytest

from plate_checker.__main__ import main


class DummyWorker:
    """A stand-in Worker that reads from the queue and marks every plate AVAILABLE."""
    def __init__(self, queue):
        self.queue = queue
    @classmethod
    async def create(cls, queue):
        return cls(queue)
    async def process_task(self):
        results = {}
        while True:
            plate = await self.queue.get()
            if plate is None:
                self.queue.task_done()
                break
            results[plate] = "AVAILABLE"
            self.queue.task_done()
        return results
    async def close(self): pass


@pytest.mark.asyncio
async def test_main_happy_path_writes_csv(monkeypatch, tmp_path):
    # Create input file
    infile = tmp_path / "plates.txt"
    infile.write_text("CAT\nDOG\n")

    outfile = tmp_path / "out.csv"

    # Replace real Worker with our DummyWorker
    import plate_checker.__main__ as main_mod
    monkeypatch.setattr(main_mod, "Worker", DummyWorker)

    await main(str(infile), str(outfile), workers=2, topic=None, num_plates=None)

    rows = list(csv.reader(outfile.open()))
    assert rows[0] == ["Plate", "Status"]
    assert any(r == ["cat", "AVAILABLE"] for r in rows[1:])
    assert any(r == ["dog", "AVAILABLE"] for r in rows[1:])


@pytest.mark.asyncio
async def test_main_expands_candidates_before_processing(monkeypatch, tmp_path):
    infile = tmp_path / "plates.txt"
    infile.write_text("SI\n")
    outfile = tmp_path / "out.csv"

    import plate_checker.__main__ as main_mod
    monkeypatch.setattr(main_mod, "Worker", DummyWorker)

    await main(str(infile), str(outfile), workers=1, topic=None, num_plates=None, expand=True)

    rows = list(csv.reader(outfile.open()))
    processed_plates = {row[0] for row in rows[1:]}
    assert processed_plates == {"51", "5i", "s1", "si"}


def test_cli_mutual_exclusive(tmp_path):
    import subprocess, sys
    infile = tmp_path / "plates.txt"; infile.write_text("CAT\n")
    cmd = [sys.executable, "-m", "plate_checker", "-i", str(infile), "-t", "animals", "-o", str(tmp_path/"o.csv")]
    p = subprocess.run(cmd, capture_output=True, text=True)
    assert p.returncode != 0


def test_cli_topic_requires_num_plates(tmp_path):
    import subprocess, sys
    cmd = [sys.executable, "-m", "plate_checker", "-t", "animals", "-o", str(tmp_path/"o.csv")]
    p = subprocess.run(cmd, capture_output=True, text=True)
    assert p.returncode != 0
    assert "num-plates" in p.stderr


def test_cli_help_lists_expand_flag():
    import subprocess, sys
    cmd = [sys.executable, "-m", "plate_checker", "--help"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    assert p.returncode == 0
    assert "--expand" in p.stdout
