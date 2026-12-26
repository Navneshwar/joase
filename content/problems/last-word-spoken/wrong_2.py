def last_word_spoken(speech):
    end = len(speech) - 1
    while speech[end] == " ":
        end -= 1
    start = end
    while start >= 0 and speech[start] != " ":
        start -= 1
    return end - start - 1
