import os
from setuptools import setup, find_packages

def read(fname):
    """Read file content for long description"""
    return open(os.path.join(os.path.dirname(__file__), fname), encoding="utf-8").read()

# Read version from __init__.py
version = {}
with open("src/inspect4cpp/__init__.py", encoding="utf-8") as fp:
    exec(fp.read(), version)

# Read dependencies from requirements.txt
with open("requirements.txt", "r", encoding="utf-8") as f:
    install_requires = [line.strip() for line in f if line.strip()]

setup(
    name="inspect4cpp",
    version=version["__version__"],
    author="Canbin Lin",
    author_email="s2666548@ed.ac.uk",
    description="A static code analysis tool for C++ repositories.",
    long_description=read("README.md"),
    long_description_content_type="text/markdown",
    url="https://git.ecdf.ed.ac.uk/msc-24-25/s2666548",
    license="MIT",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    include_package_data=True,
    install_requires=install_requires,
    python_requires=">=3.6",
    classifiers=[
        "Programming Language :: Python",
        "Operating System :: OS Independent",
        "Development Status :: 3 - Alpha",
        "License :: OSI Approved :: MIT License",
        "Topic :: Software Development :: Quality Assurance",
    ],
    entry_points={
        "console_scripts": [
            "inspect4cpp = inspect4cpp.cli:main",  # Ensure cli.py has a main() function
        ],
    },
)