def say_what_you_see(n):
    text = "1"
    for _ in range(n - 1):
        spoken, i = "", 0
        while i < len(text):
            j = i
            while j < len(text) and text[j] == text[i]:
                j += 1
            spoken += str(j - i) + text[i]
            i = j
        text = spoken
    return text
