def ink_swatch_runs(swatches):
    last = {"a": -1, "b": -1, "c": -1}
    total = 0
    for end, ink in enumerate(swatches):
        last[ink] = end
        # Every start up to the earliest of these three positions works.
        total += 1 + min(last.values())
    return total
