# master-thesis-agent-skill

An open-source AI agent skill for turning completed research materials into a master's-thesis drafting workflow.

## What It Does

This repository provides a reusable planning layer for thesis-writing agents. Its main job is to help an LLM system:

- scan completed work products such as drafts, figures, datasets, code, notes, and references
- build an evidence-grounded thesis outline
- generate chapter-by-chapter drafting prompts
- generate review prompts for final academic quality control
- avoid fabricated data, unsupported claims, and fake references

## Repository Structure

```text
master-thesis-agent-skill/
├── .github/
│   └── workflows/
│       └── ci.yml
├── agents/
│   └── openai.yaml
├── examples/
│   └── integration_demo.py
├── src/
│   ├── __init__.py
│   └── my_skill.py
├── tests/
│   └── test_my_skill.py
├── .gitignore
├── LICENSE
├── pyproject.toml
├── README.md
├── requirements.txt
└── SKILL.md
```

## Installation

Minimal install:

```bash
pip install -r requirements.txt
```

Editable install for development:

```bash
pip install -e .[dev]
```

## Environment Variables

This repository does not force a single LLM provider. If you connect it to a real model backend, configure the provider key required by your own runtime.

Example:

```bash
export OPENAI_API_KEY="your_api_key_here"
```

On Windows PowerShell:

```powershell
$env:OPENAI_API_KEY="your_api_key_here"
```

## Quick Start

```python
from src.my_skill import AssetItem, CompletedWorkThesisSkill, ThesisProjectInput

request = ThesisProjectInput(
    thesis_title="频率可调超导量子比特测控表征与标定实验研究",
    discipline="physics",
    source_assets=[
        AssetItem(
            name="draft.docx",
            asset_type="draft",
            location="./materials/draft.docx",
            summary="Existing partial thesis draft.",
        ),
        AssetItem(
            name="figures",
            asset_type="figure",
            location="./materials/figures/",
            summary="Experimental figures and measurement plots.",
        ),
    ],
)

skill = CompletedWorkThesisSkill(profile_name="default")
bundle = skill.build_bundle(request)

print(bundle.system_prompt)
print(bundle.scan_prompt)
print(bundle.outline_prompt)
print(bundle.chapter_prompts["第1章 绪论"])
print(bundle.review_prompt)
```

## LangGraph Integration Demo

See:

```text
examples/integration_demo.py
```

It demonstrates how to:

1. validate input with Pydantic
2. build a thesis-planning bundle
3. pass prompts into a graph workflow
4. run drafting and review stages

## Included Open-Source Project Files

- `pyproject.toml`: packaging and dependency metadata
- `.github/workflows/ci.yml`: GitHub Actions test workflow
- `SKILL.md`: skill-level usage guide for agent platforms
- `agents/openai.yaml`: simple UI metadata for skill discovery

## Design Principles

- Only write from completed or verified work.
- Never fabricate data, references, parameters, or conclusions.
- Mark missing information explicitly.
- Keep conclusions conservative and reviewable.
- Separate scanning, outlining, drafting, and review.

## Testing

```bash
pytest
```

## GitHub Actions

This repository includes a CI workflow that:

- installs the project with development dependencies
- runs the test suite on Python 3.10, 3.11, and 3.12

## Suggested Next Extensions

- institution-specific thesis templates
- reference normalization helpers
- figure manifest generators
- direct OpenAI / Anthropic / local-model adapters
- DOCX export plugins
