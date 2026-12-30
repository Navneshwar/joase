def debt_and_credit_twin(balances):
    known = set(balances)
    # Every match is positive or its twin is, so the largest value wins.
    return max((k for k in known if -k in known), default=-1)
