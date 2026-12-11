def combo_name(region, skill):
    prefix = "exp"
    return f"{prefix}_{region}_{skill.split('/')[-1]}"
