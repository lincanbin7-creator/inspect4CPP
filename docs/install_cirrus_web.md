# Install *inspect4C++* on Cirrus (Web Interface)

This guide explains how to install and run *inspect4C++* on the Cirrus platform with the web interface enabled.

## Prerequisites

* Access to the Cirrus HPC platform
* Python ≥ 3.10 (tested with Python 3.12.1)

## Installation Steps

### 1. Load Python 3.12.1

```bash
module load python/3.12.1
```

### 2. Clone the repository

```bash
git clone https://git.ecdf.ed.ac.uk/msc-24-25/s2666548.git
cd s2666548
```

### 3. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate
```

### 4. Install the package (CLI + Web interface)

```bash
pip install .'[web]'
```

### 5. Run the web interface

```bash
streamlit run src/inspect4cpp/web/home.py
```

After running the final command, Streamlit will display a message similar to:

```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
Network URL: http://129.215.xx.xx:8501
External URL: http://129.215.xx.xx:8501
```

### 6. Access the Web Interface

To use the web interface from outside Cirrus, open the **External URL** shown in the Streamlit output in your local web browser.
