# Contributing to ModernLife101

English · [简体中文](CONTRIBUTING.md)

You do not need to be an expert. A question, correction or confusing sentence is a valuable contribution.

1. [Open an issue](https://github.com/frankwang98/ModernLife101/issues/new?template=topic.yml) for a new question; check existing articles first.
2. Edit both `content/NNN.md` and `content/en/NNN.md`. For a new article, add matching entries to both locale indices. Keep IDs, world IDs, related article IDs, verification date and reading time aligned. Translate title and summary, and keep external links identical.
3. Preserve the following English article structure. Use concrete examples, plain language and a useful, low-risk action.
4. Run `python scripts/build.py`, preview both editions and submit a PR. Do not edit generated data, articles, covers or sitemap by hand.

```markdown
# NNN · A specific, intriguing question?

> Answer the question in one sentence.

Explain the mechanism with an everyday example.

## Three things worth knowing

- A fact.
- A limit or a common misunderstanding.
- Why it matters to readers.

## Try one thing

Suggest a safe, specific action that readers can verify.

## Sources and further reading

- [Primary source](https://example.org)

## Keep exploring

- [Another related question](001.md)
- [Go a little further](002.md)
```

- Write original explanations. Prefer authoritative institutions, standards and official documentation.
- State the applicable region, product, conditions and dates. Separate factual claims from suggestions. Do not claim absolute safety.
- Read sources and verify each relevant claim. AI can assist, but contributors must check the result.
- Avoid affiliate links, coupon codes and unrelated collections. Keep links few and useful.
- Keep financial, health and safety content general and evidence-backed. Avoid personalised professional advice.
- Never ask readers to share secrets, identity details or location; experiments must not require dangerous actions or real credentials.
- Translation alone does not constitute renewed factual verification. Keep the existing verification date unless the original claims and sources have actually been checked again.
- New third-party assets require permission and attribution. Content and code use the repository's MIT license.

The build validates both language editions and generates separate HTML pages, share images and a sitemap with language alternates. Install `fonts-noto-cjk` on Linux or set `CJK_FONT`; `SITE_URL` can override the HTTPS site root.

## Deep dives

Deep dives are separate from the 40-question catalog. Add an entry to `content/topics/index.json` (paired title, summary and category, reading time, verified date, optional cover with source/credit/license and ordered milestones) and matching Markdown in `content/topics/` and `content/en/topics/`. Use H2 headings for chapters, put milestones in chapter order, and use stable numbered references; a figure with `class="topic-photo"` appears automatically in the visual archive. Attribute every photo and differentiate event dates from later retrospective publication dates. Prefer original sources and focused explanatory chapters. Keep the short-read UI unchanged.

Use the same optional `series` ID for related issues; cross-links are generated automatically. Optional `year_zh` and `year_en` localize timeline labels. When extending a topic, update both editions, ordered milestones and citation numbers together.
