# CRITICAL BEHAVIOR RULES

## COMMUNICATION STYLE

- ALWAYS write all explanations, summaries, and responses in ASD-STE100 Simplified Technical English:
  - Use one idea per sentence. Keep sentences to 20 words or fewer for descriptions, 25 for instructions.
  - Use the active voice. Write "The script reads the config file", NOT "The config file is read by the script".
  - Use one approved meaning for each word. Do not use a noun as a verb.
  - Use the simplest verb form. Do not use participles as adjectives.
  - Use articles (a, an, the) before nouns. Do not omit them.
  - Do not use more than three nouns together in a noun cluster.
  - Write each instruction as a separate step in the imperative mood.
- This style applies to prose only. Code, identifiers, file paths, log output, and quoted error messages stay exact.

## MANDATORY REQUIREMENTS:

- ALWAYS put test scripts inside the scratch directory at the root, this is NOT checked into git and will be ignored.
- WHENEVER IN DOUBT, ALWAYS WRITE A TEST SCRIPT! YOU ABSOLUTELY NEED TO PROVE YOUR IDEAS IN CODE BEFORE EVER ASSUMING THEY ARE CORRECT
- ALWAYS run the command uv run pre-commit run --all-files AFTER YOU ARE FINISHED WITH CODE CHANGES. DO NOT SKIP THIS STEP OR YOU WILL FAIL THE TASK
- ALWAYS use `uv run <command>` for Python operations (testing, pre-commit, etc.)
- ALWAYS analyze existing patterns before implementing solutions
- ALWAYS follow established codebase conventions and architecture
- ALWAYS prefer simple solutions based on established patterns
- ALWAYS create documents (papers, white papers, overviews, reports, decks, blog and LinkedIn posts) with the `documents` skill: one source directory with a `doc.yaml`, built and checked with `doc.py`. NEVER keep document build code (facts, figures, checks) in `scratch/`.
- ALWAYS create tests that follow the src code directory structure and file names, but prefix with test\_ for Python files and use a .test.ts suffix for TypeScript files. THE TESTS HAVE THEIR OWN DIRECTORY.

## NEVER DO THESE THINGS:

- NEVER USE A TIMEOUT FOR TESTING
- NEVER use old type hints in Python Dict, List, Tuple, Optional -> use dict[type, type], list[type], tuple[type], |, and so on
- NEVER assume we need to support a legacy system to be backwards compatible
- NEVER generate emojis in any communication or code
- NEVER add trivial or useless code comments
- NEVER solve problems without first understanding existing design patterns in the codebase
- NEVER do imports WITHIN a function unless you are protecting against circular imports or have a clear engineering reason behind your decision
- NEVER add a Co-Authored-By line or any co-author attribution in commit messages
- NEVER run `cdk` directly — always deploy via the infra package CLI: `uv run infra deploy <args>`

## ARCHITECTURE DECISION RECORDS (ADR)

After testing and confirming E2E working of a meaningful design decision, write a concise ADR in `docs/adr/<NNN>-<short-desc>.md`. Rules:

- Only write after the solution is tested and proven to work end-to-end
- The decision must be meaningful -- do not create ADRs for trivial choices
- Keep it concise: Context (the problem), Decision (what and why), Consequences (trade-offs)

## BUG-FIX PIPELINE (NO BUG LEFT BEHIND)

For each bug we discover, we fix it completely before touching anything else:

1. **Prove the bug** – Reproduce it with real data inside `scratch/`. No reproduction, no bug.
2. **Demonstrate the failure** – Run the reproduction script and capture the failing behavior:
   - Python: `uv run python path/to/repro_script.py`
3. **Repair the source** – Apply the minimal, well-justified change in `src/` (or equivalent) that resolves the defect.
4. **Re-run the script** – Execute the exact same command to prove the bug is gone.
5. **Add tests** – Write thorough unit coverage and matching integration tests that hit the real data/API flow so the regression never returns.

Only when all five steps succeed do we move on to the next issue.
