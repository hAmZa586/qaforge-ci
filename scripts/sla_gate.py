
import csv
import math
import sys
from pathlib import Path


def fail(message, exit_code=2):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(exit_code)


def main():
    if len(sys.argv) != 4:
        fail(
            "Usage: python3 scripts/sla_gate.py "
            "results.jtl MAX_P95_MS MAX_ERROR_PERCENT"
        )

    file_path = Path(sys.argv[1])

    try:
        p95_max = float(sys.argv[2])
        error_max = float(sys.argv[3])
    except ValueError:
        fail("SLA thresholds must be valid numbers.")

    if p95_max < 0 or not 0 <= error_max <= 100:
        fail("Invalid SLA thresholds.")

    if not file_path.is_file():
        fail(f"JMeter results file not found: {file_path}")

    try:
        with file_path.open(
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            reader = csv.DictReader(file)

            required_columns = {"elapsed", "success"}

            if not reader.fieldnames:
                fail("JMeter results file has no CSV header.")

            missing = required_columns - set(reader.fieldnames)

            if missing:
                fail(
                    "Missing JMeter CSV columns: "
                    + ", ".join(sorted(missing))
                )

            response_times = []
            failed_samples = 0

            for row_number, row in enumerate(reader, start=2):
                try:
                    elapsed = int(row["elapsed"])

                    if elapsed < 0:
                        fail(f"Negative response time at row {row_number}.")

                    success = row["success"].strip().lower()

                    if success not in ("true", "false"):
                        fail(
                            f"Invalid success value at row {row_number}: "
                            f"{success}"
                        )

                    response_times.append(elapsed)

                    if success == "false":
                        failed_samples += 1

                except (ValueError, TypeError, AttributeError):
                    fail(f"Invalid JMeter result at row {row_number}.")

    except OSError as error:
        fail(f"Unable to read JMeter results: {error}")

    if not response_times:
        fail("No JMeter samples found. SLA cannot be evaluated.")

    response_times.sort()

    # Nearest-rank percentile calculation.
    p95_index = math.ceil(0.95 * len(response_times)) - 1
    p95 = response_times[p95_index]

    total_samples = len(response_times)
    error_percentage = (failed_samples / total_samples) * 100

    print("\n========== QAForge SLA Report ==========")
    print(f"Total samples:       {total_samples}")
    print(f"Failed samples:      {failed_samples}")
    print(f"P95 response time:   {p95} ms")
    print(f"Maximum allowed P95: {p95_max} ms")
    print(f"Error percentage:    {error_percentage:.2f}%")
    print(f"Maximum error rate:  {error_max:.2f}%")

    p95_passed = p95 <= p95_max
    error_passed = error_percentage <= error_max

    print("----------------------------------------")
    print(f"P95 SLA:             {'PASS' if p95_passed else 'FAIL'}")
    print(f"Error SLA:           {'PASS' if error_passed else 'FAIL'}")

    if p95_passed and error_passed:
        print("\nRESULT: PERFORMANCE TEST PASSED")
        sys.exit(0)

    print("\nRESULT: PERFORMANCE TEST FAILED")
    sys.exit(1)


if __name__ == "__main__":
    main()
