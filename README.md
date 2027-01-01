<p align="center"><img src="site/logo.svg" width="88" alt="ModernLife101 compass"></p>

# ModernLife101

**1,001 things nobody systematically teaches you, but worth knowing to live in the modern world.**

English · [简体中文](README.zh-CN.md)

[🌐 English site](https://frankwang98.asia/ModernLife101/en/) · [中文版](https://frankwang98.asia/ModernLife101/) · [🎲 Random question](https://frankwang98.asia/ModernLife101/en/#random) · [📝 Suggest a question](https://github.com/frankwang98/ModernLife101/issues/new?template=topic.yml)

Understand one question in two or three minutes, try one small thing, and follow the links to explore further.

**10 worlds · 40 short reads, in both English and Chinese.** The 1,001 target is a long-term aspiration, not the current count.

### Start here

- [013 · If you lose your phone, can you still sign in to your accounts?](https://frankwang98.asia/ModernLife101/en/articles/013.html)
- [011 · Why is syncing not the same as backing up?](https://frankwang98.asia/ModernLife101/en/articles/011.html)
- [022 · Why can GPS locate you without Internet access?](https://frankwang98.asia/ModernLife101/en/articles/022.html)

### Deep dives

Explore one subject in depth through illustrated chapters, navigable timelines and traceable sources. The first three-issue historical series covers China first, followed by representative historical exhibits from around the world:

- [Army equipment: Tanks](https://frankwang98.asia/ModernLife101/en/topics/china-tank-history.html)
- [Navy equipment: Aircraft carriers and destroyers](https://frankwang98.asia/ModernLife101/en/topics/china-navy-history.html)
- [Air Force equipment: Fighter aircraft](https://frankwang98.asia/ModernLife101/en/topics/fighter-aircraft-history.html)

Deep dives are separate from the short-read count.

### Explore

Internet · Communication · Money · Cloud · Identity · Digital Life · Transportation · Space · Infrastructure · AI

[Browse all articles](https://frankwang98.asia/ModernLife101/en/#learn) or [observe the real world](https://frankwang98.asia/ModernLife101/en/#explore) through seven tools for ships, aircraft, satellites, earthquakes, weather and cables.

Each article has an explanation, three things worth knowing, a small action, sources and related questions. Reading progress is stored locally and shared between the two language editions.

### Contribute

Corrections and thoughtful questions are welcome. See [CONTRIBUTING](CONTRIBUTING.en.md) / [中文指南](CONTRIBUTING.md). Focus on useful, accurate explanations rather than reaching a number.

### Local preview

```bash
python -m pip install -r requirements.txt
python scripts/build.py
python -m http.server 8080 --directory site
```

Install `fonts-noto-cjk` on Linux or set `CJK_FONT`. Keep Chinese `content/NNN.md` and English `content/en/NNN.md` in sync, with paired index entries. Keep deep dives in `content/topics/` and `content/en/topics/` with metadata in `content/topics/index.json`. The build produces both language editions, share covers and sitemap.

MIT License.
