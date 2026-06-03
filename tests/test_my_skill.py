from src.my_skill import AssetItem, CompletedWorkThesisSkill, ThesisProjectInput


def test_build_bundle_contains_chapter_prompts() -> None:
    request = ThesisProjectInput(
        thesis_title="Test Thesis",
        discipline="physics",
        source_assets=[
            AssetItem(
                name="draft.docx",
                asset_type="draft",
                location="./draft.docx",
                summary="Partial draft",
            )
        ],
    )
    bundle = CompletedWorkThesisSkill().build_bundle(request)
    assert "第1章 绪论" in bundle.chapter_prompts
    assert "do not fabricate data".lower() in bundle.system_prompt.lower()


def test_asset_summary_is_not_empty() -> None:
    skill = CompletedWorkThesisSkill()
    text = skill.summarize_assets(
        [
            AssetItem(
                name="figure.png",
                asset_type="figure",
                location="./figure.png",
                summary="Key result figure",
            )
        ]
    )
    assert "figure.png" in text
    assert "type=figure" in text
