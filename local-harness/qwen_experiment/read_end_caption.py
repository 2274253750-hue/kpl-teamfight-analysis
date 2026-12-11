from kpl_lab.material import load_case
from kpl_lab.vision import ask_images
import json

def read_ending(image, n, judge, dest):
    teams = load_case(n, 'auto', '4b')
    observations = teams.get('observations', {})
    teams = teams.get('teams', observations)
    prompt = open('experiment_bootstrap/1161.response.txt').read() + '\n' + json.dumps({'teams': teams, 'observations': observations}, ensure_ascii=False)
    model = f'qwen3-vl:{judge}b-instruct-q4_K_M'
    result = ask_images(model, prompt, [str(image)], str(dest))
    return result
