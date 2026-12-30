def mirror_to_the_letter(text, letter):
    end = text.rfind(letter)
    # find gives -1 without a match, and then nothing is reversed.
    return text[:end + 1][::-1] + text[end + 1:]
