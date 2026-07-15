from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tax_guard.client_report import generate_client_report


def test_generate_client_report_creates_pdf(tmp_path):
    records = {
        "extracted": [
            {"label": "Customs", "value": "3 declarations pending support"},
            {"label": "VAT", "value": "1 timing variance"},
        ],
        "source": "sample.xlsx",
    }
    output_path = tmp_path / "client_report.pdf"

    result = generate_client_report(records, "Alpha Industries", str(output_path))

    assert result == str(output_path)
    assert output_path.exists()
    assert output_path.stat().st_size > 1000
    assert output_path.read_bytes().startswith(b"%PDF")
