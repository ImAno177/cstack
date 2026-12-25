---
name: literature-review
description: Find, read, and synthesize primary research papers for a technical or scientific question, verify every citation, and record each claim with its evaluation conditions. Use for literature reviews, related work, "what does the research say", choosing a method from papers, or checking a cited claim.
license: MIT
---

# Literature review

Answer a research question from primary sources the reader can check.

## Scope

Write the question as one sentence with object, metric, and setting. Name what would change the answer (scale, dataset, compute, dates, baseline). Pick a depth: quick check (3 to 5 papers), method choice (5 to 15 plus implementations), or survey (search log, inclusion rules, coverage statement).

## Search and read

- Use the host's best paper search (arXiv tools, Semantic Scholar, Scholar, ACL Anthology, OpenReview, PubMed), several phrasings, and citation hops both ways from the central papers.
- Prefer the published version, note which you read, and check retractions, errata, and replications.
- Read full text, not abstracts. Record each claim with its table, figure, or section; its conditions (data, size, baselines, metric, seeds, variance); limits; and whether code matches the paper.
- Keep measured results apart from speculation.

## Cite only what you opened

Every reference resolves to a paper you opened, with correct authors, title, venue, year, and a DOI, arXiv ID, or venue URL. Name sources you could not open and lower your confidence instead of citing them. Invent no quotes, pages, or numbers.

## Hand back

1. The answer in two to four sentences, with confidence and the main caveat.
2. A claims table: claim, paper, evidence location, conditions, strength.
3. Disagreements (explain setup differences before calling a result wrong) and what no paper covers, including the reader's setting.
4. References, plus the search log for a survey.

When it informs an implementation, name the reference implementation and the one experiment that would confirm the result in the target setting.
