"""
Unit tests for doxygen_parser.py, which extracts documentation
from Doxygen-generated XML files into structured Python dicts.

These tests cover:
- Top-level (file-level) function docs
- Class-level docs and member methods
- Template classes
- Handling of malformed XML with graceful skipping and a printed warning
"""

import os
import pytest
from inspect4cpp.analyzers.doxygen_parser import parse_doxygen_xml

# Directory containing our Doxygen XML fixtures
FIXTURE_DIR = os.path.join(
    os.path.dirname(__file__),
    "test_files",
    "test_doxygen_parser"
)

def test_parse_file_level_functions():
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


def test_parse_simple_class():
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

def test_parse_template_class():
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


def test_malformed_xml_is_skipped(capsys):
    """
    If a Doxygen XML file is malformed, parse_doxygen_xml should not raise,
    should omit any entries from that file, and should print a warning.
    """
    docs = parse_doxygen_xml(FIXTURE_DIR)

    # The 'broken' entries should not appear
    assert "broken" not in docs["functions"]
    assert "broken" not in docs["classes"]

    # Capture the printed warning
    captured = capsys.readouterr().out
    assert "[WARN] Failed to parse malformed.xml" in captured