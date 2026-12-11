import os
import json
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_response_files(response_dir: str) -> list:
    """Load all .response.txt files from the specified directory."""
    files = []
    for file_path in Path(response_dir).glob("*.response.txt"):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # Try to parse as JSON if it looks like structured data
                if content.strip().startswith('{') or content.strip().startswith('['):
                    try:
                        data = json.loads(content)
                        files.append({
                            'file': str(file_path),
                            'content': data,
                            'raw': content
                        })
                    except json.JSONDecodeError:
                        # If JSON fails, store raw content
                        files.append({
                            'file': str(file_path),
                            'content': content,
                            'raw': content
                        })
                else:
                    # Store raw content for non-JSON files
                    files.append({
                        'file': str(file_path),
                        'content': content,
                        'raw': content
                    })
        except Exception as e:
            logging.error(f"Error reading file {file_path}: {e}")
            continue
    return files

def load_py_files(py_dir: str) -> list:
    """Load all .py files from the specified directory."""
    files = []
    for file_path in Path(py_dir).glob("*.py"):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                files.append({
                    'file': str(file_path),
                    'content': content,
                    'raw': content
                })
        except Exception as e:
            logging.error(f"Error reading file {file_path}: {e}")
            continue
    return files

def main():
    # Define paths
    response_dir = "experiment_bootstrap"
    py_dir = "kpl_lab"

    # Load all response files
    response_files = load_response_files(response_dir)
    py_files = load_py_files(py_dir)

    # Output the results
    for file in response_files:
        logging.info(f"Response file: {file['file']}")
        logging.info(f"Content: {file['content'][:500]}...")  # Log first 500 chars

    for file in py_files:
        logging.info(f"Python file: {file['file']}")
        logging.info(f"Content: {file['content'][:500]}...")  # Log first 500 chars

if __name__ == "__main__":
    main()
