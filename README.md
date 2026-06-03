# master-thesis-agent-skill

An open-source AI agent skill for drafting a master's thesis from completed research materials, existing drafts, figures, code, notes, and verified references.

## What It Does

This repository provides a reusable Python skill layer for academic-writing agents. Its core function is:

- turn finished or mostly finished work into a structured master's-thesis drafting workflow
- keep the process evidence-grounded
- generate outline, chapter, figure, and review prompts for downstream LLM agents
- prevent common failures such as fabricated data, unsupported conclusions, and fake references

## Repository Structure

```text
master-thesis-agent-skill/
├── src/
│   ├── __init__.py
│   └── my_skill.py
├── examples/
│   └── integration_demo.py
├── tests/
│   └── test_my_skill.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Installation

```bash
pip install -r requirements.txt
```

## Environment Variables

This repository itself does not force a specific LLM provider. If you connect it to a real model runtime, configure the provider key you use.

Example for OpenAI-compatible usage:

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
print(bundle.outline_prompt)
print(bundle.chapter_prompts["第1章 绪论"])
```

## LangGraph Integration Demo

See:

```text
examples/integration_demo.py
```

It demonstrates how to:

1. validate project input with Pydantic
2. build a thesis prompt bundle
3. feed the bundle into a simple graph workflow
4. run outline and review stages

## Design Principles

- Only write from completed or verified work.
- Never fabricate data, references, parameters, or conclusions.
- Mark missing information explicitly.
- Keep conclusions conservative and reviewable.
- Separate planning from drafting so agents can be audited stage by stage.

## Testing

```bash
pytest
```

## Suggested Next Steps

If you want to publish this on GitHub as a stronger open-source project, the next useful additions would be:

- `pyproject.toml` for packaging
- optional OpenAI / Anthropic / local-model adapters
- figure-manifest and reference-normalization helpers
- institution-specific thesis templates
