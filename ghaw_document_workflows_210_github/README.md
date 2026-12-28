# Documentation workflows in GHAW-H

This dataset covers 210 documentation-related GitHub Agentic Workflow paths across 98 repositories and 11 maintenance tasks. It provides bilingual study labels, configuration declarations from the pinned workflow versions, and the available Markdown history for those paths.

本数据集保留 210 条工作流原有的双语分类，并附有配置明细、历史索引和原始 Markdown。总体与各维护任务的统计结果可直接读取 CSV。

| File | Contents | Rows |
| --- | --- | ---: |
| [`workflows.csv`](workflows.csv) | One row per workflow path, with study labels, configuration summaries, pinned source links, and history coverage | 210 |
| [`workflow_features.csv`](workflow_features.csv) | Configuration declarations and their source YAML locations | 5,328 |
| [`workflow_history.csv`](workflow_history.csv) | Default-branch archive events with paths, commit URLs, change counts, and local snapshot locations | 2,509 |
| [`workflow_lineages.csv`](workflow_lineages.csv) | One row per lineage after linking two within-cohort renames | 208 |
| [`statistics.csv`](statistics.csv) | Configuration and classification counts overall and by maintenance task | 4,380 |
| [`history_statistics.csv`](history_statistics.csv) | Path, commit, event, and snapshot counts overall and by maintenance task | 12 |
| [`snapshots/`](snapshots/) | Original Markdown and per-workflow commit history, organized by maintenance task and workflow name | 2,507 Markdown files and 210 JSON files |

## Snapshot folders by maintenance task

Each workflow folder contains its pinned and available historical Markdown versions, plus the original archived `history.json`. The snapshot folders use the M1–M11 category names below. The CSV tables retain the study's original bilingual labels.

Workflow folder names use the original titles in `workflow_name`. Titles shared by workflows in the same category include the repository in parentheses. Folder names use a full-width colon where an original title contains a colon. The CSVs retain the original titles and use `workflow_id` as the join key.

| Snapshot folder | `maintenance_task_en` in `workflows.csv` | Workflows |
| --- | --- | ---: |
| [M1 Release Documentation](snapshots/M1%20Release%20Documentation/) | Release Documentation Maintenance | 33 |
| [M2 Documentation Synchronization](snapshots/M2%20Documentation%20Synchronization/) | Documentation Synchronization | 56 |
| [M3 Documentation Impact Analysis](snapshots/M3%20Documentation%20Impact%20Analysis/) | Documentation Impact Assessment | 12 |
| [M4 Documentation Review](snapshots/M4%20Documentation%20Review/) | Documentation Quality Review | 34 |
| [M5 Documentation Validation](snapshots/M5%20Documentation%20Validation/) | Documentation Validation | 19 |
| [M6 Documentation Authoring](snapshots/M6%20Documentation%20Authoring/) | Documentation Authoring | 17 |
| [M7 Documentation Reorganization](snapshots/M7%20Documentation%20Reorganization/) | Documentation Refactoring | 11 |
| [M8 Documentation Localization](snapshots/M8%20Documentation%20Localization/) | Documentation Localization | 3 |
| [M9 Knowledge Base Maintenance](snapshots/M9%20Knowledge%20Base%20Maintenance/) | Knowledge Resource Curation | 17 |
| [M10 Visual Documentation](snapshots/M10%20Visual%20Documentation/) | Visual Documentation Maintenance | 4 |
| [M11 Process and Policy Documentation](snapshots/M11%20Process%20and%20Policy%20Documentation/) | Governance Documentation Alignment | 4 |

## Join keys and source files

Use `workflow_id` to join the workflow, feature, and history tables. The original `source_key` identifies the repository and path. In the history table, `workflow_id` and `commit_sha` together identify one path event. Use `lineage_id` to join the history and lineage tables, including the two cases where both sides of a rename are in the cohort.

In `workflows.csv`, `snapshot_path` identifies the pinned Markdown in this release. In `workflow_history.csv`, `is_pinned=1` identifies those same 210 files. In both tables, `snapshot_sha256` verifies the exact distributed bytes. `cohort_snapshot_path` and `cohort_snapshot_sha256` retain the original cohort manifest values. The original cohort hashes match after line-ending normalization. Source attribution is available through each row's `source_url`, `commit_url`, and `history_archive_url` as applicable.

Use `history_json_path` in `workflows.csv` to open the archived commit history for a workflow. The JSON's `commits` array contains commit SHAs, timestamps, messages, upstream URLs, and file changes. The JSON preserves the upstream `snapshot_file` values. For local Markdown paths in this release, join `workflow_history.csv` on `workflow_id` and `commit_sha`.

## Configuration fields

The workflow table summarizes trigger events, schedule expressions, engine ID/model/version, GitHub toolsets, runtime declarations, timeout, permission grants, safe-output actions, and counts of imports, jobs, and steps. Multi-value summary columns use `|` and `schedule_expressions_json` stores a JSON array. The timeout column accepts both observed YAML spellings, `timeout-minutes` and `timeout_minutes`. Step, job, and import counts refer to entries directly declared in the corresponding blocks. Empty scalar fields indicate no value was extracted from the pinned frontmatter.

In the feature table, `dimension` and `feature` identify a declaration family and its member. `value` carries details such as a branch/path filter, schedule expression, output limit, or job name. `yaml_path` identifies the key in the pinned frontmatter and `yaml_line` gives its 1-based source line, using the containing YAML key for sequence items. `explicit_false=1` flags a declaration with a scalar false-like value (`false`, `off`, or `no`).

| Dimensions | Interpretation |
| --- | --- |
| `trigger`, `trigger_type`, `trigger_filter`, `trigger_setting`, `schedule` | Activation events, event subtypes, filters, other `on` keys, and schedule syntax. `schedule=cron` identifies the YAML key, whose value may be a natural-language expression. |
| `engine_id`, `engine_model`, `engine_version` | Explicit engine settings. Model expressions stay as written. |
| `tool_config`, `github_toolset`, `runtime`, `job_runner`, `timeout_minutes` | Tool settings, configured GitHub toolsets, runtimes, runner labels declared in top-level jobs, and the timeout. |
| `permission`, `trigger_permission` | Top-level and `on`-scoped permission declarations, using a scalar mode or `scope:level`. |
| `safe_output`, `safe_output_setting`, `safe_output_limit` | The 21 action types used in the study, other keys in the same block, and explicit `max` or `max-uploads` values. The original `safe_outputs` column includes all keys in the block. |
| `frontmatter_key` | Presence of a top-level YAML key. |

The observation unit in `statistics.csv` is a distinct workflow path. `n` counts paths with a declaration or label. `N` is the cohort or maintenance-task size. `not_explicitly_false_n` counts paths with at least one matching row whose flag is `0`. Multiple values for the same feature contribute once per workflow. Each row measures direct declarations in the pinned YAML before import resolution or runtime execution.

## History coverage

The history table covers the available archive for this cohort through each path's `history_collected_utc`. It contains 1,545 distinct repository/commit pairs across 2,509 path events. The two rename events with `snapshot_status=unavailable` have blank snapshot fields. The 210 pinned files are included in the 2,507 distributed Markdown snapshots.

`additions` and `deletions` come from the archived GitHub file-change metadata. `change_location` compares successive snapshots of the same path and reports `frontmatter_only`, `body_only`, `both`, `non_content`, or `unknown`. A path's first event is labeled `first_observed`. `actor_type` uses the archive's operational attribution. For repository commit counts, deduplicate on `(repository, commit_sha)`. A commit touching multiple tasks contributes once to each relevant task and once overall.

The lineage table links matching rename events when both paths are in the cohort. Its event counts deduplicate the paired exit and entry for a rename, and its revision counts compare successive snapshots across the linked paths. The path-level history table keeps both records. History contains repository changes to the Markdown definition. The source archive's scope is the observed default-branch file history.

## Recompute the statistics

The two statistics tables are included. To regenerate them locally, run this command from the release directory with Python 3.

```bash
python summarize.py
```

## Sources and rights

The study cohort and its labels come from the project's standardized 210-workflow input. Source Markdown and event metadata come from the pinned GitHub Agentic Workflows replication package. Original workflow authors retain their rights in the snapshots. Consult the linked source repositories for applicable licenses. [Pinned GHAW-H archive](https://github.com/stilab-ets/ghaw/tree/06d3e2d1f4ac5cadbf1a58e0a85a34e4b050c801) · [Upstream data and attribution notice](https://github.com/stilab-ets/ghaw/blob/06d3e2d1f4ac5cadbf1a58e0a85a34e4b050c801/DATA_NOTICE.md)
