# Style Guide: Japanese Financial Text Register Specifications

Four register styles for Japanese financial text optimization. Each style has mandatory constraints, rewrite patterns, and a red-line checkpoint.

---

## 1. formal（書き言葉・だ/である体）

**Source:** SBI証券 目論見書・商品説明書（金融庁ガイドライン準拠）

### Mandatory Constraints
- Verb ending: だ/である体 exclusively. **No です/ます** anywhere in output (RL-5).
- Technical terms: all glossary terms preserved verbatim (RL-1).
- Modification clauses: complete within the clause — no dangling modifiers.
- No ambiguity in factual claims; no hedging outside established regulatory language.

### Rewrite Patterns
| Before | After |
|--------|-------|
| 株価は上がっています | 株価は上昇している |
| ご確認ください | 確認されたい |
| 投資家の皆さんに | 投資家各位に |
| 〜と思います | 〜と考えられる / 〜である |
| 〜してみてください | 〜することが望ましい |

### Structure
1. Topic sentence states the proposition directly.
2. Support sentences use complete syntactic units.
3. Closing: action or condition stated as imperative or obligation form.

### Checkpoint
- [ ] Zero instances of 「です」「ます」in output (grep verify — RL-5)
- [ ] All input glossary terms present unchanged in output (RL-1)

### Example
**Input:** 「現在、当社の株価は上昇しています。投資家の皆さんには、ぜひご注目いただければと思います。」

**Output (formal):** 「現在、当社株価は上昇基調にある。投資家各位には注目されたい。」

**Changes:** [だ/である体に統一] [敬語除去] [不要な修飾節削除]

---

## 2. marketing（口語・です/ます体）

**Source:** 楽天証券 LP・広告コピー（MarketSpeed II 開設LP）

### Mandatory Constraints
- Verb ending: です/ます体 throughout.
- CTA (Call to Action): at least one action phrase required (e.g., 「今すぐ」「詳しくはこちら」「開設する」「確認する」). No CTA = constraint violation.
- Benefit-first: lead with reader benefit, not product features.
- No passive constructions (〜されます, 〜となっています) — convert to active voice.

### Rewrite Patterns
| Before | After |
|--------|-------|
| 当社は手数料を引き下げた | 手数料が大幅に下がりました！ |
| 利用者数が増加している | 多くの投資家に選ばれています |
| 確認してください | 今すぐ確認する |
| 投資リスクがある | リスクをしっかり把握して、賢く運用しましょう |
| 機能が多数あります | 豊富な機能で、投資をもっと便利に |

### Structure
1. Hook: benefit or value proposition (≤1 sentence).
2. Body: features framed as user outcomes.
3. CTA: imperative or invitation form.

### Checkpoint
- [ ] At least one CTA phrase present in output
- [ ] No passive constructions (〜されます / 〜となっています)
- [ ] All input glossary terms present unchanged in output (RL-1)

### Example
**Input:** 「当社では、株式取引手数料の引き下げを実施しました。詳細については、ウェブサイトをご覧ください。」

**Output (marketing):** 「株式取引の手数料がさらに安くなりました！詳しくはこちらをご確認ください。」

**Changes:** [ベネフィット先出し] [CTA追加] [能動表現に変換]

---

## 3. report（三人称・客観・推測表現）

**Source:** 野村証券 マーケット・エクスプレス週報（2024Q1）, 大和証券レポート

### Mandatory Constraints
- Third-person, objective viewpoint exclusively.
- Every forward-looking or interpretive claim MUST use hedging expressions: 「〜と見られる」「〜見込み」「〜リスクがある」「〜と考えられる」「〜の可能性がある」.
- No first-person (私, 当社, 弊社 as subject in analysis claims).
- No subjective expressions: **zero** 「思います」「感じます」「〜と思う」「〜と感じる」 (RL-3).
- Numerical claims must be attributed or hedged (e.g., 「〜によれば」「〜の見通しでは」).
- Assertions without hedging = error; rewrite as inference/outlook.

### Rewrite Patterns
| Before | After |
|--------|-------|
| 株価は上がると思います | 株価は上昇する見込みだ |
| 投資家が増えている | 投資家数は増加傾向にあると見られる |
| これはリスクです | このような動向はリスク要因となり得る |
| 当社は成長している | 当該企業は成長軌道にあると考えられる |
| 〜は確実に | 〜は概ね確実視されているものの |

### Structure
1. Context: factual background (past/current state).
2. Analysis: interpretation with hedging expressions.
3. Outlook: forward-looking with 見込み/可能性.

### Checkpoint
- [ ] Zero subjective expressions (grep for 思います|感じます|と思う|と感じる — RL-3)
- [ ] Every forward-looking claim uses hedging expression
- [ ] All input glossary terms present unchanged in output (RL-1)

### Example
**Input:** 「現在、株価は上昇しています。投資家に人気で、これからも上がると思います。」

**Output (report):** 「現在、株価は上昇基調にあると見られる。投資家の注目度は高まっており、今後も堅調に推移する見込みだ。」

**Changes:** [主観表現を客観化] [推測表現追加] [三人称化]

---

## 4. sns（短文・インパクト・≤140字）

**Source:** 楽天証券 公式Twitterアカウント（2024）

### Mandatory Constraints
- **Hard length limit: ≤140 characters** (full-width characters counted as 1 each — RL-4). This is non-negotiable.
- Second-person preferred: 「あなた」「みなさん」creates direct connection.
- Emoji: 1–2 recommended (not required, but consistent with source register). Not a hard limit.
- CTA at end: action-oriented close (「詳しくはこちら」「今すぐチェック」「チャレンジしてみよう」).
- Single clear value proposition: one idea per post. Remove secondary points if needed to meet length limit.
- Punch first: most impactful word/phrase in the first 20 characters.

### Rewrite Patterns
| Before | After |
|--------|-------|
| 当社の新機能について説明します（長文） | 新機能登場！💡詳しくはこちら |
| 株式取引手数料が引き下げになりました | 手数料がもっとお得に📉今すぐチェック |
| 投資初心者の方に向けた説明資料… | 投資はじめるならまず一歩から🚀 |

### Length enforcement strategy
If styled output > 140 chars:
1. Remove parenthetical clauses first.
2. Replace compound sentences with single strongest claim.
3. Shorten CTA to minimum form (「こちら」「今すぐ」).
4. If still > 140, strip to single subject + verb + CTA.

### Checkpoint
- [ ] `len(output) ≤ 140` (count full-width as 1 — RL-4)
- [ ] CTA present at end
- [ ] All input glossary terms present unchanged in output (RL-1)

### Example
**Input:** 「口座開設キャンペーンを実施中です。この機会にぜひ新規口座をご開設いただき、お得な特典をお受け取りください。」

**Output (sns):** 「口座開設キャンペーン開催中🎉今がチャンス！詳しくはこちら」（31字）

**Changes:** [140字以内に圧縮] [CTA最後に配置] [絵文字追加]

---

## Cross-Style Red Line Summary

| Check | When | Mechanism |
|-------|------|-----------|
| RL-1: Term lock | All styles | Grep output for each input glossary term |
| RL-3: No subjective | report only | Grep for 思います\|感じます\|と思う\|と感じる |
| RL-4: Length ≤140 | sns only | len(output) ≤ 140 |
| RL-5: No です/ます | formal only | Grep for です\|ます |
