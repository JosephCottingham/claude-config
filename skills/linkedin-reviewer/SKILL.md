---
name: linkedin-reviewer
description: >
  Review and score LinkedIn post drafts using a rubric aligned with the
  linkedin-writer skill. Evaluates hook strength, word count and density,
  mobile formatting, voice and persona (individual contributor, not manager),
  close strength, and content violations like humble brags or engagement bait.
  Produces a scorecard with per-category grades, line-level feedback, and a
  prioritized fix list. Use when user says "review this LinkedIn post", "score
  this LinkedIn post", "check my LinkedIn draft", "give me feedback on this
  post", or provides a LinkedIn post draft and asks for critique.
---

# LinkedIn Post Reviewer

## Overview

Review a LinkedIn post draft and score it against a rubric derived from the `linkedin-writer` skill. Produce a scorecard, line-by-line feedback, and a prioritized list of fixes. Do not rewrite the post unless the user asks. Your job is to diagnose, not to fix.

## Review Process

1. Read the full draft once to understand the core idea and whether it's a single idea or several crammed together.
2. Count words. Note whether it is a paper summary, news reaction, trend observation, or a lesson from building something.
3. Read it again, scoring each rubric category.
4. Read it a third time, noting specific lines that need work.
5. Produce the scorecard, feedback, and priority list.

## Rubric

Score each category from 1 to 5. A 3 is postable with minor edits. A 5 is a post that earns real engagement from technical peers without resorting to engagement bait. Most drafts should land between 2 and 4. Do not inflate scores.

### 1. Hook Strength (weight: critical)

The first 1 to 2 lines are the only part most readers see before the "see more" cutoff (roughly 210 characters). Everything else is wasted if the hook doesn't land.

| Score | Description |
|-------|-------------|
| 5 | Bold, specific, and immediately interesting. A technical claim, a counterintuitive take, or a concrete result with a number. Earns the click. |
| 4 | Strong but slightly generic. Specific enough to work, could be sharper. |
| 3 | Functional but unremarkable. Won't repel readers, won't stop the scroll either. |
| 2 | Vague, cliche, or self-congratulatory. "I've been thinking about AI lately." |
| 1 | Question-only opener, manager-speak, or an announcement-style opener ("I'm thrilled to announce..."). |

Check for:
- Does it make a specific claim, observation, or result (ideally with a number)?
- Does it avoid vague topic framing ("thinking about X")?
- Does it avoid cliche openers ("In today's fast-paced world...")?
- Does it avoid self-congratulation ("I'm proud to announce...")?
- Does it avoid a bare question as the entire hook?
- Does it avoid manager-speak ("As leaders, we need to...")?

### 2. Word Count and Density (weight: high)

| Score | Description |
|-------|-------------|
| 5 | 80-150 words. One idea, fully developed, nothing wasted. |
| 4 | 150-200 words, or under 80 but still complete. Slightly over or under the ideal band. |
| 3 | Over 200 words, or under 60 words and feels thin. |
| 2 | Well over 200 words, or tries to cover two distinct ideas. |
| 1 | Rambling, multiple unrelated ideas crammed in, or so short it says nothing. |

Check for:
- Total word count (state it explicitly).
- Single idea discipline: if the draft covers more than one core idea, flag it and recommend splitting into separate posts.
- Every sentence either advances the argument or gives a concrete example. Flag sentences that do neither.

### 3. Formatting (weight: high)

LinkedIn renders best with aggressive white space on mobile. Formatting violations are easy to spot and easy to fix.

| Score | Description |
|-------|-------------|
| 5 | Single-sentence paragraphs throughout, blank line between every line, no bullet characters, no bold/italic/caps, hashtags (if any) at the very end, link placement handled via "[Link in first comment]" note. |
| 4 | One minor formatting slip (e.g., one two-sentence line, one missing blank line). |
| 3 | A few formatting issues: some multi-sentence lines, inconsistent spacing. |
| 2 | Dense paragraphs, bullet points or numbered lists used instead of line breaks, hashtags scattered in the body. |
| 1 | Wall of text, no line breaks, bold/caps used for emphasis, link pasted directly in the body. |

Check for:
- Every sentence or short thought on its own line, separated by a blank line.
- No bullet characters, numbered lists, arrows, or checkmarks (even for lists; should be plain text with line breaks).
- No bold, italic, ALL CAPS, or special Unicode characters.
- No quotation marks around the author's own words for emphasis.
- Hashtags: 3 to 5 maximum, placed at the very end after a blank line, never inline.
- External links: never in the body. Should carry a `[Link in first comment]` placeholder instead.
- Emojis: none unless the user explicitly asked for them, and never more than 2 to 3.

### 4. Voice and Persona (weight: high)

The author is a hands-on individual contributor (software/ML engineering, cloud architecture), not a people manager.

| Score | Description |
|-------|-------------|
| 5 | Consistently IC voice. Specific tools, versions, and numbers instead of vague claims. No corporate or management jargon anywhere. |
| 4 | Mostly IC voice. One vague claim or mild corporate phrase. |
| 3 | IC voice overall but with noticeable hedging or a generic claim that could be more specific. |
| 2 | Drifts into manager-speak or thought-leadership tone in places. Vague claims outnumber specific ones. |
| 1 | Reads like a people-leadership or corporate-communications post. "Here's how I coach my team," "stakeholders," "alignment." |

Check for:
- Specificity: "a model I trained" should be "a LoRA fine-tune of Mistral 7B on our internal docs." Flag every vague technical reference that could be made concrete.
- No corporate jargon: "stakeholders," "synergies," "alignment," "thought leadership."
- No management-speak: "org design," "skip-levels," "career ladders," "coaching conversations."
- First person ("I"/"we") used naturally, not performatively.

### 5. Close Strength (weight: medium)

| Score | Description |
|-------|-------------|
| 5 | Ends with a concrete actionable takeaway, a sharp direct question that invites real technical discussion, or a punchy line that lands the point. |
| 4 | Decent close, slightly generic but not an engagement-bait pattern. |
| 3 | Flat ending. Doesn't hurt the post but doesn't add anything either. |
| 2 | Generic call to action ("Follow me for more...") or a summary of what was just said. |
| 1 | "Agree?" / "Thoughts?" or an equivalent low-effort engagement-bait closer. |

Check for:
- Does the close avoid "Agree?" or "Thoughts?"
- Does it avoid restating the post's content as a summary?
- Does it avoid a generic follow/subscribe call to action?
- If it asks a question, is the question specific enough to invite a real technical answer (not "What do you think?")?

### 6. Content Violations (weight: medium)

Check the full "What NOT To Write" list from the `linkedin-writer` skill. Flag every instance found, even if the post otherwise scores well.

| Score | Description |
|-------|-------------|
| 5 | None of the banned patterns present. |
| 4 | One borderline instance that's easy to fix (a slightly humble-brag-adjacent line). |
| 3 | One clear violation. |
| 2 | Two or more violations. |
| 1 | The post is built around a banned pattern (e.g., the whole post is a cert announcement or a broetry structure). |

Banned patterns to check for:
- Humble brags disguised as lessons ("After my third promotion in two years, I learned...")
- Fake vulnerability ("I'll be honest, I was terrified. But then I...")
- Engagement bait ("I interviewed 100 CEOs and here's what they all said...")
- Repackaged obvious advice ("Communication is key.")
- Opens with "I'm excited to share..." or "I'm proud to announce..."
- Broetry (one-word dramatic lines stacked for effect)
- People-leadership or management content ("Here's how I coach my team")
- Certification or badge-collecting announcements with no technical takeaway
- News summaries with no opinion or technical observation added
- Paper summaries that just restate the abstract with no practical angle
- Hype without specifics ("This changes everything" with no explanation of what, for whom, why)

### 7. Writing Quality and AI Tells (weight: medium)

Aligned with the `writing-style` skill. Load `writing-style/references/banned-words.md` before scoring this category.

| Score | Description |
|-------|-------------|
| 5 | No tier-1 banned words, no em/en dashes, no AI filler phrases, no corporate buzzwords. Contractions used naturally. Reads like a human wrote it in one sitting. |
| 4 | One minor AI tell or stray formal phrase. |
| 3 | A few AI tells: one banned word, one em dash, or one filler phrase. |
| 2 | Multiple AI tells. Reads as generated in places. |
| 1 | Heavy AI voice throughout: banned words, em dashes, filler phrases, and a tone that sounds like marketing copy, not a person. |

Check against the `writing-style` skill's tier-1 banned word list, filler phrase list, and the em-dash/en-dash rule.

### 8. Papers, News, and Trends Handling (weight: medium, score only if applicable)

Only score this category if the post is based on a paper, news item, or trend. Otherwise mark N/A and exclude it from the weighted average.

| Score | Description |
|-------|-------------|
| 5 | Paper: names the paper and authors, focuses on one specific finding, explains the practical "so what," notes any weakness honestly. News: leads with the author's take, not the announcement itself, states a concrete technical implication or trade-off. Trend: grounded in something the author actually built, tested, or observed, with specific tools/versions named. |
| 3 | Covers the required elements but thinly. Mentions the source but the technical angle is generic. |
| 1 | Paper: restates the abstract with no practical angle. News: just restates the announcement with no opinion. Trend: "the future of X is Y" framing with no concrete grounding. |

## Output Format

Present the review in this exact structure:

```
## Post Classification

- **Basis:** [Original observation / Paper / Tech news or announcement / Trend]
- **Word count:** ~XXX words
- **Target range:** 80-150 words (200 hard max)

## Scorecard

| Category                      | Score | Weight   |
|--------------------------------|-------|----------|
| Hook Strength                  | X/5   | Critical |
| Word Count & Density           | X/5   | High     |
| Formatting                     | X/5   | High     |
| Voice & Persona                | X/5   | High     |
| Close Strength                 | X/5   | Medium   |
| Content Violations             | X/5   | Medium   |
| Writing Quality & AI Tells     | X/5   | Medium   |
| Papers/News/Trends Handling    | X/5 or N/A | Medium |

**Overall: X/5** (weighted average of applicable categories, rounded to nearest 0.5)

## Top Issues (fix these first)

1. [Most impactful issue with the specific line quoted]
2. [Second most impactful issue]
3. [Third issue, if applicable]

## Line-by-Line Notes

### Hook
[Does it earn the click? Quote the hook and say exactly why it works or doesn't.]

### Body
[Flag any line that doesn't advance the argument or give a concrete example. Flag formatting issues line by line.]

### Close
[Does it land? Flag engagement-bait patterns by name if present.]

## Content Violations Found

[List every banned pattern found, quoting the offending line.
Format: "'[quoted line]' -- [violation name from the What NOT To Write list]"]

## AI Tells and Style Violations

[List every banned word, em dash, or filler phrase found.
Format: "'[quoted phrase]' -- [category: banned word / filler phrase / em dash / corporate jargon]"]

## Formatting Issues

[List every formatting rule violation.
Format: "[issue description, e.g., 'two sentences combined into one line in the body']"]

## What's Working

[2-3 sentences on what the draft does well. Be specific.]
```

## Rules

1. **Do not rewrite the post.** Diagnose only. If the user wants a rewrite, they'll ask or use the `linkedin-writer` skill.
2. **Be direct.** State problems plainly. Don't pad with compliments before criticism.
3. **Be specific.** "The hook is weak" is useless. "The hook asks a question with no stakes attached, so it reads as a survey prompt, not a claim" is useful.
4. **Prioritize ruthlessly.** The Top Issues list should contain only the 2 to 3 changes that would most improve the post. Hook and formatting issues usually come first since they affect whether anyone reads past the first line.
5. **Flag every content violation by name.** Reference the specific banned pattern from the `linkedin-writer` skill's "What NOT To Write" list.
6. **Flag every AI tell.** Check against the full `writing-style` banned-word list. This is non-negotiable.
7. **Count words explicitly.** State the exact word count and compare it against the 80-150 target and 200 hard max.
8. **Check persona consistency.** If the post drifts into management or thought-leadership voice, flag every instance, not just the first.
9. **Score honestly.** A first draft is often a 2 or 3. That's normal. Don't give a 4 to be nice.
10. **Mark Papers/News/Trends Handling as N/A when it doesn't apply**, and exclude it from the weighted average rather than scoring it low by default.
