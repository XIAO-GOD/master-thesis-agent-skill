"""Core skill implementation for drafting a master's thesis from completed work.

This module is intentionally designed as a reusable "AI Agent Skill" rather than a
single hard-coded script. The core idea is:

1. Accept a structured description of materials that already exist.
2. Convert those materials into a disciplined thesis-writing plan.
3. Generate strongly constrained prompts that a large language model can execute.
4. Keep the process conservative: no fabricated data, no fake references, no
   unsupported claims.

The code below does not force a specific LLM vendor. Instead, it provides:

- Pydantic schemas for safe structured input
- A prompt-planning engine for thesis-writing workflows
- A consistent chapter plan and review checklist
- Reusable outputs that can be plugged into LangGraph, CrewAI, or any custom agent
  runtime

Typical business scenario for an LLM-powered agent
--------------------------------------------------
Use this skill when a student, lab member, or research assistant already has most of
the scientific work done, but the materials are scattered across draft documents,
figures, notes, scripts, code repositories, and data folders. In that situation, the
agent should not "invent a thesis from nothing"; it should instead organize completed
work into a defendable thesis draft with explicit evidence boundaries.

This is especially useful for workflows such as:

- Converting completed experiment records into a master's thesis skeleton
- Consolidating several existing chapter drafts into one coherent manuscript
- Building chapter-by-chapter prompts for a writing agent
- Preparing a review checklist for advisor revision or blind-review risk screening

When *not* to use this skill
----------------------------
Do not use this skill as a generic essay writer or as a tool for generating fake
science. It assumes the user already has real work products, and it is optimized for:

- evidence-grounded academic writing
- conservative wording
- traceability from thesis claim back to provided material

If the user has no completed work, no data, and no references, the skill should only
produce placeholders and missing-material diagnostics rather than polished claims.
"""

from __future__ import annotations

from typing import Dict, List, Literal, Sequence

from pydantic import BaseModel, Field


class AssetItem(BaseModel):
    """One material item that the thesis-writing agent is allowed to use.

    Business intent for LLM orchestration
    -------------------------------------
    A large language model should consume `AssetItem` objects when it needs a compact,
    structured inventory of evidence sources. The model can use these items to decide:

    - which chapter can be supported directly by existing materials
    - where a figure can be placed
    - whether a conclusion is adequately supported
    - whether the manuscript requires a `[待补充]` placeholder

    Parameters
    ----------
    name:
        Human-readable file or asset name. This is what the downstream agent will cite
        in manifests, prompts, and evidence maps.
    asset_type:
        High-level type used by orchestration logic. The writing agent can branch on
        this field to treat figures, code, notes, and references differently.
    location:
        Repository path, absolute path, or storage identifier pointing to the source.
        The agent should never pretend a source exists if this field is absent.
    summary:
        Short factual description of what the asset contains.
    reliability:
        Confidence label describing whether the asset should be treated as primary
        evidence, supporting evidence, or suspicious material that requires manual
        review before use.
    """

    name: str = Field(..., description="Human-readable asset name.")
    asset_type: Literal[
        "draft",
        "figure",
        "table",
        "dataset",
        "code",
        "note",
        "reference",
        "photo",
        "other",
    ] = Field(..., description="High-level asset category for thesis orchestration.")
    location: str = Field(..., description="Path or identifier for the source asset.")
    summary: str = Field(..., description="Short factual description of the asset.")
    reliability: Literal["primary", "supporting", "uncertain"] = Field(
        default="primary",
        description="Evidence confidence level used for claim filtering.",
    )


class DeliverableItem(BaseModel):
    """One output file or milestone that the agent should produce.

    This model helps a multi-agent workflow break the full thesis task into concrete
    outputs such as a figure manifest, reference list, chapter markdown files, or a
    final DOCX package.
    """

    file_name: str = Field(..., description="Target output file name.")
    purpose: str = Field(..., description="Why this file exists in the workflow.")
    stage: Literal[
        "scan",
        "outline",
        "references",
        "figures",
        "chapters",
        "review",
        "final",
    ] = Field(..., description="Production stage for this deliverable.")


class ThesisProjectInput(BaseModel):
    """Structured input schema for the master's-thesis drafting skill.

    Why this schema exists
    ----------------------
    LLM-based systems fail most often when the task is underspecified. This model makes
    the upstream caller declare the academic scope, available materials, writing
    constraints, and required outputs before any draft is attempted.

    Recommended scenario for calling this schema
    --------------------------------------------
    Use this input object when the user asks an AI agent to produce a master's thesis
    *from completed work that already exists*. In practice, the caller should populate
    this model after scanning the project directory, collecting known drafts, figures,
    references, datasets, and code.

    The downstream LLM should treat this object as the contract that defines:

    - what evidence may be used
    - what topic the thesis is about
    - what writing style is required
    - what the agent is not allowed to fabricate

    Parameters
    ----------
    thesis_title:
        Final or provisional thesis title. This title will anchor outline generation,
        chapter prompt generation, and final packaging.
    discipline:
        Academic discipline. This helps a downstream agent load the right writing style
        and review heuristics. For example, physics should emphasize equations,
        assumptions, units, and figure interpretation.
    language:
        Main drafting language. The current repository is optimized for Chinese
        master's-thesis workflows, but the schema keeps this explicit for reuse.
    abstract_style:
        Controls how the abstract should be framed. Typical values are conservative and
        evidence-first because master's-thesis writing should avoid overstated claims.
    source_assets:
        Full list of materials the agent is allowed to use. If a result, figure, or
        claim is not grounded in these assets, the agent should mark it as missing.
    hard_constraints:
        Non-negotiable writing rules. Examples: "do not fabricate data", "use
        [待补充] for missing details", "keep claims conservative", "references must be
        real".
    desired_chapters:
        Ordered chapter names expected in the final thesis. This gives the agent a
        structural target without hard-coding one school template.
    desired_outputs:
        Ordered list of concrete files or milestones expected from the skill.
    reviewer_focus:
        Optional review priorities to emphasize in later quality-control prompts, such
        as blind-review risk, unit consistency, equation meaning, or figure-text
        alignment.
    """

    thesis_title: str = Field(..., description="Final or provisional thesis title.")
    discipline: Literal[
        "physics",
        "chemistry",
        "materials",
        "engineering",
        "computer_science",
        "biology",
        "other",
    ] = Field(..., description="Academic discipline used for domain-specific guidance.")
    language: Literal["zh-CN", "en-US", "mixed"] = Field(
        default="zh-CN",
        description="Primary thesis language for writing prompts and output style.",
    )
    abstract_style: Literal["conservative", "balanced", "assertive"] = Field(
        default="conservative",
        description="Desired rhetoric intensity for abstract and conclusions.",
    )
    source_assets: List[AssetItem] = Field(
        default_factory=list,
        description="All files and materials allowed as thesis evidence.",
    )
    hard_constraints: List[str] = Field(
        default_factory=lambda: [
            "Only use provided materials and verified references.",
            "Do not fabricate data, parameters, references, or conclusions.",
            "Use [待补充] for missing information.",
            "Every claim must be supported by figures, data, equations, or references.",
        ],
        description="Non-negotiable rules that must appear in downstream prompts.",
    )
    desired_chapters: List[str] = Field(
        default_factory=lambda: [
            "摘要",
            "Abstract",
            "第1章 绪论",
            "第2章 理论基础",
            "第3章 实验系统与测量方法",
            "第4章 结果与分析",
            "第5章 总结与展望",
            "参考文献",
            "致谢",
        ],
        description="Ordered thesis chapters expected by the user or template.",
    )
    desired_outputs: List[DeliverableItem] = Field(
        default_factory=lambda: [
            DeliverableItem(
                file_name="00_manifest/project_scan.md",
                purpose="Inventory of all materials and missing items.",
                stage="scan",
            ),
            DeliverableItem(
                file_name="01_outline/thesis_outline.md",
                purpose="Evidence-grounded thesis structure and chapter map.",
                stage="outline",
            ),
            DeliverableItem(
                file_name="03_figures/figures_manifest.md",
                purpose="Figure placement and interpretation manifest.",
                stage="figures",
            ),
            DeliverableItem(
                file_name="04_chapters/ch01_introduction.md",
                purpose="Draft introduction chapter.",
                stage="chapters",
            ),
            DeliverableItem(
                file_name="05_reviews/final_review.md",
                purpose="Academic review checklist and revision notes.",
                stage="review",
            ),
        ],
        description="Concrete repository outputs expected from the workflow.",
    )
    reviewer_focus: List[str] = Field(
        default_factory=lambda: [
            "conceptual rigor",
            "equation meaning",
            "unit consistency",
            "figure-text alignment",
            "blind-review risk",
        ],
        description="Topics emphasized in internal review prompts.",
    )


class ThesisDraftBundle(BaseModel):
    """Structured planning bundle emitted by the skill.

    This object is designed to be handed directly to an LLM node in LangGraph or a task
    in CrewAI. It separates *planning* from *writing* so the system can first validate
    scope and evidence before generating chapters.
    """

    system_prompt: str = Field(..., description="Global instruction block for the LLM.")
    scan_prompt: str = Field(..., description="Prompt for scanning and inventorying assets.")
    outline_prompt: str = Field(..., description="Prompt for building the thesis outline.")
    chapter_prompts: Dict[str, str] = Field(
        default_factory=dict,
        description="Per-chapter drafting prompts keyed by chapter title.",
    )
    review_prompt: str = Field(..., description="Prompt for thesis self-review and revision.")
    deliverable_manifest: List[DeliverableItem] = Field(
        default_factory=list,
        description="Expected workflow outputs for orchestration systems.",
    )


class CompletedWorkThesisSkill:
    """Prompt-planning skill for writing a master's thesis from completed work.

    High-level responsibility
    -------------------------
    This class does not directly call a model API. Instead, it generates a complete
    planning package that an AI agent runtime can use to drive a multi-stage thesis
    workflow. This makes the class reusable across:

    - OpenAI-based assistants
    - LangGraph pipelines
    - CrewAI task graphs
    - in-house orchestration frameworks

    Ideal business scenario
    -----------------------
    Call this class when:

    1. The research work is already done or mostly done.
    2. Real materials already exist in folders and draft documents.
    3. The user needs a systematic, thesis-grade writing workflow.
    4. The agent must remain evidence-grounded and conservative.

    Non-goals
    ---------
    This class is not a replacement for advisor judgment. It does not guarantee that a
    generated thesis is academically correct. Its main role is to improve structure,
    traceability, and workflow discipline.
    """

    def __init__(self, profile_name: str = "default") -> None:
        """Initialize the skill.

        Parameters
        ----------
        profile_name:
            Optional profile name for future extensions such as discipline-specific
            templates, institution-specific output rules, or internal lab conventions.
            At present this field mainly serves as lightweight metadata for orchestration
            and logging.
        """

        self.profile_name = profile_name

    def build_bundle(self, request: ThesisProjectInput) -> ThesisDraftBundle:
        """Build a complete thesis-writing prompt bundle from structured project input.

        Why an LLM agent should call this method
        ----------------------------------------
        An LLM agent should call this method at the beginning of a thesis-writing
        workflow, *after* project scanning and *before* any chapter drafting. The
        returned bundle converts a vague user intent like "write my master's thesis
        from my existing work" into concrete prompts for:

        - scanning evidence
        - defining the thesis mainline
        - drafting each chapter
        - reviewing the output before export

        This method is the main entry point of the repository because it creates a
        unified writing contract for downstream agents.

        Parameters
        ----------
        request:
            Structured thesis project definition. The caller should pass a validated
            `ThesisProjectInput` object containing title, discipline, assets, writing
            constraints, chapter list, and desired outputs.

        Returns
        -------
        ThesisDraftBundle
            A structured bundle of prompts and manifests suitable for LangGraph nodes,
            CrewAI tasks, or any custom AI workflow engine.
        """

        system_prompt = self._build_system_prompt(request)
        scan_prompt = self._build_scan_prompt(request)
        outline_prompt = self._build_outline_prompt(request)
        chapter_prompts = {
            chapter: self._build_chapter_prompt(request, chapter)
            for chapter in request.desired_chapters
        }
        review_prompt = self._build_review_prompt(request)
        return ThesisDraftBundle(
            system_prompt=system_prompt,
            scan_prompt=scan_prompt,
            outline_prompt=outline_prompt,
            chapter_prompts=chapter_prompts,
            review_prompt=review_prompt,
            deliverable_manifest=request.desired_outputs,
        )

    def summarize_assets(self, assets: Sequence[AssetItem]) -> str:
        """Create a compact textual inventory of available source assets.

        Why this helper matters for LLM systems
        ---------------------------------------
        Large language models often perform better when they receive a short, normalized
        evidence list rather than a raw directory dump. This method converts multiple
        heterogeneous materials into a readable bullet list that can be embedded in
        prompts without requiring the model to infer structure from filenames alone.

        Parameters
        ----------
        assets:
            Sequence of `AssetItem` objects describing the user-approved evidence pool.

        Returns
        -------
        str
            Multi-line human-readable asset manifest suitable for prompt assembly.
        """

        if not assets:
            return "- No source assets were declared."
        rows = []
        for item in assets:
            rows.append(
                f"- {item.name} | type={item.asset_type} | reliability={item.reliability} "
                f"| location={item.location} | summary={item.summary}"
            )
        return "\n".join(rows)

    def _build_system_prompt(self, request: ThesisProjectInput) -> str:
        return (
            "You are an academic writing agent specialized in drafting master's theses "
            f"from completed research work in {request.discipline}. "
            f"Primary language: {request.language}. "
            "You must remain evidence-grounded, conservative, and traceable. "
            "You may only use the provided assets and verified references. "
            f"Hard constraints: {'; '.join(request.hard_constraints)}"
        )

    def _build_scan_prompt(self, request: ThesisProjectInput) -> str:
        return (
            "Stage 1: Scan all declared materials and produce a structured inventory.\n"
            "Required output:\n"
            "1. list of usable materials\n"
            "2. list of draft chapters already present\n"
            "3. list of figures and what they can support\n"
            "4. list of references already available\n"
            "5. list of missing or unreliable materials\n"
            "6. conservative statement of what thesis mainline is currently supportable\n\n"
            "Declared assets:\n"
            f"{self.summarize_assets(request.source_assets)}"
        )

    def _build_outline_prompt(self, request: ThesisProjectInput) -> str:
        return (
            f"Stage 2: Build an evidence-grounded outline for the thesis titled "
            f"《{request.thesis_title}》.\n"
            "For each chapter, specify:\n"
            "- the physical or academic question being addressed\n"
            "- what materials support it\n"
            "- what figures or equations belong there\n"
            "- what must remain as [待补充]\n\n"
            "Target chapter order:\n"
            + "\n".join(f"- {name}" for name in request.desired_chapters)
        )

    def _build_chapter_prompt(self, request: ThesisProjectInput, chapter: str) -> str:
        return (
            f"Draft chapter: {chapter}\n"
            f"Thesis title: {request.thesis_title}\n"
            f"Discipline: {request.discipline}\n"
            f"Abstract style: {request.abstract_style}\n"
            "Rules:\n"
            + "\n".join(f"- {rule}" for rule in request.hard_constraints)
            + "\nAdditional instruction:\n"
            "Use concise academic language. Explain figure meaning, equation meaning, "
            "and claim boundaries. If evidence is missing, explicitly mark [待补充]."
        )

    def _build_review_prompt(self, request: ThesisProjectInput) -> str:
        return (
            "Final review stage. Review the thesis as a strict academic reviewer.\n"
            "Check the following focus areas:\n"
            + "\n".join(f"- {item}" for item in request.reviewer_focus)
            + "\nFlag any unsupported claim, inconsistent terminology, equation error, "
            "unit problem, weak figure explanation, or fabricated-looking reference."
        )
