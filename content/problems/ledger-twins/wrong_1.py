def ledger_twins(ledger):
    for i in range(0, len(ledger) - 1, 2):
        if ledger[i] == ledger[i + 1]:
            ledger[i] *= 2
            ledger[i + 1] = 0
    write = 0
    for amount in ledger:
        if amount:
            ledger[write] = amount
            write += 1
    for i in range(write, len(ledger)):
        ledger[i] = 0
    return ledger
