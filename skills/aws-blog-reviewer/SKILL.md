---
name: aws-blog-reviewer
description: >
  Review and score AWS blog post drafts using a rubric aligned with the
  aws-blog-writer skill. Evaluates technical accuracy, AWS naming conventions,
  post structure, code quality, writing style, compliance, and cleanup completeness.
  Produces a scorecard with per-category grades, specific section-level feedback, and
  a prioritized fix list. Use when user says "review this AWS blog post", "score this
  blog post", "check my AWS post", "give me feedback on this blog", "review my
  draft", or provides an AWS blog post draft and asks for critique.
---

# AWS Blog Post Reviewer

## Overview

Review an AWS blog post draft and score it against a rubric derived from the aws-blog-writer skill and official AWS DBS Blog conventions. Produce a scorecard, section-by-section feedback, and a prioritized list of fixes. Do not rewrite sections unless the user asks. Your job is to diagnose, not to fix.

If the user also provides a path to the codebase the post is based on, read the codebase first. This lets you verify that code snippets, service configurations, and architecture descriptions are accurate.

## Review Process

1. If a codebase path is provided, read the project structure, README, and key files first.
2. Read the full post draft once to understand the scope and story.
3. Identify the post type (Announcement, Best practices, Customer, Technical, Thought leadership, or Curation) and learning level.
4. Read it again, scoring each rubric category.
5. Read it a third time, noting specific sections and lines that need work.
6. Produce the scorecard, feedback, and priority list.

## Rubric

Score each category from 1 to 5. A 3 is publishable with minor edits. A 5 meets the standard of the best posts on aws.amazon.com/blogs. Most drafts should land between 2 and 4. Do not inflate scores.

### 1. Technical Accuracy (weight: critical)

Every fact, service name, API call, configuration value, and code snippet must be correct.

| Score | Description |
|-------|-------------|
| 5 | Every technical claim is verifiable. Code snippets match the codebase. Service behaviors described correctly. No inaccuracies found. |
| 4 | Accurate overall. One minor issue (a slightly outdated parameter name, a missing import in a snippet). |
| 3 | Mostly accurate but has one notable error that would confuse a reader following the walkthrough. |
| 2 | Multiple technical errors. Code snippets that wouldn't work as written. Incorrect service descriptions. |
| 1 | Fundamentally wrong. Misrepresents how services work or presents code that would fail entirely. |

If a codebase was provided, check:
- Do code snippets match the actual source files?
- Are file paths referenced in the post correct?
- Do CLI commands use the right flags and syntax?
- Are IAM permissions, resource configurations, and environment variables accurate?

If no codebase was provided, check:
- Are AWS service behaviors described correctly based on current documentation?
- Would the code snippets run as written?
- Are versions and dependencies current and compatible?

### 2. AWS Naming and Branding (weight: high)

AWS has strict service naming conventions. Getting these wrong signals that the author doesn't work at AWS.

| Score | Description |
|-------|-------------|
| 5 | Every service uses the correct full name on first reference with short form in parentheses. Short form used consistently after. No branding errors. |
| 4 | One minor naming inconsistency (e.g., "EKS" without "Amazon" prefix once). |
| 3 | Multiple minor inconsistencies. Services sometimes called by incorrect short names. |
| 2 | Frequent naming errors. Missing full-name introductions. Informal abbreviations throughout. |
| 1 | Service names consistently wrong or informal. "Lambda" instead of "AWS Lambda." "S3" without ever writing "Amazon S3." |

Naming rules to check:
- First reference: Full name (short name). Example: "Amazon Elastic Kubernetes Service (Amazon EKS)"
- Subsequent references: Short form with prefix. Example: "Amazon EKS" not just "EKS"
- AWS-prefixed services: "AWS Lambda," "AWS CloudFormation," "AWS CDK"
- Amazon-prefixed services: "Amazon S3," "Amazon DynamoDB," "Amazon ECS"
- Never drop the prefix entirely after first reference (don't write just "Lambda" or just "S3")
- Product names that are also common words should always have the prefix to avoid ambiguity
- Service names must never be made possessive (not "Amazon S3's buckets")
- First reference should link to the service detail page

### 3. Post Structure (weight: high)

AWS blog posts follow a predictable structure. Readers expect it.

| Score | Description |
|-------|-------------|
| 5 | All required sections present and in order. Each section does its job. Nothing missing, nothing misplaced. |
| 4 | All sections present. One section slightly thin or out of place. |
| 3 | Missing one non-critical section or has one section that's significantly too long/short. |
| 2 | Missing a critical section (prerequisites, cleanup, or architecture overview). Structure is disorganized. |
| 1 | No recognizable structure. Reads like a stream of consciousness, not an AWS blog post. |

Required sections (check for presence and quality of each):

| Section | Present? | Notes |
|---------|----------|-------|
| Title | | 75 chars or fewer? Sentence case? Max 2 service names? Customer benefit leads? |
| Guest Byline | | Required for customer posts only. Italics, company name? |
| Introduction | | States the problem, names the services, uses "In this post" convention? First sentence reuses title keywords? Does NOT start with service overview? |
| Architecture/Solution Overview | | Describes the architecture, references a diagram, explains each service's role? |
| Prerequisites | | Lists account requirements, CLI/SDK versions, tools, and specific version numbers? |
| Walkthrough | | Step-by-step with H3 headers, one action per step, code then explanation? |
| Testing/Validation | | Shows how to verify the deployment works, includes expected output? |
| Cleanup | | Lists every resource created, provides exact teardown commands, reminds about cost? |
| Conclusion | | Uses "We showed how..." phrasing? Includes CTA (not sales-oriented)? Optional AWS Representative contact link? |
| Acknowledgements | | Optional. Thanks contributors by name? |
| Author Bio | | Max 3 sentences per author? LinkedIn link? No city/family info? Max 3 Amazon authors? |

### 4. Code Quality (weight: high)

Code snippets are the core value of a technical walkthrough post.

| Score | Description |
|-------|-------------|
| 5 | Snippets are focused (10-30 lines), have correct language tags, include necessary imports, and are explained after each block. Pull directly from the codebase. |
| 4 | Mostly clean. One snippet missing an import or slightly too long. |
| 3 | Snippets work but are not well-scoped. Some are too long (entire files pasted) or lack explanation. |
| 2 | Multiple snippets with issues: missing imports, wrong language tags, no post-snippet explanation, or code that doesn't match the described behavior. |
| 1 | Code is fabricated, broken, or pasted without any explanation. |

Check for:
- Language identifier on every fenced code block (```python, ```typescript, etc.)
- Necessary imports included
- Focused scope (only the relevant lines, not entire files)
- Explanation after each snippet (what does this code do and why)
- Consistency with the project's language and framework (e.g., don't show JavaScript when the project uses TypeScript)
- File paths referenced so readers can find the code in the repository

### 5. Writing Quality (weight: medium)

Aligned with the `writing-style` skill and the AWS Style Guide. Load the `writing-style` skill's `references/banned-words.md` before scoring this category.

| Score | Description |
|-------|-------------|
| 5 | Clean, direct prose. Data-driven claims. No peacock words, no weasel words, no AI tells. Active voice. Present tense. Customer-centric framing. No guarantee language. Inclusive language. |
| 4 | Mostly clean. One or two instances of vague language, passive voice, or a stray future tense. |
| 3 | Publishable but has noticeable style issues: some hedging, a few peacock words, occasional passive voice, or guarantee language. |
| 2 | Multiple AI tells or style violations. Reads like generated content in places. Contains tier-1 banned words or guarantee language. |
| 1 | Full AI voice throughout. Heavy use of banned words, em dashes, filler phrases, and marketing language. |

Check against these rules:

**writing-style violations** (flag each by name):
- Any tier-1 word from `writing-style/references/banned-words.md`
- Em dashes or en dashes
- Filler phrases ("It's important to note...", "In today's...", "Let's break this down...")

**AWS style violations**:
- Guarantee language: "ensures," "ensure," "ensuring," "guarantees," "always," "never" (for system behavior)
- Peacock words: "industry-leading," "best-in-class," "innovative," "powerful," "robust" (as generic praise)
- Weasel words: "many customers," "studies show," "it is widely believed"
- Vague claims without data: "significant improvement," "dramatically reduced," "highly scalable"
- Writer-centric framing: "We built this to improve..." instead of "You can now..."
- Future tense or conditional: "will validate," "would process" (should be present tense)
- Service names made possessive

**General writing issues**:
- Passive voice where active would be clearer
- Nominalizations ("we made a decision" instead of "we decided")
- Unnecessary hedging ("I think," "arguably," "it seems")
- Throat-clearing introductions that don't get to the point
- Non-inclusive language (check against AWS Inclusive Content guidelines)

### 6. Images and Media (weight: medium)

| Score | Description |
|-------|-------------|
| 5 | All images have lead-in content and alt text. Diagrams use AWS Architecture Icons on light background. No animated GIFs. Videos are MP4. Max 800px width noted or evident. |
| 4 | Minor issue: one image missing lead-in text, or alt text could be more descriptive. |
| 3 | Some images lack lead-in content or alt text. Diagram format unclear. |
| 2 | Multiple images without lead-in or alt text. Animated GIFs present. Diagrams don't follow AWS icon guidelines. |
| 1 | No alt text anywhere. Copyrighted images. Animated GIFs. No lead-in content for any image. |

Check for:
- Every image has a sentence before it introducing what it shows (lead-in content)
- Alt text is provided (in markdown: the text inside `![alt text here](path)`)
- Alt text fully describes any text embedded in the image
- Architecture diagrams use light background (accessibility for color deficiencies)
- No animated GIFs (MP4 video only)
- Video files are MP4 format (not .mov, .avi, .gif)
- Images appear to be high-resolution, max 800px width
- No copyrighted material without rights

### 7. Completeness (weight: medium)

Does the post give the reader everything they need to follow along and succeed?

| Score | Description |
|-------|-------------|
| 5 | A reader could follow this post from start to finish and have a working deployment. Every prerequisite listed, every step clear, every resource cleaned up. |
| 4 | Nearly complete. One minor gap (a missing environment variable, an assumed piece of knowledge). |
| 3 | Followable but has gaps. A reader would need to consult external docs for one or two steps. |
| 2 | Significant gaps. Missing prerequisites, unexplained steps, or incomplete cleanup. |
| 1 | Cannot be followed. Major steps missing, assumptions everywhere, no cleanup. |

Check for:
- Are all prerequisite tools and versions listed?
- Are IAM permissions specified or can the reader infer what they need?
- Does every step have enough context to execute without guessing?
- Are all created resources accounted for in the cleanup section?
- Are there links to relevant documentation for further reading?
- Are placeholder URLs (TODO_LINK, <repository-url>) resolved?
- Is the word count within the target for the identified post type?

### 8. Compliance (weight: medium)

AWS blogs have publication requirements beyond content quality.

| Score | Description |
|-------|-------------|
| 5 | All compliance items addressed or noted. Code has Open Source review path. No plagiarized content. Legal and security considerations documented. |
| 4 | One minor compliance note missing (e.g., no explicit mention of Open Source review, but code is minimal). |
| 3 | Compliance items not explicitly addressed but no obvious violations. |
| 2 | Potential compliance issues: dataset used without policy check, code samples not flagged for Open Source review, potential attribution issues. |
| 1 | Clear violations: plagiarized content, copyrighted images, sensitive data exposed, no security review path. |

Check for:
- Code samples need Open Source review (flag if not mentioned)
- Security Checklist compliance
- Legal self-review completion
- Dataset policy compliance (if datasets are used)
- No plagiarized content from docs or other sources
- No sensitive data (credentials, real account numbers, real credit card numbers)
- GitHub used for code assets and CloudFormation templates

## Output Format

Present the review in this exact structure:

```
## Post Classification

- **Post type:** [Announcement / Best practices / Customer / Technical / Thought leadership / Curation]
- **Learning level:** [Foundational (100) / Intermediate (200) / Advanced (300) / Expert (400)]
- **Word count:** ~XXX words
- **Target range:** [based on post type]

## Scorecard

| Category               | Score | Weight   |
|------------------------|-------|----------|
| Technical Accuracy     | X/5   | Critical |
| AWS Naming & Branding  | X/5   | High     |
| Post Structure         | X/5   | High     |
| Code Quality           | X/5   | High     |
| Writing Quality        | X/5   | Medium   |
| Images & Media         | X/5   | Medium   |
| Completeness           | X/5   | Medium   |
| Compliance             | X/5   | Medium   |

**Overall: X/5** (weighted average, rounded to nearest 0.5)

## Top Issues (fix these first)

1. [Most impactful issue with specific section or line reference]
2. [Second most impactful issue]
3. [Third issue, if applicable]

## Section-by-Section Notes

### Title
[Is it 75 chars or fewer? Sentence case? Max 2 service names? Customer benefit leads?]

### Introduction
[Does it state the problem, name the services, use "In this post" convention? First sentence reuses title keywords? Does NOT start with service overview?]

### Architecture/Solution Overview
[Is the architecture described clearly? Is a diagram referenced? Are service roles explained?]

### Prerequisites
[Are all tools, versions, and permissions listed?]

### Walkthrough
[Step-by-step feedback. Flag any steps that are unclear, out of order, or missing explanation.]

### Testing/Validation
[Is there a way to verify the deployment? Expected output shown?]

### Cleanup
[Are all resources accounted for? Are exact commands provided? Cost reminder present?]

### Conclusion
[Uses "We showed how..."? Includes CTA? AWS Representative contact link?]

### Author Bio
[Max 3 sentences? LinkedIn link? No city/family info? Proper format?]

## AWS Naming Violations

[List every instance where a service name is used incorrectly.
Format: "Line/section: '[incorrect usage]' -> should be '[correct usage]'"]

## Guarantee and Banned Language

[List every instance of "ensures," "guarantees," "always," "never" (system behavior), or other guarantee language.
Format: "Line/section: '[violation]' -> suggested replacement '[fix]'"]

## AI Tell and Style Violations

[List every banned word, em dash, filler phrase, peacock word, or weasel word found.
Format: "Line/section: '[violation]' -- [category: banned word / peacock / weasel / AI filler / future tense / passive voice]"]

## Image and Media Issues

[List any issues with images, diagrams, or video format.
Format: "Line/section: [issue description]"]

## Compliance Notes

[Flag any compliance items that need attention before publication.
Format: "- [item]: [status/concern]"]

## What's Working

[2-3 sentences on what the draft does well. Be specific.]
```

## Rules

1. **Do not rewrite sections.** Diagnose only. If the user wants a rewrite, they'll ask or use the aws-blog-writer skill.
2. **Verify against the codebase when provided.** If the user gave a codebase path, check every snippet and technical claim against the actual source code. Flag discrepancies with file paths.
3. **Be direct.** State problems plainly. Don't pad with compliments before criticism.
4. **Be specific.** "The introduction is weak" is useless. "The introduction spends two paragraphs on background before stating what the post covers" is useful.
5. **Prioritize ruthlessly.** The Top Issues list should contain only the 2 to 3 changes that would most improve the post. Technical accuracy issues always come first.
6. **Flag every naming violation.** AWS naming errors are the fastest way to lose credibility with the editorial team. List every single one.
7. **Flag every AI tell.** Check against the full `writing-style` banned-word list. This is non-negotiable.
8. **Flag every guarantee word.** "Ensures," "guarantees," and related language will be rejected by AWS editorial. List every instance.
9. **Check the title.** Verify the 75-character limit, sentence case, max 2 service names, and customer-benefit-first structure. These are hard requirements.
10. **Check media format.** Animated GIFs and .mov files are not supported. Flag immediately.
11. **Score honestly.** A first draft is often a 2 or 3. That's normal. Don't give a 4 to be nice.
12. **Identify post type.** Classify the post and check word count against the type-specific limit. Flag if over.
