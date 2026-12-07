# Locked changed-input prediction

Student workspace for the prediction. Write with AI closed before running
the change. Preserve the first GitHub commit that contains the completed
record.

- Input and units
- Saved value
- New value
- Expected direction and approximate magnitude for the affected outputs
- Expected gate changes and committee action, with reasoning
- Time written, including timezone

After committing the prediction to GitHub, use that code revision for both
runs. Keep AI closed during execution and reconciliation.

```bash
python decision.py > /tmp/meridian-baseline.json
python decision.py --price NEW_PRICE > /tmp/meridian-changed.json
```

Replace NEW_PRICE with the independently chosen numeric value. Preserve the
changed JSON and record what moved, which gates changed, the decision effect
and what explains any mismatch. Link the prediction commit and the run
evidence in [Validation and AI use](validation-and-ai-use.md).
