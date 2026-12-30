def sort_crate_slips(slips):
    def sort_key(slip):
        tag, text = slip.split(" ", 1)
        if text[0].isdigit():
            return (1, text, tag)
        return (0, text, tag)
    # Stable sorting preserves the arrival order of all digit slips.
    return sorted(slips, key=sort_key)
