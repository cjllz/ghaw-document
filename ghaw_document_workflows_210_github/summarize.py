"""Count distinct workflows from the published CSV tables (Python standard library)."""

import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CLASSIFICATIONS = (
    "repository", "document_type_en", "maintenance_task_en",
    "documentation_role_en", "interaction_mode_en",
)
FIELDS = (
    "scope", "maintenance_task_en", "dimension", "feature", "n", "N",
    "percent", "not_explicitly_false_n",
)
HISTORY_STATUSES = ("added", "modified", "renamed")
HISTORY_LOCATIONS = ("first_observed", "frontmatter_only", "body_only", "both", "non_content", "unknown")
HISTORY_FIELDS = (
    "scope", "maintenance_task_en", "workflow_paths", "events", "repository_commits",
    "snapshots_available", "snapshots_unavailable",
) + tuple(f"events_{status}" for status in HISTORY_STATUSES + HISTORY_LOCATIONS)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summarize(workflows, declarations):
    task_by_id = {row["workflow_id"]: row["maintenance_task_en"] for row in workflows}
    if not workflows or len(task_by_id) != len(workflows) or "" in task_by_id:
        raise ValueError("workflows.csv must contain unique, non-empty workflow IDs")
    task_sizes = Counter(task_by_id.values())
    declared = defaultdict(set)
    not_false = defaultdict(set)
    for row in workflows:
        for dimension in CLASSIFICATIONS:
            key = (dimension, row[dimension])
            declared[key].add(row["workflow_id"])
            not_false[key].add(row["workflow_id"])
    for row in declarations:
        workflow_id = row["workflow_id"]
        flag = row["explicit_false"]
        if workflow_id not in task_by_id or flag not in {"0", "1"}:
            raise ValueError(f"Invalid workflow ID or explicit_false flag: {row}")
        key = (row["dimension"], row["feature"])
        declared[key].add(workflow_id)
        if flag == "0":
            not_false[key].add(workflow_id)

    result = []
    scopes = [("overall", "", len(workflows))]
    scopes += [("maintenance_task", task, size) for task, size in sorted(task_sizes.items())]
    for scope, task, size in scopes:
        for dimension, feature in sorted(declared):
            key = (dimension, feature)
            ids = declared[key]
            active_ids = not_false[key]
            if scope == "maintenance_task":
                ids = {workflow_id for workflow_id in ids if task_by_id[workflow_id] == task}
            n = len(ids)
            percent = (Decimal(100 * n) / size).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            result.append(dict(zip(FIELDS, (
                scope, task, dimension, feature, n, size, str(percent), len(ids & active_ids),
            ))))
    return result


def summarize_history(workflows, events):
    task_by_id = {row["workflow_id"]: row["maintenance_task_en"] for row in workflows}
    task_sizes = Counter(task_by_id.values())
    by_task = defaultdict(list)
    for event in events:
        by_task[task_by_id[event["workflow_id"]]].append(event)

    groups = [("overall", "", len(workflows), events)]
    groups += [("maintenance_task", task, size, by_task[task]) for task, size in sorted(task_sizes.items())]
    for scope, task, size, group in groups:
        statuses = Counter(row["event_status"] for row in group)
        locations = Counter(row["change_location"] for row in group)
        available = sum(row["snapshot_status"] == "available" for row in group)
        commits = {(row["repository"], row["commit_sha"]) for row in group}
        counts = [statuses[value] for value in HISTORY_STATUSES] + [locations[value] for value in HISTORY_LOCATIONS]
        yield dict(zip(HISTORY_FIELDS, (scope, task, size, len(group), len(commits), available,
                                        len(group) - available, *counts)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "statistics.csv")
    parser.add_argument("--history-output", type=Path, default=ROOT / "history_statistics.csv")
    args = parser.parse_args()
    workflows = read_csv(ROOT / "workflows.csv")
    rows = summarize(workflows, read_csv(ROOT / "workflow_features.csv"))
    history_rows = list(summarize_history(workflows, read_csv(ROOT / "workflow_history.csv")))
    write_csv(args.output, FIELDS, rows)
    write_csv(args.history_output, HISTORY_FIELDS, history_rows)
    print(f"Wrote {len(rows)} configuration and classification counts and {len(history_rows)} history summaries.")


if __name__ == "__main__":
    main()
