# Spoken German Corrector

Finds and explains mistakes in spoken (dictated) German, and separates real grammar mistakes from speech-recognition errors.

Written German can already go through any AI checker. Spoken German is where learners get the least help.

**Status:** working prototype, in progress. It extracts my dictated German messages, sends them to an LLM and returns each mistake with a correction, category, likely source and explanation. On a test set of 20 messages I labelled by hand, it finds 62% of the mistakes, with the same score on a repeat run.

**Next:**
1. Improve the prompt, focusing on the mistakes both runs missed. Most are in long messages and in articles, gender and case.
2. Run it on all my dictated German messages.
3. Summarise the patterns: which mistakes I make most often.

## Decisions

- 2026-10-29: Only dictated messages. Written German can already go through any AI checker; spoken German is where learners get the least help.
- 2026-11-06: Dictated = my messages from voice-mode conversations. The export doesn't mark dictation on my messages, but Claude's replies in voice mode carry a `voice_spoken_chars` field. 51 conversations; I checked the titles by hand and I identify most of them as voice chats. 
- 2026-11-07: The threshold for defining a section of text as german is 0.8: 80% of words in a section are german words.
- 2026-11-09: Spoken = filler words, repeated word or ellipsis, and no line breaks. Tested against 102 certain voice turns: catches 86%.
- 2026-11-10: for API calls, model choice is Haiku 5.5 for cost reasons. max_tokens currently set to 4000. 1024 was not enough due to output tokens spent on thinking
- 2026-11-25: Baseline token amount and cost for evaluating a set of 20 messsages:
    Estimated input tokens per message: 1600
    Estimated output tokens per message: 930
    Cost of 20 messages: ?
- 2026-11-25: Transcription errors are scored separately from my own mistakes; the goal is that they're never reported as mine.
- 2026-12-15:
    - Only certain labels are scored (sure = yes, source ≠ unsure).
    - A hit = same mistake found (overlapping "original" text), regardless of category. Category, source and severity agreement are measured separately, on hits only.
    - Matching: containment first, then a shared content word. One model finding may match several labels. Known limitation: overlapping labels can both match one finding.
    - Every run saves a full report, an extras file for manual sorting, and a summary row in eval_summary.csv (numbers only, committed to the repo).
    - run_001 baseline: recall 62% (24 of 39), category agreement 20 of 24, 1 transcription error reported as mine, 11 extras (8 as "mine", not yet sorted). Misses cluster in long messages and in articles, gender and case. Cost: about $0.01 for 20 messages. 
- 2026-12-20: Noise check run_001b: same recall, but about 6 of ~34 mistakes swap between runs. Category agreement varies by ~4 of 28 (mostly gender vs. case). Labels added from run_001's extras favour run_001. Prompt changes are judged on the misses common to both runs.