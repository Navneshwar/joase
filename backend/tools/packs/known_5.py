import random

P = []


def E(id, title, topic, method, *, level, leetcode, statement, args, solution, second,
      wrong, hints, shown, whys, more, limits, time, space, **options):
    header = f"def {id.replace('-', '_')}({args}):\n"
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level,
                  leetcode=leetcode, statement=statement, solution=header + solution,
                  second=header + second, wrong=wrong, hints=hints, shown=shown,
                  whys=whys, more=more, limits=limits, time=time, space=space, **options))


def singles(*values):
    return [[value] for value in values]


E("tripled-rolls", "Tripled Rolls", "others", "number-theory", level="easy", leetcode="power-of-three",
  statement="A paper counter starts at one roll and triples its reading at each delivery. Could it ever display the integer `reading`, including before the first delivery? Return a boolean.",
  args="reading", solution="""    if reading < 1:
        return False
    while reading % 3 == 0:
        reading //= 3
    return reading == 1""", second="""    rolls = 1
    while rolls < reading:
        rolls *= 3
    return rolls == reading""",
  wrong=[(("reading < 1", "reading <= 1"), "wrong_start")],
  hints=["What was the reading one delivery earlier?", "Undo a delivery with exact division.", "Divide while the positive reading is divisible by three. Check whether you reach the initial reading."],
  shown=[[243], [45]], whys=["Five deliveries give 243 rolls.", "Working backwards from 45 gives 15 and then 5, where division stops."],
  more=lambda: singles(0, 1, -3, 3, 9, 80, 81, 82, 3**19, 2**31-1, -2**31),
  limits=["-2^31 <= reading <= 2^31 - 1"], time="O(log |reading|) for |reading| > 1", space="O(1)")

E("locker-stickers", "Locker Stickers", "hashing", "counting", level="easy", leetcode="set-mismatch",
  statement="A sheet should contain one sticker for every locker numbered 1 through the length of `stickers`. One number was printed in another number's place. Return [number printed twice, missing number]. The sheet can be in any order.",
  args="stickers", solution="""    seen = set()
    for number in stickers:
        if number in seen:
            repeated = number
        seen.add(number)
    for number in range(1, len(stickers) + 1):
        if number not in seen:
            return [repeated, number]""", second="""    ordered = sorted(stickers)
    repeated = next(a for a, b in zip(ordered, ordered[1:]) if a == b)
    n = len(ordered)
    missing = n * (n + 1) // 2 - sum(ordered) + repeated
    return [repeated, missing]""",
  wrong=[(("return [repeated, number]", "return [number, repeated]"), "wrong_order")],
  hints=["Which number have you already seen?", "Keep a set of printed numbers.", "Record the repeated number on your first pass. Check the locker numbers in order to find the absent sticker."],
  shown=[[[5,2,4,5,1]], [[3,1,3]]], whys=["Locker 5 has two stickers and locker 3 has none.", "The extra 3 took the place of 2."],
  more=lambda: singles([2,2], [1,1], [2,2,1], [2,3,2], [4,3,1,1], [4,4,3,2], [1,3,2,2], [3,2,1,3,4], [2,3,4,5,5], list(range(10000,1,-1))+[9999]),
  limits=["2 <= len(stickers) <= 10000", "Each number is between 1 and len(stickers)."], time="O(n)", space="O(n)")

E("closing-tickets", "Closing Tickets", "others", "number-theory", level="easy", leetcode="nim-game",
  statement="Two clerks take turns closing 1, 2, or 3 open tickets, up to the number left. You move first. Whoever closes the last ticket wins. Given the positive integer `tickets`, return whether you can force a win against a clerk who plays optimally.",
  args="tickets", solution="""    # After giving the other clerk a multiple of four, answer each move with its complement to four.
    return tickets % 4 != 0""", second="""    # Build winning and losing positions until the last three results repeat.
    recent = (False, False, False)
    seen = {}
    closed = 0
    while closed < tickets:
        if recent in seen:
            period = closed - seen[recent]
            remaining = (tickets - closed) % period
            for _ in range(remaining):
                recent = (*recent[1:], not all(recent))
            break
        seen[recent] = closed
        recent = (*recent[1:], not all(recent))
        closed += 1
    return recent[-1]""",
  wrong=[(("tickets % 4", "tickets % 3"), "misread")],
  hints=["What happens with four tickets?", "Look for positions where every move helps the opponent.", "From a multiple of four, the opponent can make the two moves total four. From any other positive number, leave a multiple of four on your first turn."],
  shown=[[14], [20]], whys=["Close two tickets and leave twelve. Each pair of later turns can close four.", "The other clerk can make each pair of turns close four tickets."],
  more=lambda: singles(1,2,3,5,6,7,8,11,12,2**31-4,2**31-1),
  limits=["1 <= tickets <= 2^31 - 1"], time="O(1)", space="O(1)")

E("reversible-price", "Reversible Price", "greedy", "sort-then-pick", level="easy", leetcode="maximum-69-number",
  statement="Every digit on a price tag shows either 6 or 9. You may flip at most one digit, changing it to the other digit. Return the largest integer price you can display from `price`.",
  args="price", solution="""    digits = list(str(price))
    for index, digit in enumerate(digits):
        if digit == '6':
            digits[index] = '9'
            break
    return int(''.join(digits))""", second="""    best = price
    place = 1
    while place <= price:
        digit = price // place % 10
        change = 3 if digit == 6 else -3
        best = max(best, price + change * place)
        place *= 10
    return best""",
  wrong=[(("            break", "            continue"), "misread")],
  hints=["Which digit affects the price most?", "Start at the highest place value.", "Increasing a six gains three times its place value. Flip the first six you find and stop."],
  shown=[[669], [9696]], whys=["Flipping the hundreds digit gives 969.", "The first six is worth hundreds, so the new price is 9996."],
  more=lambda: singles(6,9,66,69,96,99,666,696,996,6666,9966),
  limits=["1 <= price <= 10000", "All digits are 6 or 9."], time="O(d) for d digits", space="O(d)")

E("shared-type-tray", "Shared Type Tray", "hashing", "counting", level="easy", leetcode="find-common-characters",
  statement="A printer lays out each word in `labels` with separate letter tiles. Return a list containing each letter as many times as it occurs in every layout, using the smallest count across layouts. Any order is fine. Return an empty list if no tile is shared.",
  args="labels", solution="""    shared = collections.Counter(labels[0])
    for label in labels[1:]:
        shared &= collections.Counter(label)
    return list(shared.elements())""", second="""    tiles = []
    for letter in 'abcdefghijklmnopqrstuvwxyz':
        copies = min(label.count(letter) for label in labels)
        tiles.extend([letter] * copies)
    return tiles""",
  wrong=[(("list(shared.elements())", "list(shared)"), "wrong_duplicates")],
  hints=["How many copies can the shortest supply support?", "Count letters separately for each layout.", "Intersect the counts using the smaller count for each letter. Expand the final counts into tiles."],
  shown=[[["spool","loops","pool"]], [["ink","wax"]]], whys=["Every layout has two o tiles, one p and one l.", "The two layouts share no letter."],
  more=lambda: singles(["z"],["tattoo"],["aaa","aaaa"],["ab","ba"],["x","xx","y"],["aaa","a","aa"],["fog","frog"],["ax","xb","cx"],["paper","pepper","per"],["a"*100]*5),
  limits=["1 <= len(labels) <= 100", "Each word contains 1 to 100 lowercase English letters."], time="O(total letters)", space="O(number of words + alphabet size), excluding output", compare="return_unordered")

E("folded-bunting", "Folded Bunting", "arrays", "one-pass", level="easy", leetcode="determine-if-string-halves-are-alike",
  statement="A strip of bunting spells the even-length text `strip`. Fold it exactly in half. Return whether both halves contain the same number of vowels. Count each occurrence of a, e, i, o or u in either case.",
  args="strip", solution="""    balance = 0
    middle = len(strip) // 2
    for index, letter in enumerate(strip):
        if letter.lower() in 'aeiou':
            balance += 1 if index < middle else -1
    return balance == 0""", second="""    left = strip[:len(strip)//2].lower()
    right = strip[len(strip)//2:].lower()
    return sum(left.count(v) for v in 'aeiou') == sum(right.count(v) for v in 'aeiou')""",
  wrong=[(("letter.lower()", "letter"), "misread")],
  hints=["How does each vowel affect the difference?", "Maintain a balance between halves.", "Add one for a vowel before the fold. Subtract one for a vowel after it and check the final balance."],
  shown=[["MIntPlUm"], ["AEzz"]], whys=["Mint and plum each have one vowel.", "Both vowels occur before the fold."],
  more=lambda: singles("Yy","Az","bU","Io","aAAa","steamY","YYyy","paperS","eBBE","AB"*250+"bc"*250),
  limits=["2 <= len(strip) <= 1000, even", "Only English letters appear."], time="O(n)", space="O(1)")

E("portion-slip", "Portion Slip", "hashing", "hash-lookup", level="medium", leetcode="fraction-to-recurring-decimal",
  statement="A scale divides the signed integer reading `amount` by the nonzero signed integer `shares`. Print the exact quotient as a string. Use a minus sign only for a negative result. Omit the decimal point for whole numbers and stop as soon as a decimal terminates. Otherwise put the shortest repeating block in parentheses starting at the first repeating position. Keep any needed zeros.",
  args="amount, shares", solution="""    sign = '-' if amount * shares < 0 else ''
    denominator = abs(shares)
    whole, remainder = divmod(abs(amount), denominator)
    prefix = sign + str(whole)
    if remainder == 0:
        return prefix
    digits = []
    positions = {}
    while remainder and remainder not in positions:
        # Equal remainders produce the same future digits.
        positions[remainder] = len(digits)
        digit, remainder = divmod(remainder * 10, denominator)
        digits.append(str(digit))
    if remainder:
        digits.insert(positions[remainder], '(')
        digits.append(')')
    return prefix + '.' + ''.join(digits)""", second="""    divisor = abs(shares)
    integer, rem = divmod(abs(amount), divisor)
    result = ('-' if amount * shares < 0 else '') + str(integer)
    if not rem:
        return result
    result += '.'
    reduced = divisor // gcd(abs(amount), divisor)
    # Each decimal place cancels one factor of ten from the denominator.
    while gcd(reduced, 10) > 1:
        reduced //= gcd(reduced, 10)
        digit, rem = divmod(10 * rem, divisor)
        result += str(digit)
    if not rem:
        return result
    start = rem
    digits = []
    while True:
        digit, rem = divmod(10 * rem, divisor)
        digits.append(str(digit))
        if rem == start:
            return result + '(' + ''.join(digits) + ')'""",
  wrong=[(("positions[remainder], '('", "0, '('"), "wrong_start")],
  hints=["What information determines the next digit?", "Save each remainder's position during long division.", "Stop at zero for a terminating decimal. If a remainder returns, enclose the digits from its first position onward."],
  shown=[[-17,12],[13,8]], whys=["The quotient starts with -1.41 and then repeats 6 forever.", "Thirteen eighths is exactly 1.625."],
  more=lambda: [[0,-31],[8,-4],[-28,-4],[2,27],[7,22],[19,15],[1,81],[1,-2000],[-2**31,-1],[31,125],[7,9973]],
  limits=["-2^31 <= amount, shares <= 2^31 - 1", "shares != 0", "The answer has fewer than 10000 characters."], time="O(output length)", space="O(output length)")

E("engraver-key-bands", "Engraver Key Bands", "hashing", "hash-lookup", level="easy", leetcode="keyboard-row",
  statement="An engraver keeps letter keys in three bands labeled qwertyuiop, asdfghjkl, and zxcvbnm. From `names`, return the entries that use just one band each. Ignore case when checking keys. Keep the original spelling, order, and duplicates. Return an empty list if none qualify.",
  args="names", solution="""    band = {}
    for index, keys in enumerate(('qwertyuiop', 'asdfghjkl', 'zxcvbnm')):
        for key in keys:
            band[key] = index
    result = []
    for name in names:
        first = band[name[0].lower()]
        if all(band[key.lower()] == first for key in name):
            result.append(name)
    return result""", second="""    bands = [set(row) for row in ('qwertyuiop', 'asdfghjkl', 'zxcvbnm')]
    return [name for name in names if any(set(name.lower()) <= row for row in bands)]""",
  wrong=[(("result.append(name)", "result.append(name.lower())"), "wrong_return")],
  hints=["Which band must contain the whole name?", "Map each lowercase key to its band.", "Look up the band for the first letter. Keep the name when every letter uses that band."],
  shown=[[["Pepper","Sash","Mint"]],[["Box","Moss"]]], whys=["Pepper stays on the first band and Sash stays on the second.", "Both names cross bands."],
  more=lambda: singles(["Z"],["Mm","mM"],["abc"],["ZIP","zip"],["zzz","zzz"],["FALL","FALL","oak"],["up","ox","ax"],["pQ","qP"],["V"*100],["y","H","b"]),
  limits=["1 <= len(names) <= 20", "Each name contains 1 to 100 English letters."], time="O(total letters)", space="O(1) excluding output")

E("fabric-swatch-run", "Fabric Swatch Run", "sliding-window", "stretching-window", level="medium", leetcode="length-of-longest-subarray-with-at-most-k-frequency",
  statement="An uncut strip holds fabric swatches in the order given by `colors`. Return the greatest number of consecutive swatches you can display with each color appearing at most `cap` times. Equal-length displays give the same answer.",
  args="colors, cap", solution="""    counts = collections.Counter()
    left = best = 0
    for right, color in enumerate(colors):
        counts[color] += 1
        # Only the newly added color can exceed the cap.
        while counts[color] > cap:
            counts[colors[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
    return best""", second="""    best = 0
    for start in range(len(colors)):
        counts = {}
        for end in range(start, len(colors)):
            color = colors[end]
            counts[color] = counts.get(color, 0) + 1
            if counts[color] > cap:
                break
            best = max(best, end - start + 1)
    return best""",
  wrong=[(("while counts[color] > cap:", "if counts[color] > cap:"), "wrong_loop")],
  hints=["Which count changes when the display grows?", "Slide the start forward until the display fits.", "Count the new rightmost swatch. Remove swatches from the left until its color fits, then measure the display."],
  shown=[[[8,4,4,4,2,3],2],[[7,5,7,5],1]], whys=["The last four swatches use 4 twice and each other color once.", "Every three adjacent swatches repeat a color."],
  more=lambda: [[[1],1],[[5]*8,3],[[1,2,3],9],[[8,4,4,2,3,1],1],[[9,8,7,7,1,2,3],1],[[2,2,1,1,2],2],[[10**9]*3,1],[[3,2,1,3,2,1],2],[[random.randint(1,8) for _ in range(130)],3],[list(range(1,15001)),1]],
  limits=["1 <= len(colors), cap <= 100000", "1 <= color <= 10^9"], time="O(n)", space="O(distinct colors)")

E("dispatch-code-count", "Dispatch Code Count", "others", "text-matching", level="easy", leetcode="counting-words-with-a-given-prefix",
  statement="A dispatcher files each entry in `codes` that begins with the full text `prefix`. Return the number filed. Count duplicate entries separately. An exact match qualifies and zero is possible.",
  args="codes, prefix", solution="""    return sum(code.startswith(prefix) for code in codes)""", second="""    ordered = sorted(codes)
    start = bisect.bisect_left(ordered, prefix)
    end = bisect.bisect_left(ordered, prefix + '{')
    return end - start""",
  wrong=[(("code.startswith(prefix)", "prefix in code"), "misread")],
  hints=["Where must the matching letters begin?", "Check the beginning of each code.", "Test one entry at a time against the full prefix. Add one for each match, even when another entry has the same spelling."],
  shown=[[["reed","red","greed","reed"],"ree"],[["nest","net"],"net"]], whys=["Both copies of reed begin with ree.", "Only net begins with the complete prefix."],
  more=lambda: [[["a"],"b"],[["a"],"a"],[["ab"],"abc"],[["x","xx","xxx"],"x"],[["abx","xab"],"ab"],[["b","ba","bab"],"ba"],[["zz","z","zzz"],"zz"],[["ebb"]*12,"e"],[["ax","bx","cx"],"x"],[["a"*100],"a"*100]],
  limits=["1 <= len(codes) <= 100", "Each code and prefix contains 1 to 100 lowercase English letters."], time="O(number of codes × prefix length)", space="O(1)")

E("tarped-floor-route", "Tarped Floor Route", "graphs", "breadth-first-search", level="hard", leetcode="shortest-path-in-a-grid-with-obstacles-elimination",
  statement="A porter starts at the top left of the rectangular `floor` and needs to reach the bottom right. Both corners are clear. Each move goes one square horizontally or vertically within the floor. Clear squares are 0. A 1 is a covered square that must be uncovered to enter. The porter can uncover at most `allowance` squares. Return the fewest moves, 0 if already there, or -1 if no route fits.",
  args="floor, allowance", solution="""    rows, cols = len(floor), len(floor[0])
    best = [[-1] * cols for _ in floor]
    best[0][0] = allowance
    queue = collections.deque([(0, 0, allowance, 0)])
    while queue:
        row, col, left, steps = queue.popleft()
        if (row, col) == (rows - 1, cols - 1):
            return steps
        for dr, dc in ((1,0), (-1,0), (0,1), (0,-1)):
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                remaining = left - floor[nr][nc]
                # Earlier arrivals with at least this allowance cover all our options.
                if remaining > best[nr][nc]:
                    best[nr][nc] = remaining
                    queue.append((nr, nc, remaining, steps + 1))
    return -1""", second="""    rows, cols = len(floor), len(floor[0])
    # For each distance, keep the lowest cost of a walk to each square.
    costs = {(0, 0): 0}
    for steps in range(rows * cols):
        if (rows - 1, cols - 1) in costs:
            return steps
        following = {}
        for (row, col), cost in costs.items():
            for nr, nc in ((row+1,col),(row-1,col),(row,col+1),(row,col-1)):
                if 0 <= nr < rows and 0 <= nc < cols:
                    total = cost + floor[nr][nc]
                    if total <= allowance:
                        following[nr,nc] = min(total, following.get((nr,nc), allowance+1))
        costs = following
    return -1""",
  wrong=[(("remaining > best[nr][nc]", "remaining >= 0 and best[nr][nc] == -1"), "wrong_structure")],
  hints=["Can two visits to one square leave different options?", "Search by distance and track the remaining allowance.", "Queue a visit when it improves the best allowance seen at that square. The first destination removed from the queue has minimum distance."],
  shown=[[[[0,1,1,0]],1],[[[0,1],[1,0]],1]], whys=["The only route needs two covers lifted.", "Either route takes two moves and lifts one cover."],
  more=lambda: [[[[0]],1],[[[0,0]],1],[[[0],[1],[0]],1],[[[0,1,1,0]],2],[[[0,0,1],[1,0,0]],1],[[[0,0,0],[1,1,0],[0,1,0]],1],[[[0,0,0],[1,0,1],[1,1,1],[1,1,0]],1],[[[0,0,0],[1,0,1],[1,1,0]],1],[[[0,1,0,1,0],[0,0,0,1,0]],1],[[[0]*10 for _ in range(10)],100],[[[0,1,0,0,0],[0,1,0,1,0],[0,0,0,1,0],[1,1,1,1,0],[0,0,0,0,0],[0,1,1,1,1],[0,1,1,1,1],[0,1,0,0,0]],1],[[[0,0,0,1,1],[1,0,0,1,1],[1,1,0,1,0]],1]],
  limits=["1 <= rows, cols <= 40", "1 <= allowance <= rows × cols", "Every square is 0 or 1."], time="O(rows × cols × allowance)", space="O(rows × cols × allowance)")

E("station-dial-gap", "Station Dial Gap", "others", "simulation", level="medium", leetcode="angle-between-hands-of-a-clock",
  statement="At a station, a dial has a short pointer that makes one full turn in twelve hours and a long pointer that makes one per hour. Both start at the top at noon and move clockwise continuously. At exactly `hour` and `minute` on a twelve-hour clock, return the smaller angle between them in degrees, from 0 to 180 inclusive. Half degrees are exact.",
  args="hour, minute", solution="""    short = (hour % 12) * 30 + minute / 2
    long = minute * 6
    gap = abs(short - long)
    return min(gap, 360 - gap)""", second="""    # Count half-degree ticks clockwise from the minute hand to the hour hand.
    ticks = (hour * 60 - 11 * minute) % 720
    if ticks > 360:
        ticks = 720 - ticks
    return ticks / 2""",
  wrong=[(("+ minute / 2", "+ 0"), "misread")],
  hints=["How far does each pointer move in a minute?", "Convert both positions to degrees from the top.", "The short pointer gains half a degree per minute. Measure the gap and take the shorter of the two arcs."],
  shown=[[8,20],[11,59]], whys=["The pointers sit at 250 and 120 degrees, leaving 130 degrees.", "The pointers are 5.5 degrees apart just before twelve."],
  more=lambda: [[12,0],[6,0],[1,0],[9,0],[12,1],[12,59],[1,58],[4,17],[10,49],[7,37]],
  limits=["1 <= hour <= 12", "0 <= minute <= 59"], time="O(1)", space="O(1)")

E("twin-leaf-sweepers", "Twin Leaf Sweepers", "dynamic-programming", "grid-dp", level="hard", leetcode="cherry-pickup-ii",
  statement="Two sweepers start in the leftmost and rightmost squares of the top row of `yard`. Each square holds the indicated number of leaves. On every turn both sweepers move down one row, staying in their column or shifting one column left or right within the yard. They collect all leaves where they stand, including on the first and last rows. If they share a square, count its leaves once. They may cross. Return the largest total by the time both reach the bottom.",
  args="yard", solution="""    cols = len(yard[0])
    scores = {(0, cols - 1): yard[0][0] + yard[0][-1]}
    for row in yard[1:]:
        following = {}
        for (first, second), score in scores.items():
            for a in range(max(0, first-1), min(cols, first+2)):
                for b in range(max(0, second-1), min(cols, second+2)):
                    gain = row[a] + (row[b] if a != b else 0)
                    # Only the best history for a pair of columns matters.
                    following[a,b] = max(following.get((a,b), 0), score + gain)
        scores = following
    return max(scores.values())""", second="""    cols = len(yard[0])
    # Enumerate complete paths for the first sweeper. Optimize the other path independently.
    def pair_with(path):
        scores = {cols - 1: yard[0][-1]}
        for row, occupied in zip(yard[1:], path[1:]):
            following = {}
            for col, score in scores.items():
                for dest in range(max(0, col-1), min(cols, col+2)):
                    gain = 0 if dest == occupied else row[dest]
                    following[dest] = max(following.get(dest, 0), score + gain)
            scores = following
        return sum(row[col] for row, col in zip(yard, path)) + max(scores.values())
    def visit(path):
        if len(path) == len(yard):
            return pair_with(path)
        col = path[-1]
        return max(visit(path + [dest]) for dest in range(max(0, col-1), min(cols, col+2)))
    return visit([0])""",
  wrong=[(("row[b] if a != b else 0", "row[b]"), "wrong_duplicates")],
  hints=["What must you know about both sweepers before the next turn?", "Track the best total for each pair of columns.", "Try every legal pair of moves from each reachable pair. Add the leaves in the landing squares and keep the best total for each new pair."],
  shown=[[[[4,0,2],[0,9,0]]],[[[2,8],[1,4],[7,3]]]], whys=["The corners give six leaves and the middle adds nine once.", "By staying in separate columns they collect all 25 leaves."],
  more=lambda: singles([[0,0],[0,0]], [[1,2],[4,5]], [[0,100,0],[0,1,0]], [[3,0,0,3],[0,9,8,0]], [[8,1],[0,7],[6,0],[3,3]], [[1,0,2],[2,9,1],[9,1,9]], [[0]*6,[0,2,9,9,2,0]], [[2]*3 for _ in range(5)], [[random.randint(0,20) for _ in range(5)] for _ in range(6)], [[random.randint(0,100) for _ in range(48)] for _ in range(16)]),
  limits=["2 <= rows, cols <= 70", "0 <= leaves in a square <= 100"], time="O(rows × cols²)", space="O(cols²)")

E("plaque-fragments", "Plaque Fragments", "others", "text-matching", level="easy", leetcode="number-of-strings-that-appear-as-substrings-in-word",
  statement="A sign maker checks `fragments` against one unbroken `inscription`. Count how many list entries occur as consecutive letters anywhere in the inscription. Count a matching entry once even if it occurs several times. Count duplicate list entries separately. Return zero when none occur.",
  args="fragments, inscription", solution="""    return sum(fragment in inscription for fragment in fragments)""", second="""    found = 0
    for fragment in fragments:
        for start in range(len(inscription) - len(fragment) + 1):
            if inscription[start:start + len(fragment)] == fragment:
                found += 1
                break
    return found""",
  wrong=[(("for fragment in fragments", "for fragment in set(fragments)"), "wrong_duplicates")],
  hints=["Are you counting list entries or locations?", "Use one membership check per fragment.", "Search for the entire fragment in the inscription. Add one on success and move to the next list entry."],
  shown=[[["elm","lm","el","elm"],"helms"],[["oak","ko"],"acorn"]], whys=["All four entries occur in helms, including both copies of elm.", "Neither fragment occurs in acorn."],
  more=lambda: [[["a"],"a"],[["z"],"a"],[["aaa","aa","a"],"aaaa"],[["abc"],"ab"],[["ace","ce"],"abcde"],[["z","az"],"az"],[["aba","bab"],"ababa"],[["ee"]*10,"e"],[["kit","it","t"],"kit"],[["a"*100,"a"*99],"a"*100]],
  limits=["1 <= len(fragments) <= 100", "All strings contain 1 to 100 lowercase English letters."], time="O(number of fragments × inscription length × longest fragment length) worst case", space="O(1)")

def job_chain(size):
    # Encode job names in lowercase letters only.
    names = ['job' + chr(97+i//26) + chr(97+i%26) for i in range(size)]
    return [names[::-1], [[name] for name in names[:-1]][::-1] + [['pin']], ['pin']]


E("print-shop-jobs", "Print Shop Jobs", "graphs", "topological-sort", level="medium", leetcode="find-all-possible-recipes-from-given-supplies",
  statement="A print shop lists its `jobs`. To finish job i it needs every item in `needs[i]`. The `stock` list names items already available in unlimited amounts. Finishing a job makes its name available as an unlimited item for other jobs. Dependencies can form cycles and some items may be unavailable. Return the names of all jobs you can finish in any order, or an empty list if none can be finished.",
  args="jobs, needs, stock", solution="""    waiting = collections.defaultdict(list)
    remaining = {}
    for job, items in zip(jobs, needs):
        remaining[job] = len(items)
        for item in items:
            waiting[item].append(job)
    ready = collections.deque(stock)
    finished = []
    while ready:
        item = ready.popleft()
        for job in waiting[item]:
            remaining[job] -= 1
            if remaining[job] == 0:
                finished.append(job)
                ready.append(job)
    return finished""", second="""    available = set(stock)
    while True:
        before = len(available)
        for job, items in zip(jobs, needs):
            if all(item in available for item in items):
                available.add(job)
        if len(available) == before:
            return [job for job in jobs if job in available]""",
  wrong=[(("remaining[job] == 0", "remaining[job] <= 1"), "misread")],
  hints=["Which jobs become closer to completion when a new item appears?", "Index jobs by the items they need.", "Process available items in a queue. Decrease the missing count for each waiting job and queue its name when the count reaches zero."],
  shown=[[["poster","proof","card"],[["proof","ink"],["scan"],["foil"]],["scan","ink"]],[["cover","panel"],[["panel"],["cover"]],["ink"]]],
  whys=["The scan allows a proof, which combines with ink for a poster. The foil is missing.", "Each job needs the other to finish first."],
  more=lambda: [job_chain(n) for n in (1,2,4,8,16,100)] + [[["tag"],[["pin","clip"]],["pin"]],[["mat"],[["mat"]],["pin"]],[["tag","pad"],[["pin"],["pin"]],["pin"]],[["mat","tag","box"],[["tag"],["mat"],["pin"]],["pin"]],[["lid"],[["pin","mat"]],["pin","mat"]]],
  limits=["1 <= len(jobs) == len(needs) <= 100", "1 <= len(stock), len(needs[i]) <= 100", "Names contain 1 to 10 lowercase English letters. Job and stock names are all distinct. Each job's requirements are distinct."], time="O(jobs + requirements + stock)", space="O(jobs + requirements + stock)", compare="return_unordered")

E("two-bin-log", "Two Bin Log", "arrays", "one-pass", level="easy", leetcode="check-if-all-as-appears-before-all-bs",
  statement="A sorter logs each parcel as a lowercase a or b in `log`. Return whether every a occurs before every b. A log containing only one kind of parcel qualifies.",
  args="log", solution="""    seen_b = False
    for parcel in log:
        if parcel == 'b':
            seen_b = True
        elif seen_b:
            return False
    return True""", second="""    return log == ''.join(sorted(log))""",
  wrong=[(("return True", "return seen_b"), "misread")],
  hints=["What letter makes a later a invalid?", "Remember whether a b has appeared.", "Scan from the start. Seeing an a after a b proves the order is wrong, and reaching the end proves it is valid."],
  shown=[["aaabbbbb"],["bbbaab"]], whys=["All three a entries precede the b entries.", "An a appears after the opening b entries."],
  more=lambda: singles("a","b","aa","ab","ba","bb","baa","aaba","babab","a"*99+"b","b"*99+"a"),
  limits=["1 <= len(log) <= 100", "Only a and b appear."], time="O(n)", space="O(1)")

E("market-stall-pair", "Market Stall Pair", "arrays", "one-pass", level="medium", leetcode="best-sightseeing-pair",
  statement="Market stalls stand one pace apart in a line. A visit to two different stalls earns their two ratings minus the distance walked between them. Given `ratings` in line order, return the highest possible score. For positions i < j, the distance is j - i. Ties give the same score.",
  args="ratings", solution="""    best_left = ratings[0]
    answer = ratings[0] + ratings[1] - 1
    for right in range(1, len(ratings)):
        # Separate the score into a left contribution and a right contribution.
        answer = max(answer, best_left + ratings[right] - right)
        best_left = max(best_left, ratings[right] + right)
    return answer""", second="""    return max(ratings[i] + ratings[j] - (j-i)
               for j in range(1, len(ratings)) for i in range(j))""",
  wrong=[(("ratings[right] + right", "ratings[right] - right"), "misread")],
  hints=["When the right stall is fixed, which part depends on the left stall?", "Keep the largest earlier rating plus its index.", "Combine that saved contribution with the current rating minus its index. Update the saved contribution after scoring so the stalls are distinct."],
  shown=[[[3,9,1,8]],[[7,2]]], whys=["The stalls rated 9 and 8 are two paces apart, for a score of 15.", "The only pair earns 7 + 2 - 1 = 8."],
  more=lambda: singles([1,1],[100,100],[4,4,4],[1,2,3,4],[9,7,5,3],[10,1,1,10],[1,9,9,1],[2,1,1,1,8,7],[random.randint(1,100) for _ in range(80)],[i%11+1 for i in range(28000)]),
  limits=["2 <= len(ratings) <= 50000", "1 <= rating <= 100"], time="O(n)", space="O(1)")

