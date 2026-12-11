def at_target(card, seconds):
    from kpl_lab.econ_targets import econ_targets
    target_records = econ_targets(card)
    return [record for record in target_records if record.get('sec') is not None and abs(record['sec'] - seconds) <= 1e-6]
