"""
doxygen_parser.py
========================================================

This module parses Doxygen-generated XML files and extracts structured documentation
for C++ classes, structs, and functions. It processes descriptions, parameters,
return types, and access modifiers to build a JSON-serialisable representation
of code-level documentation.

Features
--------
- Parses Doxygen XML outputs from a specified directory
- Supports:
    - Class and struct definitions (`<compounddef kind="class|struct">`)
    - File-level (non-member) functions (`<compounddef kind="file">`)
    - Brief and detailed descriptions
    - Function parameters (name and type)
    - Return types and access modifiers (public/protected/private)
- Supports both member and non-member function documentation
- Handles short (`briefdescription`) and long (`detaileddescription`) doc comments

Returned Structure
------------------
The `parse_doxygen_xml(xml_dir)` function returns:
    {
        "classes": {
            "ClassName": {
                "doc": {"short": "...", "long": "..."},
                "methods": {
                    "methodName": {
                        "doc": {...},
                        "params": [...],
                        "return_type": "...",
                        "access": "public"
                    },
                    ...
                }
            },
            ...
        },
        "functions": {
            "functionName": {
                "doc": {...},
                "params": [...],
                "return_type": "...",
                "access": "public"
            },
            ...
        }
    }
"""

import os
import logging
import xml.etree.ElementTree as ET

logging.basicConfig(level=logging.INFO)


def parse_doxygen_xml(xml_dir):
    """
    Parse all Doxygen XML files in a directory to extract structured documentation.

    Args:
        xml_dir (str): Path to the directory where Doxygen XML files are stored.

    Returns:
        dict: Dictionary with 'functions' and 'classes' documentation.
    """
    documentation = {"functions": {}, "classes": {}}

    for filename in os.listdir(xml_dir):
        if not filename.endswith(".xml"):
            continue

        filepath = os.path.join(xml_dir, filename)
        try:
            tree = ET.parse(filepath)
            root = tree.getroot()

            for compound in root.findall(".//compounddef"):
                kind = compound.attrib.get("kind")
                if kind in ("class", "struct"):
                    class_name = compound.findtext("compoundname")
                    documentation["classes"][class_name] = extract_class(compound)
                elif kind == "file":
                    documentation["functions"].update(
                        extract_file_level_functions(compound)
                    )

        except Exception as e:
            logging.warning(f"Failed to parse {filename}: {e}")

    return documentation


def extract_class(compound):
    """
    Extract documentation from a <compounddef> node representing a class or struct.

    Args:
        compound (ET.Element): The compounddef element for the class/struct.

    Returns:
        dict: Dictionary with documentation and method info.
    """
    class_info = {"doc": extract_description(compound), "methods": {}}

    for section in compound.findall("sectiondef"):
        if section.attrib.get("kind", "").endswith("func"):
            for member in section.findall("memberdef"):
                if member.attrib.get("kind") == "function":
                    method_name = member.findtext("name")
                    class_info["methods"][method_name] = extract_function(member)

    return class_info


def extract_file_level_functions(compound):
    """
    Extract file-level (non-member) functions from a compounddef node.

    Args:
        compound (ET.Element): The compounddef element for a file.

    Returns:
        dict: Dictionary of top-level function documentation.
    """
    functions = {}

    for section in compound.findall("sectiondef"):
        for member in section.findall("memberdef"):
            if member.attrib.get("kind") == "function":
                func_name = member.findtext("name")
                functions[func_name] = extract_function(member)

    return functions


def extract_function(member):
    """
    Extract function metadata from a <memberdef> node.

    Args:
        member (ET.Element): The memberdef element for the function.

    Returns:
        dict: Dictionary containing documentation, parameters, return type, and access modifier.
    """
    return {
        "doc": extract_description(member),
        "params": extract_parameters(member),
        "return_type": member.findtext("type", default=""),
        "access": member.attrib.get("prot", "public"),
    }


def extract_parameters(member):
    """
    Extract parameters from a function <memberdef> node.

    Args:
        member (ET.Element): The function member element.

    Returns:
        list[dict]: List of parameters with name and type.
    """
    params = []
    for param in member.findall("param"):
        param_name = param.findtext("declname") or ""
        param_type = param.findtext("type") or ""
        params.append({"name": param_name.strip(), "type": param_type.strip()})
    return params


def extract_description(node):
    """
    Extract short and long descriptions from a documentation node.

    Args:
        node (ET.Element): The element containing descriptions.

    Returns:
        dict: Dictionary with 'short' and 'long' description texts.
    """
    return {
        "short": extract_text_from_para(node.find("briefdescription")),
        "long": extract_text_from_para(node.find("detaileddescription")),
    }


def extract_text_from_para(section):
    """
    Extract textual content from <para> nodes inside a section.

    This implementation uses Element.itertext() so that both element .text and
    child .tail are captured in document order (e.g., '<bold>beta</bold> gamma.'
    yields 'beta gamma.'). Each <para> becomes one line; lines are joined by '\n'.

    Args:
        section (ET.Element): The description section (brief/detailed).

    Returns:
        str: Cleaned-up text content.
    """
    if section is None:
        return ""

    lines = []
    for p in section.findall("para"):
        text = "".join(p.itertext()).strip()
        if text:
            lines.append(text)

    return "\n".join(lines).strip()
