def brackets_everywhere(text):
    @cache
    def results(start, end):
        found = []
        for i in range(start, end):
            if text[i] in "+-*":
                # This sign is worked out last.
                for a in results(start, i):
                    for b in results(i + 1, end):
                        found.append(a + b if text[i] == "+" else a - b if text[i] == "-" else a * b)
        return list(set(found)) or [int(text[start:end])]
    return results(0, len(text))
