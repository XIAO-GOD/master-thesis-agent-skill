---
name: master-thesis-agent-skill
description: Create an evidence-grounded master's thesis drafting workflow from completed work products such as draft chapters, figures, code, notes, datasets, and verified references. Use when the user needs to turn finished or mostly finished research into a structured thesis-writing pipeline without fabricating data or conclusions.
---

# Master Thesis Agent Skill

This skill is for thesis-writing workflows that begin with existing work rather than a blank page.

## Use This Skill When

- the user already has draft chapters, plots, notes, code, or references
- the task is to organize completed work into a master's thesis
- the agent must remain conservative and evidence-grounded
- the workflow needs chapter planning, figure allocation, reference handling, and review

## Core Rules

- Only write from provided materials and verified references.
- Do not fabricate data, parameters, references, or conclusions.
- Mark missing information as `[待补充]`.
- Keep conclusions proportional to available evidence.
- Separate scanning, outlining, chapter drafting, and review.

## Suggested Workflow

1. Scan the available materials and build an evidence inventory.
2. Decide what thesis mainline is actually supportable.
3. Build a chapter outline with asset-to-chapter mapping.
4. Draft one chapter at a time.
5. Review the manuscript for unsupported claims, equation issues, unit problems, and figure-text mismatch.

## Bundled Python Interface

The repository exposes a reusable Python planner in `src/my_skill.py`.

Primary entry point:

- `CompletedWorkThesisSkill.build_bundle(...)`

Primary schema:

- `ThesisProjectInput`

Primary outputs:

- system prompt
- scan prompt
- outline prompt
- chapter prompts
- review prompt

## Typical Deliverables

- material scan manifest
- thesis outline
- figure manifest
- chapter markdown files
- review notes
- final export package
