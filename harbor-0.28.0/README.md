# RefSpatial-Bench controls on Harbor 0.28.0

All three runs used Docker 27.5.1 and separate verifiers. Each Oracle job covers 100 Location and 100 Placement tasks. The no-op controls use the same 20 tasks as the paired model evaluation.

| Run | Oracle, 200 rewards of 1 | No-op, 20 rewards of 0 | Errors | Retries |
| --- | --- | --- | ---: | ---: |
| Dec 14, before the review fixes | [Job](2026-12-14/oracle-200/result.json) · [Trials](2026-12-14/oracle-200/trials.csv) | [Job](2026-12-14/nop-20/result.json) · [Trials](2026-12-14/nop-20/trials.csv) | 0 | 0 |
| Dec 15, revised tasks | [Job](2026-12-15/oracle-200/result.json) · [Trials](2026-12-15/oracle-200/trials.csv) | [Job](2026-12-15/nop-20/result.json) · [Trials](2026-12-15/nop-20/trials.csv) | 0 | 0 |
| [Dec 16, `209e2ed`](2026-12-16/README.md) | [Job](2026-12-16/oracle-200/result.json) · [Trials](2026-12-16/oracle-200/trials.csv) | [Job](2026-12-16/nop-20/result.json) · [Trials](2026-12-16/nop-20/trials.csv) | 0 | 0 |

The [Dec 16 controls](2026-12-16/runtime.json) used the atomic reward writer. Every task digest in the trial locks matched the submitted dataset manifest. The [aggregation audit](2026-12-16/aggregation.json) covers the 120 archived answers.

The [Dec 14 jobs](2026-12-14/runtime.json) correspond to the completed, reduced-concurrency rerun described in [the adapter README](https://github.com/ZZongzheng0918/adapters/tree/59308997a370236d2d96dd841f0143ebfb897267/src/refspatial-bench). An earlier interrupted attempt and a single-task smoke test are excluded. The [Dec 15 jobs](2026-12-15/runtime.json) use the updated network policy, author list and tuple parser. The Dec 15 dataset manifest had SHA-256 `8e850d868e5f246f1ce19be31a1aa4d369c1ddaebec0ae2f47f5b7586ed6d34c`.

Each `result.json` is the unmodified Harbor job summary. Each CSV lists the trial, task checksum, timing, reward, verifier mode, validity and hashes of the original trial result and reward file. Host paths and private execution settings are omitted from the CSVs. The runtime records include concurrency, job IDs and the SHA-256 of each job summary.

The [offline comparison](offline-checks.json) checks the revised parser against RoboRefer and the archived formal responses. The [single-task checks](smoke-checks.json) cover the truncated answer and the Claude Code startup test, including the uncached installer timeout. A cached CLI was used for the successful version probe. These controls made no new model requests. The original paired comparison remains on Harbor 0.21.0.
