from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tax_guard.report_generator import create_report


def test_create_report_generates_pdf(tmp_path):
    output_path = tmp_path / "tax_guard_report.pdf"

    result = create_report(str(output_path))

    assert result == str(output_path)
    assert output_path.exists()
    assert output_path.stat().st_size > 1000
    assert output_path.read_bytes().startswith(b"%PDF")
