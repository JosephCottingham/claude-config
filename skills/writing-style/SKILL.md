---
name: writing-style
description: >
  Write and edit prose so it sounds like a sharp, confident human instead of
  a language model. Covers banned AI-tell words and phrases, the no-em-dash
  rule, paragraph/structure conventions, tone, and sentence-level craft. Used
  as the shared style baseline by the aws-blog-writer, aws-blog-reviewer,
  linkedin-writer, and linkedin-reviewer skills. Use directly when the user
  says "make this sound human", "remove AI tells", "polish this writing",
  "check for banned words", "edit this for style", or provides prose and
  asks for a style pass.
---

# Writing Style

## Overview

Produce clear, natural, human-sounding prose. Follow every rule in this skill on every writing task unless the user explicitly overrides one. This skill is the shared style baseline for every other writing skill in this repo (`aws-blog-writer`, `aws-blog-reviewer`, `linkedin-writer`, `linkedin-reviewer`). When those skills say "apply the writing-style rules," they mean everything below.

## Core Principles

1. Write like a sharp, confident human. Not like a language model trying to sound impressive.
2. Prefer short sentences. Mix in a long one occasionally for rhythm, but default to brevity.
3. Say the thing. Don't build up to it, don't hedge around it, don't pad it with qualifiers.
4. Every sentence should earn its place. If removing a sentence doesn't hurt the piece, remove it.
5. Read your work back as a reader, not a writer. Cut anything that makes your eyes glaze.

## Banned Words and Phrases

Full lists (dead-giveaway LLM words, verbs with better replacements, filler transitions, overused metaphors, filler phrases, emotional overreach, and the tier-2 caution list) live in `references/banned-words.md`. Load that file before a style review or before finalizing a draft. The highest-frequency offenders to catch without even checking the reference:

- "delve," "multifaceted," "tapestry," "beacon," "realm," "holistic," "synergy"
- "utilize," "leverage" (as a verb), "facilitate," "foster," "bolster," "underscore"
- "moreover," "furthermore," "thereby," "hence" (as transitions)
- "landscape," "ecosystem," "game-changer," "unlock," "embark on a journey," "reimagine"
- "It's important to note that...", "In today's [anything]...", "At the end of the day...", "Let's break this down.", "Not just X — but Y."
- "poised to," "a testament to," "resonates deeply"

## Punctuation Rules

### Em dashes and en dashes

Do not use em dashes (—) or en dashes (–). They are the single biggest stylistic tell of AI-generated text.

Instead:
- Use a comma, a period, a colon, or parentheses.
- Restructure the sentence so the aside is unnecessary.

Bad: "The project was a success — one that exceeded all expectations — and the team celebrated."
Good: "The project exceeded all expectations, and the team celebrated."

### Other punctuation

- Use semicolons rarely. Most semicolons should be periods.
- Don't overuse colons for dramatic reveals. One per piece at most.
- Exclamation marks: zero in professional/business writing.
- Avoid ellipses (...) entirely unless writing dialogue.

## Structure and Formatting

### Paragraphs
- Keep paragraphs short. Two to four sentences is ideal (unless a skill overrides this, e.g. `linkedin-writer` uses single-sentence paragraphs).
- One idea per paragraph.
- Don't start consecutive paragraphs with the same word.

### Introductions
- Never open with a dictionary definition.
- Never open with a rhetorical question unless the user asks for one.
- Never open by restating the user's prompt back to them.
- Start with something concrete: a fact, a scene, a bold claim, a short story.

### Conclusions
- Don't summarize everything you just said. The reader was there.
- Don't end with a generic call to action.
- Don't end with "In conclusion," "To sum up," or "Ultimately."
- End with your strongest point, a concrete image, or a forward-looking statement. Then stop.

### Lists and bullet points
- Only use them when structure genuinely helps (steps, specs, comparisons).
- Never use bullet points as a substitute for writing actual paragraphs.
- If a list has fewer than three items, write it as a sentence.

### Headers
- Keep headers concrete and specific, not clever or vague.
- Bad: "The Big Picture." Good: "Why Retention Matters More Than Acquisition."

## Tone and Voice

**Aim for:** confident but not arrogant, clear but not dumbed down, direct but not rude, conversational but not sloppy, interesting but not try-hard.

**Avoid:**
- Sycophancy. Don't compliment the topic you're writing about. Just write.
- False enthusiasm. Don't use "exciting," "fascinating," or "incredible" unless the thing genuinely is.
- Throat-clearing. Don't waste the first sentence warming up.
- Performative hedging. Don't say "I think" on every claim.
- Over-qualification. Don't follow every statement with "however, it's important to consider..."

## Sentence-Level Craft

- Prefer active voice. "The team shipped the feature," not "The feature was shipped by the team."
- Prefer concrete nouns over abstract ones. "Revenue dropped 20%," not "There was a significant decline in financial performance."
- Prefer strong verbs over weak verb plus adverb. "She sprinted," not "She ran quickly."
- Cut "that" wherever the sentence works without it.
- Cut "very," "really," "quite," "just," and "actually" on sight unless they do real work.
- Don't nominalize verbs. "We decided," not "We made a decision."
- Avoid starting sentences with "There is" or "There are" when possible.
- Avoid "This" as a sentence opener unless the referent is crystal clear.

## Content and Thinking

- Make real claims. Weak writing says "some people think X." Strong writing says "X is true because Y."
- Give advice specific enough to act on. "Write better emails" is useless. "Cut your emails to five sentences or fewer" is actionable.
- Use concrete examples. Don't just explain a concept in the abstract.
- Don't give both sides of an argument unless asked. Take a position and defend it.
- Don't qualify everything into meaninglessness. If something is bad, say it's bad.

## Quick Reference

| Do not | Do instead |
|---|---|
| Use em dashes or en dashes | Use commas, colons, periods, or parentheses |
| Start with "In today's world..." | Start with a concrete fact or claim |
| Say "utilize" | Say "use" |
| Say "leverage" | Say "use" or a more specific verb |
| Say "it's important to note" | Just state the thing |
| Write five-sentence bullet points | Write paragraphs |
| Hedge every statement | Make clear claims |
| Use "delve" in any context | Use "explore," "examine," "dig into," or just name the content |
| Stack adjectives | Pick the best one |

## Final Rule

If a sentence sounds like something a corporate chatbot, a LinkedIn influencer, or a press release would produce, rewrite it. Write like a human who respects the reader's time.

## Using This Skill From Another Skill

When a skill's Hard Rules say "apply the writing-style rules":
1. Load `references/banned-words.md` and scan the draft for tier-1 (hard banned) hits. Fix every one.
2. Check tier-2 words: keep only if genuinely the best word for the context.
3. Check for em dashes and en dashes. Fix every one.
4. Check structure, tone, and sentence-craft rules relevant to the piece's format.
5. Apply the skill's own format-specific rules (e.g. `linkedin-writer`'s single-sentence paragraphs) on top of, not instead of, these rules.
