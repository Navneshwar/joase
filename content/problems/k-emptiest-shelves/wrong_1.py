def k_emptiest_shelves(shelves, k):
    def books(shelf):
        # Find the first 0 with a binary search.
        low, high = 0, len(shelf)
        while low < high:
            middle = (low + high) // 2
            if shelf[middle] == 1:
                low = middle + 1
            else:
                high = middle
        return low
    order = sorted(range(len(shelves)), key=lambda i: (books(shelves[i]), -i))
    return order[:k]
