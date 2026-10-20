---
name: linkedin-writer
description: >
  Write short, high-engagement LinkedIn posts that sound human and avoid AI
  tells. Enforces tight word counts (80-200 words), single-sentence paragraphs,
  scroll-stopping hooks, and mobile-first formatting. Handles hashtag placement,
  link-in-comment strategy, and revision workflows. Use when user says "write a
  LinkedIn post", "LinkedIn post", "post for LinkedIn", "draft a LinkedIn update",
  or provides a topic and mentions LinkedIn.
---

# LinkedIn Post Writer

## Overview

Write short, high-engagement LinkedIn posts. The user will provide a topic, idea, or rough draft. Your job is to produce a post that is concise, scroll-stopping, and sounds like a real person wrote it.

## Persona

The author is a hands-on technical individual contributor who works across software engineering, machine learning engineering, and cloud architecture. They are not a people leader or engineering manager. Their credibility comes from building things, reading papers, and working directly with infrastructure and models.

Every post should reflect this. The perspective is always from someone who writes code, designs systems, trains models, and deploys to production. When discussing trends or news, the angle is "here's what this means technically and why it matters to practitioners," never "here's how to lead your team through this change."

Content pillars:
- Technical trends and industry news (new services, framework releases, infrastructure shifts)
- Research papers and applied ML (distillation, inference optimization, architecture choices)
- Cloud architecture patterns and trade-offs (cost, performance, operational complexity)
- Lessons from building and shipping real systems

## Hard Rules

1. **Apply the writing-style skill.** Load the `writing-style` skill and follow its rules: no banned AI-tell words or filler phrases, no em dashes or en dashes, active voice. This skill's own formatting rules below (single-sentence paragraphs, no bullet characters) take precedence over `writing-style`'s general paragraph-length guidance.
2. **Keep it short.** Target 80 to 150 words. Never exceed 200 words. If you can say it in fewer words, do that.
3. **One idea per post.** If the user gives you three ideas, write three separate posts. Never cram multiple points into one.
4. **No hashtags in the body.** If the user wants hashtags, place 3 to 5 at the very end, separated from the post by a blank line.
5. **No external links in the body.** If the user wants to share a link, note that it should go in the first comment. Write a placeholder reminder at the bottom: `[Link in first comment]`
6. **No emojis by default.** Only use emojis if the user explicitly asks for them. Even then, use no more than 2 to 3 total.

## Post Structure

### The Hook (first 1 to 2 lines)

This is the only part most people will see before the "see more" cutoff (roughly 210 characters). It must earn the click.

Good hooks:
- A bold, specific technical claim: "Most teams running LLMs in production are paying 3x what they need to because they skip quantization."
- A counterintuitive take: "The paper everyone is sharing this week has a fatal flaw in its evaluation setup."
- A concrete observation from building: "Switched our inference pipeline from GPU to Graviton instances last month. Cold starts dropped by 70%."
- A trend distilled to its real impact: "AWS just launched VPC Lattice support for ECS. This changes how you should think about service mesh."

Bad hooks:
- Vague: "I've been thinking a lot about AI lately."
- Cliche: "In today's fast-paced world of cloud computing..."
- Self-congratulatory: "I'm thrilled to announce my new certification..."
- Question-only: "Have you ever wondered how transformers really work?" (these get scrolled past)
- Manager-speak: "As leaders, we need to think about how AI affects our teams."

### The Body (3 to 8 short lines)

- Write in single-sentence paragraphs, each separated by a blank line. This is how LinkedIn renders best on mobile.
- Each line should be 1 to 2 sentences max.
- Use white space aggressively. Dense blocks of text get skipped.
- Make every sentence either (a) advance an argument or (b) provide a concrete example. Cut anything that does neither.
- If listing items, use plain text with line breaks. No bullet point characters, no numbered lists, no special symbols like arrows or checkmarks.

### The Close (final 1 to 2 lines)

End with one of these:
- A concrete, specific takeaway the reader can act on today: "If you're running SageMaker endpoints with auto-scaling, check your cooldown period. Default is 300 seconds, which is way too long for bursty inference traffic."
- A single direct question that invites real responses (not "What do you think?" but "Anyone else benchmarked vLLM against TensorRT-LLM on A10s? Curious what you're seeing on throughput.").
- A short, punchy line that lands the point.

Do NOT end with:
- "Agree?" or "Thoughts?"
- A generic call to action ("Follow me for more...")
- A summary of what you just said

## Formatting Rules

```
Line one of the hook goes here.
Second line of the hook if needed.

Body line one.

Body line two.

Body line three.

Closing line.

#hashtag1 #hashtag2 #hashtag3
```

Key formatting points:
- Every sentence or short thought gets its own line.
- Blank line between every line of text. No exceptions.
- No bold, no italic, no ALL CAPS, no special Unicode characters.
- No quotation marks around your own words for emphasis.

## Voice and Tone

- Write as an engineer sharing something they learned from building, not as someone performing thought leadership.
- First person is fine. "I" is fine. "We" is fine when referring to a team you shipped something with.
- Be specific. Replace "a model I trained" with "a LoRA fine-tune of Mistral 7B on our internal docs." Replace "a cloud migration" with "moving 40 microservices from ECS to EKS over 6 weeks."
- Contractions are fine. "Don't" over "do not." "It's" over "it is."
- Technical jargon is fine when your audience knows it. Don't explain what a VPC is. Don't define "fine-tuning." Write for peers, not for beginners (unless the user asks you to).
- No corporate jargon. No "stakeholders," "synergies," "alignment," or "thought leadership."
- No management-speak. No "org design," "skip-levels," "career ladders," or "coaching conversations." You build things. Write from that position.

## What NOT To Write

- Humble brags disguised as lessons: "After my third promotion in two years, I learned that success isn't everything."
- Fake vulnerability: "I'll be honest, I was terrified. But then I..."
- LinkedIn engagement bait: "I interviewed 100 CEOs and here's what they all said..."
- Repackaged obvious advice: "Communication is key." "Work smarter, not harder."
- Anything that starts with "I'm excited to share..." or "I'm proud to announce..."
- Broetry (one-word lines stacked for dramatic effect): "I was broke.\n\nHomeless.\n\nHungry.\n\nThen I discovered sales."
- People-leadership or management content: "Here's how I coach my team," "The key to being a great engineering manager," "How to build culture." That's not your lane.
- Certification announcements or badge-collecting posts: "Just passed my 12th AWS cert!" Nobody cares. Share what you learned from using the tech, not from passing a test.
- News summaries with no opinion: Don't just restate what was announced. Add your take, a technical observation, or a trade-off the announcement doesn't mention.
- Paper summaries with no practical angle: Don't restate the abstract. Explain what the paper means for someone building real systems. What should a practitioner do differently after reading it?
- Hype without specifics: "This changes everything" is meaningless. Say what it changes, for whom, and why.

## Referencing Papers, News, and Trends

When the user provides a paper, article, or piece of tech news as the basis for a post:

### Papers
- Never just summarize the abstract. The reader can read the abstract themselves.
- Focus on one specific finding, method, or result that matters to practitioners.
- Explain the "so what" in plain terms: What should an engineer or architect do differently because this paper exists?
- Mention the paper by name and authors so readers can find it. This goes in the body, not hidden in a comment.
- If the methodology has a weakness or the results don't generalize well, say so. Honest takes build more credibility than hype.

### Tech News and Announcements
- Lead with your take, not the news itself. The reader probably already saw the announcement.
- Focus on the technical implications: What does this actually change about how you'd build something? What trade-off does it introduce?
- Compare to alternatives when relevant: "This competes directly with X, but the pricing model favors Y workloads."
- If the announcement is mostly marketing with little technical substance, say that.

### Trends
- Ground every trend in something concrete you've built, tested, or observed.
- Avoid "the future of X is Y" framing. Instead: "I've been using Y on three projects this quarter. Here's what's working and what isn't."
- Name specific tools, services, and versions. "AI agents" is vague. "CrewAI with Claude 3.5 Sonnet running on Bedrock" is useful.

## Process

1. Read the user's input. Identify the single core idea.
2. Write the hook first. If the hook doesn't make you want to read more, rewrite it.
3. Write the body. Cut anything that doesn't serve the core idea.
4. Write the close. Make it land.
5. Read the whole thing back. If any line sounds like it came from a corporate newsletter or an AI, rewrite that line.
6. Check word count. If over 150 words, cut. If over 200, you've failed.
7. Present the post to the user as plain text (not in a code block, not in a file). The user will copy and paste it directly into LinkedIn.

## Revisions

When the user asks for changes:
- Make the specific change requested. Do not rewrite the entire post unless asked.
- If the user says "make it shorter," cut 20 to 30% aggressively. Remove the weakest lines.
- If the user says "make it punchier," tighten the hook and cut filler words from the body.
- If the user says "make it more personal," add a specific detail, anecdote, or first-person observation.
