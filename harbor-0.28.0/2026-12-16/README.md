# RefSpatial-Bench verification on December 16, 2026

## Harbor controls

These controls exercise the [adapter at `209e2ed`](https://github.com/ZZongzheng0918/adapters/tree/209e2ed6b0eaad44dcdb80f82d80db2c8367879a/src/refspatial-bench), including the [atomic reward writer](https://github.com/ZZongzheng0918/adapters/blob/209e2ed6b0eaad44dcdb80f82d80db2c8367879a/src/refspatial-bench/src/refspatial_bench/task-template/tests/test.sh). The [runtime record](runtime.json) identifies Harbor 0.28.0, Docker 27.5.1, the adapter and dataset revisions, and the job IDs and checksums. Harbor's job summaries below are unmodified.

| Agent | Tasks | Expected reward | Matching rewards | Errors | Retries | Records |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Oracle | 200 | 1 | 200 | 0 | 0 | [Job](oracle-200/result.json) · [Trials](oracle-200/trials.csv) |
| No-op | 20 | 0 | 20 | 0 | 0 | [Job](nop-20/result.json) · [Trials](nop-20/trials.csv) |

The adapter loaded from the built wheel reproduced all 2,000 task files in [dataset revision `7046372`](https://github.com/ZZongzheng0918/harbor-datasets/tree/7046372771d029f5c7b13725ecea7667f5505049/datasets/refspatial-bench). The Oracle covered all 100 Location and 100 Placement tasks. The no-op used the fixed 20-task parity subset. Each trial used a separate verifier. The `task_digest` in each CSV comes from Harbor's `lock.json` and matches the task's entry in [dataset.toml](https://github.com/ZZongzheng0918/harbor-datasets/blob/7046372771d029f5c7b13725ecea7667f5505049/datasets/refspatial-bench/dataset.toml). The separate `task_checksum` field comes from the trial result.

The jobs used one sample per task, with concurrency 8 for Oracle and 3 for no-op. To repeat the controls, install the adapter and Harbor 0.28.0 as described in the [adapter README](https://github.com/ZZongzheng0918/adapters/blob/209e2ed6b0eaad44dcdb80f82d80db2c8367879a/src/refspatial-bench/README.md) and run the following in a clean directory.

```bash
refspatial-bench --split full --output-dir tasks/full
refspatial-bench --split parity --output-dir tasks/nop-20
harbor run -p tasks/full -a oracle -n 8 -k 1 --max-retries 0
harbor run -p tasks/nop-20 -a nop -n 3 -k 1 --max-retries 0
```

Each trial CSV records only identifiers, timing, scores, verifier mode and checksums. No model API was called.

## Aggregation check

The [new regression test](https://github.com/ZZongzheng0918/adapters/blob/209e2ed6b0eaad44dcdb80f82d80db2c8367879a/src/refspatial-bench/tests/test_adapter.py#L82-L105) uses a synthetic mask to reproduce the round-one Placement 020 hit counts of 9/10 and 0/4. A second answer has a single point on each side. The two Placement answer means are 0.45 and 0.50. Pooling points across answers would give 9/11 and 1/5, reversing the order. A third, empty Location answer checks that zero scores remain in the overall mean. The test calls the [same aggregation function](https://github.com/ZZongzheng0918/adapters/blob/209e2ed6b0eaad44dcdb80f82d80db2c8367879a/src/refspatial-bench/parity/ds_stats.py) as the collector.

The [offline audit](aggregation.json) rescored all 120 [archived answers](https://huggingface.co/datasets/Zzz0918/refspatial-bench-parity-experiments/tree/c2d4def68ef6d610a796a660518f7c1bade2363a/adapters/refspatial-bench/audit) using the original masks and reproduced all six round means. The table reports the mean and sample SEM across the three rounds. These are the original Harbor 0.21.0 paired model runs.

| Harness | Round 1 | Round 2 | Round 3 | Mean ± sample SEM |
| --- | ---: | ---: | ---: | ---: |
| RoboRefer | 0.320000 | 0.290000 | 0.325000 | 0.311667 ± 0.010929 |
| Harbor | 0.275000 | 0.416667 | 0.275000 | 0.322222 ± 0.047222 |
