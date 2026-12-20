"""Contract tests for the editable deterministic-data template."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "deterministic-data"
EXAMPLE = PLUGIN / "catalogues" / "example.catalogue.json"
VALIDATOR = PLUGIN / "scripts" / "validate_catalogue.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("validate_catalogue", VALIDATOR)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def example() -> dict[str, object]:
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_example_catalogue_is_structurally_valid() -> None:
    assert load_validator().validate_catalogue(example()) == []


def test_catalogue_schema_encodes_cli_portable_constraints() -> None:
    schema = json.loads(
        (PLUGIN / "references" / "catalogue.schema.json").read_text(encoding="utf-8")
    )
    definition = schema["properties"]["definitions"]["items"]

    assert definition["properties"]["definition_id"]["pattern"]
    assert len(definition["allOf"]) == 2


def test_duplicate_alias_is_rejected() -> None:
    catalogue = example()
    catalogue["definitions"][1]["aliases"] = [" ACTIVE   UNITS "]
    assert "alias_duplicate" in load_validator().validate_catalogue(catalogue)


def test_approved_definition_requires_a_binding() -> None:
    catalogue = example()
    catalogue["definitions"][0]["source_binding"] = None
    assert "approved_without_source_binding" in load_validator().validate_catalogue(
        catalogue
    )


def test_candidate_cannot_have_a_binding() -> None:
    catalogue = example()
    catalogue["definitions"][1]["source_binding"] = {
        "adapter_id": "synthetic",
        "query_id": "synthetic",
    }
    assert "nonapproved_with_source_binding" in load_validator().validate_catalogue(
        catalogue
    )


def test_catalogue_cli_does_not_echo_values(tmp_path: Path) -> None:
    catalogue = example()
    secret = "CANARY-CATALOGUE-VALUE-MUST-NOT-ECHO"
    catalogue["definitions"][0]["aliases"] = [secret, secret]
    path = tmp_path / "catalogue.json"
    path.write_text(json.dumps(catalogue), encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(VALIDATOR), str(path)],
        capture_output=True,
        check=False,
        text=True,
    )

    output = json.loads(result.stdout)
    assert result.returncode == 1
    assert output["authority"] == "structural_only"
    assert secret not in result.stdout


def test_plugin_ships_only_the_synthetic_example_catalogue() -> None:
    # The skill counts any other file under catalogues/ as a user-owned
    # catalogue, so shipping one would make it engage for every installer.
    shipped = sorted(path.name for path in (PLUGIN / "catalogues").iterdir())
    assert shipped == ["example.catalogue.json"]


def test_docs_make_user_ownership_and_data_boundary_explicit() -> None:
    readme = (PLUGIN / "README.md").read_text(encoding="utf-8")
    skill = (PLUGIN / "skills" / "data-routing" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    normalized_skill = " ".join(skill.split())

    assert "Fork or copy this repository" in readme
    assert "Do not edit an installed marketplace cache" in readme
    assert "Never put credentials" in readme
    assert "supported window token does not establish concrete dates" in " ".join(
        readme.split()
    ).lower()
    assert "calendar, timezone and close rule" in readme
    assert "user-owned catalogue" in skill
    output = skill.split("## Output", 1)[1]
    assert output.index("Evidence receipt") < output.index("Canonical value")
    assert "routing does not engage" in " ".join(readme.split())
    head = skill.split("---", 2)[1]
    assert "Use only when the user has a deterministic-data catalogue" in head
    assert "Not for ordinary analysis when no catalogue exists" in head
    assert "If no user-owned catalogue exists and the user did not ask for the example, this skill does not apply" in normalized_skill
    # A customised catalogue shipped in the plugin (the documented fork setup)
    # is user-owned; only the synthetic example needs an explicit request.
    assert "a customised catalogue shipped in this plugin under `${CLAUDE_PLUGIN_ROOT}/catalogues/`" in normalized_skill
    assert "(any file there except `example.catalogue.json`)" in normalized_skill
    assert "route through it only when the user explicitly asks for the example" in normalized_skill
    assert "label any figure as non-canonical" in normalized_skill
    assert "Do not withhold an answer, or produce an evidence receipt, only because no catalogue exists" in normalized_skill
    assert "Use this command shape unchanged" in normalized_skill
    assert "\n   ```\n\n   Exit code 0 means" in skill
    assert skill.count("```") % 2 == 0
    assert "When no user-owned catalogue exists, skip this section" in output
    assert 'validate_evidence_receipt.py" --expected-epoch "<prompt_epoch>" <<\'RECEIPT_JSON\'' in skill
    assert "supported window token does not define concrete dates" in normalized_skill
    assert "supply all three required rules" in normalized_skill
    assert "calendar, timezone and close rule" in normalized_skill
    assert "concrete bounds are unresolved" in normalized_skill
    assert "Return one evidence receipt inline" in skill
    assert "Do not write the receipt to a file" in skill
    assert "temporary or scratchpad file" in normalized_skill
    assert "pass the JSON through standard input" in normalized_skill
    assert "`<<'RECEIPT_JSON'`" in skill
    assert "never create a file just to validate it" in normalized_skill.lower()
    assert "--expected-epoch" in skill
    assert '`--expected-epoch "<prompt_epoch>"` as one quoted argument' in skill
    assert "calendar date alone is not a prompt epoch" in normalized_skill
    assert "Set `prompt_epoch` to that exact route ID" in skill
    assert "must remain usable when LLM Accuracy is not installed" in normalized_skill
    assert "Apply the LLM Accuracy claim-fidelity check" not in skill
    assert "Structural validation" in skill
    assert "same response before any canonical value" in normalized_skill
    assert "must contain exactly" in normalized_skill
    assert "A routing summary or a different" in normalized_skill
    assert "`claim_status` to `withheld`" in skill
    assert "`source_refs`: a non-empty list" in skill
    assert "`freshness`, `completeness`, and `conflict`" in skill
    assert "any completed nonzero" in normalized_skill
    assert "could not be launched" in normalized_skill


@pytest.mark.parametrize("invalid", [[], {}, None, True, 1, 1.5, "invalid"])
def test_invalid_status_types_return_structured_errors(invalid, tmp_path):
    catalogue = example()
    catalogue["definitions"][0]["status"] = invalid
    assert "status_invalid" in load_validator().validate_catalogue(catalogue)
    path = tmp_path / "catalogue.json"
    path.write_text(json.dumps(catalogue), encoding="utf-8")
    process = subprocess.run(
        [sys.executable, str(VALIDATOR), str(path)],
        text=True, capture_output=True, check=False,
    )
    assert process.returncode == 1
    assert process.stderr == ""
    output = json.loads(process.stdout)
    assert output["status"] == "fail"
    assert output["authority"] == "structural_only"
    assert "status_invalid" in output["errors"]


def test_deep_catalogue_json_fails_without_echo(tmp_path):
    path = tmp_path / "catalogue.json"
    path.write_text(
        "[" * 10_000 + '"SYNTHETIC-NO-ECHO"' + "]" * 10_000, encoding="utf-8"
    )
    process = subprocess.run(
        [sys.executable, str(VALIDATOR), str(path)],
        text=True, capture_output=True, check=False,
    )
    assert process.returncode == 1
    assert process.stderr == ""
    output = json.loads(process.stdout)
    assert output["status"] == "fail"
    # Decoder recursion limits differ by Python version and OS. A decoder may
    # reject the depth or parse the outer list, which is still an invalid catalogue.
    assert output["errors"] in (["catalogue_unreadable"], ["catalogue_not_object"])
    assert "SYNTHETIC-NO-ECHO" not in process.stdout


def test_huge_integer_catalogue_fails_without_traceback(tmp_path):
    # Python rejects integers over 4,300 digits with a plain ValueError, not JSONDecodeError.
    path = tmp_path / "catalogue.json"
    path.write_text('{"schema_version":' + "9" * 5_000 + "}", encoding="utf-8")
    process = subprocess.run(
        [sys.executable, str(VALIDATOR), str(path)],
        text=True, capture_output=True, check=False,
    )
    assert process.returncode == 1
    assert process.stderr == ""
    output = json.loads(process.stdout)
    assert output["status"] == "fail"
    if hasattr(sys, "get_int_max_str_digits"):
        assert output["errors"] == ["catalogue_unreadable"]
    else:  # Python builds before the 4,300-digit limit parse the number
        assert "catalogue_unreadable" not in output["errors"]
    assert "9" * 50 not in process.stdout
