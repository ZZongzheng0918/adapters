# RoboEscape follow-up experiments

This check covers [adapter 779d907](https://github.com/harbor-index/adapters/commit/779d907b8d781c63f1465b71fc28279a790d4afb) and [dataset a1437cf](https://github.com/harbor-framework/harbor-datasets/commit/a1437cfa5bb55ebe059b4ee6ec763a39e8a1cc4d). The subsequent [05a8f82 update](https://github.com/harbor-index/adapters/commit/05a8f821ddb61526b94d4ef7fc12e461d8d8f928) changed only metadata. These checks incurred no model API charges. The published GPT-6.2 Sol parity scores are unchanged.

## Oracle

All 100 distinct levels earned reward 1, with 20/20 in each tier. Three GPUs completed the batch in 24 h 17 min, with 69.28 cumulative trial hours. The run reused a read-only Isaac Sim 5.1 cache. A cold build remains untested. After 73 completed trials, the queue paused for storage. All existing files were checked by hash after relocation. The remaining 27 levels ran once each. The Easy level gen-421-0173 passed with the scoped reference-controller adjustment.

- [Oracle score table](oracle-verified.csv)
- SHA-256 `58fa8edb210c5aebed97d000f0657c9135ed9bd09e2d9a4749afcbcc7464bd94`

## Installed agent on all five parity levels

Harbor 0.28.0 ran its built-in `claude-code` agent with the preinstalled Claude Code 2.1.347 CLI. A local bridge connected it to Qwen3.5 4B running offline on CPU. This checks the agent and simulator integration. It does not test Anthropic's hosted model, provider connectivity, or fresh CLI installation.

| Level | Valid reward | Progress | Robot calls | Image blocks returned |
|---|---:|---:|---:|---:|
| gen-602-0000 | 0 | 25% | 367 | 89 |
| gen-631-0000 | 0 | 0% | 378 | 331 |
| gen-632-0000 | 0 | 0% | 202 | 61 |
| gen-608-0000 | 0 | 0% | 330 | 91 |
| gen-605-0000 | 0 | 0% | 50 | 13 |

All five passed the health check, interacted with the physics simulator and received valid Harbor grades. None escaped. Mean progress was 5%. The verifier rewards, simulator verdicts and action counts agreed. Each action log ended with `finish`. We kept the first valid result for each level.

Two attempts had invalid rewards and are recorded separately. The first 602 attempt exposed a local template error on a nested tool reference. The bridge now serializes that reference as text. The first 608 attempt produced no reward because the player could not execute the cleanup helper using the cached interpreter. For the replacement run the verifier used the task image's Python with a read-only PyYAML mount. The simulator retained its cached interpreter. Task instructions, budgets and scoring code were unchanged.

The 608 replacement finished within the 24-hour limit. Scheduled wakeups produced 12 successful CLI result events in one session. The launcher's single-event assertion failed after Harbor exited successfully. A separate audit verified the raw Harbor result with Harbor's TrialResult, all 12 events and the 330-action log. This was one graded trial.

- [Trial table](standard-trials.csv) and [launch evidence](launch-evidence.json)
- [Five trial summaries](standard-complete.json) with SHA-256 `3e26bca394e8eed88b207ed9acc4d955313fb90345b7260b70aa48897e8d1703`
- [602 interruption](interrupted-first.json) and [608 interruption](verifier-interruptions.json)

## Verifier and compatibility checks

A diskless QEMU guest booted the Rocky Linux 8.10 kernel 4.18.0-553.el8_10.x86_64. The original idle verifier and process cleanup tests passed in eight cases. Four exercised a real ENOSYS response and four used a Python build without the pidfd method. This covers the legacy process cleanup path only. Isaac Sim ran on the Linux 6.8 host. A physical RHEL 8 deployment remains unverified.

A separate CPU-only Docker test confirmed the health check, player execution and root verification. The player could not invoke the reference controller or seal the score. The idle reward was a valid 0.

- [Kernel test with ENOSYS](verified-418.txt) and [kernel test without pidfd](verified-418-no-method.txt)
- [Docker role check](roles.json) and [cleanup regression](verifier-regression.json)

The [historical trial table](trials.csv) adds the transport for the previous 20 parity episodes. Sixteen have WebSocket markers. The four HTTPS labels were inferred from the available code paths and the absence of WebSocket markers. See the [marker table](transport-markers.csv).

## Verifying this snapshot

Run `python verify.py` with Python 3.11 or newer. It checks the [manifest](SHA256SUMS), [Oracle totals](summary.json), individual score summaries, role checks, kernel logs and transport labels without network access. Trial digests identify the original records. The bundle excludes camera frames, commands, credentials and private agent logs. These summaries cannot replay the simulator on their own.

The [role check](roles.json) exercised a normal player with no uploaded reference controller. The service still relies on the presence, permissions and hash of that controller. It does not implement an additional caller-identity gate for reference execution. The [local template regression](ref-regression.json) covers the nested tool reference. The [full five-trial summaries](standard-complete.json) and [launch records](launch-evidence.json) include the replacement for 608. The null launcher record digest for 608 reflects the single-event assertion described above.

The Rocky guest used kernel 4.18.0-553.el8_10.x86_64 (SHA-256 `4df48703b86574bb20576b14f9c209e6149aabe6ad06ccb709131fee48b46fed`). Tests covered idle, stale output, a held connection and a non-dumpable holder using the gen-602-0000 verifier. The tests do not cover seccomp EPERM or deliberate interference with the cleanup helper.
