import subprocess
import os

def run_qwen_evaluation(judge_id: int, case_id: str, score_label: str, input_dir: str, image_path: str, output_dir: str):
    cmd = [
        'python', '-X', 'utf8', '-m', 'kpl_lab.blind',
        str(judge_id),
        case_id,
        score_label,
        input_dir,
        image_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(f"Scoring failed with return code {result.returncode}: {result.stderr}")
    print("Scoring completed successfully.")
