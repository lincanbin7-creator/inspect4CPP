import os
import xml.etree.ElementTree as ET


def parse_doxygen_xml(xml_dir):
    """
    Parse all Doxygen XML files in a directory to extract structured documentation.

    :param xml_dir: Path to the directory where Doxygen XML files are stored.
    :return: Dictionary with 'functions' and 'classes' documentation.
    """
    documentation = {
        "functions": {},
        "classes": {}
    }

    for filename in os.listdir(xml_dir):
        if not filename.endswith(".xml"):
            continue

        filepath = os.path.join(xml_dir, filename)
        try:
            tree = ET.parse(filepath)
            root = tree.getroot()

            for compound in root.findall(".//compounddef"):
                kind = compound.attrib.get("kind")
                if kind == "class":
                    class_name = compound.findtext("compoundname")
                    documentation["classes"][class_name] = extract_class(compound)
                elif kind == "file":
                    documentation["functions"].update(extract_file_level_functions(compound))
        except Exception as e:
            print(f"[WARN] Failed to parse {filename}: {e}")

    return documentation


def extract_class(compound):
    """
    Extract documentation from a class compounddef node.
    """
    class_info = {
        "doc": extract_description(compound),
        "methods": {}
    }

    for section in compound.findall("sectiondef"):
        if section.attrib.get("kind", "").endswith("func"):
            for member in section.findall("memberdef"):
                if member.attrib.get("kind") == "function":
                    method_name = member.findtext("name")
                    class_info["methods"][method_name] = extract_function(member)

    return class_info


def extract_file_level_functions(compound):
    """
    Extract top-level (non-class) functions from a file compound.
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
    Extract function-level documentation and signature info from a memberdef node.
    """
    return {
        "doc": extract_description(member),
        "params": extract_parameters(member),
        "return_type": member.findtext("type", default="")
    }


def extract_parameters(member):
    """
    Extract parameter list with name and type.
    """
    params = []
    for param in member.findall("param"):
        param_name = param.findtext("declname") or ""
        param_type = param.findtext("type") or ""
        params.append({
            "name": param_name.strip(),
            "type": param_type.strip()
        })
    return params


def extract_description(node):
    """
    Extract both short (brief) and long (detailed) descriptions from a node.
    """
    return {
        "short": extract_text_from_para(node.find("briefdescription")),
        "long": extract_text_from_para(node.find("detaileddescription"))
    }


def extract_text_from_para(section):
    """
    Extract text content from <para> nodes in a section.
    """
    if section is None:
        return ""

    paras = section.findall("para")
    lines = []
    for p in paras:
        if p.text:
            lines.append(p.text.strip())
        for child in p.findall(".//*"):
            if child.text:
                lines.append(child.text.strip())
    return "\n".join(lines).strip()