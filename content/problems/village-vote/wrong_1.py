def village_vote(row):
    return "A" if row.count("A") > row.count("B") or row.count("A") == row.count("B") and row[0] == "A" else "B"
