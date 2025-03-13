# Meeting Minutes

**Date:** January 24, 2025  
**Location:** Online (Microsoft Teams)   
**Attendees:** Juan Rodriguez Herrera, Canbin Lin  

---

## **Agenda**
1. Introduction to Inspect4[c/c++/j] project guidance
2. Discussion on Python libraries for parsing Java, C and C++ files
3. Overview of project-related notebooks and resources
4. Project repository management and collaboration requirements

---

## **Discussion Points**

### **1. Inspect4[c/c++/j] Project Guidance**
- Juan provided information about Inspect4py, including:
  - **Inspect4py Paper:** [IEEE Paper](https://ieeexplore.ieee.org/document/9796219)
  - **Inspect4py GitHub Repository:** [GitHub Repository](https://github.com/SemanticRepoHub/inspect4py)
  - **Installation & Setup:**
    - A Conda Python 3.10 environment is required.
    - Installation steps:
      ```bash
      conda create --name py10 python=3.10
      conda activate py10
      pip install inspect4py
      ```
    - Key code files:
      - `cli.py` (core logic)
      - `utils.py`
      - `staticfg/builder.py`
  - **Core Features of Inspect4[c/c++/j]:**
    - Extract imported modules and determine whether they are internal or external.
    - Extract all functions, including documentation, parameters, arguments, AST tree (if possible), and call lists.
    - Extract all classes, their methods, documentation, and hierarchical structures.
    - Extract README files and directory hierarchies.
    - Extract project dependencies, licenses, and GitHub metadata.
    - Additional features (if time permits):
      - Classify test files.
      - Classify the type of software project (script, package, library, or service).
      - Generate a ranked list of software invocation methods.

### **2. Python Libraries for Parsing Java and C Files**
- Juan provided Python libraries for parsing Java and C code:
  - **Java Parsing:** `javalang`
  - **C Parsing:** `pycparser`
    - Requires preprocessing with `gcc` to clean up macros and includes.
    - Related code is included in this [Google Colab Notebook](https://colab.research.google.com/drive/1yy6x7BjHz_vlMfov2KODghR4tjOCi6gq?usp=sharing).
  - These tools can serve as a starting point for students but should be extended further.

### **3. Shared Notebooks and Resources**
- Juan compiled a set of useful Jupyter Notebooks, stored in a GitHub repository:
  - **Repository Link:** [SemanticRepoHub/Collection_Notebooks](https://github.com/SemanticRepoHub/Collection_Notebooks)
  - Key Google Colab Resources:
    - [`PythonSim.ipynb`](https://colab.research.google.com/drive/1BWSxM95NPGrmkpXH_2iGiKSpDUhpt_WE?usp=sharing)
      - Demonstrates the use of Inspect4py to extract repository information.
    - [`parsing_java_c_test.ipynb`](https://colab.research.google.com/drive/1yy6x7BjHz_vlMfov2KODghR4tjOCi6gq?usp=sharing)
      - Parses Java and C code into AST structures.

### **4. Project Repository Management and Collaboration**
- **Project Packaging:**
  
  - Inspect4c, Inspect4c++, and Inspect4j should be packaged using `setuptools` and support installation via `pip`:
    ```bash
    pip install inspect4py
    ```
- **GitLab Collaboration:**
  
  - Create GitHub repositories.
  - Active collaboration is expected to begin around early February.

---

## **Next Steps**
1. Familiarize with the Inspect4py code structure and adopt the same vocabulary format for data storage.
2. Explore and evaluate `javalang` and `pycparser`, and research suitable libraries for C++ parsing.
3. Utilize shared Google Colab notebooks as a foundation for development.
4. Work on packaging the project as an installable tool using `setuptools`.
5. Start selecting the programming language for the project.

### **Next Meeting**
**Date:** Friday, January 31, 2025  
**Time:** 11:00 - 11:45  
**Location:** BAYES Meeting Room 2.56 (Capacity 10) (GB)  
**Agenda:** Review progress on project setup and discuss challenges encountered.

---

**Meeting End Time:** January 24, 2025  
**Recorder:** Canbin Lin