def letter_set_kits(words, kits):
    return [text for text in words if all(set(kit) <= set(text) for kit in kits)]
