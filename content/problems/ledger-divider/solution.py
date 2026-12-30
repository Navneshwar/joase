def ledger_divider(ledger):
    total = sum(ledger)
    left = count = 0
    for i in range(len(ledger) - 1):
        left += ledger[i]
        if left >= total - left:
            count += 1
    return count
