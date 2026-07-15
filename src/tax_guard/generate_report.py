from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tax_guard.report_generator import create_report


if __name__ == "__main__":
    output = Path("reports/tax_guard_report.pdf")
    output.parent.mkdir(parents=True, exist_ok=True)
    created = create_report(str(output))
    print(f"Report generated at {created}")
