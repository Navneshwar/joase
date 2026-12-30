def directory_visit_ledger(entries):
    totals = {}
    for entry in entries:
        count, name = entry.split()
        while True:
            totals[name] = totals.get(name, 0) + int(count)
            if "." not in name:
                break
            name = name.split(".", 1)[1]
    return [f"{count} {name}" for name, count in totals.items()]
