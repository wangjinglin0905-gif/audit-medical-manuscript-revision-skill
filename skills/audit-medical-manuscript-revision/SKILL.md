---
name: audit-medical-manuscript-revision
description: Audit, revise, and quality-control medical manuscripts, narrative reviews, original articles, bioinformatics studies, reviewer responses, and DOCX submission packages. Use for 投稿前自查、多角色审稿、返修审计、审稿意见逐点回复、医学论文科学性/真实性/原创性/可复现性检查、公共数据库分析复核、参考文献核验、机制图与临床试验表审查、去 AI 味及最终 Word 交付。
---

# Medical Manuscript Audit and Revision

Treat the submitted manuscript and reviewer material as an auditable evidence system. Preserve the authoritative baseline, verify every new fact independently, and deliver only claims whose wording matches their evidence level.

## Route the task

Read `references/core-standard-v3.1.md` for every task, then load exactly the applicable route:

- Quick pre-submission self-check: `references/scenario-a-quick-check-v3.0.md`.
- Deep pre-submission review of a narrative review: `references/scenario-b-multirole-review-v3.0.md`.
- Revision after editor or reviewer comments: `references/scenario-c-revision-audit-v3.0.md`.
- Deep pre-submission review of an original article: `references/scenario-d-original-article-v3.0.md`.
- Planning or auditing bioinformatics method choice: `references/bioinformatics-method-selection-v1.0.md`.

Do not use this skill for a systematic review or meta-analysis that claims PRISMA compliance; route to a dedicated systematic-review workflow.

## Apply the core workflow

1. **Establish authority.** Identify the actual submitted manuscript, original reviewer comments, candidate revisions, figures, data, code, and journal instructions. Hash every input. Never overwrite source files.
2. **Extract before judging.** Extract DOCX paragraphs, tables, comments, revisions, references, media, and metadata. Use `scripts/extract_docx.py` and `scripts/build_input_manifest.py` where useful.
3. **Build the revision closure matrix.** Preserve each editor or reviewer comment verbatim, assign stable IDs, identify the substantive request, required evidence, target location, verification method, and state: `未开始`, `已核验`, `部分完成`, `需作者输入`, or `无法支持并删除`.
4. **Separate review roles.** For deep B/C/D tasks, run independent journal-review, domain-expert, and biostatistics/bioinformatics passes before synthesis. When collaboration tools are available, use separate subagents for these bounded passes; do not show later reviewers earlier conclusions. Merge only after all independent passes finish.
5. **Create a claim ledger.** Split central claims into minimal units and record disease/model, evidence type, citation, permanent identifier, support scope, E0–E3 level, and action.
6. **Audit high-risk evidence.** Verify public-data provenance, patient/sample units, pairing, normalization, batch handling, multiplicity, effect sizes, uncertainty, data leakage, incorporation bias, and reproducibility. Verify clinical-trial status from the registry with a query timestamp.
7. **Audit citations and visuals atomically.** Check bibliographic identity, permanent identifier, and support scope as separate tests. Audit every table row and every figure node, arrow, label, legend, boundary statement, and evidence encoding.
8. **Revise from the baseline.** Accept candidate text only after independent verification. Choose among preserving baseline, adopting a verified candidate change, merging and rewriting, recalculating/redrawing, or deleting unsupported content.
9. **Freeze facts before language.** Renumber and machine-check citations only after scientific content stabilizes. Then remove AI-like Chinese phrasing without changing numbers, comparisons, causal verbs, negation, limitations, drug/gene names, study status, or citations.
10. **Build and verify delivery files.** Preserve the manuscript's usable styles, create final DOCX copies, render every page to PNG, inspect all pages, and iterate until no clipping, overlap, missing glyphs, broken tables, wrong figures, or accidental placeholders remain.

## Enforce evidence language

- `E3`: direct experimental or prospective clinical evidence in the target disease/population; causal wording may be used only within the tested scope.
- `E2`: cohort, single-cell, spatial, or retrospective evidence in the target disease; use association language.
- `E1`: cross-cancer, animal, in-vitro, platform, or computational prediction evidence; label extrapolation or hypothesis generation explicitly.
- `E0`: unverified, unsupported, internally inconsistent, or candidate-only content; exclude it from the final manuscript.

Never substitute association, spatial proximity, mechanism, therapeutic efficacy, registration status, or imaging uptake for one another. `Completed` and `Recruiting` are process states, not efficacy outcomes.

## Stop at integrity gates

Stop the affected workflow and surface the risk when:

- the authoritative baseline or reviewer wording is uncertain;
- the data source, patient/sample unit, key column mapping, or analysis provenance cannot be established;
- a derived field is mislabeled or contaminated;
- a DOI, PMID, NCT identifier, title, or URL appears fabricated or mismatched;
- a claimed revision, analysis, experiment, or figure cannot be traced to supplied evidence;
- any final DOCX page fails visual QA.

Do not repair a statistical or bioinformatics conclusion by prose alone when the required reanalysis data or code are unavailable. Soften or remove the claim and mark the author action.

## Control response letters

Treat the point-by-point letter as an editor-facing verification record. Preserve comments, answer every ID, map each claimed change to a real manuscript location, and keep unresolved items explicit. Never invent line numbers, experiments, citations, statistics, figure panels, approvals, or completed actions. The response state must match the closure matrix; only `已核验` permits wording equivalent to “we verified”.

## Deliverables

For a full revision task, produce:

- a Markdown scientific audit report with severity, evidence level, source location, action, remaining author responsibility, and final `Accept / Minor Revision / Major Revision / Reject-Rebuild` assessment;
- a revised manuscript DOCX that preserves the source and passes page rendering;
- an audited point-by-point response DOCX with no unsupported completion claims;
- reproducibility and citation-verification artifacts when public data or extensive reference changes are involved.

State the boundary between verified work and author-supplied or still-dynamic information. Final academic responsibility remains with the authors.
