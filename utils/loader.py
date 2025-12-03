import json
import os

def load_documents():
    """
    Loads sample document data from the data folder.
    Returns parsed JSON as a Python dict.
    """
    file_path = os.path.join("data", "sample_documents.json")
    with open(file_path, "r") as f:
        return json.load(f)
