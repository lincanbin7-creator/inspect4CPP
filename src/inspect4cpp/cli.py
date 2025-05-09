# src/inspect4cpp/cli.py
import os
import sys
import argparse

# Add project root to PYTHONPATH dynamically
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from inspect4cpp.core.code_inspection import CodeInspection

def main():
    parser = argparse.ArgumentParser(
        description="inspect4cpp - C++ Static Code Analysis Tool"
    )
    parser.add_argument("source", help="Path to the C++ source file (.cpp)")
    parser.add_argument("-o", "--out", default="outputs", help="Output directory for JSON results")

    args = parser.parse_args()

    try:
        inspector = CodeInspection(args.source, args.out)
        inspector.run()
    except Exception as e:
        print(f"[ERROR] Analysis failed: {e}")

if __name__ == "__main__":
    main()
