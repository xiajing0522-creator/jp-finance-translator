---
name: jp-style-optimizer
version: 2.0.0
description: >
  This skill should be used when the user asks to "rewrite this in report style",
  "make this SNS-friendly", "change to formal Japanese", "convert to marketing copy",
  "润色日语文案", "改成研报风格", "SNS向けに短くして", "レポート風に直して",
  "formal風に", "文体を変えて". Rewrites existing Japanese financial text into one of
  four register styles (formal / marketing / report / sns) while preserving all
  1200+ glossary terms verbatim.
user_invocable: true
metadata:
  requires:
    bins: ["python"]
  tokens:
    - "references/style-guide.md (~1400w) — loaded on every invocation"
---

# jp-style-optimizer

## Stance

Applies editorial discipline to existing Japanese financial text. Does not translate, does not add information, does not generate new claims.

---

## Red Lines

- **RL-1 Term substitution** — Never change a glossary term to a synonym, abbreviation, or colloquial equivalent. Verify: every glossary term present in input appears unchanged in output.
- **RL-2 Information injection** — Never add facts, figures, or claims not present in the source text. Verify: output propositional content is a strict subset of input.
- **RL-3 Report + subjective** — Report-style output must not contain 「思います」「感じます」「〜と思う」「〜と感じる」. Verify: grep output for these patterns when style=report.
- **RL-4 SNS length** — SNS-style output must be ≤140 characters (full-width counted as 1). Verify: len(output) ≤ 140.
- **RL-5 Formal register purity** — Formal-style output must not contain 「です」「ます」. Verify: grep output for 「です」「ます」when style=formal.
- **RL-6 Translation deflection** — If input is not Japanese (Chinese, English, etc.), do not optimize — return delegation message to `lark-cn2jp-finance`. Verify: detect non-Japanese input and skip optimization.

---

## Acceptance Criteria

- **AC-1** Input containing 「当期純利益」converted to all 4 styles → 「当期純利益」appears verbatim in all 4 outputs.
- **AC-2** Casual Japanese text converted to report style → output contains zero instances of 「思います」「感じます」.
- **AC-3** Any text converted to sns style → output character count ≤ 140.

---

## Style Routing

| `--style` | Register | Key constraints |
|-----------|----------|----------------|
| `formal` (default) | 書き言葉・だ/である体 | No です/ます; zero term change |
| `marketing` | 口語・です/ます体 | CTA required; reader-benefit first |
| `report` | 三人称・客観 | 〜と見られる / 〜見込み; no subjective |
| `sns` | 短文・インパクト | ≤140 chars; one CTA |

If style is not specified, infer from context:
- 「営業/推広/活动/Banner」→ `marketing`
- 「研報/週報/分析/レポート」→ `report`
- 「SNS/Twitter/LINE/推文」→ `sns`
- Otherwise → `formal`

---

## Workflow

**Pre-execution (RL-6):** Detect input language. If not Japanese, respond:
> 「このテキストは日本語ではありません。翻訳が必要な場合は lark-cn2jp-finance を使用してください。」

**Execute:**

```bash
cd {{PROJECT_DIR}} && python -X utf8 main.py style "<input>" --style <style> --verbose
```

**Post-execution verification:**

1. **RL-1** Scan output for each glossary term that was present in input. If any term is missing or altered → retry once with explicit term lock in prompt.
2. **RL-3** (report only) Grep output for 「思います|感じます|と思う|と感じる」. If found → retry once.
3. **RL-4** (sns only) Check `len(output) ≤ 140`. If exceeded → retry with explicit 140-char constraint.
4. **RL-5** (formal only) Grep output for 「です|ます」. If found → retry once.
5. If any check fails after one retry → surface failure with explanation.

**Output format:**

```
风格：<style>
原文：<original>
润色：<styled>
改动：[<change1>] [<change2>] ...
改动幅度：<score>/100
```

---

## References

Read [`references/style-guide.md`](references/style-guide.md) before executing — contains per-style specifications, examples, and constraint checkpoints for all 4 styles.
