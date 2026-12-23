# RefSpatial-Bench installed-agent check

Two trials used the built-in Harbor `codex` agent on 21 December 2026. We selected the first task by name in each split of the 20-task parity subset. Both trials read the original RGB image, wrote a prediction and received a valid reward from the separate offline verifier. Neither answer hit its target. These checks are excluded from the DeepSeek comparison.

[Adapter eff6091](https://github.com/ZZongzheng0918/adapters/tree/eff60918b4258ff4a5ea477c3a577f9a3878002d/src/refspatial-bench) · [Dataset 7046372](https://github.com/ZZongzheng0918/harbor-datasets/tree/7046372771d029f5c7b13725ecea7667f5505049/datasets/refspatial-bench) · [Trial summaries and hashes](verified-ref21.json)

| Task | Setup | Execution | Image reads | Hits / points | Reward |
|---|---:|---:|---:|---:|---:|
| Location 003 | 0.503 s | 50.19 s | 1 | 0/1 | 0 |
| Placement 010 | 0.60 s | 230.98 s | 1 | 0/36 | 0 |

Harbor 0.28.0 and Docker 27.5.1 used the preinstalled Codex CLI 0.177.3 and its helpers. A local Responses relay connected the CLI to Qwen3.5 4B via a Unix socket. The inference container ran llama.cpp b13560 on CPU with networking disabled. The relay combined system and developer instructions in their original order. Codex used fallback parameters for the custom model. The local runtime ignored unsupported namespace tools. Image viewing and shell commands worked. Model API charges were USD 0.

All ten source file hashes per task were checked. An execution-only Compose overlay mounted the CLI, helpers and local inference connection. The 300-second limit, task instructions, image, grader and agent network policy were unchanged. The allowlist contained no task-specified hosts. Harbor disabled web search and used a separate offline verifier. This test did not exercise provider DNS, cloud API access, automatic hostname exceptions or a cold CLI installation. The first Location launch failed before agent startup due to a missing log directory. Its record is retained separately. Once the directory was available, we kept the first valid answer on each task.

## Independent checks

The submitted grader and direct mask indexing both reproduced the two rewards in the [summary](verified-ref21.json). The original images and target masks are omitted. Each answer can be checked against the pinned dataset using the corresponding task's `tests/grade.py` and `tests/target.bin`.

The [parser replay](parser-audit.csv) checks a different set of answers, the 120 archived DeepSeek responses. None lost an upstream accuracy field. The upstream score, the Harbor score and the archived score agreed on all 120. Three synthetic cases are labeled separately. The original parser raised on each reversed rectangle, so upstream skipped that answer. Harbor returned zero. Both scored an empty answer as zero. The paired collector requires an accuracy value for every response and would stop if a value were missing.

Run the [audit script](audit_parser.py) from this directory with Python, NumPy, Pillow and tqdm. Supply a trusted [RoboRefer checkout at d97a995](https://github.com/Zhoues/RoboRefer/tree/d97a995ad28376720a4c8beb64915c58ed16c844), the pinned dataset directory containing the tasks and the [historical audit directory with r1.json, r2.json and r3.json](https://huggingface.co/datasets/Zzz0918/refspatial-bench-parity-experiments/tree/c2d4def68ef6d610a796a660518f7c1bade2363a/adapters/refspatial-bench/audit). The script checks input hashes, reconstructs binary masks from the submitted tasks and runs the unmodified upstream scoring function. It raises on any skipped formal response or changed score.

```bash
python audit_parser.py /path/to/RoboRefer /path/to/datasets/refspatial-bench /path/to/audit
```
