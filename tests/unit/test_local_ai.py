from reviable.adapters.local_ai import note_form, to_findings, worked_examples
from reviable.adapters.pack import load_pack
from reviable.application.notes import sort_findings

PACK = load_pack("packs/education.yaml")


def findings_from(answer):
    form = note_form(PACK).model_validate_json(answer["content"])
    return to_findings(form.model_dump(), PACK)


def test_the_worked_examples_are_correct():
    answers = worked_examples(PACK)[1::2]
    for example, answer in zip(PACK.examples, answers, strict=True):
        findings = findings_from(answer)
        assert {finding.name for finding in findings} == set(example.answers)
        assert sort_findings(findings, example.note, PACK) == (findings, [])


def test_code_decides_what_is_a_need_or_a_fact():
    findings = findings_from(worked_examples(PACK)[1])
    assert [finding.kind for finding in findings] == ["need", "need", "fact", "blocker"]
    assert findings[0].value == "45000"