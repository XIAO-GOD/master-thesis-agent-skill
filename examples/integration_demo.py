"""Minimal integration example for LangGraph-based orchestration.

This example keeps the LLM call mocked on purpose so the repository stays runnable
without requiring a paid API key. To switch to a real model, replace `fake_llm_call`
with a LangChain chat model invocation such as `ChatOpenAI().invoke(...)`.
"""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, StateGraph

from src.my_skill import AssetItem, CompletedWorkThesisSkill, ThesisProjectInput


class ThesisState(TypedDict, total=False):
    request: ThesisProjectInput
    bundle: dict
    outline_result: str
    review_result: str


def fake_llm_call(prompt: str) -> str:
    """Return a deterministic placeholder to demonstrate orchestration flow."""
    return f"[MOCK LLM OUTPUT]\n{prompt[:400]}..."


def build_bundle_node(state: ThesisState) -> ThesisState:
    skill = CompletedWorkThesisSkill(profile_name="github-demo")
    bundle = skill.build_bundle(state["request"])
    return {"bundle": bundle.model_dump()}


def draft_outline_node(state: ThesisState) -> ThesisState:
    prompt = state["bundle"]["system_prompt"] + "\n\n" + state["bundle"]["outline_prompt"]
    return {"outline_result": fake_llm_call(prompt)}


def review_node(state: ThesisState) -> ThesisState:
    prompt = state["bundle"]["system_prompt"] + "\n\n" + state["bundle"]["review_prompt"]
    return {"review_result": fake_llm_call(prompt)}


def main() -> None:
    request = ThesisProjectInput(
        thesis_title="频率可调超导量子比特测控表征与标定实验研究",
        discipline="physics",
        source_assets=[
            AssetItem(
                name="superconducting_qubit_master_thesis_draft.docx",
                asset_type="draft",
                location="./materials/superconducting_qubit_master_thesis_draft.docx",
                summary="Existing thesis draft with partial chapters and figures.",
            ),
            AssetItem(
                name="measurement_plots",
                asset_type="figure",
                location="./materials/figures/",
                summary="Experimental plots for readout, spectroscopy, and calibration.",
            ),
            AssetItem(
                name="lab_notes",
                asset_type="note",
                location="./materials/notes/",
                summary="Notes on methods, assumptions, and missing details.",
                reliability="supporting",
            ),
        ],
    )

    graph = StateGraph(ThesisState)
    graph.add_node("build_bundle", build_bundle_node)
    graph.add_node("draft_outline", draft_outline_node)
    graph.add_node("review", review_node)

    graph.set_entry_point("build_bundle")
    graph.add_edge("build_bundle", "draft_outline")
    graph.add_edge("draft_outline", "review")
    graph.add_edge("review", END)

    app = graph.compile()
    result = app.invoke({"request": request})

    print("=== Outline Result ===")
    print(result["outline_result"])
    print("\n=== Review Result ===")
    print(result["review_result"])


if __name__ == "__main__":
    main()
