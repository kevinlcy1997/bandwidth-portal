import csv
import io


def rollup_to_csv(rollup: dict) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Client", "Hours", "People", "Share %"])
    for c in rollup.get("clients", []):
        writer.writerow([c["client"], c["hours"], c["people_count"], c["share_pct"]])
    writer.writerow([])
    writer.writerow(["Total", rollup.get("total_hours", 0), "", "100.0"])
    return output.getvalue()
