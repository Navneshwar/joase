def two_basket_orchard(trees):
    return sum(n for _, n in Counter(trees).most_common(2))
