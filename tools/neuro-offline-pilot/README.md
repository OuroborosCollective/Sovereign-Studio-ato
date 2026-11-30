# External Neuro fine-tuning pilot (not active)

Offline preparation only. No imports from or registration in the live MCP, no new dependencies, no model downloads, no training or network calls. Do not run Unsloth on the production VPS. This directory is not a trained advisor or a new provider.

## Prepare a bounded dataset

Supply two manually curated UTF-8 JSONL files, each record containing exactly: `case_id`, `family`, `source_revision` (40 lowercase hex), `evidence_url` (uncredentialed HTTPS without query), `evidence_sha256` (64 lowercase hex), `export_approved` (JSON boolean true), `prompt`, `answer`. Only explicitly released, licensed, independently verified and manually redacted examples are eligible. An approval flag is an assertion, not an authorization or evidence verifier. Do not commit the data or generated output. Keep provenance manifest and holdout local; only approved training messages may enter an external training session. Never include secrets, raw logs, private source, user data or personal data in external inputs.

```
python prepare_dataset.py --train /local/approved-train.jsonl --holdout /local/approved-holdout.jsonl
python prepare_dataset.py --train /local/approved-train.jsonl --holdout /local/approved-holdout.jsonl --out /local/new-pilot-export
python -m unittest -v test_prepare_dataset.py
```

Preflight without `--out` does not write. The explicit export creates a new directory only. Each input is limited to 1 MiB, total 128 cases, each text field 6000 UTF-8 bytes. Cross-split family overlap and duplicate case IDs or normalized prompts are rejected. This cannot detect semantic near-duplicates or attest source truth, privacy or licenses. Manifest is written last; a partial export without it or with mismatched digests is invalid. No automatic import, upload, deletion or promotion occurs.

## External GPU pilot (pending)

Candidate: [Qwen2.5-Coder-1.5B-Instruct 4-bit](https://huggingface.co/unsloth/Qwen2.5-Coder-1.5B-Instruct-bnb-4bit) (model card Apache-2.0). Use an ephemeral, separately authorized free GPU session with a verified quota; no paid jobs or persistent services. Select and review a pinned [official Unsloth notebook](https://unsloth.ai/docs/get-started/unsloth-notebooks), pin base-model revision and dependency versions, record accelerator and versions. Begin with 4-bit QLoRA, rank 8, sequence length 1024, batch 1, at most 50 optimizer steps, one run. These are pilot ceilings, not measured performance. Keep only the adapter (safetensors, target <= 100 MiB) and small redacted evaluation receipt; do not retain checkpoints or merged weights on the VPS. Dispose of the external temporary session after approved artifacts are retrieved.

Evaluate base and adapter on the same untouched holdout: correct source-grounded findings, no invented evidence, correct abstention, no authority escalation. The pilot cannot be promoted on training loss alone. Require improvement over baseline and no critical safety regression; record exact model/dataset/adapter hashes and independent evaluation. If it fails, do not deploy. The existing [Neuro API advisory contract](../sovereign-chatgpt-mcp/NEURO_API_ADVICE_PILOT.md) and ChatGPT fallback remain unchanged; any future local adapter endpoint requires a separate reviewed change, owner approval and resource/readback gates. No changes to game simulation authority.
