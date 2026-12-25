# CSV Data Reconciliation & Audit

Audit exact CSV rows and left lookup joins while keeping duplicate counts, leading zeros, blank fields and zero values distinct.

This repository distributes one skill from [AI Workflow Verification Skills](https://github.com/monu-singh786/ai-workflow-verification-skills). Development, releases and [issue tracking](https://github.com/monu-singh786/ai-workflow-verification-skills/issues) are shared with the collection. The package matches the [original source](https://github.com/monu-singh786/ai-workflow-verification-skills/tree/3edcc0f6c15ee266cb5b4591ff29df4b922bb784/skills/csv-data-reconciliation-audit) and [collection release](https://github.com/monu-singh786/ai-workflow-verification-skills/releases/tag/v0.1.0-rc.1) byte for byte.

## Install v0.1.0-rc.1

1. Download [csv-data-reconciliation-audit-0.1.0-rc.1.zip](https://github.com/monu-singh786/csv-data-reconciliation-audit/releases/download/v0.1.0-rc.1/csv-data-reconciliation-audit-0.1.0-rc.1.zip) and [SHA256SUMS](https://github.com/monu-singh786/csv-data-reconciliation-audit/releases/download/v0.1.0-rc.1/SHA256SUMS) from the [pre-release](https://github.com/monu-singh786/csv-data-reconciliation-audit/releases/tag/v0.1.0-rc.1) into a fresh directory. This checksum file contains the corresponding line from the collection.
2. In that directory run `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. Compare with the [collection checksums](https://github.com/monu-singh786/ai-workflow-verification-skills/releases/download/v0.1.0-rc.1/SHA256SUMS). Extract the verified ZIP into an empty folder.
3. From the extracted `csv-data-reconciliation-audit` folder, run the example below with Python 3.10 or later. No third-party packages are needed.
4. To use it in Codex, copy the entire named folder under your client's skill root, such as `~/.agents/skills`, only if the skill is absent. Skip this step if you already installed it from the collection. In a fresh turn, invoke `$csv-data-reconciliation-audit`.

## Try the synthetic example

A lookup adds a color to each record. The original includes two identical records and a blank count. Check that the exported rows still account for every occurrence.

```sh
python3 -B -m unittest discover -s tests -v
cd assets
python3 -B ../scripts/check.py example.json
```

Three records match, including two identical rows and one blank count. Exit 0. An exit code of 1 signals a review finding. Exit 2 signals invalid input or an operation failure.

## What to check yourself

A blank field and a zero count produce different results. Header order matters. The lookup requires unique keys on the right. Numeric tolerances and arbitrary joins are outside scope.

See the [workflow](SKILL.md), [quick start and troubleshooting](references/quick-start.md), [privacy and security guidance](SECURITY.md) and [contribution guide](CONTRIBUTING.md). Distributed under the [MIT license](LICENSE).
