def plaque_fragments(fragments, inscription):
    return sum(fragment in inscription for fragment in set(fragments))
