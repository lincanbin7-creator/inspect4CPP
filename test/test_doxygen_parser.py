"""
Unit tests for doxygen_parser.py

These tests verify that Doxygen-generated XML is parsed into the expected
Python dict structure by `parse_doxygen_xml`.

The suite contains two kinds of tests:

1) Fixture-based tests
   - They reuse your existing sample XML files under:
       tests/test_files/test_doxygen_parser/
     If the directory is missing on a machine (e.g., CI without fixtures),
     we mark those tests as skipped so the rest can still run.

2) Self-contained tests (no external fixtures)
   - They create minimal XML files inside pytest's `tmp_path` at runtime.
   - These hit edge cases and robustness branches:
       * empty directories / non-XML files
       * access modifiers
       * missing fields (type/params/descriptions)
       * parameter combinations (missing name/type)
       * nested description tags
       * overloaded functions (key overwrite behavior)
       * malformed XML warning logging (captured with `caplog`)
"""

import os
from pathlib import Path
import pytest

# Import the function under test
from inspect4cpp.analyzers.doxygen_parser import parse_doxygen_xml

# -----------------------------------------------------------------------------
# Fixture directory support (your original samples). If not present,
# fixture-based tests will be skipped gracefully.
# -----------------------------------------------------------------------------

FIXTURE_DIR = os.path.join(
    os.path.dirname(__file__),
    "test_files",
    "test_doxygen_parser",
)
HAS_FIXTURES = Path(FIXTURE_DIR).exists()


# -----------------------------------------------------------------------------
# Helpers for self-contained XML creation
# -----------------------------------------------------------------------------


def _write(tmp_path, name: str, content: str) -> Path:
    """
    Write a text file under tmp_path and return the Path.
    All XML snippets in this test file are minimal-yet-valid for the parser.
    """
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


# -----------------------------------------------------------------------------
# Your original (fixture-based) tests, with a fix for the malformed-XML assertion
# -----------------------------------------------------------------------------


@pytest.mark.skipif(not HAS_FIXTURES, reason="Fixture directory not found")
def test_parse_file_level_functions_with_fixtures():
    """
    Given functions.xml describing two top-level functions foo and bar,
    ensure parse_doxygen_xml populates documentation['functions'] correctly.
    """
    docs = parse_doxygen_xml(FIXTURE_DIR)
    funcs = docs["functions"]

    # foo
    assert "foo" in funcs
    foo = funcs["foo"]
    assert foo["doc"]["short"] == "Compute foo"
    assert foo["doc"]["long"] == "Long description of foo."
    assert foo["return_type"] == "int"
    assert foo["params"] == [{"name": "a", "type": "int"}]

    # bar
    assert "bar" in funcs
    bar = funcs["bar"]
    assert bar["doc"]["short"] == "Perform bar"
    assert bar["doc"]["long"] == "Long description of bar."
    assert bar["return_type"] == "void"
    assert bar["params"] == []


@pytest.mark.skipif(not HAS_FIXTURES, reason="Fixture directory not found")
def test_parse_simple_class_with_fixtures():
    """
    Given class_simple.xml describing MyClass with one method,
    ensure parse_doxygen_xml populates documentation['classes'] correctly.
    """
    docs = parse_doxygen_xml(FIXTURE_DIR)
    classes = docs["classes"]

    assert "MyClass" in classes
    cls = classes["MyClass"]

    # Class-level documentation
    assert "Brief for MyClass." in cls["doc"]["short"]
    assert "Detailed docs for MyClass." in cls["doc"]["long"]

    # Single method doSomething
    methods = cls["methods"]
    assert "doSomething" in methods
    m = methods["doSomething"]
    assert m["doc"]["short"] == "Does something important."
    assert "Full explanation of doSomething." in m["doc"]["long"]
    assert m["return_type"] == "void"
    assert m["params"] == [{"name": "x", "type": "float"}]


@pytest.mark.skipif(not HAS_FIXTURES, reason="Fixture directory not found")
def test_parse_template_class_with_fixtures():
    """
    Given class_template.xml describing TemplateClass<T>,
    ensure parse_doxygen_xml picks up templated class name and its method.
    """
    docs = parse_doxygen_xml(FIXTURE_DIR)
    classes = docs["classes"]

    # The template name includes the angle brackets
    tpl_name = "TemplateClass<T>"
    assert tpl_name in classes
    cls = classes[tpl_name]

    # Method getValue
    assert "getValue" in cls["methods"]
    g = cls["methods"]["getValue"]
    assert g["doc"]["short"] == "Get the stored value."
    # No parameters in this fixture
    assert g["params"] == []
    assert g["return_type"] == "T"


@pytest.mark.skipif(not HAS_FIXTURES, reason="Fixture directory not found")
def test_malformed_xml_is_skipped_with_fixtures(caplog):
    """
    If a Doxygen XML file is malformed, parse_doxygen_xml should not raise,
    should omit any entries from that file, and should log a warning.

    NOTE: This assumes your fixture directory contains a 'malformed.xml' file.
    """
    caplog.set_level("WARNING")

    docs = parse_doxygen_xml(FIXTURE_DIR)

    # The 'broken' entries should not appear
    assert "broken" not in docs["functions"]
    assert "broken" not in docs["classes"]

    # Verify a warning log was emitted for malformed.xml
    found = any(
        "Failed to parse" in message and "malformed.xml" in message
        for message in caplog.messages
    )
    assert found, f"No warning log found. Captured logs: {caplog.messages}"


# -----------------------------------------------------------------------------
# Self-contained tests (no external fixtures required)
# -----------------------------------------------------------------------------


def test_empty_dir_returns_empty(tmp_path):
    """
    The parser should tolerate an empty directory and return empty dicts.
    """
    docs = parse_doxygen_xml(tmp_path)
    assert docs == {"functions": {}, "classes": {}}


def test_ignores_non_xml_files(tmp_path):
    """
    Non-XML files in the input directory should be ignored silently.
    """
    _write(tmp_path, "note.txt", "not xml")
    docs = parse_doxygen_xml(tmp_path)
    assert docs == {"functions": {}, "classes": {}}


def test_member_access_levels_and_section_filtering(tmp_path):
    """
    The parser only collects functions from sectiondefs whose kind endswith('func'),
    and should preserve the 'prot' attribute as the 'access' value.
    """
    xml = """<doxygen>
      <compounddef kind="class">
        <compoundname>AccessDemo</compoundname>
        <sectiondef kind="public-func">
          <memberdef kind="function" prot="public">
            <type>void</type><name>pub</name>
          </memberdef>
        </sectiondef>
        <sectiondef kind="protected-func">
          <memberdef kind="function" prot="protected">
            <type>int</type><name>prot</name>
          </memberdef>
        </sectiondef>
        <sectiondef kind="private-func">
          <memberdef kind="function" prot="private">
            <type>bool</type><name>priv</name>
          </memberdef>
        </sectiondef>
        <!-- This should be ignored (not a *-func section) -->
        <sectiondef kind="public-attrib">
          <memberdef kind="variable"><name>ignoredVar</name></memberdef>
        </sectiondef>
      </compounddef>
    </doxygen>"""
    _write(tmp_path, "access.xml", xml)
    docs = parse_doxygen_xml(tmp_path)
    methods = docs["classes"]["AccessDemo"]["methods"]
    assert set(methods) == {"pub", "prot", "priv"}
    assert methods["pub"]["access"] == "public"
    assert methods["prot"]["access"] == "protected"
    assert methods["priv"]["access"] == "private"


def test_missing_fields_defaults(tmp_path):
    """
    If a function lacks a <type> or descriptions, the parser should
    apply defaults: return_type="", doc.short="", doc.long="".
    """
    xml = """<doxygen>
      <compounddef kind="file">
        <sectiondef>
          <memberdef kind="function">
            <name>noTypeFunc</name>
          </memberdef>
        </sectiondef>
      </compounddef>
    </doxygen>"""
    _write(tmp_path, "missing_fields.xml", xml)
    docs = parse_doxygen_xml(tmp_path)
    f = docs["functions"]["noTypeFunc"]
    assert f["return_type"] == ""  # default when <type> missing
    assert f["doc"]["short"] == ""
    assert f["doc"]["long"] == ""
    assert f["params"] == []


def test_params_without_declname_or_type(tmp_path):
    """
    Parameter extraction should be resilient:
    - when <declname> is missing -> name=""
    - when <type> is missing     -> type=""
    - empty <param> becomes {"name":"", "type":""}
    """
    xml = """<doxygen>
      <compounddef kind="file">
        <sectiondef>
          <memberdef kind="function">
            <type>void</type><name>mixParams</name>
            <param><type>int</type><declname>a</declname></param>
            <param><type>float</type></param>
            <param><declname>c</declname></param>
            <param></param>
          </memberdef>
        </sectiondef>
      </compounddef>
    </doxygen>"""
    _write(tmp_path, "params.xml", xml)
    docs = parse_doxygen_xml(tmp_path)
    params = docs["functions"]["mixParams"]["params"]
    assert params == [
        {"name": "a", "type": "int"},
        {"name": "", "type": "float"},
        {"name": "c", "type": ""},
        {"name": "", "type": ""},
    ]


def test_nested_description_text_extraction(tmp_path):
    """
    Descriptions can contain nested tags. The parser flattens <para> text and
    nested child texts, joining lines with '\n'. We assert presence of key tokens.
    """
    xml = """<doxygen>
      <compounddef kind="file">
        <sectiondef>
          <memberdef kind="function">
            <type>int</type><name>descFun</name>
            <briefdescription>
              <para>Alpha <bold>beta</bold> gamma.</para>
            </briefdescription>
            <detaileddescription>
              <para>First line.</para>
              <para>Second <computeroutput>code</computeroutput> line.</para>
            </detaileddescription>
          </memberdef>
        </sectiondef>
      </compounddef>
    </doxygen>"""
    _write(tmp_path, "desc.xml", xml)
    docs = parse_doxygen_xml(tmp_path)
    d = docs["functions"]["descFun"]["doc"]
    # The helper collects parent text and nested children texts.
    assert "Alpha" in d["short"]
    assert "beta" in d["short"]
    assert "gamma." in d["short"]
    assert d["long"].startswith("First line.")
    assert "Second" in d["long"]
    assert "code" in d["long"]


def test_overloaded_functions_last_wins(tmp_path):
    """
    When two functions share the same <name>, the dict key collides.
    Current behavior: later definitions overwrite earlier ones ("last wins").
    This test documents that behavior explicitly.
    """
    xml = """<doxygen>
      <compounddef kind="file">
        <sectiondef>
          <memberdef kind="function"><type>int</type><name>over</name>
            <param><type>int</type><declname>a</declname></param>
          </memberdef>
          <memberdef kind="function"><type>float</type><name>over</name>
            <param><type>float</type><declname>x</declname></param>
          </memberdef>
        </sectiondef>
      </compounddef>
    </doxygen>"""
    _write(tmp_path, "over.xml", xml)
    docs = parse_doxygen_xml(tmp_path)
    f = docs["functions"]["over"]
    assert f["return_type"] == "float"
    assert f["params"] == [{"name": "x", "type": "float"}]


def test_logs_warning_on_malformed_xml(tmp_path, caplog):
    """
    A malformed XML file should be skipped and produce a WARNING log.
    We also assert that no exceptions escape from parse_doxygen_xml.
    """
    # Intentionally broken XML (closing tags don't match)
    bad = "<doxygen><compounddef></doxygen>"
    _write(tmp_path, "malformed.xml", bad)

    caplog.set_level("WARNING")
    docs = parse_doxygen_xml(tmp_path)
    assert docs == {"functions": {}, "classes": {}}

    # Verify a warning mentioning this filename
    assert any(
        "Failed to parse" in m and "malformed.xml" in m for m in caplog.messages
    ), f"No warning log found. Captured logs: {caplog.messages}"
