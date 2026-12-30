def parade_banner_chant(sentence):
    chant = []
    for position, word in enumerate(sentence.split(), 1):
        if word[0].lower() not in "aeiou":
            word = word[1:] + word[0]
        chant.append(word + "ma" + "a" * position)
    return " ".join(chant)
