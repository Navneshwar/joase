"""Questions from college placement tests: arrays and strings, in our own words.
`name` is the name learners know the question by, `site` where it comes from. Both also stand in content/questions.json."""
import random
r = random.randint
P = []
def E(id, title, topic, method, level, name, site, statement, solution, second, wrong, hints, shown, whys, more, limits, time, space, **k):
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level, also=id, name=name, site=site, statement=statement, solution=solution, second=second,
                  wrong=wrong, hints=hints, shown=shown, whys=whys, more=more, limits=limits, time=time, space=space, **k))
def ints(n, a, b): return [r(a, b) for _ in range(n)]
def word(n, letters="abc"): return "".join(random.choice(letters) for _ in range(n))
GFG = "GeeksforGeeks"

E("calm-post", "The Calm Post", "arrays", "prefix-sum", "medium", "Element with Left Side Smaller and Right Side Greater", GFG,
  "Fence posts stand in a row, and `posts[i]` is the height of post i. A post is calm if every post on its left is lower or equal and every post on its right is higher or equal. The first and the last post do not count, because they have neighbours on one side only. Return the height of the first calm post from the left, or -1 if there is none.",
  '''
def calm_post(posts):
    n = len(posts)
    # lowest[i] is the smallest height from post i to the end.
    lowest = posts[:]
    for i in range(n - 2, -1, -1):
        lowest[i] = min(posts[i], lowest[i + 1])
    highest = posts[0]
    for i in range(1, n - 1):
        if highest <= posts[i] <= lowest[i + 1]:
            return posts[i]
        highest = max(highest, posts[i])
    return -1''', '''
def calm_post(posts):
    for i in range(1, len(posts) - 1):
        if all(x <= posts[i] for x in posts[:i]) and all(x >= posts[i] for x in posts[i + 1:]):
            return posts[i]
    return -1''',
  [(("range(1, n - 1)", "range(n - 1)"), "wrong_start"), (("highest <= posts[i] <= lowest[i + 1]", "highest < posts[i] < lowest[i + 1]"), "misread")],
  ["For one post, which two numbers from the left and right side are enough?", "Only the highest post on the left and the lowest post on the right matter.", "Walk once from the right and note the lowest height from each place on. Then walk from the left and carry the highest height so far. A post is calm if it lies between these two values."],
  [[[6, 3, 8, 9, 12]], [[7, 5, 9]]], ["6 and 3 are lower than 8, and 9 and 12 are higher.", "Only the post in the middle counts, and 7 on its left is higher than 5."],
  lambda: [[[1, 1, 1]], [[1, 2, 3]], [[3, 2, 1]], [[2, 2, 5]], [[4, 1, 4, 4, 3]], [[5, 1, 2, 9, 9, 12]]] + [[sorted(ints(n, 1, 30))[:n // 2] + ints(n, 25, 60)] for n in (4, 6, 9, 14, 30)] + [[ints(9000, 1, 10**6)], [list(range(9000, 1, -1)) + [1, 9001, 9002]]],
  ["3 <= len(posts) <= 20000", "1 <= posts[i] <= 1000000"], "O(n)", "O(n)")

E("tall-short-line", "Tall, Short, Tall", "arrays", "rewrite-in-place", "medium", "Rearrange Array Alternately", GFG,
  "A photographer wants a lively row. The first place goes to the tallest person, the second to the shortest, the third to the second tallest, the fourth to the second shortest, and so on. Change the list `heights` itself into this order. The function returns nothing.",
  '''
def tall_short_line(heights):
    heights.sort()
    big = heights[-1] + 1
    low, high = 0, len(heights) - 1
    for i in range(len(heights)):
        if i % 2 == 0:
            source, high = high, high - 1
        else:
            source, low = low, low + 1
        # Keep the old value as the remainder and the new one as the multiple.
        heights[i] += heights[source] % big * big
    for i in range(len(heights)):
        heights[i] //= big''', '''
def tall_short_line(heights):
    left = sorted(heights)
    row = []
    while left:
        row.append(left.pop())
        if left:
            row.append(left.pop(0))
    heights[:] = row''',
  [(("if i % 2 == 0", "if i % 2 == 1"), "misread"), (("    heights.sort()\n", ""), "wrong_order")],
  ["After sorting, from which two places do the next values come?", "Take turns: one from the end of the sorted list, one from its start.", "Sort the list and keep one pointer at each end. To save the extra list, store two values in one number: old + new * big, where big is larger than every height. The remainder is the old value, and dividing by big gives the new one."],
  [[[150, 160, 170, 180, 190]], [[172, 158, 181, 165]]], ["190 is the tallest, 150 the shortest, 180 the second tallest.", "Sorted it is 158, 165, 172, 181."],
  lambda: [[[5]], [[1, 2]], [[2, 1]], [[7, 7, 7]], [[3, 3, 1, 1]]] + [[ints(n, 1, 200)] for n in (3, 5, 6, 9, 16, 41)] + [[ints(12000, 1, 10**6)]],
  ["1 <= len(heights) <= 20000", "1 <= heights[i] <= 1000000"], "O(n log n)", "O(1) besides sorting", compare="mutated_first_arg")

E("still-to-buy", "Still to Buy", "hashing", "hash-lookup", "easy", "Find Missing in Second Array", GFG,
  "`wanted` is your shopping list, `basket` what is already in your basket. Both hold product numbers. Return all entries of `wanted` that are not in the basket, in the order of the shopping list. If a missing product is on the list twice, it appears twice in the answer.",
  '''
def still_to_buy(wanted, basket):
    # A set answers "is it in there?" in one step.
    bought = set(basket)
    return [product for product in wanted if product not in bought]''', '''
def still_to_buy(wanted, basket):
    basket = sorted(basket)
    missing = []
    for product in wanted:
        i = bisect_left(basket, product)
        if i == len(basket) or basket[i] != product:
            missing.append(product)
    return missing''',
  [('''
def still_to_buy(wanted, basket):
    return sorted(set(wanted) - set(basket))''', "wrong_order")],
  ["How long does it take to look for one product in a long list?", "Put the basket into a set first.", "Turn `basket` into a set. Then walk through `wanted` once and keep every product that the set does not hold. The order stays as it is."],
  [[[8, 3, 5, 12], [5, 8, 7]], [[4, 4, 9], [9]]], ["3 and 12 are not in the basket.", "4 is on the list twice."],
  lambda: [[[1], [1]], [[1], [2]], [[2, 1], [3]], [[5, 5, 5], [5]], [[9, 2, 7, 2], [7, 7]]] + [[ints(n, 1, n), ints(n, 1, n)] for n in (3, 6, 10, 25, 80)] + [[ints(9000, 1, 10**5), ints(9000, 50000, 10**5) + list(range(1, 2))]],
  ["1 <= len(wanted), len(basket) <= 100000", "1 <= product number <= 100000"], "O(n + m)", "O(m)")

E("guest-book-once", "Each Guest Once", "hashing", "hash-lookup", "easy", "Remove Duplicates from an Unsorted Array", GFG,
  "Guests sign the guest book of a hotel with their number, some of them on several days. Return the list of guest numbers without repeats. Each guest stays at the place of their first entry.",
  '''
def guest_book_once(entries):
    seen = set()
    guests = []
    for number in entries:
        if number not in seen:
            seen.add(number)
            guests.append(number)
    return guests''', '''
def guest_book_once(entries):
    first = {}
    for day in range(len(entries) - 1, -1, -1):
        first[entries[day]] = day
    return sorted(first, key=lambda number: first[number])''',
  [('''
def guest_book_once(entries):
    return sorted(set(entries))''', "wrong_order"), ('''
def guest_book_once(entries):
    return [x for i, x in enumerate(entries) if i == 0 or x != entries[i - 1]]''', "misread")],
  ["When you read a number, what do you have to remember to know if it is new?", "Keep a set of all numbers you have already seen.", "Go through the entries once. If a number is not in the set, add it to the set and to the answer. Otherwise skip it. The answer list keeps the order, the set gives the fast check."],
  [[[4, 9, 4, 7, 9]], [[6, 1, 3]]], ["The second 4 and the second 9 are left out.", "Nobody signed twice."],
  lambda: [[[5, 5]], [[1, 2]], [[2, 1, 2]], [[3, 3, 3, 3]], [[9, 8, 9, 8, 7]]] + [[ints(n, 1, n)] for n in (4, 7, 12, 30, 90)] + [[ints(9000, 1, 10**9)]],
  ["2 <= len(entries) <= 100000", "1 <= entries[i] <= 1000000000"], "O(n)", "O(n)")

E("extra-ticket", "The Extra Ticket", "binary-search", "binary-search", "easy", "Index of an Extra Element", GFG,
  "Two machines print ticket numbers in rising order, without repeats. `first` holds exactly the numbers of `second` plus one extra ticket somewhere. Return the index of the extra ticket in `first`, counted from 0. Try to do it without looking at every ticket.",
  '''
def extra_ticket(first, second):
    low, high = 0, len(second)
    while low < high:
        middle = (low + high) // 2
        # Up to the extra ticket both lists are the same.
        if first[middle] == second[middle]:
            low = middle + 1
        else:
            high = middle
    return low''', '''
def extra_ticket(first, second):
    extra = sum(first) - sum(second)
    return first.index(extra)''',
  [(("low, high = 0, len(second)", "low, high = 0, len(second) - 1"), "off_by_one"), ('''
def extra_ticket(first, second):
    return next(i for i in range(len(second)) if first[i] != second[i]) if first[:-1] != second else len(second) - 1''', "off_by_one")],
  ["What do the two lists look like before the extra ticket, and what after it?", "Before the extra ticket all places are equal, after it none is. That allows a binary search.", "Look at the middle place. If both lists hold the same number there, the extra ticket comes later. Otherwise it is here or earlier. Halve the range until one place is left. That place can also be the end of `first`."],
  [[[3, 8, 11, 15, 20], [3, 8, 15, 20]], [[4, 6], [4]]], ["11 at index 2 is missing in the second list.", "The extra ticket is the last one."],
  lambda: [(lambda a, i: [a, a[:i] + a[i + 1:]])(sorted(random.sample(range(1, 50 * n), n)), i) for n, i in ((2, 0), (3, 0), (3, 1), (3, 2), (5, 4), (8, 3), (13, 12), (40, 21), (90, 0), (9000, 8999), (9000, 4711))],
  ["2 <= len(first) <= 100000", "len(second) == len(first) - 1", "1 <= ticket number <= 1000000"], "O(log n)", "O(1)")

E("even-odd-seats", "Even Seats Up, Odd Seats Down", "arrays", "rewrite-in-place", "easy", "Sort Even-Placed in Increasing and Odd-Placed in Decreasing Order", GFG,
  "People sit in a row, and `ages[i]` is the age of the person on seat i. Seats count from 0. Build a new row: first everybody from the even seats, youngest first, then everybody from the odd seats, oldest first. Return the new row of ages.",
  '''
def even_odd_seats(ages):
    # A slice with step 2 takes every second seat.
    even = sorted(ages[::2])
    odd = sorted(ages[1::2], reverse=True)
    return even + odd''', '''
def even_odd_seats(ages):
    keyed = []
    for seat, age in enumerate(ages):
        keyed.append((1, -age, age) if seat % 2 else (0, age, age))
    return [age for _, _, age in sorted(keyed)]''',
  [('''
def even_odd_seats(ages):
    return sorted(a for a in ages if a % 2 == 0) + sorted((a for a in ages if a % 2), reverse=True)''', "misread"), ((", reverse=True", ""), "wrong_order")],
  ["Is it about even ages or about even places?", "Split the row by place, then sort both parts on their own.", "Take the places 0, 2, 4 and so on into one list and the places 1, 3, 5 into another. Sort the first one upwards and the second one downwards. Then join them."],
  [[[30, 12, 25, 41, 7]], [[9, 4, 9, 6]]], ["Seats 0, 2, 4 hold 30, 25, 7. Seats 1 and 3 hold 12 and 41.", "Even seats: 9, 9. Odd seats: 6, 4."],
  lambda: [[[5]], [[2, 1]], [[1, 2]], [[4, 4, 4]], [[1, 3, 5, 7]], [[2, 4, 6, 8]]] + [[ints(n, 1, 99)] for n in (3, 6, 9, 20, 61)] + [[ints(9000, 1, 10**5)]],
  ["1 <= len(ages) <= 100000", "1 <= ages[i] <= 100000"], "O(n log n)", "O(n)")

E("locker-tally", "Locker Tally", "hashing", "counting", "easy", "Frequencies in a Limited Array", GFG,
  "A school has n lockers with the numbers 1 to n. Today n keys were handed in, and `keys` holds their locker numbers. Some numbers appear several times, others never. Return a list of length n that says how many keys came in for locker 1, locker 2, and so on up to locker n.",
  '''
def locker_tally(keys):
    tally = [0] * len(keys)
    for number in keys:
        # Locker 1 is counted at index 0.
        tally[number - 1] += 1
    return tally''', '''
def locker_tally(keys):
    keys = sorted(keys)
    return [bisect_right(keys, number) - bisect_left(keys, number) for number in range(1, len(keys) + 1)]''',
  [(("tally[number - 1] += 1", "tally[number % len(keys)] += 1"), "off_by_one")],
  ["Which index belongs to locker 1?", "The numbers are small enough to be used as places in a list.", "Start with n zeros. For each key, add one at index number - 1. One walk is enough, because the locker number tells you directly where to count."],
  [[[4, 2, 4, 4]], [[1, 5, 5, 2, 1]]], ["Nobody brought a key for lockers 1 and 3.", "Lockers 3 and 4 got none."],
  lambda: [[[1]], [[1, 1]], [[2, 2]], [[2, 1]], [[3, 3, 3]]] + [[ints(n, 1, n)] for n in (4, 7, 12, 30, 90)] + [[ints(18000, 1, 18000)]],
  ["1 <= len(keys) <= 100000", "1 <= keys[i] <= len(keys)"], "O(n)", "O(n)")

E("radio-top-songs", "Radio Chart After Each Song", "heap", "top-k", "medium", "Top K Numbers in a Stream", GFG,
  "A radio station plays songs, and `plays` holds their numbers in order. After every song the station updates its chart. The chart lists at most `k` songs that were played so far, the most played first. If two songs were played equally often, the smaller number comes first. Return the list of all charts, one after each song.",
  '''
def radio_top_songs(plays, k):
    count = {}
    chart = []
    charts = []
    for song in plays:
        count[song] = count.get(song, 0) + 1
        if song not in chart:
            chart.append(song)
        # Only this song's count changed, so it can only move up.
        i = chart.index(song)
        while i > 0 and (-count[song], song) < (-count[chart[i - 1]], chart[i - 1]):
            chart[i] = chart[i - 1]
            i -= 1
        chart[i] = song
        if len(chart) > k:
            chart.pop()
        charts.append(chart[:])
    return charts''', '''
def radio_top_songs(plays, k):
    charts = []
    for end in range(1, len(plays) + 1):
        count = Counter(plays[:end])
        charts.append(sorted(count, key=lambda song: (-count[song], song))[:k])
    return charts''',
  [(("(-count[song], song) < (-count[chart[i - 1]], chart[i - 1])", "count[song] > count[chart[i - 1]]"), "wrong_order"), (("len(chart) > k", "len(chart) >= k"), "off_by_one")],
  ["How many songs change their count when one song is played?", "Only one. So the old chart is almost right, and one song may move up.", "Count each song in a dictionary. Put the new song at the end of the chart if it is missing, then let it move up while it beats the song before it. Cut the chart to k songs and save a copy."],
  [[[7, 2, 7, 5], 2], [[3, 1, 3, 1], 4]], ["After the third song 7 leads with two plays. 5 is not better than 2, so it does not enter.", "At the end both songs have two plays, and 1 is the smaller number."],
  lambda: [[[5], 1], [[1, 2, 3], 1], [[3, 2, 1], 1], [[2, 2, 2], 3], [[4, 3, 4, 3, 3], 2]] + [[ints(n, 1, m), k] for n, m, k in ((5, 3, 2), (8, 4, 3), (12, 5, 4), (20, 30, 5), (60, 8, 3), (90, 12, 12))] + [[ints(3000, 1, 100), 8]],
  ["1 <= len(plays) <= 3000", "1 <= k <= 100", "1 <= plays[i] <= 100"], "O(n * k)", "O(n * k) for the answer")

E("kth-cheapest", "The k-th Cheapest Flight", "heap", "top-k", "medium", "Kth Smallest Element", GFG,
  "A travel site shows flight prices in no special order. Return the `k`-th smallest price. Equal prices count one by one, so in [5, 5, 8] the second smallest price is 5.",
  '''
def kth_cheapest(prices, k):
    # The heap keeps the k smallest prices, the largest of them on top.
    heap = []
    for price in prices:
        heappush(heap, -price)
        if len(heap) > k:
            heappop(heap)
    return -heap[0]''', '''
def kth_cheapest(prices, k):
    low, high = min(prices), max(prices)
    while low < high:
        middle = (low + high) // 2
        if sum(price <= middle for price in prices) >= k:
            high = middle
        else:
            low = middle + 1
    return low''',
  [('''
def kth_cheapest(prices, k):
    different = sorted(set(prices))
    return different[min(k, len(different)) - 1]''', "wrong_duplicates"), ('''
def kth_cheapest(prices, k):
    return sorted(prices)[-k]''', "misread")],
  ["Do you need the full sorted order to know one place in it?", "It is enough to remember the k smallest prices so far.", "Push every price on a heap that has its largest value on top. As soon as it holds more than k prices, remove the largest. At the end the top is the k-th smallest price."],
  [[[410, 95, 230, 180, 520], 3], [[60, 60, 75], 2]], ["In order: 95, 180, 230.", "60 counts twice."],
  lambda: [[[9], 1], [[2, 1], 1], [[2, 1], 2], [[4, 4, 4], 2], [[3, 1, 2], 3]] + [[ints(n, 1, 50), r(1, n)] for n in (4, 7, 12, 30, 90)] + [[ints(12000, 1, 10**5), 6000]],
  ["1 <= k <= len(prices) <= 100000", "1 <= prices[i] <= 100000"], "O(n log k)", "O(k)")

TEST = "Placement test"

E("warm-enough-days", "Close to the Perfect Temperature", "arrays", "one-pass", "easy", "Find Count of Close Elements", TEST,
  "`days` holds the temperature of each day. A day is pleasant if its temperature differs from `best` by at most `diff` degrees, up or down. Return the number of pleasant days. If there is no pleasant day at all, return -1.",
  '''
def warm_enough_days(days, best, diff):
    count = 0
    for temperature in days:
        if abs(temperature - best) <= diff:
            count += 1
    return count if count > 0 else -1''', '''
def warm_enough_days(days, best, diff):
    days = sorted(days)
    count = bisect_right(days, best + diff) - bisect_left(days, best - diff)
    return count or -1''',
  [(("<= diff", "< diff"), "off_by_one"), (("abs(temperature - best)", "temperature - best"), "misread"), (("count if count > 0 else -1", "count"), "wrong_return")],
  ["How do you write \"at most diff away, up or down\"?", "The absolute value of the difference tells you the distance.", "Walk through the days once and count those with abs(temperature - best) <= diff. After the walk, check the special case: a count of 0 becomes -1."],
  [[[21, 14, 25, 30, 19], 22, 3], [[2, 35], 20, 5]], ["21, 25 and 19 are at most 3 degrees away from 22.", "Neither day is close."],
  lambda: [[[], 5, 5], [[5], 5, 0], [[5], 6, 0], [[-4, 4], 0, 4], [[-4, 4], 0, 3], [[1, 1, 1], 2, 1]] + [[ints(n, -20, 40), r(-5, 30), r(0, 9)] for n in (3, 6, 12, 40, 90)] + [[ints(9000, -1000, 1000), 50, 300]],
  ["0 <= len(days) <= 20000", "0 <= diff"], "O(n)", "O(1)")

E("second-best-lanes", "Second Best Lanes", "arrays", "one-pass", "easy", "Large Small Sum", TEST,
  "Swimmers with different points stand in a line, and `points[i]` belongs to place i. Places count from 0, and place 0 is even. Take the second largest value from the even places and the second smallest value from the odd places. Return their sum. If there are 3 swimmers or fewer, return 0.",
  '''
def second_best_lanes(points):
    if len(points) <= 3:
        return 0
    even = sorted(points[::2])
    odd = sorted(points[1::2])
    return even[-2] + odd[1]''', '''
def second_best_lanes(points):
    if len(points) <= 3:
        return 0
    large, small = [], []
    for i, value in enumerate(points):
        if i % 2 == 0:
            large = sorted(large + [value])[-2:]
        else:
            small = sorted(small + [value])[:2]
    return large[0] + small[1]''',
  [(("even[-2] + odd[1]", "even[1] + odd[-2]"), "misread"), (("    if len(points) <= 3:\n        return 0\n", ""), "missed_empty")],
  ["Which places belong to which group?", "Split by place first. Then look for the second value from the right side of each group.", "Take every second value from place 0 and every second value from place 1. Sort both. The second largest is the last but one, the second smallest is at index 1."],
  [[[14, 3, 9, 8, 20, 5]], [[7, 1, 2]]], ["Even places: 14, 9, 20, second largest 14. Odd places: 3, 8, 5, second smallest 5.", "Only three swimmers."],
  lambda: [[[]], [[4]], [[4, 2]], [[1, 2, 3, 4]], [[4, 3, 2, 1]], [[-5, 6, -7, 8, 9]]] + [[random.sample(range(-n * 5, n * 5), n)] for n in (5, 6, 9, 14, 41, 90)] + [[random.sample(range(10**6), 9000)]],
  ["0 <= len(points) <= 20000", "All values are different"], "O(n log n)", "O(n)")

E("two-shelves-second", "Second on Both Shelves", "arrays", "one-pass", "easy", "Sum of Second Largest in Even and Odd Sub-Matrices", TEST,
  "Boxes with the weights `weights` arrive one after the other. Box 0 goes on the even shelf, box 1 on the odd shelf, box 2 on the even shelf, and so on. Sort each shelf by weight. Return the sum of the second heaviest box of the even shelf and the second heaviest box of the odd shelf. Equal weights count one by one.",
  '''
def two_shelves_second(weights):
    def second(shelf):
        first = next_one = -inf
        for weight in shelf:
            if weight > first:
                first, next_one = weight, first
            elif weight > next_one:
                next_one = weight
        return next_one
    return second(weights[::2]) + second(weights[1::2])''', '''
def two_shelves_second(weights):
    return sorted(weights[::2])[-2] + sorted(weights[1::2])[-2]''',
  [(("first, next_one = weight, first", "first = weight"), "pointer_not_moved"), ('''
def two_shelves_second(weights):
    return sorted(weights[::2])[1] + sorted(weights[1::2])[1]''', "misread")],
  ["Can you find the second largest value without sorting everything?", "Remember the largest and the second largest while you walk.", "Split the boxes by place. On each shelf keep two values. A new record pushes the old record down to second place. A value between both replaces only the second one."],
  [[[8, 5, 2, 9, 6, 1]], [[4, 4, 4, 4]]], ["Even shelf 8, 2, 6: second is 6. Odd shelf 5, 9, 1: second is 5.", "Equal boxes count one by one."],
  lambda: [[[1, 2, 3, 4]], [[4, 3, 2, 1]], [[9, 1, 9, 1, 3]], [[0, 0, 5, 5]], [[7, 1, 2, 3, 4, 9, 8]]] + [[ints(n, 0, 99)] for n in (5, 8, 13, 30, 91)] + [[ints(9000, 0, 10**6)]],
  ["4 <= len(weights) <= 20000", "0 <= weights[i] <= 1000000"], "O(n)", "O(n)")

E("sunset-view-count", "New Records on the Board", "arrays", "one-pass", "easy", "Count Elements Greater Than All Prior Elements", TEST,
  "A runner notes a score after every training. A score is a record if it is higher than all scores before it. The first score is always a record. Return how many records there are in `scores`.",
  '''
def sunset_view_count(scores):
    records = 0
    best = -inf
    for score in scores:
        if score > best:
            records += 1
            best = score
    return records''', '''
def sunset_view_count(scores):
    return sum(all(old < scores[i] for old in scores[:i]) for i in range(len(scores)))''',
  [(("score > best", "score >= best"), "misread"), ('''
def sunset_view_count(scores):
    return sum(i == 0 or scores[i] > scores[i - 1] for i in range(len(scores)))''', "misread")],
  ["Which single number do you need from all earlier scores?", "The best score so far is enough.", "Walk through the scores and carry the best one. If the new score is higher, it is a record: count it and make it the new best. An equal score is not a record."],
  [[[5, 3, 8, 8, 11]], [[9, 7, 4]]], ["5, 8 and 11. The second 8 is only equal.", "Only the first score is a record."],
  lambda: [[[]], [[4]], [[1, 2]], [[2, 2]], [[-5, -7, -1, 0]], [[3, 1, 2, 4]]] + [[ints(n, 0, 50)] for n in (5, 9, 20, 60)] + [[list(range(12000))], [ints(12000, 0, 10**6)]],
  ["0 <= len(scores) <= 20000"], "O(n)", "O(1)")

E("lonely-balloon", "The Lonely Balloon", "hashing", "counting", "easy", "Odd Number of Balloons", TEST,
  "A seller ties balloons in pairs of the same colour. `balloons` lists the colour of every balloon in lower case. Return the first colour in the list that appears an odd number of times in total. If every colour appears an even number of times, return the text `All are even`.",
  '''
def lonely_balloon(balloons):
    count = Counter(balloons)
    # Going through the list again keeps the order of the balloons.
    for colour in balloons:
        if count[colour] % 2 == 1:
            return colour
    return "All are even"''', '''
def lonely_balloon(balloons):
    odd = set()
    for colour in balloons:
        odd ^= {colour}
    places = [balloons.index(colour) for colour in odd]
    return balloons[min(places)] if places else "All are even"''',
  [(("% 2 == 1", "== 1"), "misread"), ('''
def lonely_balloon(balloons):
    count = Counter(balloons)
    return min((c for c in count if count[c] % 2), default="All are even")''', "wrong_order")],
  ["Can you decide about the first balloon before you have seen the last one?", "Count first, decide afterwards.", "Count all colours in one walk. Then go through the list a second time from the start and return the first colour with an odd count. If the walk ends without one, all are even."],
  [[["red", "blue", "red", "green", "red"]], [["pink", "gold", "gold", "pink"]]], ["Red appears three times and comes first.", "Both colours appear twice."],
  lambda: [[["b"]], [["b", "b"]], [["z", "a"]], [["z", "z", "a"]], [["c", "a", "c", "b"]], [["r"] * 4 + ["g"] * 3]] + [[[random.choice(["red", "blue", "green", "pink", "gold"]) for _ in range(n)]] for n in (3, 6, 10, 25, 60)] + [[[word(3, "abcdefgh") for _ in range(6000)]]],
  ["1 <= len(balloons) <= 20000"], "O(n)", "O(n)")

E("hungry-monkeys", "Hungry Monkeys", "others", "number-theory", "easy", "Monkeys on the Tree", TEST,
  "`n` monkeys sit on a tree. Travellers put `m` bananas and `p` peanuts on the ground. One monkey after the other climbs down, eats and does not climb up again. A monkey eats either exactly `k` bananas or exactly `j` peanuts. If fewer than k bananas and fewer than j peanuts are left, one last monkey may eat all that is left, if anything is left. Return how many monkeys stay on the tree.",
  '''
def hungry_monkeys(n, m, p, k, j):
    fed = m // k + p // j
    # One more monkey takes the rest of both piles.
    if m % k or p % j:
        fed += 1
    return max(0, n - fed)''', '''
def hungry_monkeys(n, m, p, k, j):
    while n > 0 and (m > 0 or p > 0):
        if m >= k:
            m -= k
        elif p >= j:
            p -= j
        else:
            m = p = 0
        n -= 1
    return n''',
  [(("max(0, n - fed)", "n - fed"), "missed_empty"), (("    if m % k or p % j:\n        fed += 1\n", ""), "misread"), (("    if m % k or p % j:\n        fed += 1\n", "    fed += (m % k > 0) + (p % j > 0)\n"), "off_by_one")],
  ["How many monkeys get a full meal of bananas, and how many of peanuts?", "Whole divisions give the full meals. The remainders feed at most one more monkey.", "m // k monkeys eat bananas and p // j eat peanuts. If any rest is left, exactly one more monkey eats both rests. Subtract from n, but never go below 0."],
  [[20, 14, 9, 4, 3], [5, 6, 8, 3, 4], [3, 50, 50, 2, 2]], ["3 monkeys eat bananas and 3 eat peanuts. One more takes the last 2 bananas.", "2 and 2 monkeys eat, and nothing is left.", "There is more than enough food."],
  lambda: [[1, 0, 0, 1, 1], [0, 5, 5, 2, 2], [4, 1, 0, 2, 2], [4, 1, 1, 2, 2], [9, 4, 4, 4, 4]] + [[r(1, 40), r(0, 60), r(0, 60), r(1, 9), r(1, 9)] for _ in range(12)],
  ["0 <= n, m, p <= 100000", "1 <= k, j <= 100000"], "O(1)", "O(1)")

E("green-light-game", "The Green Light Game", "graphs", "flood-fill", "medium", "Checkers: Cells the Second Player Captures", TEST,
  "Two players share a board of lights. `board[i][j]` is 1 for a green light and 0 for a black one. In one turn a player picks a green light and captures it together with all green lights that are connected to it, up, down, left or right. Then it is the other player's turn. Both always take the largest group that is left. Return how many lights the second player captures in total.",
  '''
def green_light_game(board):
    rows, columns = len(board), len(board[0])
    seen = set()
    groups = []
    for start in product(range(rows), range(columns)):
        if start in seen or board[start[0]][start[1]] == 0:
            continue
        seen.add(start)
        stack, size = [start], 0
        while stack:
            r, c = stack.pop()
            size += 1
            for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= a < rows and 0 <= b < columns and board[a][b] == 1 and (a, b) not in seen:
                    seen.add((a, b))
                    stack.append((a, b))
        groups.append(size)
    # The second player gets every second group, from the largest down.
    groups.sort(reverse=True)
    return sum(groups[1::2])''', '''
def green_light_game(board):
    boss = {(r, c): (r, c) for r, row in enumerate(board) for c, v in enumerate(row) if v}
    def find(x):
        while boss[x] != x:
            boss[x] = boss[boss[x]]
            x = boss[x]
        return x
    for r, c in list(boss):
        for other in ((r + 1, c), (r, c + 1)):
            if other in boss:
                boss[find(other)] = find((r, c))
    sizes = sorted(Counter(find(x) for x in boss).values())
    turn = second = 0
    while sizes:
        size = sizes.pop()
        if turn % 2:
            second += size
        turn += 1
    return second''',
  [(("groups[1::2]", "groups[::2]"), "misread"), (("    groups.sort(reverse=True)\n", ""), "wrong_order")],
  ["What does one turn remove from the board?", "Find the size of every connected group. Then only the sizes matter.", "Start a flood fill from every green light that is not seen yet and count its group. Sort the sizes from large to small. The first player takes places 0, 2, 4, the second player places 1, 3, 5."],
  [[[[1, 0, 1, 1], [1, 0, 0, 1], [0, 0, 0, 0], [1, 0, 1, 1]]], [[[1, 1], [1, 1]]]], ["The groups have 3, 2, 2 and 1 lights. The second player gets 2 and 1.", "There is only one group, so nothing is left for the second player."],
  lambda: [[[[0]]], [[[1]]], [[[1, 0, 1]]], [[[1, 0], [0, 1]]], [[[1, 0, 1, 0, 1]]], [[[0, 0], [0, 0]]]] + [[[[int(random.random() < .45) for _ in range(m)] for _ in range(n)]] for n, m in ((3, 3), (4, 5), (6, 6), (9, 4), (12, 15))] + [[[[int(random.random() < .55) for _ in range(90)] for _ in range(90)]]],
  ["1 <= rows, columns <= 100"], "O(rows * columns)", "O(rows * columns)")

E("bikers-crossing", "Bikers Crossing", "arrays", "one-pass", "easy", "Count Crossing Bikers (Passing Cars)", TEST,
  "Bikers ride along a road. `riders` lists them by place: 0 rides north, 1 rides south. A pair crosses if a biker who rides north stands before a biker who rides south in the list. Return the number of crossing pairs.",
  '''
def bikers_crossing(riders):
    north = pairs = 0
    for direction in riders:
        if direction == 0:
            north += 1
        else:
            # This biker crosses everybody who rides north before them.
            pairs += north
    return pairs''', '''
def bikers_crossing(riders):
    return sum(riders[i] == 0 and riders[j] == 1 for i in range(len(riders)) for j in range(i + 1, len(riders)))''',
  [('''
def bikers_crossing(riders):
    return riders.count(0) * riders.count(1)''', "misread"), (("direction == 0", "direction == 1"), "misread")],
  ["How many pairs does one biker who rides south add?", "Exactly as many as there were riders to the north before.", "Walk through the list and count the riders to the north. Each time you meet a rider to the south, add this count to the answer. No second loop is needed."],
  [[[0, 1, 0, 0, 1]], [[1, 1, 0]]], ["The first rider south crosses 1 biker, the second crosses 3.", "Nobody rides south after a rider north."],
  lambda: [[[]], [[0]], [[1]], [[0, 1]], [[1, 0]], [[0, 0, 0]]] + [[ints(n, 0, 1)] for n in (4, 7, 12, 30, 90)] + [[ints(20000, 0, 1)], [[0] * 9000 + [1] * 9000]],
  ["0 <= len(riders) <= 100000"], "O(n)", "O(1)")

E("cheapest-tile-out", "Take Out the Smallest Tiles", "arrays", "matrix-walk", "easy", "Remove Minimum from Rows and Columns", TEST,
  "A wall is a grid of tiles with different numbers. First take the smallest tile out of every row and push the rest of the row to the left. Then take the smallest tile out of every column of the new grid and push the rest of the column up. Return the grid that is left.",
  '''
def cheapest_tile_out(wall):
    narrow = []
    for row in wall:
        smallest = min(row)
        narrow.append([tile for tile in row if tile != smallest])
    columns = []
    for column in zip(*narrow):
        smallest = min(column)
        columns.append([tile for tile in column if tile != smallest])
    # Turn the columns back into rows.
    return [list(row) for row in zip(*columns)]''', '''
def cheapest_tile_out(wall):
    rows = [row[:] for row in wall]
    for row in rows:
        row.pop(row.index(min(row)))
    for c in range(len(rows[0])):
        lowest = min(range(len(rows)), key=lambda r: rows[r][c])
        for r in range(lowest, len(rows) - 1):
            rows[r][c] = rows[r + 1][c]
    return rows[:-1]''',
  [('''
def cheapest_tile_out(wall):
    narrow = [[t for t in row if t != min(row)] for row in wall]
    return [row for row in narrow if min(map(min, narrow)) not in row]''', "misread"), (("    return [list(row) for row in zip(*columns)]", "    return columns"), "wrong_return")],
  ["What do rows and columns look like after the first step?", "Work on rows first. For the columns, turn the grid with zip(*grid).", "Remove the minimum of each row, so each row is one shorter. Then read the grid column by column, remove the minimum of each column, and turn the columns back into rows."],
  [[[[5, 2, 9], [4, 8, 1], [7, 3, 6]]], [[[10, 40, 20], [35, 15, 25], [5, 30, 45], [50, 12, 18]]]], ["The rows become 5 9, 4 8 and 7 6. Then 4 and 6 leave their columns.", "After the rows: 40 20, 35 25, 30 45, 50 18. Then 30 and 18 leave."],
  lambda: [(lambda v: [[v[i * c:i * c + c] for i in range(n)]])(random.sample(range(1, 10001), n * c)) for n, c in ((3, 3), (3, 4), (4, 3), (4, 4), (5, 5), (3, 9), (9, 3), (12, 12), (30, 20), (50, 50))],
  ["3 <= rows, columns <= 50", "1 <= tile <= 10000, all different"], "O(rows * columns)", "O(rows * columns)")

E("odd-points-race", "The Odd Points Race", "arrays", "prefix-sum", "easy", "Higher Running Sum of Odd Elements", TEST,
  "Ann and Ben play n rounds. `ann[i]` and `ben[i]` are their points in round i. Only odd points count, even points are ignored. After every round, both add up their odd points so far. Return a list with the higher of the two sums after each round.",
  '''
def odd_points_race(ann, ben):
    sum_ann = sum_ben = 0
    leader = []
    for a, b in zip(ann, ben):
        if a % 2:
            sum_ann += a
        if b % 2:
            sum_ben += b
        leader.append(max(sum_ann, sum_ben))
    return leader''', '''
def odd_points_race(ann, ben):
    def odd(points, end):
        return sum(p for p in points[:end] if p % 2)
    return [max(odd(ann, i), odd(ben, i)) for i in range(1, len(ann) + 1)]''',
  [(("leader.append(max(sum_ann, sum_ben))", "leader.append(max(a, b))"), "misread"), (("if a % 2:", "if len(leader) % 2 == 0:"), "misread")],
  ["Do you have to add everything again after each round?", "Keep two running sums.", "Go through both lists at the same time. Add a value only if it is odd. After each round, note the larger of the two sums."],
  [[[3, 4, 7], [5, 1, 2]], [[2, 2], [4, 6]]], ["The sums are 3 and 5, then 3 and 6, then 10 and 6.", "Nobody has odd points."],
  lambda: [[[1], [1]], [[1], [2]], [[2], [3]], [[1, 1, 1], [3, 2, 2]]] + [[ints(n, 1, 30), ints(n, 1, 30)] for n in (2, 4, 7, 12, 40, 90)] + [[ints(5000, 1, 10**5), ints(5000, 1, 10**5)]],
  ["1 <= len(ann) == len(ben) <= 10000", "1 <= points <= 100000"], "O(n)", "O(n)")

E("shortest-rainy-stretch", "Shortest Very Rainy Stretch", "sliding-window", "stretching-window", "medium", "Smallest Subarray with Sum Greater Than X", GFG,
  "`rain[i]` is the rain of day i in millimetres. Find the shortest stretch of days in a row with more than `x` millimetres in total, and return its length in days. Exactly x is not enough. If there is no such stretch, return 0.",
  '''
def shortest_rainy_stretch(rain, x):
    shortest = inf
    total = start = 0
    for end, amount in enumerate(rain):
        total += amount
        # Drop days at the front as long as the rest is still enough.
        while total > x:
            shortest = min(shortest, end - start + 1)
            total -= rain[start]
            start += 1
    return shortest if shortest < inf else 0''', '''
def shortest_rainy_stretch(rain, x):
    for length in range(1, len(rain) + 1):
        if any(sum(rain[i:i + length]) > x for i in range(len(rain) - length + 1)):
            return length
    return 0''',
  [(("total > x", "total >= x"), "off_by_one"), (("while total > x", "if total > x"), "wrong_loop"), (("shortest if shortest < inf else 0", "shortest"), "missed_empty")],
  ["If a stretch has enough rain, does it help to make it longer?", "Use a window that grows at the end and shrinks at the front.", "Add day after day. As soon as the window has more than x, note its length and drop days at the front until it is too dry again. Every day enters and leaves the window once."],
  [[[4, 9, 2, 8, 7, 1], 14], [[5, 5], 10]], ["8 and 7 give 15 in two days.", "The whole list has exactly 10, which is not more than 10."],
  lambda: [[[3], 2], [[3], 3], [[1, 1, 1], 9], [[0, 0, 5, 0], 4], [[2, 2, 2, 2], 5]] + [[ints(n, 0, 20), r(5, 60)] for n in (4, 7, 12, 30, 80)] + [[ints(15000, 1, 4), 30000]],
  ["1 <= len(rain) <= 100000", "0 <= rain[i] <= 10000", "1 <= x"], "O(n)", "O(1)")

def bst(values):
    """Level order of the search tree that grows when the values arrive in this order."""
    tree = {}
    for v in values:
        i = 0
        while i in tree and tree[i] != v:
            i = 2 * i + 1 + (v > tree[i])
        tree[i] = v
    out, row = [], [0]
    while row:
        out += [tree.get(i) for i in row]
        row = [c for i in row if i in tree for c in (2 * i + 1, 2 * i + 2)]
    while out and out[-1] is None:
        out.pop()
    return out

E("museum-years", "Paintings from These Years", "trees", "search-tree-order", "easy", "Count BST Nodes That Lie in a Given Range", GFG,
  "A museum stores its paintings in a binary search tree. The value of a node is the year of a painting, and every year appears at most once. Return how many paintings are from the years `low` to `high`, both included.",
  '''
def museum_years(root, low, high):
    if not root:
        return 0
    if root.val < low:
        # Everything on the left is even smaller.
        return museum_years(root.right, low, high)
    if root.val > high:
        return museum_years(root.left, low, high)
    return 1 + museum_years(root.left, low, high) + museum_years(root.right, low, high)''', '''
def museum_years(root, low, high):
    years, stack = [], [root]
    while stack:
        node = stack.pop()
        if node:
            years.append(node.val)
            stack += [node.left, node.right]
    return len([y for y in years if y in range(low, high + 1)])''',
  [(("root.val < low", "root.val <= low"), "off_by_one"), (("root.val > high", "root.val >= high"), "off_by_one"), (("return museum_years(root.right, low, high)", "return 0"), "misread")],
  ["If a node is too old, on which side can there still be fitting years?", "The order of a search tree lets you skip whole branches.", "If the year is below low, only the right side can fit. If it is above high, only the left side can. Otherwise count the node and look at both sides."],
  [[[1900, 1850, 1950, 1820, None, 1920], 1840, 1920], [[5, 3], 7, 9]], ["1850, 1900 and 1920 fit.", "No year fits."],
  lambda: [[[4], 4, 4], [[4], 5, 5], [[2, 1, 3], 1, 3], [[2, 1, 3], 2, 2], [[2, 1, 3], 3, 9]] + [[bst(random.sample(range(1, 5 * n), n)), *sorted((r(1, 5 * n), r(1, 5 * n)))] for n in (4, 7, 12, 30, 90)] + [[bst(random.sample(range(1, 10**5), 6000)), 20000, 60000]],
  ["1 <= number of nodes <= 10000", "1 <= low <= high <= 100000"], "O(n)", "O(height)", kinds=["tree", None, None])

def shuffled_pair(n, letters):
    a = word(n, letters)
    b = list(a)
    for _ in range(r(0, 3)):
        b.insert(0, b.pop(r(0, n - 1)))
    return [a, "".join(b)]

E("move-to-the-front", "Move a Letter to the Front", "two-pointers", "same-direction", "medium", "Transform One String to Another by Moving Characters to the Front", GFG,
  "A sign shows the text `sign`, but it should show `target`. In one step you may take one letter out of the sign and put it at the very front. Return the smallest number of steps that turns the sign into the target. If it is impossible, return -1.",
  '''
def move_to_the_front(sign, target):
    if Counter(sign) != Counter(target):
        return -1
    # Letters that never move keep their order. They are the end of the target.
    i = len(target) - 1
    for letter in reversed(sign):
        if letter == target[i]:
            i -= 1
    return i + 1''', '''
def move_to_the_front(sign, target):
    if sorted(sign) != sorted(target):
        return -1
    for steps in range(len(target) + 1):
        letters = iter(sign)
        if all(c in letters for c in target[steps:]):
            return steps''',
  [(("    if Counter(sign) != Counter(target):\n        return -1\n", ""), "missed_empty"), ('''
def move_to_the_front(sign, target):
    if Counter(sign) != Counter(target):
        return -1
    return sum(a != b for a, b in zip(sign, target))''', "misread")],
  ["Which letters can stay where they are?", "The letters that never move must appear in the sign in the same order as at the end of the target.", "First check that both texts have the same letters. Then compare from the right: walk back through the sign and match the target from its last letter. Every match is a letter that can stay. All others must move once."],
  [["trace", "crtae"], ["note", "tone"], ["cat", "dog"]], ["Move r and then c to the front.", "Move o and then t to the front.", "The letters are different."],
  lambda: [["a", "a"], ["a", "b"], ["ab", "ba"], ["aab", "aba"], ["abc", "ab"], ["abcd", "dcba"]] + [shuffled_pair(n, "abcd") for n in (4, 6, 9, 14, 30, 90)] + [shuffled_pair(5000, "abcdefgh"), (lambda s: [s, s[::-1]])(word(400, "ab"))],
  ["1 <= len(sign), len(target) <= 10000"], "O(n)", "O(number of different letters)")

E("bead-necklaces", "Strings of Red, Blue and Green Beads", "others", "number-theory", "medium", "Count of Strings with at Least R, B and G Characters", GFG,
  "You thread `n` beads in a row. Each bead is red, blue or green. The row must have at least `red` red beads, at least `blue` blue ones and at least `green` green ones. Return how many different rows are possible.",
  '''
def bead_necklaces(n, red, blue, green):
    rows = 0
    for r in range(red, n - blue - green + 1):
        for b in range(blue, n - r - green + 1):
            # Choose the places of the red beads, then those of the blue ones.
            rows += math.comb(n, r) * math.comb(n - r, b)
    return rows''', '''
def bead_necklaces(n, red, blue, green):
    @cache
    def count(left, r, b, g):
        if left == 0:
            return int(r == b == g == 0)
        return count(left - 1, max(r - 1, 0), b, g) + count(left - 1, r, max(b - 1, 0), g) + count(left - 1, r, b, max(g - 1, 0))
    return count(n, red, blue, green)''',
  [(("n - r - green + 1", "n - r - green"), "off_by_one"), (("math.comb(n - r, b)", "math.comb(n, b)"), "misread")],
  ["If you fix how many beads of each colour there are, how many orders are possible?", "Try every fitting pair of numbers for red and blue. The rest is green.", "For r red and b blue beads, choose r of the n places for red and then b of the n - r other places for blue. Multiply both counts, and add this up over all allowed r and b."],
  [[3, 1, 1, 0], [5, 2, 1, 1]], ["One colour each gives 6 rows, two red and one blue 3 more, one red and two blue 3 more.", "The numbers can be 3-1-1, 2-2-1 or 2-1-2."],
  lambda: [[1, 1, 0, 0], [1, 0, 0, 1], [2, 1, 1, 0], [3, 1, 1, 1], [4, 0, 3, 1], [4, 0, 1, 0], [6, 2, 2, 2], [7, 0, 0, 2], [9, 3, 1, 2], [12, 2, 4, 1], [15, 1, 1, 1], [40, 5, 6, 7]],
  ["1 <= red + blue + green <= n <= 60"], "O(n * n)", "O(1)")

def formula(depth):
    """A random formula with some brackets that are not needed."""
    if depth == 0 or random.random() < .2:
        s = random.choice("ABCDEFGH")
    else:
        s = formula(depth - 1) + random.choice("+-*/") + formula(depth - 1)
        return f"({s})" if random.random() < .6 else s
    return f"({s})" if random.random() < .25 else s

E("tidy-formula", "Tidy the Formula", "stack", "matching-stack", "hard", "Remove Redundant Parentheses", GFG,
  "A formula has capital letters, the signs `+`, `-`, `*`, `/` and brackets. `*` and `/` bind stronger than `+` and `-`, and signs of equal strength are worked out from left to right. Remove every pair of brackets that is not needed. A pair is needed if removing it changes the order of work, except in these two cases, where it can go: after a `+` around a part with only `+` and `-` outside of inner brackets, and after a `*` around a part with only `*` and `/` outside of inner brackets. So `A+(B-C)` becomes `A+B-C`, while `A-(B-C)` stays. Return the short formula.",
  '''
def tidy_formula(text):
    # Each finished part is stored with its weakest sign: 1 for + -, 2 for * /, 3 for a single letter.
    parts, signs = [], []
    strength = {"+": 1, "-": 1, "*": 2, "/": 2}
    def join():
        sign = signs.pop()
        right, weak_right = parts.pop()
        left, weak_left = parts.pop()
        power = strength[sign]
        if weak_left < power:
            left = "(" + left + ")"
        if weak_right < power or weak_right == power and sign in "-/":
            right = "(" + right + ")"
        parts.append((left + sign + right, power))
    for c in text:
        if c.isalpha():
            parts.append((c, 3))
        elif c == "(":
            signs.append(c)
        elif c == ")":
            while signs[-1] != "(":
                join()
            signs.pop()
        else:
            while signs and signs[-1] != "(" and strength[signs[-1]] >= strength[c]:
                join()
            signs.append(c)
    while signs:
        join()
    return parts[0][0]''', '''
def tidy_formula(text):
    def weakest(s):
        depth, found = 0, 3
        for c in s:
            depth += (c == "(") - (c == ")")
            if depth == 0 and c in "+-":
                found = 1
            if depth == 0 and c in "*/":
                found = min(found, 2)
        return found
    changed = True
    while changed:
        changed = False
        for i, c in enumerate(text):
            if c != "(":
                continue
            depth, j = 1, i
            while depth:
                j += 1
                depth += (text[j] == "(") - (text[j] == ")")
            before, after = text[i - 1:i], text[j + 1:j + 2]
            inner = weakest(text[i + 1:j])
            if inner == 1 and (before in ("-", "*", "/") and before or after in ("*", "/") and after):
                continue
            if inner == 2 and before == "/":
                continue
            text = text[:i] + text[i + 1:j] + text[j + 1:]
            changed = True
            break
    return text''',
  [((" or weak_right == power and sign in \"-/\"", ""), "misread"), ('''
def tidy_formula(text):
    return text.replace("(", "").replace(")", "")''', "misread")],
  ["Which two signs around a bracket decide if it is needed?", "Compare the weakest sign inside with the signs directly before and after it.", "Work the formula out as usual with a stack of parts and a stack of signs. For each part remember the weakest sign in it. When you join two parts, add brackets only if a part is weaker than the sign, or equally weak on the right side of a - or /."],
  [["((A+B)*(C))"], ["A-(B-(C*D))"], ["(A*B)+(C/D)"]], ["The outer pair and the pair around C can go.", "The outer brackets change the result, the inner ones do not.", "* and / are done first anyway."],
  lambda: [["A"], ["((A))"], ["A+(B+C)"], ["A/(B*C)"], ["A*(B/C)"], ["(A-B)-C"], ["A-(B+C)*D"], ["(A+B)/(C-D)"]] + [[formula(d)] for d in (2, 2, 3, 3, 4, 4, 5, 5)],
  ["1 <= len(text) <= 10000", "The formula is always correct"], "O(n) steps on the stacks", "O(n)")

E("few-vowels-in-a-row", "Few Vowels in a Row", "dynamic-programming", "state-dp", "medium", "K Vowel Words", GFG,
  "A robot invents words of exactly `n` lower-case letters. A word may never have more than `k` vowels directly next to each other. The vowels are a, e, i, o and u. Return how many different words are possible, modulo 1000000007.",
  '''
def few_vowels_in_a_row(n, k):
    mod = 1000000007
    # ways[v] counts the words that end with exactly v vowels in a row.
    ways = [1] + [0] * k
    for _ in range(n):
        consonant = sum(ways) * 21 % mod
        ways = [consonant] + [count * 5 % mod for count in ways[:-1]]
    return sum(ways) % mod''', '''
def few_vowels_in_a_row(n, k):
    @cache
    def words(left, row):
        if left == 0:
            return 1
        total = 21 * words(left - 1, 0)
        if row < k:
            total += 5 * words(left - 1, row + 1)
        return total
    return words(n, 0) % 1000000007''',
  [(("ways[:-1]", "ways[1:]"), "off_by_one"), (("[1] + [0] * k", "[1] + [0] * (k + 1)"), "off_by_one"), (("sum(ways) * 21", "ways[0] * 21"), "misread")],
  ["What do you have to know about a word before you add one more letter?", "Only the number of vowels at its end matters.", "Keep one count for each number of vowels at the end, from 0 to k. A consonant (21 choices) brings every word back to 0. A vowel (5 choices) moves a word one place up, and words that already have k vowels cannot take one."],
  [[2, 1], [3, 0]], ["26 * 26 = 676 words, minus the 25 with two vowels.", "Only consonants are allowed: 21 * 21 * 21."],
  lambda: [[1, 0], [1, 1], [2, 0], [2, 2], [3, 1], [3, 2], [5, 2], [8, 3], [12, 12], [30, 4], [200, 7], [400, 50]],
  ["1 <= n <= 500", "0 <= k <= n"], "O(n * k)", "O(k)")

E("stars-and-hashes", "Stars and Hashes", "arrays", "one-pass", "easy", "Balance the Stars and Hashes", TEST,
  "A pattern has only the signs `*` and `#`. It is balanced if both appear equally often. Return the number of stars minus the number of hashes: a positive number means that hashes are missing, a negative one that stars are missing, and 0 means balanced.",
  '''
def stars_and_hashes(pattern):
    balance = 0
    for sign in pattern:
        balance += 1 if sign == "*" else -1
    return balance''', '''
def stars_and_hashes(pattern):
    return pattern.count("*") - pattern.count("#")''',
  [(("return balance", "return abs(balance)"), "wrong_return"), (("1 if sign == \"*\" else -1", "-1 if sign == \"*\" else 1"), "misread")],
  ["Can one single number hold the state of the pattern?", "Let a star count +1 and a hash -1.", "Start at 0 and walk through the pattern. Add 1 for each star and subtract 1 for each hash. The number at the end is the answer, with its sign."],
  [["**#*"], ["#*##"]], ["3 stars and 1 hash.", "1 star and 3 hashes."],
  lambda: [[""], ["*"], ["#"], ["*#"], ["##"], ["***"]] + [[word(n, "*#")] for n in (3, 5, 9, 20, 61, 9000)],
  ["0 <= len(pattern) <= 100000"], "O(n)", "O(1)")

E("ring-bus-fare", "Ring Bus Fare", "others", "simulation", "easy", "City Bus Fare on a Ring Route", TEST,
  "A city bus drives in a circle through the stops in `stops`, always in the same direction. After the last stop comes the first one again. `path[i]` is the distance in metres from the stop before stop i to stop i, so `path[0]` is the way from the last stop to the first. A ride costs 5 rupees per 1000 metres. A part of a rupee is rounded up to a full one. Return the fare from stop `start` to stop `goal`. If both are the same stop, the fare is 0.",
  '''
def ring_bus_fare(stops, path, start, goal):
    here, end = stops.index(start), stops.index(goal)
    metres = 0
    while here != end:
        here = (here + 1) % len(stops)
        # path[here] is the way that leads to this stop.
        metres += path[here]
    # Whole numbers only: this rounds up without a float.
    return (metres * 5 + 999) // 1000''', '''
def ring_bus_fare(stops, path, start, goal):
    a, b = stops.index(start), stops.index(goal)
    if b < a:
        b += len(stops)
    metres = sum((path + path)[a + 1:b + 1])
    return -(-metres * 5 // 1000)''',
  [('''
def ring_bus_fare(stops, path, start, goal):
    here, end = stops.index(start), stops.index(goal)
    metres = 0
    while here != end:
        metres += path[here]
        here = (here + 1) % len(stops)
    return (metres * 5 + 999) // 1000''', "off_by_one"), (("(metres * 5 + 999) // 1000", "metres * 5 // 1000"), "wrong_return")],
  ["Which entry of path belongs to the way to the next stop?", "Move from stop to stop, and use the remainder to get from the last stop to the first.", "Find the index of both stops. Step forward with (here + 1) % n and add path at the new stop, until you reach the goal. Then work out 5 rupees per 1000 metres and round up."],
  [[["AB", "CD", "EF", "GH"], [700, 500, 900, 1300], "CD", "GH"], [["AB", "CD", "EF"], [400, 600, 800], "EF", "CD"]], ["900 + 1300 = 2200 metres cost exactly 11 rupees.", "400 + 600 = 1000 metres, past the end of the list."],
  lambda: [[["A", "B"], [100, 100], "A", "A"], [["A", "B"], [100, 200], "A", "B"], [["A", "B"], [100, 201], "A", "B"], [["A", "B"], [201, 100], "B", "A"]] + [(lambda s: [s, [r(1, 40) * 50 for _ in s], random.choice(s), random.choice(s)])([a + b for a in "PQRSTU" for b in "XYZ"][:n]) for n in (3, 4, 5, 8, 8, 12, 18, 18)],
  ["2 <= len(stops) == len(path) <= 100", "All stop names are different"], "O(n)", "O(1)")

E("forbidden-letters", "Forbidden Letters", "hashing", "hash-lookup", "easy", "Remove Characters of B from A", TEST,
  "Jill writes a text, but some letters of her keyboard are broken. Return the `text` without any character that appears in `broken`. The other characters keep their order. Upper and lower case are different characters.",
  '''
def forbidden_letters(text, broken):
    bad = set(broken)
    return "".join(c for c in text if c not in bad)''', '''
def forbidden_letters(text, broken):
    for c in broken:
        text = text.replace(c, "")
    return text''',
  [('''
def forbidden_letters(text, broken):
    return text.replace(broken, "")''', "misread"), ('''
def forbidden_letters(text, broken):
    for c in broken:
        text = text.replace(c, "", 1)
    return text''', "misread")],
  ["For each character of the text, which question do you ask?", "\"Is it broken?\" A set answers that in one step.", "Put the broken characters into a set. Walk through the text and keep every character that is not in the set. Join the kept characters to one text."],
  [["garden gate", "ae"], ["Noon", "n"]], ["Every a and every e is gone.", "The capital N stays."],
  lambda: [["", "a"], ["a", "a"], ["a", ""], ["abcabc", "ca"], ["aaaa", "a"], ["xyz", "abc"]] + [[word(n, "abcdeXY"), word(m, "abXY")] for n, m in ((4, 1), (8, 2), (15, 2), (40, 3), (9000, 3))],
  ["0 <= len(text) <= 100000", "0 <= len(broken) <= 100"], "O(n + m)", "O(m)")

E("fair-cut", "The Fair Cut", "arrays", "prefix-sum", "medium", "Equal Point in a String of Brackets", GFG,
  "`brackets` is a text of `(` and `)`. Cut it at a position from 0 to its length. The cut at position i puts the first i characters on the left side and the rest on the right side. The cut is fair if the number of `(` on the left equals the number of `)` on the right. Return the position of the fair cut. There is always exactly one.",
  '''
def fair_cut(brackets):
    opened, closing = 0, brackets.count(")")
    for i, c in enumerate(brackets):
        if opened == closing:
            return i
        if c == "(":
            opened += 1
        else:
            closing -= 1
    return len(brackets)''', '''
def fair_cut(brackets):
    for i in range(len(brackets) + 1):
        if brackets[:i].count("(") == brackets[i:].count(")"):
            return i''',
  [(("return len(brackets)", "return -1"), "wrong_return"), (("            closing -= 1", "            pass"), "pointer_not_moved")],
  ["What changes in the two counts when the cut moves one place to the right?", "Either the left side gets one more ( or the right side loses one ).", "Count all closing brackets first. Move the cut from the left. For ( add one to the left count, for ) take one from the right count. The difference shrinks by one in every step, so it reaches zero exactly once."],
  [["(()("], ["()))"]], ["One ( on the left, one ) on the right.", "The left side has one (, and one ) is on the right."],
  lambda: [["("], [")"], ["()"], [")("], ["((("], [")))"], ["(())"]] + [[word(n, "()")] for n in (5, 8, 13, 40, 90, 20000)],
  ["1 <= len(brackets) <= 100000"], "O(n)", "O(1)")
