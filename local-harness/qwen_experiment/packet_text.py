def packet_text(criterion, evidence, template, instruction):
    return template.format(criterion=criterion) + '\n' + '\n'.join(evidence) + '\n' + instruction
