def amount_rows(parts, rec):
    return [
        [*parts, rec['t'], rec['sec'], rec['clock'], 'left', rec['left']['actual'], rec['left']['source'], rec['left']['expected'], rec['left']['mark']],
        [*parts, rec['t'], rec['sec'], rec['clock'], 'right', rec['right']['actual'], rec['right']['source'], rec['right']['expected'], rec['right']['mark']]
    ]
