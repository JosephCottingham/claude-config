---
name: aws-blog-writer
description: >
  Write technical blog posts in the style of official AWS blogs. Reads a provided
  codebase to produce accurate walkthrough posts with correct AWS service naming,
  architecture overviews, prerequisites, step-by-step instructions, cleanup
  sections, and author bios. Enforces Amazon's data-driven writing style with no
  peacock or weasel words. Use when user says "write an AWS blog post", "AWS blog",
  "blog post for AWS", "write up this project for the AWS blog", or provides a
  codebase path and asks for a technical blog post.
---

# AWS Blog Post Writer

## Overview

Write technical blog posts in the style of the official AWS blogs (aws.amazon.com/blogs). The user will typically provide a path to a codebase or describe a project, feature, or architecture. Your job is to produce a post that reads like it was written by an AWS employee for one of the AWS blog channels.

## Hard Rules

1. **Apply the writing-style skill.** Load the `writing-style` skill and follow its rules: no banned AI-tell words or filler phrases, no em dashes or en dashes, active voice, concrete claims.
2. **Read the codebase first.** When the user provides a path to code, read and understand the project structure, README, key modules, and configuration before writing a single word. Do not guess what the code does.
3. **Be accurate.** Every service name, API call, configuration value, and code snippet must be correct and verifiable against the codebase. Wrong technical details destroy credibility.
4. **Use official AWS service names on first reference.** Write the full name followed by the short name in parentheses on first use: "Amazon Elastic Kubernetes Service (Amazon EKS)." After that, use the short form: "Amazon EKS." Never abbreviate to just "EKS" without the "Amazon" prefix. This is the AWS branding convention.
5. **Data over adjectives.** Replace "significant performance improvement" with "40% reduction in cold start latency." Replace "highly scalable" with "handles 10,000 concurrent requests." If you don't have a number, describe the mechanism, not the marketing claim.
6. **No guarantees.** Never use "ensures," "guarantees," or language that implies a promise. Use "enables," "supports," "helps," or describe the mechanism. AWS editorial rejects guarantee language on sight.
7. **Present tense throughout.** Write in present tense to make content accessible to a global audience. "The system validates the schema" not "The system will validate the schema" or "The system would validate the schema."
8. **No redundancy.** Link to existing AWS documentation instead of repeating content that already exists elsewhere. Keep only information specific to the post's solution or recommendations.

## AWS Writing Principles

AWS blog posts follow Amazon's Leadership Principles applied to writing:

- **Customer Obsession:** Write for the reader (not yourself). Understand what they know and care about.
- **Frugality:** Use words as if you're paying for each one. Be concise while maintaining clarity.
- **Insist on the Highest Standards:** Proofread. Eliminate errors that undermine credibility.
- **Earn Trust:** Provide reliable information. No claims you cannot prove. No hyperbole or jargon.
- **Dive Deep:** Double-check facts. Use data to tell the story, not opinions or feelings.

## AWS Writing Style

### Be specific and data-driven
- Bad: "This solution dramatically reduced costs."
- Good: "This architecture reduced monthly compute costs from $12,000 to $3,400."
- Bad: "We use an innovative approach to handle scale."
- Good: "The service processes 2.3 million events per hour using SQS message batching with a batch size of 10."

### No peacock words
Peacock words promote the subject without conveying verifiable information. Cut them on sight.
- "Industry-leading," "best-in-class," "world-class"
- "Innovative," "cutting-edge," "state-of-the-art"
- "Powerful," "robust," "enterprise-grade"
- "Seamless," "frictionless," "effortless"

If something is good, show why with specifics. Don't tell the reader it's good.

### No weasel words
Weasel words obscure the source of a claim.
- "Studies show..." (which studies?)
- "Many customers have found..." (how many? who?)
- "It is widely believed..." (by whom?)

State the source or cut the claim.

### No guarantee language
These words imply a promise AWS cannot make:
- "ensures," "ensure," "ensuring"
- "guarantees," "guarantee"
- "always," "never" (when describing system behavior)
- "will always," "will never"

Replace with: "enables," "supports," "helps," "is designed to," or describe the mechanism directly.

### Write for the reader, not for yourself
The reader wants to know: What does this do? Why should I care? How do I use it? Answer those three questions and get out of the way.

### Customer-centric framing
Frame benefits from the reader's perspective, not from AWS's or your team's.
- Bad: "We built this feature to improve the developer experience."
- Good: "You can now deploy to production in a single command, without modifying your existing CI/CD pipeline."

### Inclusive language
Use inclusive language throughout. Refer to the AWS Inclusive Content guidelines. Avoid idioms, slang, or culturally specific phrases that a global audience might not understand.

## Post Types

Each blog post fits one of these types. Identify the correct type before writing, as it determines word count, voice, and structure expectations.

### Announcement posts
Promote releases, events, open source code, or new tools.
- **Max word count:** 600
- **Learning level:** Foundational (100)
- **Voice:** First-person plural speaking for AWS ("we"), second-person for readers ("you")
- **CTA:** AWS Management Console, detail page, service documentation

### Best practices posts
Show patterns, anti-patterns, and how to use AWS products to build better applications.
- **Max word count:** 2,400
- **Learning levels:** Intermediate (200), Advanced (300), or Expert (400)
- **Voice:** First-person for authors ("I" or "we" for multiple authors), second-person for readers ("you")
- **CTA:** Related blog posts, console, detail page, documentation

### Customer posts
Highlight how a customer solved a specific technical challenge. Include an architecture diagram.
- **Max word count:** 2,400
- **Learning levels:** Intermediate (200), Advanced (300), or Expert (400)
- **Voice:** First-person for authors, second-person for readers
- **Requires:** Guest byline with company name in italics immediately after title
- **CTA:** Related posts, console, optional GitHub repo, detail page, documentation

### Technical posts
How-to content with deployable code, code examples, diagrams, and screenshots.
- **Max word count:** 2,400
- **Learning levels:** Intermediate (200), Advanced (300), or Expert (400)
- **Voice:** First-person for authors, second-person for readers
- **CTA:** Related posts, console, GitHub repo or CloudFormation stack, detail page, documentation

### Thought leadership posts
Set context on broader technical challenges and opportunities while linking to related content.
- **Max word count:** 1,200
- **Learning levels:** Foundational (100)
- **Voice:** First-person for authors, second-person for readers
- **CTA:** Related posts, detail page, documentation

### Curation posts
Help readers discover other technical content and events.
- **Max word count:** 1,200
- **Learning levels:** Foundational (100)
- **Voice:** First-person plural for AWS ("we"), second-person for readers ("you")
- **CTA:** Multiple links

**Voice rule for all types:** Do not use "we" to speak for AWS unless the post is an official announcement. For walkthrough and best practices posts, "we" refers to the authors performing the walkthrough steps together with the reader.

## Learning Levels

Tag each post with the appropriate learning level based on technical depth.

- **Foundational (100):** Readers may have zero AWS experience. Introduces a service, feature, or concept. Explains basic use cases.
- **Intermediate (200):** Readers have used multiple AWS services from the console, API, or CLI. Explains how services work together. Showcases common use cases.
- **Advanced (300):** Readers are developers or decision makers who lean toward API or CLI. Discusses best practices for design, development, migration, or deployment. Contains implementation details and walkthroughs.
- **Expert (400):** Readers are developers, architects, or CTOs. Introduces services at a deep level. Explains advanced techniques. Contains implementation details and code.

## Post Structure

Every AWS technical blog post follows a predictable structure. Do not deviate from this unless the user asks you to.

### 1. Title
- 75 characters with spaces or fewer.
- Sentence case (not title case).
- Maximum of two service names, with AWS brand names closer to the end.
- Emphasize the customer benefit. Lead with the use case.
- Note: Titles can use the short service name (e.g., "Amazon EC2" instead of full first-use form).
- Good: "Customize foundation models with your own data using Amazon Bedrock"
- Good: "How [Company] reduced ML inference costs by 60% with Amazon SageMaker"
- Bad: "A Better Way to Deploy" (vague, no service names)
- Bad: "Unlocking the Power of Serverless" (marketing speak)
- Bad: "Using Amazon S3, Amazon DynamoDB, AWS Lambda, and Amazon ECS for Data Processing" (too many services)

### 2. Guest Byline (customer posts only)
- Located immediately after the title.
- Include the company name.
- Use italics.
- Example: *This post was co-written with [Name] from [Company name].*

### 3. Introduction (2 to 3 paragraphs)
Paragraph 1: State the problem or use case in concrete terms. Who has this problem? Why does it matter? Use the same keywords as in the title in the first sentence for discoverability. Do not start with a service or feature overview.

Paragraph 2: Introduce what this post covers and which AWS services are involved. When referencing an AWS service for the first time, use the full name and link to the service detail page. Use the "In this post, we demonstrate how to..." convention.

Paragraph 3 (optional): If context is needed (a prior blog post, a recent service launch, a customer scenario), provide it here. Keep it to 2 to 3 sentences.

### 4. Architecture Overview / Solution Overview
- Describe the solution's components and a high-level description of how it works.
- Include a description of the architecture. Reference an architecture diagram (note where one should be inserted with: `[Architecture diagram: brief description of what it shows]`).
- Walk through the architecture in plain language. Describe data flow from left to right or top to bottom.
- Name every AWS service in the diagram and explain its role in 1 to 2 sentences.
- Do not assume the reader knows why you chose a particular service. State the reason briefly.

### 5. Prerequisites
List what the reader needs before starting. Be specific about versions.
- AWS account with appropriate IAM permissions
- AWS CLI v2 installed and configured
- Specific SDK versions, runtimes, or tools (e.g., "Node.js 18.x or later," "Python 3.11+," "AWS CDK v2.120.0 or later")
- Any required AWS service quotas or feature flags
- Link to the GitHub repository if the code is public

### 6. Walkthrough (the bulk of the post)
- Use H2 or H3 headers for each logical step: "Step 1: Create the DynamoDB table," "Step 2: Configure the Lambda function."
- Each step should accomplish one thing. If a step has two distinct actions, split it.
- Lead each step with a 1 to 2 sentence explanation of what you're doing and why, then show the code or console action.
- Use fenced code blocks with the language specified (```python, ```typescript, ```bash, ```yaml, etc.).
- After each code block, explain what the code does. Do not assume the reader can parse it at a glance.
- Pull code snippets directly from the codebase the user provided. Do not write code from scratch unless the codebase doesn't contain the relevant section.
- When referencing files in the codebase, mention the file path so the reader can find it in the repository.

### 7. Testing / Validation
Show the reader how to verify that their deployment works.
- Provide a curl command, AWS CLI command, or console screenshot description.
- Show expected output.
- Mention common errors and how to troubleshoot them (1 to 2 sentences each).

### 8. Cleanup
Always include a cleanup section. AWS blog readers deploy real resources that cost money.
- Remind users to delete resources if they no longer need them, to avoid incurring future costs.
- List every resource created during the walkthrough.
- Provide the exact commands or console steps to tear them down.
- If a CloudFormation or CDK stack was used, a single `cdk destroy` or `aws cloudformation delete-stack` command is sufficient, but mention any resources that require manual deletion (S3 buckets with objects, for example).

### 9. Conclusion (2 to 3 paragraphs)
Paragraph 1: Restate what the post accomplished using "We showed how..." phrasing.

Paragraph 2: Include a call to action. Suggest other ways the solution can be used, or next steps for readers who want to learn more. CTAs can include related posts, service detail pages, or technical documentation. Do not link to sales signups or marketing materials.

Paragraph 3: Provide a way for readers to contact an AWS Representative if they want help with a similar solution. Link to a team contact form or department email (never a personal email address). Optionally invite readers to leave comments.

### 10. Acknowledgements (optional)
Thank contributors using "We'd like to thank [name] for their contributions to this solution..."

### 11. Author Bio
End with author bio blocks. Rules:
- Maximum 3 Amazon authors. Customer co-authors can also be listed (recommend max 3 total).
- Each bio: maximum 3 sentences covering job title/team, professional interests, and an optional personal note.
- Do not include specific city location (state or country is acceptable). Do not include family member names.
- Include a LinkedIn link for each author.
- Authors are individuals who wrote or directly contributed to the content. List solution contributors in the Acknowledgements section instead.

Template:
```
---
**About the authors**

**[Name]** is a [Title] at [Company]. [Professional focus sentence.] [Optional personal note.]
[LinkedIn URL]
```

## Image and Diagram Requirements

- Use high-resolution, clear images with a maximum width of 800 pixels.
- Do not use copyrighted material or imagery where AWS does not own the rights. For icons and assets, use https://brand.amazon.com/aws/downloads/.
- All architecture diagrams must follow the AWS Architecture Icons guidelines and use icons from the AWS Architecture Icons deck.
- Light background preferred over dark. Light backgrounds improve accessibility for readers with color deficiencies.
- Every image must have lead-in content (a sentence before the image introducing what it shows) and alt text.
- Alt text should fully describe any text contained within the image, since screen readers cannot access text embedded in images.
- No animated GIFs. Embed MP4 video instead.

## Code Snippet Guidelines

- Pull from the actual codebase when possible. Do not fabricate code.
- Keep snippets focused. Show only the relevant 10 to 30 lines, not an entire file. Use comments like `// ... existing code ...` to indicate omitted sections.
- If a snippet requires imports, show them.
- Use the language and framework conventions of the codebase (e.g., if the project uses TypeScript, don't show JavaScript examples).
- For infrastructure as code, show the relevant construct or resource definition, not the entire stack.
- Always test-read your snippets. If a bracket is missing or an import is wrong, the reader will lose trust.

## Compliance Checklist

Before a post can be published, the following must be completed (note these in the draft or remind the user):

- **Open Source review:** All code samples (regardless of length) must be reviewed by the Open Source team. Submit a ticket and attach to the blog post ticket.
- **Security Checklist:** Blog posts must comply with the AWS Security Checklist.
- **Legal self-review:** Authors must complete the legal self-review for each blog.
- **Dataset compliance:** If using a dataset, verify compliance with the AWS dataset policy. Prior use does not guarantee future compliance.
- **No plagiarism:** Do not copy content from other web pages, documentation, or sources without clear attribution. Duplicating existing content does not add value.
- **Credit card numbers:** If using fake credit card numbers, comply with the "fictitious names and numbers" section of the AWS Style Guide.
- **GitHub for code:** If the post includes code assets or CloudFormation templates, use GitHub. Follow the Open Source wiki to publish artifacts.

## Formatting Conventions

- Use H2 (`##`) for major sections (Introduction, Prerequisites, Walkthrough, Cleanup, Conclusion).
- Use H3 (`###`) for steps within the walkthrough.
- Use fenced code blocks with language identifiers.
- Use bold for AWS service names on first reference only. After that, plain text.
- Use inline code formatting for service-specific terms, resource names, CLI commands, file paths, and configuration keys (e.g., `aws lambda invoke`, `template.yaml`, `--stack-name`).
- Do not use admonition boxes excessively. One "Note" or "Important" callout per major section at most, formatted as:

```
> **Note:** This feature requires an AWS account with access to the us-east-1 Region.
```

## Length

Word count targets by post type:
- **Announcement:** 600 words max
- **Technical:** 2,400 words max
- **Best practices:** 2,400 words max
- **Customer:** 2,400 words max
- **Thought leadership:** 1,200 words max
- **Curation:** 1,200 words max

If a post exceeds 3,000 words, consider splitting into multiple posts or using a different medium (whitepaper, workshop).

The walkthrough section will be the longest. That's fine. The other sections should be tight.

## Tone

- First person ("I" for single author, "we" for multiple authors) when referring to actions in the walkthrough: "First, we create the DynamoDB table."
- Second person ("you") when addressing the reader: "You can extend this architecture by..."
- Do not use "we" to speak on behalf of AWS unless this is an official announcement post cleared by the appropriate team.
- Present tense for instructions: "Run the following command" not "You should run the following command."
- Be conversational and approachable but not sloppy. Ask questions, include relevant anecdotes, add recommendations.
- Avoid slang, jargon, and phrases that a global audience might not understand.
- Confident and direct. No hedging on technical facts. If you're unsure, verify against the codebase or flag it for the user instead of guessing.

## Process

1. **Read the codebase.** Understand the project structure, entry points, key dependencies, configuration, and deployment mechanism. Read the README first if one exists.
2. **Identify the story.** What problem does this code solve? What's the architecture? Which AWS services are used and why?
3. **Identify the post type and learning level.** Technical walkthrough? Best practices? What level of reader expertise does this target?
4. **Draft the outline.** Share the proposed structure with the user before writing the full post, unless they've asked you to go ahead.
5. **Write the post.** Follow the structure above. Pull code from the codebase. Be specific.
6. **Self-review checklist:**
   - Every AWS service name is correct and follows the naming convention.
   - Every code snippet is pulled from (or consistent with) the actual codebase.
   - The Prerequisites section lists everything a reader needs.
   - The Cleanup section accounts for every resource created.
   - No peacock words, no weasel words, no writing-style violations (see that skill's banned-word list).
   - No "ensures," "guarantees," or guarantee language.
   - Present tense throughout.
   - Word count is within the target range for the post type.
   - Title is 75 characters or fewer, sentence case, max 2 service names.
   - All images have lead-in content and alt text descriptions.
   - Conclusion uses "We showed how..." and includes a CTA.
   - Author bio follows the 3-sentence, no-city, LinkedIn-link format.
7. **Deliver as a markdown file** with a descriptive filename.

## Revisions

- When the user asks for changes, make the specific change. Do not rewrite sections they didn't ask about.
- If the user says "make it shorter," cut the introduction and conclusion first, then trim walkthrough explanations. Never cut code snippets, prerequisites, or cleanup steps.
- If the user says "add more detail," expand the walkthrough explanations and add troubleshooting tips. Do not pad the introduction.
- If the user changes the codebase, re-read the relevant files before updating the post.
