"""Questions from college placement tests: sorting, searching, dynamic programming and digits, in our own words.
`name` is the name learners know the question by, `site` where it comes from. Both also stand in content/questions.json."""
import random
from placement_1 import GFG, TEST, ints, word
r = random.randint
P = []
def E(id, title, topic, method, level, name, site, statement, solution, second, wrong, hints, shown, whys, more, limits, time, space, **k):
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level, also=id, name=name, site=site, statement=statement, solution=solution, second=second,
                  wrong=wrong, hints=hints, shown=shown, whys=whys, more=more, limits=limits, time=time, space=space, **k))
def grid(rows, columns, a, b): return [ints(columns, a, b) for _ in range(rows)]

E("nearest-in-age", "Nearest in Age", "greedy", "sort-then-pick", "easy", "Sum of Minimum Absolute Differences", GFG,
  "At a party everybody has a different age. For each guest, take the difference to the guest who is nearest in age. Return the sum of these differences over all guests.",
  '''
def nearest_in_age(ages):
    ages = sorted(ages)
    total = 0
    for i in range(len(ages)):
        # After sorting, the nearest age is a direct neighbour.
        left = ages[i] - ages[i - 1] if i > 0 else inf
        right = ages[i + 1] - ages[i] if i < len(ages) - 1 else inf
        total += min(left, right)
    return total''', '''
def nearest_in_age(ages):
    return sum(min(abs(a - b) for j, b in enumerate(ages) if i != j) for i, a in enumerate(ages))''',
  [(("    ages = sorted(ages)\n", ""), "wrong_order"), ('''
def nearest_in_age(ages):
    ages = sorted(ages)
    return sum(b - a for a, b in zip(ages, ages[1:]))''', "misread")],
  ["Where does the nearest age stand if everybody lines up by age?", "Sort first. Then only the two neighbours matter.", "Sort the ages. For each guest take the smaller of the gaps to the left and to the right neighbour. The first and the last guest have only one neighbour. Add all these gaps."],
  [[[30, 24, 33]], [[8, 40, 12, 41]]], ["30 and 33 are 3 apart, which counts for both. 24 is 6 away from 30.", "4 for 8 and 12, 1 for 40 and 41, each counted twice."],
  lambda: [[[1, 2]], [[9, 4]], [[1, 5, 6]], [[-3, 3, 0]], [[1, 2, 3, 4]]] + [[random.sample(range(-5 * n, 5 * n), n)] for n in (4, 6, 10, 25, 80)] + [[random.sample(range(10**6), 9000)]],
  ["2 <= len(ages) <= 20000", "All values are different"], "O(n log n)", "O(n)")

E("three-gift-cards", "Three Gift Cards", "two-pointers", "opposite-ends", "medium", "Triplet Sum in Array", GFG,
  "`cards` holds the values of your gift cards. You must pay exactly `price` with three different cards. Two cards may have the same value, but no card may be used twice. Return True if this is possible, otherwise False.",
  '''
def three_gift_cards(cards, price):
    cards = sorted(cards)
    for i in range(len(cards) - 2):
        left, right = i + 1, len(cards) - 1
        while left < right:
            total = cards[i] + cards[left] + cards[right]
            if total == price:
                return True
            if total < price:
                left += 1
            else:
                right -= 1
    return False''', '''
def three_gift_cards(cards, price):
    for i in range(len(cards)):
        seen = set()
        for j in range(i + 1, len(cards)):
            if price - cards[i] - cards[j] in seen:
                return True
            seen.add(cards[j])
    return False''',
  [(("left, right = i + 1", "left, right = i"), "wrong_start"), (("    cards = sorted(cards)\n", ""), "wrong_order")],
  ["If you fix one card, which easier question is left?", "Then you need two cards with a given sum. In a sorted list, two pointers find them.", "Sort the cards. For each first card, put one pointer right behind it and one at the end. If the sum is too small, move the left pointer, if it is too large, move the right one."],
  [[[15, 40, 5, 25, 10], 50], [[20, 20, 5], 60]], ["For example 15, 25 and 10.", "The two cards of 20 and the 5 give only 45."],
  lambda: [[[], 0], [[5], 15], [[5, 5], 15], [[5, 5, 5], 15], [[30, 10, 40], 50], [[-4, 1, 3], 0], [[1, 2, 9], 5]] + [[ints(n, 1, 60), r(20, 120)] for n in (4, 6, 9, 15, 40)] + [[[2 * x for x in ints(1200, 1, 10**4)], 20001]],
  ["0 <= len(cards) <= 1500", "-100000 <= cards[i], price <= 100000"], "O(n * n)", "O(n)")

E("two-train-cars", "Two Sorted Train Cars", "two-pointers", "merge-sorted", "hard", "Merge Two Sorted Arrays Without Extra Space", GFG,
  "Two train cars hold boxes with the weights `front` and `back`, both sorted from light to heavy. Move boxes so that the front car holds the lightest boxes and the back car the rest. Both cars keep their number of boxes and are sorted again. Return both cars as `[front, back]`. Try to swap boxes instead of building a third list.",
  '''
def two_train_cars(front, back):
    # The heaviest in front and the lightest at the back change places if needed.
    i, j = len(front) - 1, 0
    while i >= 0 and j < len(back) and front[i] > back[j]:
        front[i], back[j] = back[j], front[i]
        i -= 1
        j += 1
    front.sort()
    back.sort()
    return [front, back]''', '''
def two_train_cars(front, back):
    row, i, j = [], 0, 0
    while i < len(front) or j < len(back):
        if j == len(back) or i < len(front) and front[i] <= back[j]:
            row.append(front[i])
            i += 1
        else:
            row.append(back[j])
            j += 1
    return [row[:len(front)], row[len(front):]]''',
  [(("    front.sort()\n    back.sort()\n", ""), "wrong_order"), (("while i >= 0 and j < len(back) and front[i] > back[j]:", "if front[i] > back[j]:"), "wrong_loop")],
  ["Which boxes in front are certainly in the wrong car?", "Compare the heaviest box in front with the lightest box at the back.", "Put one pointer at the end of front and one at the start of back. While the front box is heavier, swap both and move both pointers inwards. Then every box is in the right car, and each car only has to be sorted."],
  [[[3, 9, 14], [2, 5, 20]], [[1, 2], [4, 6, 7]]], ["The three lightest are 2, 3 and 5.", "Nothing has to move."],
  lambda: [[[1], [2]], [[2], [1]], [[3, 3], [3]], [[5, 6, 7], [1]], [[9], [1, 2, 3]], [[4, 5], [1, 2]]] + [[sorted(ints(n, 0, 60)), sorted(ints(m, 0, 60))] for n, m in ((3, 5), (6, 4), (9, 9), (20, 35))] + [[sorted(ints(6000, 0, 10**6)), sorted(ints(5000, 0, 10**6))]],
  ["1 <= len(front), len(back) <= 100000"], "O((n + m) log (n + m))", "O(1) besides sorting")

E("three-friends-prices", "Most Similar Prices", "two-pointers", "merge-sorted", "medium", "Smallest Difference Triplet from Three Arrays", GFG,
  "Three shops each have a price list: `a`, `b` and `c`, in any order. Three friends buy one thing each, one friend per shop, and want prices that are as similar as possible. Choose one price from each list so that the largest minus the smallest of the three is as small as possible. If several choices are equally good, take the one with the smallest sum. Return the three prices from high to low.",
  '''
def three_friends_prices(a, b, c):
    a, b, c = sorted(a), sorted(b), sorted(c)
    i = j = k = 0
    best = None
    while i < len(a) and j < len(b) and k < len(c):
        trio = [a[i], b[j], c[k]]
        low = min(trio)
        gap = max(trio) - low
        if best is None or (gap, sum(trio)) < (best[0], sum(best[1])):
            best = (gap, trio)
        # Only a larger smallest price can make the gap smaller.
        if a[i] == low:
            i += 1
        elif b[j] == low:
            j += 1
        else:
            k += 1
    return sorted(best[1], reverse=True)''', '''
def three_friends_prices(a, b, c):
    best = min(product(set(a), set(b), set(c)), key=lambda t: (max(t) - min(t), sum(t)))
    return sorted(best, reverse=True)''',
  [(("(gap, sum(trio)) < (best[0], sum(best[1]))", "gap <= best[0]"), "misread"), (("sorted(best[1], reverse=True)", "sorted(best[1])"), "wrong_order")],
  ["You have three prices. Which one must change if the gap should get smaller?", "Sort the lists. Raising the smallest of the three is the only move that can help.", "Put a pointer at the start of each sorted list. Note the gap and the sum of the three prices, then move the pointer at the smallest price. Stop when one list ends, because the smallest price can then not grow any more."],
  [[[4, 30, 11], [18, 9, 25], [2, 16, 28]], [[5, 20], [6, 21], [7, 22]]], ["30, 25 and 28 lie within 5.", "Both trios have a gap of 2, and 5, 6, 7 has the smaller sum."],
  lambda: [[[1], [2], [3]], [[3], [2], [1]], [[4, 4], [4], [4, 9]], [[1, 10], [10, 1], [5, 6]]] + [[ints(n, 1, 90) for _ in range(3)] for n in (2, 3, 5, 8, 14, 25)] + [[ints(4000, 1, 10**8) for _ in range(3)]],
  ["1 <= len(a), len(b), len(c) <= 100000", "1 <= price <= 100000000"], "O(n log n)", "O(n)")

E("skilled-dance-pairs", "Dance Pairs for the Stage", "greedy", "sort-then-pick", "easy", "Permutations in Array (Permuting Two Arrays)", GFG,
  "A dance school has two groups of the same size. `a` and `b` hold the skill of each dancer. Everybody from the first group gets exactly one partner from the second group. A pair may dance on stage if their skills add up to at least `k`. Return True if the pairs can be chosen so that every pair may dance, otherwise False.",
  '''
def skilled_dance_pairs(a, b, k):
    # The weakest of one group needs the strongest of the other.
    weakest_first = sorted(a)
    strongest_first = sorted(b, reverse=True)
    return all(x + y >= k for x, y in zip(weakest_first, strongest_first))''', '''
def skilled_dance_pairs(a, b, k):
    free = sorted(b)
    for x in sorted(a, reverse=True):
        # Give each dancer, strongest first, the weakest partner that is enough.
        i = bisect_left(free, k - x)
        if i == len(free):
            return False
        free.pop(i)
    return True''',
  [((", reverse=True", ""), "wrong_order"), (("x + y >= k", "x + y > k"), "off_by_one"), ('''
def skilled_dance_pairs(a, b, k):
    return sum(a) + sum(b) >= k * len(a)''', "misread")],
  ["Who is the hardest dancer to find a partner for?", "The weakest one. Which partner gives them the best chance?", "Sort one group upwards and the other one downwards and pair them in this order. If even this pairing has a pair below k, no other pairing works, because the weakest already had the strongest partner that was free."],
  [[[3, 8, 5], [6, 2, 4], 9], [[1, 6], [3, 4], 6]], ["3 with 6, 5 with 4 and 8 with 2 give 9, 9 and 10.", "The dancer with 1 reaches at most 5."],
  lambda: [[[1], [1], 2], [[1], [1], 3], [[2, 2], [2, 2], 4], [[0, 9], [9, 0], 9], [[1, 9], [9, 1], 10], [[5, 5], [1, 9], 10]] + [(lambda a, b, s: [a, b, min(x + y for x, y in zip(sorted(a), sorted(b)[::-1])) + s])(ints(n, 0, 50), ints(n, 0, 50), s) for n, s in ((3, 0), (5, 1), (8, 0), (20, 1), (60, 0))] + [[[10**5] * 5000, ints(5000, 1, 10**5), 10**5 + 1]],
  ["1 <= len(a) == len(b) <= 100000", "0 <= a[i], b[i], k <= 1000000"], "O(n log n)", "O(n)")

E("river-stones-hops", "Fewest Hops to the Last Stone", "greedy", "farthest-reach", "medium", "Minimum Jumps to Reach the End", GFG,
  "Stones lie in a row across a river. From stone i you can hop at most `power[i]` stones forward. You start on stone 0. Return the smallest number of hops to the last stone. If you cannot reach it, return -1.",
  '''
def river_stones_hops(power):
    hops = end = farthest = 0
    for i in range(len(power) - 1):
        farthest = max(farthest, i + power[i])
        if i == end:
            # Everything that this many hops can reach is used up.
            if farthest == i:
                return -1
            hops += 1
            end = farthest
    return hops''', '''
def river_stones_hops(power):
    n = len(power)
    hops = [0] + [inf] * (n - 1)
    for i in range(n):
        for j in range(i + 1, min(n, i + power[i] + 1)):
            hops[j] = min(hops[j], hops[i] + 1)
    return hops[-1] if hops[-1] < inf else -1''',
  [(("range(len(power) - 1)", "range(len(power))"), "off_by_one"), (("            if farthest == i:\n                return -1\n", ""), "missed_empty"), ('''
def river_stones_hops(power):
    i = hops = 0
    while i < len(power) - 1:
        if power[i] == 0:
            return -1
        i += power[i]
        hops += 1
    return hops''', "misread")],
  ["With one hop you reach a whole range of stones. What does the next hop add?", "Think in rounds: which stones can be reached with 1 hop, with 2 hops, and so on?", "Walk over the stones and carry the farthest stone that can be reached. When you come to the end of the current range, count one hop and extend the range to the farthest stone. If the range does not grow, you are stuck."],
  [[[2, 1, 3, 0, 1, 2]], [[1, 1, 0, 4]]], ["0 to 2, then 2 to 5.", "From stone 2 you cannot go on."],
  lambda: [[[0]], [[5]], [[0, 1]], [[1, 0]], [[1, 1]], [[3, 0, 0, 0]], [[2, 0, 0]], [[1, 2, 0, 0, 3]]] + [[ints(n, 0, 4)] for n in (5, 8, 12, 25)] + [[ints(n, 1, 6)] for n in (15, 60, 9000)],
  ["1 <= len(power) <= 100000", "0 <= power[i] <= 10000"], "O(n)", "O(1)")

E("joint-ranking", "The k-th Place in Two Rankings", "binary-search", "binary-search", "hard", "K-th Element of Two Sorted Arrays", GFG,
  "Two schools ran the same race, and each has its list of times sorted from fast to slow: `a` and `b`. Put both lists together and sort them. Return the time at place `k`, where the best place is 1. Try to do it without merging the lists.",
  '''
def joint_ranking(a, b, k):
    if len(a) > len(b):
        a, b = b, a
    # Take i times from a and k - i from b.
    low, high = max(0, k - len(b)), min(k, len(a))
    while low < high:
        i = (low + high) // 2
        if a[i] < b[k - i - 1]:
            low = i + 1
        else:
            high = i
    last_a = a[low - 1] if low > 0 else -inf
    last_b = b[k - low - 1] if k - low > 0 else -inf
    return max(last_a, last_b)''', '''
def joint_ranking(a, b, k):
    i = j = 0
    for _ in range(k):
        if j == len(b) or i < len(a) and a[i] <= b[j]:
            time = a[i]
            i += 1
        else:
            time = b[j]
            j += 1
    return time''',
  [(("max(0, k - len(b))", "0"), "wrong_start"), (("max(last_a, last_b)", "min(last_a, last_b)"), "wrong_return")],
  ["If i of the first k times come from a, how many come from b?", "Search for the right i with a binary search.", "The first k places hold i times from a and k - i from b. If a[i] is smaller than the last time taken from b, more must come from a. Halve the range of i until the split is right. The answer is the larger of the two last times."],
  [[[4, 9, 13], [6, 7, 20, 25], 4], [[1, 2], [8], 3]], ["Together: 4, 6, 7, 9.", "The last place is 8."],
  lambda: [[[1], [2], 1], [[1], [2], 2], [[5], [1, 2, 3], 4], [[3, 3], [3, 3], 3], [[7, 8, 9], [1, 2, 3], 3], [[7, 8, 9], [1, 2, 3], 4]] + [(lambda a, b: [a, b, r(1, len(a) + len(b))])(sorted(ints(n, 0, 90)), sorted(ints(m, 0, 90))) for n, m in ((3, 5), (6, 2), (1, 9), (12, 12), (40, 25))] + [[sorted(ints(8000, 0, 10**7)), sorted(ints(6000, 0, 10**7)), 9876]],
  ["1 <= len(a), len(b) <= 1000000", "1 <= k <= len(a) + len(b)"], "O(log(min(n, m)))", "O(1)")

E("wavy-hedge", "The Wavy Hedge", "arrays", "rewrite-in-place", "easy", "Wave Array", GFG,
  "A gardener plants bushes so that the hedge goes up and down: bush 0 is at least as high as bush 1, bush 1 at most as high as bush 2, bush 2 at least as high as bush 3, and so on. Several orders do that. Use this one: sort the bushes from low to high, then swap places 0 and 1, places 2 and 3, and so on. If one bush is left at the end, it stays. Return the new list.",
  '''
def wavy_hedge(bushes):
    bushes = sorted(bushes)
    for i in range(0, len(bushes) - 1, 2):
        bushes[i], bushes[i + 1] = bushes[i + 1], bushes[i]
    return bushes''', '''
def wavy_hedge(bushes):
    heap = bushes[:]
    heapify(heap)
    hedge = []
    while heap:
        pair = [heappop(heap)]
        if heap:
            pair.append(heappop(heap))
        hedge += pair[::-1]
    return hedge''',
  [(("range(0, len(bushes) - 1, 2)", "range(0, len(bushes) - 1)"), "wrong_loop"), (("range(0, len(bushes) - 1, 2)", "range(1, len(bushes) - 1, 2)"), "wrong_start")],
  ["Why does swapping neighbours in a sorted list make a wave?", "After sorting, each pair is at most as high as the next pair.", "Sort the list. Then go through it in steps of two and swap each pair. The larger one of a pair now stands first, and it is still not higher than anything in the next pair."],
  [[[60, 20, 90, 40, 70]], [[3, 8]]], ["Sorted: 20, 40, 60, 70, 90. Then the pairs are swapped and 90 stays.", "The higher bush comes first."],
  lambda: [[[5]], [[2, 1]], [[4, 4]], [[1, 2, 3]], [[1, 2, 3, 4]]] + [[ints(n, 0, 99)] for n in (5, 8, 13, 30, 91)] + [[ints(12000, 0, 10**9)]],
  ["1 <= len(bushes) <= 100000", "0 <= bushes[i] <= 1000000000"], "O(n log n)", "O(n)")

E("best-magnet-pair", "The Strongest Magnet Pair", "arrays", "one-pass", "easy", "Pair with Maximum Product", GFG,
  "Magnets have a charge that can be positive, negative or zero. The force of two magnets is the product of their charges. Choose two different magnets from `charges` and return the largest possible product.",
  '''
def best_magnet_pair(charges):
    high1 = high2 = -inf
    low1 = low2 = inf
    for charge in charges:
        if charge > high1:
            high1, high2 = charge, high1
        elif charge > high2:
            high2 = charge
        if charge < low1:
            low1, low2 = charge, low1
        elif charge < low2:
            low2 = charge
    # Two very negative charges also give a large product.
    return max(high1 * high2, low1 * low2)''', '''
def best_magnet_pair(charges):
    return max(x * y for x, y in combinations(charges, 2))''',
  [(("max(high1 * high2, low1 * low2)", "high1 * high2"), "misread"), (("high1, high2 = charge, high1", "high1 = charge"), "pointer_not_moved")],
  ["When is the product of two negative numbers large?", "Only two pairs can win: the two largest or the two smallest values.", "In one walk, keep the two largest and the two smallest charges. Multiply each pair. The larger product is the answer."],
  [[[4, -9, 2, -6, 7]], [[-3, 0, 2]]], ["-9 * -6 = 54 beats 4 * 7 = 28.", "Every product is 0 or less, and 0 is the largest."],
  lambda: [[[1, 2]], [[-1, 5]], [[-1, -5]], [[0, 0]], [[1, 2, 3]], [[3, 3, 1]], [[-7, -7, 6]]] + [[ints(n, -30, 30)] for n in (3, 5, 8, 20, 60)] + [[ints(9000, -10**4, 10**4)], [ints(300, -10**4, -1)]],
  ["2 <= len(charges) <= 100000", "-10000 <= charges[i] <= 10000"], "O(n)", "O(1)")

E("next-bus-size", "The Next Larger Size", "binary-search", "binary-search", "easy", "Next Greater Element in a Sorted Array", TEST,
  "A shoe shop has the sizes `sizes`, sorted from small to large. Some sizes are there several times. Return the smallest size that is strictly larger than `key`. If no size is larger, return `key` itself.",
  '''
def next_bus_size(sizes, key):
    low, high = 0, len(sizes)
    while low < high:
        middle = (low + high) // 2
        # Equal is not enough, so also skip sizes equal to key.
        if sizes[middle] <= key:
            low = middle + 1
        else:
            high = middle
    return sizes[low] if low < len(sizes) else key''', '''
def next_bus_size(sizes, key):
    return min((size for size in sizes if size > key), default=key)''',
  [(("sizes[middle] <= key", "sizes[middle] < key"), "off_by_one"), (("sizes[low] if low < len(sizes) else key", "sizes[low % len(sizes)]"), "missed_empty")],
  ["The list is sorted. Do you have to look at every size?", "Search for the border between \"at most key\" and \"larger than key\".", "Halve the range: if the middle size is at most key, the answer lies to the right, otherwise it is the middle or to the left. If the border is behind the last size, return key."],
  [[[36, 38, 38, 41, 44], 38], [[36, 40], 40]], ["41 is the first size above 38.", "Nothing is larger than 40."],
  lambda: [[[5], 4], [[5], 5], [[5], 9], [[2, 2, 2], 2], [[2, 2, 2], 1], [[-5, -2, 0], -3]] + [[sorted(ints(n, -50, 50)), r(-55, 55)] for n in (3, 6, 11, 30, 90)] + [[sorted(ints(9000, -10**6, 10**6)), 4321]],
  ["1 <= len(sizes) <= 10000", "-1000000 <= sizes[i], key <= 1000000"], "O(log n)", "O(1)")

E("same-melody-part", "The Longest Common Tune", "dynamic-programming", "two-text-dp", "medium", "Longest Common Substring", GFG,
  "Two songs are written as texts, one letter for each note. Return the length of the longest piece without gaps that appears in both songs. If they share no note, return 0.",
  '''
def same_melody_part(a, b):
    best = 0
    # row[j] is the length of the common piece that ends at the current note of a and note j of b.
    row = [0] * (len(b) + 1)
    for note in a:
        new_row = [0]
        for j, other in enumerate(b):
            new_row.append(row[j] + 1 if note == other else 0)
        best = max(best, max(new_row))
        row = new_row
    return best''', '''
def same_melody_part(a, b):
    def shared(size):
        pieces = {a[i:i + size] for i in range(len(a) - size + 1)}
        return any(b[i:i + size] in pieces for i in range(len(b) - size + 1))
    size = 0
    while size < min(len(a), len(b)) and shared(size + 1):
        size += 1
    return size''',
  [(("row[j] + 1 if note == other else 0", "row[j] + 1 if note == other else max(row[j + 1], new_row[j])"), "misread"), (("return best", "return row[-1]"), "wrong_return")],
  ["If two pieces end with the same note, how long is the common piece that ends there?", "One longer than the common piece that ended one note earlier in both songs.", "Fill a table with one row per note of a and one column per note of b. If the notes are equal, the value is the one diagonally before plus 1, otherwise 0. The largest value is the answer. Two rows are enough."],
  [["cdefgab", "xxefgay"], ["cde", "gab"]], ["The piece efga is in both songs.", "They share no note."],
  lambda: [["", ""], ["a", ""], ["", "b"], ["a", "a"], ["ab", "ba"], ["aaaa", "aa"], ["abcde", "abfde"]] + [[word(n, "abc"), word(m, "abc")] for n, m in ((5, 7), (12, 9), (30, 40), (90, 80))] + [[word(800, "ab"), word(900, "ab")]],
  ["0 <= len(a), len(b) <= 1000"], "O(n * m)", "O(m)")

E("ribbon-cutting-sale", "Cutting the Ribbon for the Best Price", "dynamic-programming", "knapsack", "medium", "Rod Cutting", GFG,
  "A shop has one ribbon of n metres. `price[i]` is what a piece of i metres sells for. `price[0]` is always 0, and the list has n + 1 entries. The shop may cut the ribbon into pieces of whole metres or sell it in one piece. Return the most money it can make.",
  '''
def ribbon_cutting_sale(price):
    n = len(price) - 1
    # best[k] is the most money for a ribbon of k metres.
    best = [0] * (n + 1)
    for length in range(1, n + 1):
        for piece in range(1, length + 1):
            best[length] = max(best[length], price[piece] + best[length - piece])
    return best[n]''', '''
def ribbon_cutting_sale(price):
    n = len(price) - 1
    money = {0: 0}
    for piece in range(1, n + 1):
        for total in range(piece, n + 1):
            if total - piece in money:
                money[total] = max(money.get(total, 0), money[total - piece] + price[piece])
    return money[n]''',
  [(("range(1, length + 1)", "range(1, length)"), "off_by_one"), ('''
def ribbon_cutting_sale(price):
    n = len(price) - 1
    left, money = n, 0
    while left:
        piece = max(range(1, left + 1), key=lambda i: price[i] / i)
        money += price[piece]
        left -= piece
    return money''', "misread")],
  ["If the first piece has 3 metres, what is left to decide?", "The best price for the rest. That is the same question for a shorter ribbon.", "Work out the best price for 1 metre, 2 metres and so on. For each length try every first piece: its price plus the best price of what is left. Keep the largest."],
  [[[0, 2, 7, 9, 11]], [[0, 4, 5]]], ["Two pieces of 2 metres bring 14.", "Two pieces of 1 metre bring 8."],
  lambda: [[[0, 5]], [[0, 1, 9]], [[0, 1, 1, 1]], [[0, 0, 0, 7]], [[0, 1, 6, 10, 11]]] + [[[0] + ints(n, 1, 9 * n)] for n in (3, 5, 8, 14, 40)] + [[[0] + sorted(ints(700, 1, 5000))]],
  ["2 <= len(price) <= 1000", "0 <= price[i] <= 1000000"], "O(n * n)", "O(n)")

E("exact-coins-left", "Exactly the Right Weight", "dynamic-programming", "knapsack", "medium", "Subset Sum Problem", GFG,
  "`weights` holds the weights of some stones. You want to put some of them on a scale so that it shows exactly `target`. Each stone can be used at most once. Return True if that is possible, otherwise False. With no stone at all the scale shows 0.",
  '''
def exact_coins_left(weights, target):
    possible = [True] + [False] * target
    for weight in weights:
        # From high to low, so that no stone is used twice.
        for total in range(target, weight - 1, -1):
            if possible[total - weight]:
                possible[total] = True
    return possible[target]''', '''
def exact_coins_left(weights, target):
    sums = {0}
    for weight in weights:
        sums |= {s + weight for s in sums if s + weight <= target}
    return target in sums''',
  [(("range(target, weight - 1, -1)", "range(weight, target + 1)"), "wrong_loop"), ('''
def exact_coins_left(weights, target):
    for weight in sorted(weights, reverse=True):
        if weight <= target:
            target -= weight
    return target == 0''', "misread")],
  ["Which totals can the scale show after the first stone, and which after the second?", "Keep a list of all totals that are possible so far.", "Start with total 0. For each stone, every possible total also gives total + weight. Go from high totals to low ones, otherwise the same stone could count twice."],
  [[[6, 11, 4, 9], 15], [[5, 8], 10]], ["6 and 9, or 11 and 4.", "5 may be used only once."],
  lambda: [[[], 0], [[], 3], [[3], 3], [[3], 6], [[0, 2], 0], [[4, 4, 4], 8], [[8, 5, 5], 10]] + [[ints(n, 1, 40), r(20, 25 * n)] for n in (3, 5, 8, 14, 40)] + [[[2 * x for x in ints(150, 1, 60)], 4001]],
  ["0 <= len(weights) <= 200", "0 <= weights[i], target <= 10000"], "O(n * target)", "O(target)")

E("two-diaries-rising", "Rising Together", "dynamic-programming", "two-text-dp", "hard", "Longest Common Increasing Subsequence", GFG,
  "Two friends note a number every day, in the lists `a` and `b`. Find the longest row of numbers that can be read from left to right in both lists, where each number is strictly larger than the one before. Other numbers may stand in between. Return its length.",
  '''
def two_diaries_rising(a, b):
    # ends[j] is the longest fitting row that ends with b[j].
    ends = [0] * len(b)
    for x in a:
        before = 0
        for j, y in enumerate(b):
            if x == y:
                ends[j] = max(ends[j], before + 1)
            elif y < x:
                before = max(before, ends[j])
    return max(ends, default=0)''', '''
def two_diaries_rising(a, b):
    # Every pair of places with the same number, and the longest row that ends there.
    pairs = [(i, j) for i, x in enumerate(a) for j, y in enumerate(b) if x == y]
    best = {}
    for i, j in pairs:
        best[i, j] = 1 + max((size for (k, m), size in best.items() if k < i and m < j and a[k] < a[i]), default=0)
    return max(best.values(), default=0)''',
  [(("elif y < x", "elif y != x"), "misread"), (("return max(ends, default=0)", "return ends[-1] if ends else 0"), "wrong_return")],
  ["Which number does a good row end with?", "For every number of b, remember the longest row that ends there.", "Go through a. For each x walk through b and carry the longest row that ends with a smaller number so far. When you meet x in b, this row can grow by one. The largest value at the end is the answer."],
  [[[2, 7, 4, 9, 5], [7, 2, 4, 5, 9]], [[8, 6], [6, 8]]], ["2, 4, 5 or 2, 4, 9.", "Only one number at a time fits."],
  lambda: [[[], [1]], [[1], []], [[1], [1]], [[1], [2]], [[3, 3, 3], [3, 3]], [[1, 2, 3], [1, 2, 3]], [[3, 2, 1], [3, 2, 1]]] + [[ints(n, 1, n), ints(m, 1, n)] for n, m in ((5, 6), (8, 8), (12, 10), (20, 25))] + [[ints(700, 1, 300), ints(700, 1, 300)]],
  ["0 <= len(a), len(b) <= 1000"], "O(n * m)", "O(m)")

# ---------------------------------------------------------------- digits and grids

E("bike-lock-wheels", "Setting the Bike Lock", "others", "simulation", "easy", "Odometer Combinations", TEST,
  "A bike lock has 5 wheels and shows 00000. You want to set the number `n`. Start with the wheel on the far right and turn it up, one digit at a time, until it is right. Then do the same with the next wheel to the left, and so on. A wheel is only turned from 0 upwards. Return the list of everything the lock shows, as texts with 5 digits, from 00000 to the final number.",
  '''
def bike_lock_wheels(n):
    goal = str(n).zfill(5)
    wheels = ["0"] * 5
    shown = ["00000"]
    for i in range(4, -1, -1):
        while wheels[i] != goal[i]:
            wheels[i] = str(int(wheels[i]) + 1)
            shown.append("".join(wheels))
    return shown''', '''
def bike_lock_wheels(n):
    shown, done = ["00000"], 0
    for place in (1, 10, 100, 1000, 10000):
        digit = n // place % 10
        shown += [f"{done + step * place:05d}" for step in range(1, digit + 1)]
        done += digit * place
    return shown''',
  [(("range(4, -1, -1)", "range(5)"), "wrong_order"), ('''
def bike_lock_wheels(n):
    return [str(i).zfill(5) for i in range(n + 1)]''', "misread")],
  ["How many different pictures does one wheel add?", "Handle one wheel after the other, from right to left.", "Write n with 5 digits, with zeros in front. Keep the wheels in a list. For each wheel from the right, add 1 until it shows the right digit, and note the whole lock after each turn."],
  [[203], [40]], ["Three turns on the last wheel, two on the third from the right.", "The last wheel is already right."],
  lambda: [[1], [9], [10], [100], [10000], [99999], [90009], [1234], [30150], [55555], [60708], [r(1, 99999)], [r(1, 99999)]],
  ["1 <= n <= 99999"], "O(number of digits)", "O(number of digits)")

E("rain-tanks-drain", "Rain Tanks", "others", "simulation", "easy", "Water in the Tanks After T Hours of Rain", TEST,
  "Water tanks stand in a row, and `water[i]` is the number of litres in tank i. Each tank holds at most `m` litres. It rains for `t` hours, and every hour each tank gets 1 litre. As soon as a tank holds `m` litres, `k` litres are drained from it at once. Return the litres in each tank after the rain.",
  '''
def rain_tanks_drain(water, m, k, t):
    result = []
    for litres in water:
        for _ in range(t):
            litres += 1
            if litres == m:
                litres -= k
        result.append(litres)
    return result''', '''
def rain_tanks_drain(water, m, k, t):
    result = []
    for litres in water:
        to_full = m - litres
        # From the first drain on, the level repeats every k hours.
        result.append(litres + t if t < to_full else m - k + (t - to_full) % k)
    return result''',
  [(("litres -= k", "litres = 0"), "misread"), (("litres == m", "litres > m"), "off_by_one"), (("range(t)", "range(t - 1)"), "off_by_one")],
  ["What happens to one tank in one hour?", "The tanks do not touch each other, so handle them one by one.", "For each tank repeat t times: add 1 litre, and if the tank is full, take k litres out. To save time, notice that after the first drain the level repeats every k hours."],
  [[[4, 9, 0], 10, 3, 5], [[1], 2, 2, 3]], ["The second tank is full after 1 hour and again after 4 hours.", "The tank is drained after hour 1 and after hour 3."],
  lambda: [[[0], 1, 1, 1], [[0], 5, 5, 4], [[0], 5, 5, 5], [[0, 1, 2], 3, 1, 9]] + [(lambda m: [ints(n, 0, m - 1), m, r(1, m), r(1, 60)])(r(2, 40)) for n in (1, 3, 5, 9, 20, 50, 100)] + [[ints(100, 0, 99), 100, 37, 1000]],
  ["1 <= len(water) <= 100", "1 <= k <= m <= 100", "0 <= water[i] < m", "1 <= t <= 1000"], "O(n * t)", "O(n)")

E("first-even-winners", "The First Even Winners", "arrays", "one-pass", "easy", "First K Positive Even Integers", TEST,
  "Every visitor of a fair draws a number. The first `k` visitors with a positive even number win a prize. Return the winning numbers in the order in which they were drawn. Zero is not positive. There are always at least k winning numbers.",
  '''
def first_even_winners(numbers, k):
    winners = []
    for number in numbers:
        if number > 0 and number % 2 == 0:
            winners.append(number)
            if len(winners) == k:
                break
    return winners''', '''
def first_even_winners(numbers, k):
    return list(islice(filter(lambda x: x > 0 and not x & 1, numbers), k))''',
  [(("number > 0", "number >= 0"), "off_by_one"), (("number > 0 and ", ""), "misread"), ('''
def first_even_winners(numbers, k):
    return sorted(x for x in numbers if x > 0 and x % 2 == 0)[:k]''', "wrong_order")],
  ["Which two things must be true for a winning number?", "Check both conditions, and stop as soon as you have k numbers.", "Walk through the numbers. If a number is larger than 0 and has no remainder when divided by 2, add it to the answer. When the answer holds k numbers, stop."],
  [[[7, -4, 12, 0, 6, 3, 2], 2], [[8, 1], 1]], ["-4 is not positive, and 0 is not positive either.", "8 wins."],
  lambda: [[[2], 1], [[0, 2], 1], [[-2, 4, 6], 2], [[10, 8, 6, 4], 3]] + [(lambda a: [a, r(1, sum(x > 0 and x % 2 == 0 for x in a))])(ints(n, -50, 50) + [2 * r(1, 25)]) for n in (3, 6, 10, 20, 50, 99)] + [[ints(9000, -10**5, 10**5) + [4], 1]],
  ["1 <= k <= len(numbers) <= 10000", "-100000 <= numbers[i] <= 100000"], "O(n)", "O(k)")

E("magic-receipt", "The Magic Receipt", "others", "simulation", "easy", "Product with First Digit or Last Digit", TEST,
  "A strange shop changes every amount on your receipt. An odd amount is multiplied by its last digit. An even amount is multiplied by its first digit. Digits are always positive or zero, also for a negative amount: the first digit of -46 is 4. No amount is 0. Return the sum of all changed amounts.",
  '''
def magic_receipt(amounts):
    total = 0
    for amount in amounts:
        # The minus sign must not get in the way of the digits.
        digits = str(abs(amount))
        digit = digits[-1] if amount % 2 else digits[0]
        total += amount * int(digit)
    return total''', '''
def magic_receipt(amounts):
    total = 0
    for amount in amounts:
        size = abs(amount)
        if size % 2 == 1:
            total += amount * (size % 10)
        else:
            first = size
            while first >= 10:
                first //= 10
            total += amount * first
    return total''',
  [(("digits[-1] if amount % 2 else digits[0]", "digits[0] if amount % 2 else digits[-1]"), "misread"), ('''
def magic_receipt(amounts):
    total = 0
    for amount in amounts:
        first = amount
        while first >= 10:
            first //= 10
        total += amount * (amount % 10 if amount % 2 else first)
    return total''', "python_slip")],
  ["How do you get the first and the last digit of a number?", "Look at the number without its sign. As text, the digits are easy to reach.", "Take the absolute value first, because in Python -46 % 10 is 4, not 6, and the text has a minus sign. For an odd amount use the last digit, for an even one the first. Multiply the amount with its sign and add it up."],
  [[[23, 58, -7]], [[-46, 200]]], ["23 * 3 + 58 * 5 - 7 * 7 = 310.", "-46 * 4 + 200 * 2 = 216."],
  lambda: [[[1]], [[-1]], [[10]], [[-10]], [[-13]], [[11, -11]], [[100000, -99999]]] + [[[x or 1 for x in ints(n, -10**4, 10**4)]] for n in (3, 6, 12, 40, 100)],
  ["1 <= len(amounts) <= 100", "-1000000 <= amounts[i] <= 1000000, never 0"], "O(n)", "O(1)")

E("odd-neighbour-gaps", "Too Close or Too Far", "arrays", "one-pass", "easy", "Adjacent Integers by Difference", TEST,
  "Street lamps stand along a road, and `places` holds their positions in the order of a list, not sorted. Two lamps next to each other in the list need a check if their distance is at most `x` or more than `y`. Return all these neighbours as pairs `[left, right]` in the order of the list. If there are none, return an empty list.",
  '''
def odd_neighbour_gaps(places, x, y):
    pairs = []
    for left, right in zip(places, places[1:]):
        distance = abs(left - right)
        if distance <= x or distance > y:
            pairs.append([left, right])
    return pairs''', '''
def odd_neighbour_gaps(places, x, y):
    fine = [x < max(places[i:i + 2]) - min(places[i:i + 2]) <= y for i in range(len(places) - 1)]
    return [places[i:i + 2] for i, good in enumerate(fine) if not good]''',
  [(("distance > y", "distance >= y"), "off_by_one"), (("abs(left - right)", "right - left"), "misread"), (("distance <= x or", "distance <= x and"), "misread")],
  ["How many pairs of neighbours does a list of n places have?", "Look at each place together with the next one.", "Go through all pairs of neighbours. Work out the absolute difference, because the list is not sorted. Keep the pair if the difference is at most x or larger than y."],
  [[[10, 14, 60, 260, 200], 5, 100], [[0, 30, 60], 10, 50]], ["10 and 14 are 4 apart, 60 and 260 are 200 apart.", "Every distance is 30."],
  lambda: [[[1, 1], 1, 1], [[1, 9], 1, 8], [[9, 1], 1, 8], [[9, 1], 1, 7], [[5, 3, 5], 2, 9]] + [[ints(n, -99, 99), *sorted((r(1, 90), r(1, 190)))] for n in (3, 6, 10, 25, 80)] + [[ints(9000, -10**4, 10**4), 900, 15000]],
  ["2 <= len(places) <= 10000", "-10000 <= places[i] <= 10000", "1 <= x, y <= 10000"], "O(n)", "O(n)")

E("eight-lines-of-sight", "Eight Lines of Sight", "arrays", "matrix-walk", "medium", "Last Integer in Eight Directions", TEST,
  "A castle map is a grid of numbers. Look for the number `x`, but only inside the border: not in the first or last row and not in the first or last column. If it is there several times, take the first one, row by row from the top and from left to right. From there look in all 8 directions to the edge of the map and note the last number you see in each. Return them in this order: north, north-east, east, south-east, south, south-west, west, north-west. If `x` is not inside the border, return `[-1]`.",
  '''
def eight_lines_of_sight(castle, x):
    rows, columns = len(castle), len(castle[0])
    directions = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    for r in range(1, rows - 1):
        for c in range(1, columns - 1):
            if castle[r][c] == x:
                last = []
                for down, right in directions:
                    a, b = r, c
                    # Walk on while the next step is still on the map.
                    while 0 <= a + down < rows and 0 <= b + right < columns:
                        a, b = a + down, b + right
                    last.append(castle[a][b])
                return last
    return [-1]''', '''
def eight_lines_of_sight(castle, x):
    n, m = len(castle), len(castle[0])
    spots = [(r, c) for r in range(1, n - 1) for c in range(1, m - 1) if castle[r][c] == x]
    if not spots:
        return [-1]
    r, c = min(spots)
    up, down, left, right = r, n - 1 - r, c, m - 1 - c
    ne, se, sw, nw = min(up, right), min(down, right), min(down, left), min(up, left)
    return [castle[0][c], castle[r - ne][c + ne], castle[r][-1], castle[r + se][c + se], castle[-1][c], castle[r + sw][c - sw], castle[r][0], castle[r - nw][c - nw]]''',
  [(("range(1, rows - 1)", "range(rows)"), "wrong_start"), (("(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)", "(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)"), "wrong_order")],
  ["How can one piece of code walk in all eight directions?", "Describe a direction by two numbers: the step in the row and the step in the column.", "Find x first, without the border. For each pair of steps, walk while the next field is still on the map, and note the last value. Write the eight pairs in the order that the task asks for."],
  [[[[3, 8, 1, 6], [9, 4, 7, 2], [5, 0, 12, 11]], 7], [[[1, 2, 3], [4, 5, 6], [7, 8, 9]], 2]], ["7 stands in row 1, column 2.", "2 stands only on the border."],
  lambda: [[[[1, 2, 3], [4, 5, 6], [7, 8, 9]], 5], [[[1, 1, 1], [1, 2, 1], [1, 1, 1]], 1], [[[5, 6, 7, 8], [1, 9, 9, 2], [3, 9, 4, 0]], 9]] + [(lambda g: [g, random.choice(random.choice(g))])(grid(n, m, 1, n * m)) for n, m in ((3, 4), (4, 4), (5, 6), (6, 5), (3, 9), (9, 3), (12, 12), (20, 30), (50, 50))],
  ["3 <= rows, columns <= 50", "0 <= number, x <= 10000"], "O(rows * columns)", "O(1)")

E("prime-slices", "Prime Slices", "others", "number-theory", "medium", "Prime Numbers from the Substrings of N", TEST,
  "Write the number `n` on paper and cut out any piece of digits that stand next to each other. Go through all pieces: first those that start at the first digit, from short to long, then those that start at the second digit, and so on. Return all pieces that are prime numbers, in this order. A piece may start with 0, so 03 counts as 3. The same prime appears once for each piece. If there is none, return `[-1]`.",
  '''
def prime_slices(n):
    def is_prime(value):
        if value < 2:
            return False
        # A divisor above the square root has a partner below it.
        return all(value % d for d in range(2, math.isqrt(value) + 1))
    digits = str(n)
    primes = []
    for start in range(len(digits)):
        value = 0
        for digit in digits[start:]:
            value = value * 10 + int(digit)
            if is_prime(value):
                primes.append(value)
    return primes or [-1]''', '''
def prime_slices(n):
    def is_prime(v):
        if v < 4:
            return v > 1
        if v % 2 == 0 or v % 3 == 0:
            return False
        d = 5
        while d * d <= v:
            if v % d == 0 or v % (d + 2) == 0:
                return False
            d += 6
        return True
    s = str(n)
    pieces = [int(s[i:j]) for i in range(len(s)) for j in range(i + 1, len(s) + 1)]
    return [p for p in pieces if is_prime(p)] or [-1]''',
  [(("value < 2", "value < 1"), "off_by_one"), (("return primes or [-1]", "return sorted(set(primes)) or [-1]"), "wrong_duplicates")],
  ["How many pieces does a number with 9 digits have at most?", "Only 45. So you can test each piece.", "Use one loop for the start and one for the end. Build the value digit by digit with value * 10 + digit. Test for a prime by trying divisors up to the square root. 0 and 1 are not prime."],
  [[1379], [468]], ["13 and 137 start at the first digit. 3, 37 and 379 follow, then 7 and 79.", "Every piece is even and larger than 2."],
  lambda: [[2], [4], [10], [11], [22], [103], [907], [2003], [100000000], [99999989]] + [[r(10**k, 10**(k + 1))] for k in (2, 3, 4, 5, 7)],
  ["2 <= n <= 100000000"], "O(d * d * sqrt(n)) for d digits", "O(d * d)")

E("tens-digit-climb", "The Climbing Tens Digit", "arrays", "one-pass", "easy", "Tens Digit Greater Than the Previous One", TEST,
  "A list holds house numbers of at least 10. Keep a number if its tens digit is larger than the tens digit of the number before it. The tens digit is the second digit from the right: for 1073 it is 7. The first number is compared with the last number of the list. Return the numbers you keep, in order.",
  '''
def tens_digit_climb(houses):
    kept = []
    for i, number in enumerate(houses):
        # For i = 0 the index -1 is the last number.
        before = houses[i - 1]
        if number // 10 % 10 > before // 10 % 10:
            kept.append(number)
    return kept''', '''
def tens_digit_climb(houses):
    tens = [int(str(number)[-2]) for number in houses]
    shifted = tens[-1:] + tens[:-1]
    return [number for number, now, old in zip(houses, tens, shifted) if now > old]''',
  [(("number // 10 % 10 > before // 10 % 10", "number // 10 > before // 10"), "misread"), (("> before", ">= before"), "off_by_one"), (("before = houses[i - 1]", "before = houses[max(i - 1, 0)]"), "missed_empty")],
  ["How do you get the tens digit without text?", "Divide by 10 to drop the last digit, then take the remainder of 10.", "Go through the list with the index. The tens digit is number // 10 % 10. In Python houses[-1] is the last number, so the first number needs no special case."],
  [[[45, 172, 61, 390]], [[33, 30, 39]]], ["172 has 7 after 4. 390 has 9 after 6. 45 is compared with 390.", "All tens digits are 3."],
  lambda: [[[10, 20]], [[20, 10]], [[11, 11]], [[100, 90]], [[909, 10, 201]]] + [[ints(n, 10, 2000)] for n in (3, 6, 10, 25, 90)] + [[ints(9000, 10, 10**5)]],
  ["2 <= len(houses) <= 10000", "10 <= houses[i] <= 100000"], "O(n)", "O(n)")

E("tiles-by-diagonal", "Tiles by Diagonal", "arrays", "matrix-walk", "easy", "Print Matrix Diagonals from the Bottom Left", TEST,
  "A floor is a grid of numbered tiles. Read it diagonal by diagonal. Each diagonal goes down to the right. Start with the diagonal that has only the tile in the bottom left corner and end with the one in the top right corner. Return a list with one list for each diagonal, read from top to bottom.",
  '''
def tiles_by_diagonal(floor):
    rows, columns = len(floor), len(floor[0])
    # On one diagonal the column minus the row is always the same.
    diagonals = [[] for _ in range(rows + columns - 1)]
    for r in range(rows):
        for c in range(columns):
            diagonals[c - r + rows - 1].append(floor[r][c])
    return diagonals''', '''
def tiles_by_diagonal(floor):
    n, m = len(floor), len(floor[0])
    starts = [(r, 0) for r in range(n - 1, 0, -1)] + [(0, c) for c in range(m)]
    return [[floor[r + i][c + i] for i in range(min(n - r, m - c))] for r, c in starts]''',
  [(("c - r + rows - 1", "c + r"), "misread"), (("return diagonals", "return diagonals[::-1]"), "wrong_order")],
  ["What do all tiles of one diagonal have in common?", "Column minus row is the same for all of them.", "Make rows + columns - 1 empty lists. The bottom left corner has the smallest value of column minus row, so shift by rows - 1 to start at 0. Go through the grid row by row and put each tile into its list."],
  [[[[5, 9, 2], [7, 1, 8]]], [[[4], [6]]]], ["First 7, then 5 and 1, then 9 and 8, then 2.", "Two diagonals with one tile each."],
  lambda: [[[[1]]], [[[1, 2, 3]]], [[[1, 2], [3, 4]]]] + [[grid(n, m, 1, 99)] for n, m in ((3, 3), (3, 4), (4, 3), (1, 6), (6, 1), (7, 9), (20, 12), (80, 80))],
  ["1 <= rows, columns <= 100"], "O(rows * columns)", "O(rows * columns)")

E("garden-block-sums", "Sums of Garden Blocks", "arrays", "prefix-sum", "medium", "Sum of Non-Overlapping Submatrices", TEST,
  "A field is a grid, and each cell holds the number of plants in it. Split the field into blocks with `x` rows and `y` columns, starting in the top left corner. Blocks lie next to each other and do not overlap. Rows at the bottom and columns on the right that do not fill a whole block are ignored. Return the number of plants of each block, row by row and from left to right.",
  '''
def garden_block_sums(field, x, y):
    rows, columns = len(field), len(field[0])
    sums = []
    # Stop early enough that a whole block still fits.
    for top in range(0, rows - x + 1, x):
        for left in range(0, columns - y + 1, y):
            sums.append(sum(sum(row[left:left + y]) for row in field[top:top + x]))
    return sums''', '''
def garden_block_sums(field, x, y):
    n, m = len(field), len(field[0])
    p = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        for j in range(m):
            p[i + 1][j + 1] = field[i][j] + p[i][j + 1] + p[i + 1][j] - p[i][j]
    return [p[(i + 1) * x][(j + 1) * y] - p[i * x][(j + 1) * y] - p[(i + 1) * x][j * y] + p[i * x][j * y] for i in range(n // x) for j in range(m // y)]''',
  [(("range(0, rows - x + 1, x)", "range(0, rows, x)"), "wrong_loop"), (("range(0, columns - y + 1, y)", "range(0, columns - y + 1)"), "wrong_loop")],
  ["Where do the top left corners of the blocks lie?", "Go down in steps of x and to the right in steps of y.", "Use one loop for the top row of a block and one for its left column. Stop when the block would leave the field. Add up the x rows and y columns of each block."],
  [[[[3, 1, 4, 1, 5], [9, 2, 6, 5, 3], [5, 8, 9, 7, 9]], 2, 2], [[[1, 2], [3, 4]], 2, 2]], ["Only two whole blocks fit: 3 + 1 + 9 + 2 and 4 + 1 + 6 + 5.", "The whole field is one block."],
  lambda: [[grid(n, m, 1, 20), x, y] for n, m, x, y in ((2, 3, 2, 2), (3, 2, 2, 2), (4, 4, 2, 2), (4, 6, 2, 3), (5, 5, 3, 2), (6, 6, 5, 5), (7, 9, 3, 4), (10, 9, 4, 4), (50, 50, 2, 3), (50, 49, 7, 7))],
  ["2 <= x <= rows <= 50", "2 <= y <= columns <= 50", "1 <= field[i][j] <= 1000"], "O(rows * columns)", "O(1) besides the answer")

E("shared-light-code", "The Shared Light Code", "others", "text-matching", "hard", "Consecutive 1s Between 0s", TEST,
  "Write the numbers `x` and `y` in binary, without zeros in front. A code is a 0, then one or more 1s, then a 0, like 010 or 0110. Find the longest code that appears in both binary texts. If there is none, return x + y. Otherwise change both texts: go from left to right, keep every place where the code appears without overlapping an earlier one, and turn all other 1s into 0s. Read both texts as numbers again and return their sum.",
  '''
def shared_light_code(x, y):
    a, b = bin(x)[2:], bin(y)[2:]
    code = ""
    for size in range(1, 32):
        candidate = "0" + "1" * size + "0"
        if candidate in a and candidate in b:
            code = candidate
    if not code:
        return x + y
    def keep(text):
        kept, i = "", 0
        while i < len(text):
            if text.startswith(code, i):
                kept += code
                i += len(code)
            else:
                kept += "0"
                i += 1
        return int(kept, 2)
    return keep(a) + keep(b)''', '''
def shared_light_code(x, y):
    a, b = f"{x:b}", f"{y:b}"
    both = [n for n in range(1, 32) if all("0" + "1" * n + "0" in t for t in (a, b))]
    if not both:
        return x + y
    code = "0" + "1" * both[-1] + "0"
    total = 0
    for text in (a, b):
        # split also finds the places from left to right without overlap.
        total += int(code.join("0" * len(part) for part in text.split(code)), 2)
    return total''',
  [(("i += len(code)", "i += len(code) - 1"), "off_by_one"), (("        return x + y\n", "        return 0\n"), "missed_empty")],
  ["What does the longest code look like if you only know how many 1s it has?", "Try every number of 1s and test whether the code is in both texts.", "The code is 0, then n times 1, then 0. Keep the largest n that works for both texts. Then walk through each text: where the code starts, copy it and jump behind it, everywhere else write a 0."],
  [[90, 22], [7, 12]], ["The texts are 1011010 and 10110. Both hold 0110, so 0011000 and 00110 stay: 24 + 6.", "111 and 1100 share no code."],
  lambda: [[1, 1], [10, 10], [2, 5], [2**31 - 1, 2**31 - 1], [84, 84], [1370, 85]] + [[r(2**k, 2**(k + 1)), r(2**k, 2**(k + 1))] for k in (6, 8, 10, 12, 16, 20, 25, 29, 29)] + [[2925, 1462]],
  ["1 <= x, y < 2147483648"], "O(d * d) for d binary digits", "O(d)")

E("saving-for-a-kite", "Saving for a Kite", "others", "simulation", "easy", "Piggy Bank and Toy", TEST,
  "A child saves for a kite that costs `t` rupees and already has `x` rupees. The first day of saving is a Sunday, and the child saves `y` rupees on it. On every other day they save 1 rupee more than the day before. But on each Sunday they start again, with 1 rupee more than on the Sunday before. Return the number of days until they have at least `t` rupees.",
  '''
def saving_for_a_kite(t, x, y):
    days = 0
    while x < t:
        week, weekday = divmod(days, 7)
        # Each week starts 1 higher, and each day adds 1.
        x += y + week + weekday
        days += 1
    return days''', '''
def saving_for_a_kite(t, x, y):
    days, sunday = 0, y
    while True:
        for amount in range(sunday, sunday + 7):
            if x >= t:
                return days
            x += amount
            days += 1
        sunday += 1''',
  [(("while x < t", "while x <= t"), "off_by_one"), (("y + week + weekday", "y + days"), "misread")],
  ["How much does the child save on day 10?", "It depends on the number of the week and on the day in the week.", "Count the days from 0. Then days // 7 is the week and days % 7 the weekday. The amount is y + week + weekday. Add it up until the money is enough."],
  [[40, 10, 6], [100, 30, 5]], ["6 + 7 + 8 = 21 is not enough, with 9 more it is exactly 30.", "The first week brings 56. On the second Sunday they save 6, then 7 and 8 more."],
  lambda: [[1, 0, 1], [2, 0, 1], [1, 0, 100], [10, 9, 1], [28, 0, 1], [29, 0, 1], [30, 0, 1], [31, 0, 1], [5000, 17, 3], [10000, 0, 1], [10000, 5000, 100], [r(50, 900), r(0, 49), r(1, 20)], [r(50, 900), r(0, 49), r(1, 20)]],
  ["1 <= t <= 10000", "0 <= x < t", "1 <= y <= 100"], "O(number of days)", "O(1)")

E("apple-tree-visits", "Visits to the Apple Trees", "others", "simulation", "easy", "Targets in a Row of Houses", TEST,
  "Apple trees stand in a row, and `apples[i]` is the number of apples on tree i + 1, so the first tree has the number 1. A child visits the trees in `visits`, one after the other. If the visited tree has no apples, nothing happens. Otherwise the child picks 2 apples from it, or 1 if there is only one. Then the shaking makes 1 apple fall from each direct neighbour, left and right, that still has one. Return the number of apples on each tree at the end.",
  '''
def apple_tree_visits(apples, visits):
    apples = apples[:]
    for number in visits:
        i = number - 1
        if apples[i] == 0:
            continue
        apples[i] -= min(2, apples[i])
        for side in (i - 1, i + 1):
            if 0 <= side < len(apples) and apples[side] > 0:
                apples[side] -= 1
    return apples''', '''
def apple_tree_visits(apples, visits):
    # An extra empty tree at both ends, so that every tree has two neighbours.
    row = [0] + apples + [0]
    for i in visits:
        if row[i]:
            row[i - 1:i + 2] = [max(0, have - gone) for have, gone in zip(row[i - 1:i + 2], (1, 2, 1))]
    return row[1:-1]''',
  [(("        if apples[i] == 0:\n            continue\n", ""), "missed_empty"), (("i = number - 1", "i = number % len(apples)"), "off_by_one"), (("0 <= side < len(apples) and ", "side < len(apples) and "), "python_slip")],
  ["Which trees can change in one visit?", "Only the visited tree and its two neighbours.", "Do exactly what the text says, visit by visit. Turn the number into an index first. Skip the visit if the tree is empty. Take care at both ends of the row, and never go below 0."],
  [[[5, 1, 3, 0], [2, 4, 3]], [[4], [1, 1]]], ["Visit 2 gives 4, 0, 2, 0. Tree 4 is empty. Visit 3 empties tree 3.", "Two visits, 2 apples each."],
  lambda: [[[0], [1]], [[1], [1]], [[1, 1], [1]], [[3, 0, 3], [2, 1]], [[1, 0, 9], [1]]] + [[ints(n, 0, 9), ints(m, 1, n)] for n, m in ((3, 3), (5, 6), (8, 12), (20, 30), (60, 90))] + [[ints(100, 0, 1000), ints(1000, 1, 100)]],
  ["1 <= len(apples) <= 100", "0 <= apples[i] <= 1000", "1 <= len(visits) <= 1000"], "O(number of visits)", "O(n)")

E("even-lights-first", "Even Lights First", "others", "bit-tricks", "easy", "Sort Integers by Parity of Their Bits", TEST,
  "Each number switches on lamps: one lamp for every 1 in its binary form. Sort the numbers so that all numbers with an even number of lamps come first, then those with an odd number. Inside both groups sort from small to large. Return the new list.",
  '''
def even_lights_first(numbers):
    def lamps(number):
        count = 0
        while number:
            # The last bit is 1 or 0.
            count += number & 1
            number >>= 1
        return count
    return sorted(numbers, key=lambda number: (lamps(number) % 2, number))''', '''
def even_lights_first(numbers):
    even, odd = [], []
    for number in sorted(numbers):
        (odd if bin(number).count("1") % 2 else even).append(number)
    return even + odd''',
  [(("lamps(number) % 2, number", "lamps(number), number"), "misread"), (("(lamps(number) % 2, number)", "lamps(number) % 2"), "wrong_order")],
  ["How do you count the 1s of a binary number?", "The key for sorting has two parts: the group and the number itself.", "Count the 1s with & 1 and >> 1. The remainder of 2 tells you the group: 0 comes before 1. Sort by the pair of group and number."],
  [[[7, 6, 4, 9, 3]], [[8, 2]]], ["6, 9 and 3 have two lamps. 4 has one and 7 has three.", "Both have one lamp."],
  lambda: [[[1, 3]], [[3, 1]], [[5, 5]], [[1, 2, 4]], [[15, 7, 3, 1]]] + [[ints(n, 1, 1000)] for n in (4, 7, 12, 30, 100)] + [[ints(9000, 1, 10**6)]],
  ["2 <= len(numbers) <= 10000", "1 <= numbers[i] <= 1000000"], "O(n log n)", "O(n)")

E("round-hedge-garden", "The Round Garden", "others", "simulation", "medium", "Trees in a Circle", TEST,
  "Trees stand in a circle, and `trees[i]` is the height of tree i. Every day the gardener plans to cut the next `x` trees. On day 1 these are the trees 0 to x - 1. Each following day they go on right where they stopped, and after the last tree comes tree 0 again. A tree that is cut gets 1 lower that day. Every tree that is not cut gets 1 higher. A tree of height 1 is never cut, even if it is on the plan, so it grows that day. Return the heights after `t` days.",
  '''
def round_hedge_garden(trees, x, t):
    trees = trees[:]
    n = len(trees)
    start = 0
    for _ in range(t):
        planned = {(start + i) % n for i in range(x)}
        for i in range(n):
            if i in planned and trees[i] > 1:
                trees[i] -= 1
            else:
                trees[i] += 1
        # Tomorrow the gardener goes on here.
        start = (start + x) % n
    return trees''', '''
def round_hedge_garden(trees, x, t):
    n = len(trees)
    result = []
    for i, height in enumerate(trees):
        for day in range(t):
            on_plan = (i - day * x) % n < x
            height += -1 if on_plan and height > 1 else 1
        result.append(height)
    return result''',
  [(("start = (start + x) % n", "start = 0"), "misread"), ((" and trees[i] > 1", ""), "missed_empty")],
  ["Which trees are on the plan on day 2?", "Keep the place where the gardener stopped, and use the remainder to walk in a circle.", "For each day collect the x planned trees, counting on from the start with % n. Change every tree once: minus 1 if it is planned and higher than 1, otherwise plus 1. Then move the start by x."],
  [[[6, 4, 9, 5], 3, 2], [[1, 3], 1, 1]], ["Day 1 cuts trees 0, 1 and 2. Day 2 cuts trees 3, 0 and 1.", "Tree 0 has height 1, so it grows instead."],
  lambda: [[[5], 1, 1], [[1], 1, 2], [[2, 2], 2, 3], [[1, 1, 1], 2, 1]] + [[ints(n, 1, 12), r(1, n), t] for n, t in ((3, 2), (4, 5), (5, 4), (7, 10), (12, 20), (40, 60), (100, 100))],
  ["1 <= x <= len(trees) <= 100", "1 <= t <= 100", "1 <= trees[i] <= 1000"], "O(n * t)", "O(n)")

E("upside-down-digits", "Upside-Down Digits", "others", "simulation", "easy", "Rotate Digits by 180 Degrees", TEST,
  "A display hangs upside down. Each digit is turned at its own place: 2 becomes 5 and 5 becomes 2, 6 becomes 9 and 9 becomes 6. All other digits look the same. The order of the digits does not change. Return the sum of `n` and the number that the display shows.",
  '''
def upside_down_digits(n):
    turn = {"2": "5", "5": "2", "6": "9", "9": "6"}
    shown = "".join(turn.get(digit, digit) for digit in str(n))
    return n + int(shown)''', '''
def upside_down_digits(n):
    change = [0, 0, 3, 0, 0, -3, 3, 0, 0, -3]
    total, place, rest = 2 * n, 1, n
    while rest:
        total += change[rest % 10] * place
        rest //= 10
        place *= 10
    return total''',
  [(("in str(n)", "in reversed(str(n))"), "misread"), ('''
def upside_down_digits(n):
    shown = str(n).replace("2", "5").replace("5", "2").replace("6", "9").replace("9", "6")
    return n + int(shown)''', "changed_while_looping")],
  ["What happens if you first replace every 2 by 5 and then every 5 by 2?", "Look up each digit on its own, in a table.", "Write the four changes into a dictionary. Go through the digits of n once, take the new digit from the table or keep the old one, and join them. Turn the text into a number and add n."],
  [[2690], [431]], ["The display shows 5960, and 2690 + 5960 = 8650.", "No digit changes."],
  lambda: [[1], [2], [5], [6], [9], [25], [52], [10], [100000000], [99999999], [20506090], [r(100, 9999)], [r(10**5, 10**8)]],
  ["1 <= n <= 100000000"], "O(number of digits)", "O(number of digits)")

E("two-kinds-of-bread", "Two Kinds of Bread", "others", "number-theory", "medium", "Cow and Goat Fodder", TEST,
  "A baker has `x` bags of wheat and `y` bags of rye. A light bread needs 2 bags of wheat and 1 bag of rye. A dark bread needs 1 bag of wheat and 2 bags of rye. Each bread brings 1 rupee of profit. Return the largest profit the baker can make.",
  '''
def two_kinds_of_bread(x, y):
    # Each bread uses 3 bags, and at least 1 of each kind.
    return min(x, y, (x + y) // 3)''', '''
def two_kinds_of_bread(x, y):
    low, high = 0, x + y
    while low < high:
        count = (low + high + 1) // 2
        # Every bread takes one of each. The second bag of its main kind is free to choose.
        if count <= x and count <= y and (x - count) + (y - count) >= count:
            low = count
        else:
            high = count - 1
    return low''',
  [(("min(x, y, (x + y) // 3)", "(x + y) // 3"), "misread"), (("min(x, y, (x + y) // 3)", "min(x, y) // 2"), "misread")],
  ["How many bags does every bread need in total?", "Three limits count: all bags together, the wheat and the rye.", "Every bread uses 3 bags, so (x + y) // 3 is a limit. Every bread also uses at least one bag of each kind, so x and y are limits too. The smallest of the three can always be reached."],
  [[7, 5], [10, 2]], ["For example 3 light breads and 1 dark one.", "Two light breads use up all the rye."],
  lambda: [[0, 0], [0, 9], [1, 1], [2, 1], [1, 2], [2, 2], [3, 3], [5, 5], [100000000, 100000000], [100000000, 1], [49999999, 100000000], [r(1, 99), r(1, 99)], [r(1, 99), r(1, 99)]],
  ["0 <= x, y <= 100000000"], "O(1)", "O(1)")

E("turning-snail-shell", "The Snail That Turns Round", "arrays", "matrix-walk", "medium", "Spiral Matrix with Alternate Directions", TEST,
  "A snail visits every field of a grid, ring by ring from the outside to the inside. Every ring starts in its top left corner. In the first ring it goes clockwise: right, down, left, up. In the second ring it goes the other way: down, right, up, left. The third ring is clockwise again, and so on. A ring can be a single row or a single column, which is read from left to right or from top to bottom. Return all numbers in the order of the visit.",
  '''
def turning_snail_shell(grid):
    top, bottom, left, right = 0, len(grid) - 1, 0, len(grid[0]) - 1
    path = []
    clockwise = True
    while top <= bottom and left <= right:
        ring = [(top, c) for c in range(left, right + 1)]
        ring += [(r, right) for r in range(top + 1, bottom + 1)]
        # A single row or column has no way back.
        if top < bottom and left < right:
            ring += [(bottom, c) for c in range(right - 1, left - 1, -1)]
            ring += [(r, left) for r in range(bottom - 1, top, -1)]
            if not clockwise:
                # Same start, the rest of the ring backwards.
                ring[1:] = ring[:0:-1]
        path += [grid[r][c] for r, c in ring]
        top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
        clockwise = not clockwise
    return path''', '''
def turning_snail_shell(grid):
    n, m = len(grid), len(grid[0])
    seen, path = set(), []
    turns = [[(0, 1), (1, 0), (0, -1), (-1, 0)], [(1, 0), (0, 1), (-1, 0), (0, -1)]]
    layer = 0
    while (layer, layer) not in seen and layer < n and layer < m:
        r = c = layer
        seen.add((r, c))
        path.append(grid[r][c])
        for dr, dc in turns[layer % 2]:
            while layer <= r + dr < n - layer and layer <= c + dc < m - layer and (r + dr, c + dc) not in seen:
                r, c = r + dr, c + dc
                seen.add((r, c))
                path.append(grid[r][c])
        layer += 1
    return path''',
  [(("clockwise = not clockwise", "clockwise = True"), "misread"), (("        if top < bottom and left < right:\n", "        if True:\n"), "wrong_duplicates")],
  ["Can you list the places of one ring, clockwise, and change only the direction afterwards?", "A ring walked the other way has the same start, and the rest is reversed.", "Keep four borders. Collect the places of the ring: top row, right column, bottom row, left column. For every second ring keep the first place and turn the rest round. Then move all four borders inwards."],
  [[[[11, 12, 13, 14], [15, 16, 17, 18], [19, 20, 21, 22], [23, 24, 25, 26]]], [[[1, 2, 3], [4, 5, 6]]]], ["The inner ring starts at 16 and goes down: 16, 20, 21, 17.", "One ring, clockwise."],
  lambda: [[[[7]]], [[[1, 2, 3]]], [[[1], [2], [3]]], [[[1, 2], [3, 4]]]] + [[[list(range(i * m, i * m + m)) for i in range(n)]] for n, m in ((3, 3), (3, 5), (5, 3), (4, 6), (5, 5), (6, 6), (7, 4), (9, 10), (60, 60))],
  ["1 <= rows, columns <= 100"], "O(rows * columns)", "O(rows * columns)")
