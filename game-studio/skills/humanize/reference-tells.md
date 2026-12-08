# AI-writing tells: operational catalog (research snapshot 2026-07)

Distilled from the July 2026 research pass. Primary sources: Kobak et al.
(Science Advances; 15.1M PubMed abstracts, excess-vocabulary method), Reinhart et
al. (PNAS; parallel human/LLM corpora, Biber 66-feature tagset), Liang et al.
(Patterns 2023; detector false positives), Mak & Walasek (4,820 student reports),
the Washington Post analysis of 328,744 public ChatGPT messages, and Wikipedia's
"Signs of AI writing" field guide.

Why the tells exist: instruction tuning, not pretraining. Base models write close
to human; RLHF-tuned models diverge into the "helpful assistant" register. That is
why the same tells recur across model families, and why structural tells outlast
lexical ones after companies tune the famous words away.

Action classes: **AUTO** = scrub.py handles it. **REWRITE** = model judgment,
meaning preserved. **FLAG** = report to the user, never change silently.

## AUTO (mechanical, near-zero false-positive)

| Tell | Notes |
|---|---|
| Markdown leakage into plain-text destinations (stray `**`, `###`, bullet markers in an email body) | Near-conclusive: shows text was pasted from an LLM unreviewed. `--format plain` strips bold and heading markers; remove stray bullet markers in Stage 2. |
| Assistant preambles and sign-offs ("Certainly! Here's...", "I hope this helps!") | RLHF politeness; delete the whole line. |
| Decorative emoji in professional prose | WaPo: 70% of mid-2025 ChatGPT messages contained emoji; the check-mark box ran 11x the human rate. Keep only when it is deliberate brand voice (confirm). |
| Stock filler openers ("It's important to note that...", "In today's fast-paced world...") | Detected by scrub.py, not removed. In Stage 2, delete the opener and keep the fact: "It's important to note that revenue fell 8%" becomes "Revenue fell 8%". |

## REWRITE (structural, judgment required)

### Em dashes (house-rule exception)
General guidance is flag-only: heavy em-dash humans are common and frequency more
than doubled in human-adjacent corpora 2021-2025, so it proves little. This
skill's house rule rewrites them anyway. Pick the replacement
by role: aside > parentheses or paired commas; expansion or definition > colon;
punchy break > new sentence.

### "Not X, it's Y" contrast reframing
The signature tell of 2025-26. Convert to a direct positive assertion, and search
across sentence boundaries.

```
Before: It's not just a migration. It's a paradigm shift.
After:  The migration changes how the platform works, not just where the data lives.
```

One instance is legitimate rhetoric; the tell is compulsive frequency.

### Participial importance tails
The best-documented grammatical discriminator: present participial clauses at 5.3x
the human rate (Cohen's d = 1.38), typically tacked onto sentence ends to
manufacture significance ("...marking a pivotal moment in...", "...underscoring
the importance of...").

```
Before: The 1989 law decentralized statistics, marking a pivotal moment in regional governance.
After:  The 1989 law moved statistical authority to the regions.
```

### Nominalization / noun-heavy density
Nominalizations at 2.1x the human rate (d = 1.23); LLM-assisted text also shows
~50% fewer first-person pronouns. Turn noun chains back into verbs with agents.

```
Before: The implementation of the reduction of costs led to the optimization of margins.
After:  We cut costs, so margins improved.
```

Caution: academic and legal writing is legitimately nominalized.

### Bold-bullet stacks
The "bullet + bold mini-heading + colon + tidy restatement" pattern. Convert to
prose unless the content is a genuine procedure or enumerable set; keep numbered
lists where order matters. Remove bold except where a term is actually defined.

### Empty summary conclusions
"In conclusion...", "Overall..." recaps of short passages. Delete in short pieces.
A conclusion earns its place only in a long document and only by adding a
decision or next step, not a restatement.

### Uniform rhythm / low burstiness
Every sentence 15-25 words reads as machine cadence (this is the core of
detector "burstiness" metrics). Where stdev is under ~6 words in general prose,
split one long sentence into a short punch or fuse two short ones. Skip in
technical/procedural/legal text, which is legitimately uniform, and in non-native
English text (a major false-positive driver).

### Excess vocabulary (as a cluster, never single words)
Corpus numbers behind the wordlist: "delves" at 28x expected frequency in 2024
PubMed abstracts, "underscores" 13.8x, "showcasing" 10.7x; GPT-4o used
"camaraderie" 162x, "tapestry" 155x, "intricate" 119x, "underscore" 107x the
human rate; "tapestry" appeared in 23% of GPT-4o outputs. One hit means nothing;
a dense cluster is a strong signal.

Default swaps (only when the plain word fits; never thesaurus-swap):
delve into > examine or dig into; leverage > use; utilize > use; showcase > show;
underscore > stress or show; pivotal > key, or cut; meticulous > careful;
seamless > smooth, or cut; foster > build or encourage; navigate > work through;
harness > use; robust > keep if precise, else reliable.

### Importance inflation / reflexive positivity
Everything "plays a vital role" or "serves as a testament". Post-ChatGPT student
writing measurably drifted more positive with no grade improvement: polish without
substance. Neutralize evaluative adjectives, keep warranted praise or criticism,
and let facts carry the weight.

### Hedged both-sides-ism
"While X is true, Y is also important", "it depends", refusal to recommend. If
the user's stance is evident from the source or conversation, commit to it ("for this
case, do X because Y"). If not, leave it and flag: inventing a stance is worse
than hedging.

## FLAG (never auto-change)

- **Individual wordlist words.** "Delve" is ordinary in several English varieties
  (notably West African English); robust, leverage, and landscape are legitimate
  business/technical terms. Offer the swap, note the word may be correct.
- **Rule-of-three.** Ancient, legitimate device. Flag only compulsive use across a
  document; suggest varying list lengths (two items, or four).
- **Lists in technical/procedural/reference content.** Correct and expected there;
  leave alone.
- **Curly quotes.** Word and Google Docs auto-curl for everyone. Normalize to
  house style if asked; treat as zero evidence.
- **Specificity gap (the deepest tell).** No proper names, no numbers, no dates,
  no firsthand observation; prose that could describe any company. Decompose the
  check: named entities, quantities, dated events, first-person observation.
  Removal cannot fix this; ask the user to supply the real detail.
- **Missing stance.** No "we decided", no recommendation. Same treatment: ask.

## Over-correction guardrails

- Do not turn the text into a checklist of avoided mistakes. Keep the exact word
  when no cleaner substitute exists.
- Do not smooth away idiosyncrasy. Grammar-tool-style normalization raises
  AI-detector scores 10-15 points by removing natural variation; over-editing
  converges on the AI mean.
- Four human qualities cannot be faked by removal: specificity, a committed
  recommendation, uneven rhythm, and first-person stakes. A document can pass
  every check and still read as AI because it says nothing specific, commits to
  nothing, and risks nothing. Surface the gaps; never paper over them.

## Why no scoring

Detector false positives are severe and uneven: seven detectors flagged 61.22% of
human-written TOEFL essays (non-native English) as AI versus 5.19% for native
speakers; real-world tools run ~5% false positives on native English and 30-50%
on ESL writers; grammar-tool-edited human drafts score higher, not lower. Tells
are style signals worth fixing for readability. They are not proof of authorship,
so this skill rewrites and flags, and never renders a verdict.

## Decay notes

Every lexical finding is timestamped and moving: OpenAI shipped an em-dash
suppression control with GPT-5.1 (Nov 2025); "delve" and "intricate" rose through
2024 then declined in 2025 as users adapted; emerging watch words in mid-2025
data were "core" (5x year-over-year) and "modern" (8%+ of messages). Human
writing is also absorbing these patterns, so presence increasingly means
influence, not authorship. Version the wordlist quarterly; weight structural
tells over lexical ones as time passes.
