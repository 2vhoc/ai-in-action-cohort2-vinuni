"""Run Assignment 11 defense pipeline tests.

This script generates the evidence needed for submission: required test-suite
outputs, monitoring metrics, and JSON audit logs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from defense_pipeline import run_required_tests, summarize_results


def main() -> None:
    """Execute all assignment tests and export a machine-readable result file.

    The script is needed so graders can rerun the same pipeline without opening
    a notebook or manually copying test cases.
    """

    parser = argparse.ArgumentParser(description="Run Assignment 11 defense pipeline tests.")
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Directory for audit logs and assignment result JSON.",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results = run_required_tests(output_dir=output_dir)
    result_path = output_dir / "assignment11_results.json"
    result_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    print(summarize_results(results))
    print(f"\nResult JSON: {result_path}")


if __name__ == "__main__":
    main()

