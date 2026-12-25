# csv-data-reconciliation-audit · 0.1.0-rc.1

## Install one skill

Use Python 3.10 or later. No package installs are needed. Inspect the archive and compare its SHA-256 with the trusted release checksum. Extract to a new folder. Keep the entire `csv-data-reconciliation-audit` directory together. Test from that directory before installation.

```sh
python3 -B -m unittest discover -s tests -v
cd assets
python3 -B ../scripts/check.py example.json
```

Three records match, including two identical rows and one blank count. Exit 0. The example uses only synthetic inputs.

Copy the whole skill directory under your client's skill root only if the name is unused. Codex documents `~/.agents/skills` for user skills. Some installations use `~/.codex/skills`. Use one root. Start a fresh turn and select `$csv-data-reconciliation-audit`. If missing, restart the client and check that SKILL.md is directly inside the named directory.

## Use and troubleshoot

If rows_compared is false, reconcile column order before interpreting differences. For malformed records, inspect quoting and field counts in a separate working copy. Exit 2 means the check failed. Verify paths, encoding and required fields against [the example](../assets/example.json). The [workflow](../SKILL.md) explains how to interpret the report.

## Privacy and limits

Use a dedicated, trusted folder containing only approved files. Review every path before running a supplied plan. Paths are relative to the current data folder. No parent traversal, absolute paths or symlinks. Use small, stable local snapshots. The script has no network or telemetry and reads only named files. Results can reveal names, content or hashes. Do not send sensitive inputs or outputs to hosted agents or public issue trackers. Report security concerns privately to the distributor. Preserve [the MIT notice](../LICENSE) when redistributing.
