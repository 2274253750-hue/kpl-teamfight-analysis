from copy import deepcopy
from kpl_lab.rating_schema import FORMAT

def fmt(count):
    new = deepcopy(FORMAT)
    for key in ('ratings', 'evidence'):
        actual = new['json_schema']['schema']['properties'][key]
        actual['minItems'] = actual['maxItems'] = count
    return new
