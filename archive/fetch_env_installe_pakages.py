import subprocess

# List of packages to record
packages = [
    'fastapi', 'uvicorn', 'gradio', 'pydantic', 'python-multipart',
    'langchain', 'langchain-core', 'langchain-community', 'langchain-google-vertexai', 'langgraph',
    'google-cloud-aiplatform', 'google-cloud-storage', 'google-auth',
    'chromadb', 'faiss-cpu',
    'pypdf', 'python-docx', 'unstructured', 'tiktoken',
    'python-dotenv', 'requests', 'numpy', 'pandas'
]

# Get exact installed versions for these packages
# This assumes the code is running inside the 'run1' environment
results = {}
for pkg in packages:
    try:
        version = subprocess.check_output(["pip", "show", pkg]).decode()
        v = [line for line in version.splitlines() if line.startswith("Version:")]
        results[pkg] = v[0].split(": ")[1] if v else 'Not installed'
    except Exception:
        results[pkg] = 'Not installed'

# Output as a CSV
import pandas as pd
pd.DataFrame(list(results.items()), columns=["Package", "Installed_Version"]).to_csv("conda_run1_installed_versions.csv", index=False)
'conda_run1_installed_versions.csv created with installed package versions.'