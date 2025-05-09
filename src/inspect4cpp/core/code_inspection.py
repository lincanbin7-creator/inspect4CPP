# src/inspect4cpp/core/code_inspection.py
import os
from inspect4cpp.analyzers.ast_parser import parse_cpp_file
from inspect4cpp.analyzers.function_extractor import extract_functions
from inspect4cpp.analyzers.class_extractor import extract_classes
import json

class CodeInspection:
    def __init__(self, source_file, output_dir):
        """
        Initializes the inspection pipeline for a given C++ source file.

        :param source_file: Path to the .cpp file
        :param output_dir: Directory to store the output JSON
        """
        self.source_file = source_file
        self.output_dir = output_dir
        self.translation_unit = None
        self.result = {}

    def run(self):
        # Parse AST
        self.translation_unit = parse_cpp_file(self.source_file)

        # Extract functions and classes
        functions = extract_functions(self.translation_unit)
        classes = extract_classes(self.translation_unit)

        # Organize output
        self.result = {
            "file": os.path.abspath(self.source_file),
            "functions": functions,
            "classes": classes
        }

        # Write to JSON
        os.makedirs(self.output_dir, exist_ok=True)
        filename = os.path.basename(self.source_file).replace(".cpp", "_analysis.json")
        out_path = os.path.join(self.output_dir, filename)

        with open(out_path, 'w') as f:
            json.dump(self.result, f, indent=4)

        print(f"Analysis complete. Output saved to {out_path}")
        return self.result