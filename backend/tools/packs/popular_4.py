"""Well-known LeetCode questions, fourth part. See popular_1.py for how these packs work."""
import random
from placement_1 import bst, ints, word
from popular_1 import N1, T, grid, pack, tree, words
r = random.randint
P, E = pack()

E("find-the-difference", "extra-letter-stamp", "The Extra Letter", "hashing", "counting",
  "`after` has the same letters as `before`, in a new order, plus one more letter. Return the letter that was added.",
  '''
def f(before, after):
    code = 0
    # Equal letters cancel each other with XOR.
    for letter in before + after:
        code ^= ord(letter)
    return chr(code)''', '''
def f(before, after):
    return next(iter((Counter(after) - Counter(before)).keys()))''',
  ['''
def f(before, after):
    return next(c for c in after if c not in before) if set(after) - set(before) else after[-1]'''],
  ["Is it enough to look for a letter that is not in the first text?", "No, the new letter can be one that was there already. Compare the counts.", "Count the letters of both texts. One letter has a larger count in the second. Another way: XOR all character codes, then all pairs cancel and the new letter is left."],
  [["plum", "mulpe"], ["aab", "abaa"]], ["e is new.", "There is one more a."],
  lambda: [["", "x"], ["a", "aa"], ["ab", "cba"], ["abc", "bcab"]] + [(lambda s, c: [s, "".join(random.sample(s + c, len(s) + 1))])(word(n, "abcdef"), random.choice("abcdefg")) for n in (4, 7, 12, 30, 90, 1000)],
  ["0 <= len(before) <= 1000, only lower-case letters"], "O(n)", "O(1)")

def score_sheet(n):
    out, size = [], 0
    for _ in range(n):
        o = random.choice(["n"] * 3 + ["+"] * (size > 1) + ["D"] * (size > 0) + ["C"] * (size > 0))
        out.append(str(r(-20, 20)) if o == "n" else o)
        size += -1 if o == "C" else 1
    return [out]

E("baseball-game", "messy-score-sheet", "The Messy Score Sheet", "stack", "matching-stack",
  "A score sheet has one entry per line, given as texts. A number is a new score. `+` is a new score, the sum of the last two scores. `D` is a new score, twice the last one. `C` crosses out the last score. Every entry refers to the scores that are still valid. Return the sum of all valid scores at the end.",
  '''
def f(sheet):
    scores = []
    for entry in sheet:
        if entry == "+":
            scores.append(scores[-1] + scores[-2])
        elif entry == "D":
            scores.append(2 * scores[-1])
        elif entry == "C":
            scores.pop()
        else:
            scores.append(int(entry))
    return sum(scores)''', '''
def f(sheet):
    def go(entries, scores):
        for entry in entries:
            *rest, last = scores if scores else (0,)
            match entry:
                case "C": scores = tuple(rest)
                case "D": scores = (*scores, last * 2)
                case "+": scores = (*scores, last + rest[-1])
                case _: scores = (*scores, int(entry))
        return scores
    return sum(go(sheet, ()))''',
  [(("            scores.pop()", "            pass"), "misread"), (("2 * scores[-1]", "2 * sum(scores)"), "misread")],
  ["Which scores do you need for the next entry?", "Only the last one or two. A stack keeps them on top.", "Put every new score on a stack. + and D look at the top of the stack, and C removes the top. At the end add everything up."],
  [[["6", "4", "+", "C", "D"]], [["-3", "C"]]], ["6 and 4 are valid, 10 is crossed out, and D adds 8.", "Nothing is left."],
  lambda: [[["1"]], [["1", "D"]], [["1", "2", "+"]], [["5", "C", "7"]], [["5", "D", "D", "+"]]] + [score_sheet(n) for n in (6, 9, 15, 40, 90, 1000)],
  ["1 <= len(sheet) <= 1000", "Every entry is possible when it comes"], "O(n)", "O(n)")

def mails(n):
    return [[random.choice([word(2, "ab"), "a.b", "ab+x", "a.b+y.z", "b.a+" + word(2, "ab")]) + "@" + random.choice(["x.com", "x.y.com", "y+z.com"]) for _ in range(n)]]

E("unique-email-addresses", "real-mailboxes-count", "How Many Real Mailboxes?", "hashing", "hash-lookup",
  "An address has a name, an `@` and a domain. In the name, dots do not count, and everything from the first `+` on is ignored. In the domain nothing changes. So `an.na+news@shop.com` arrives at `anna@shop.com`. Return the number of different mailboxes that get a mail if you write to every address in `addresses`.",
  '''
def f(addresses):
    mailboxes = set()
    for address in addresses:
        name, domain = address.split("@")
        name = name.split("+")[0].replace(".", "")
        mailboxes.add((name, domain))
    return len(mailboxes)''', '''
def f(addresses):
    seen = []
    for address in addresses:
        box, ignore, inside = "", False, True
        for c in address:
            if c == "@":
                inside, ignore = False, False
            elif inside and c == "+":
                ignore = True
            if not ignore and not (inside and c == "."):
                box += c
        if box not in seen:
            seen.append(box)
    return len(seen)''',
  ['''
def f(addresses):
    return len({a.replace(".", "") for a in addresses})''', (('name.split("+")[0].replace(".", "")', 'name.replace(".", "")'), "misread")],
  ["To which part do the rules apply?", "Only to the name before the @.", "Split at the @. Cut the name at the first + and remove its dots. Put name and domain into a set and count the entries."],
  [[["a.nna@shop.com", "anna+x@shop.com", "anna@sh.op.com"]], [["b@c.de", "b.b@c.de"]]], ["The first two are the same mailbox. The domain sh.op.com is a different one.", "b and bb are different."],
  lambda: [[["a@b.com"]], [["a@b.com", "a@b.com"]], [["a@b.c.com", "a@bc.com"]], [["a+b@c.com", "a+c@c.com", "a@c.com"]]] + [mails(n) for n in (3, 5, 8, 15, 40, 100)],
  ["1 <= len(addresses) <= 100", "Exactly one @ in each address"], "O(total length)", "O(total length)")

E("partition-array-according-to-given-pivot", "smaller-equal-larger-queue", "Smaller, Equal, Larger", "two-pointers", "same-direction",
  "Arrange `numbers` anew: first all numbers smaller than `pivot`, then all equal to it, then all larger ones. Inside each group the numbers keep their old order. Return the new list.",
  '''
def f(numbers, pivot):
    smaller, equal, larger = [], [], []
    for number in numbers:
        if number < pivot:
            smaller.append(number)
        elif number == pivot:
            equal.append(number)
        else:
            larger.append(number)
    return smaller + equal + larger''', '''
def f(numbers, pivot):
    # Python's sort keeps the order of equal keys.
    return sorted(numbers, key=lambda n: (n > pivot) - (n < pivot))''',
  ['''
def f(numbers, pivot):
    return sorted(numbers)''', (("smaller + equal + larger", "smaller + larger + equal"), "wrong_order")],
  ["Do you have to sort the numbers?", "No, only put them into three groups.", "Walk through the list once and add every number to one of three lists. Join the lists at the end."],
  [[[9, 4, 7, 2, 7, 11, 1], 7], [[5, 3], 3]], ["4, 2, 1 are smaller, then come both 7s, then 9 and 11.", "Nothing is smaller than 3."],
  lambda: [[[1], 1], [[2, 1], 1], [[2, 1], 2], [[3, 3, 3], 3]] + [(lambda a: [a, random.choice(a)])(ints(n, -m, m)) for n, m in ((4, 3), (7, 5), (12, 8), (30, 10), (90, 50), (9000, 10**6))],
  ["1 <= len(numbers) <= 100000", "pivot is one of the numbers"], "O(n)", "O(n)")

E("remove-all-occurrences-of-a-substring", "cut-out-the-stamp", "Cut Out the Word", "stack", "matching-stack",
  "As long as `part` appears in `text`, remove its leftmost appearance. The rest moves together, so new ones can appear. Return the text that is left.",
  '''
def f(text, part):
    stack = []
    for letter in text:
        stack.append(letter)
        # A part can only be complete with the newest letter.
        if letter == part[-1] and "".join(stack[-len(part):]) == part:
            del stack[-len(part):]
    return "".join(stack)''', '''
def f(text, part):
    while part in text:
        text = text.replace(part, "", 1)
    return text''',
  ['''
def f(text, part):
    return text.replace(part, "")'''],
  ["Is one pass with replace enough?", "No. After a removal, a new copy can form from both sides.", "Repeat the removal until the part is gone. Or build the result letter by letter on a stack and remove the part whenever it stands at the end."],
  [["xaabcbcy", "abc"], ["ttt", "tt"]], ["Remove abc, then the new abc: xy.", "One t is left."],
  lambda: [["a", "a"], ["a", "b"], ["aabb", "ab"], ["ababab", "aba"], ["abcabc", "abc"]] + [[word(n, "ab"), word(m, "ab")] for n, m in ((6, 2), (10, 2), (20, 3), (50, 3), (90, 2), (1000, 2))],
  ["1 <= len(text), len(part) <= 1000"], "O(n * len(part))", "O(n)")

E("left-and-right-sum-differences", "seesaw-differences", "The Seesaw Differences", "arrays", "prefix-sum",
  "For each place in the list, add up everything to its left and everything to its right. The number at the place itself does not count. Return the list of the differences between both sums, always as a number that is not negative.",
  '''
def f(weights):
    left, right = 0, sum(weights)
    result = []
    for weight in weights:
        right -= weight
        result.append(abs(left - right))
        # Only now does this weight belong to the left side.
        left += weight
    return result''', '''
def f(weights):
    return [abs(sum(weights[:i]) - sum(weights[i + 1:])) for i in range(len(weights))]''',
  [(("abs(left - right)", "left - right"), "misread"), (("        right -= weight\n", ""), "off_by_one")],
  ["What changes in the two sums from one place to the next?", "One number leaves the right sum, and later one joins the left sum.", "Start with left 0 and right the total. At each place first subtract the number from right, note the difference, then add the number to left."],
  [[[6, 2, 9, 4]], [[5]]], ["For the first place 0 and 15, for the second 6 and 13.", "Both sides are empty."],
  lambda: [[[1, 1]], [[1, 2, 3]], [[0, 0, 7]], [[9, 1, 1, 9]]] + [[ints(n, 1, 50)] for n in (4, 7, 12, 40, 90)] + [[ints(9000, 1, 10**5)]],
  ["1 <= len(weights) <= 10000", "0 <= weights[i] <= 100000"], "O(n)", "O(n)")

E("largest-number-at-least-twice-of-others", "clear-winner-votes", "The Clear Winner", "arrays", "one-pass",
  "`votes[i]` is the number of votes for player i, and there is only one largest number. This player is a clear winner if their number is at least twice as large as every other number. Return the index of the clear winner, or -1 if there is none.",
  '''
def f(votes):
    winner = votes.index(max(votes))
    # Compare with everybody except the winner.
    if all(votes[winner] >= 2 * vote for i, vote in enumerate(votes) if i != winner):
        return winner
    return -1''', '''
def f(votes):
    *_, second, first = sorted(votes)
    return votes.index(first) if first >= 2 * second else -1''',
  [((" if i != winner", ""), "misread"), ((">= 2 * vote", "> 2 * vote"), "off_by_one"), (("        return winner", "        return votes[winner]"), "wrong_return")],
  ["With which other number must you compare the largest one?", "The second largest is enough.", "Find the largest number and its index. Check that it is at least twice the second largest. Return the index, not the number."],
  [[[3, 8, 1, 4]], [[5, 9]]], ["8 is exactly twice 4.", "9 is less than 10."],
  lambda: [[[0, 1]], [[1, 0]], [[1, 2, 3]], [[0, 0, 0, 1]], [[6, 3, 1, 0]]] + [[random.sample(range(0, m), n)] for n, m in ((3, 9), (4, 20), (5, 100), (9, 90), (50, 100))] + [[random.sample(range(0, 45), 20) + [95]]],
  ["2 <= len(votes) <= 50", "0 <= votes[i] <= 100"], "O(n)", "O(1)")

E("minimum-number-of-operations-to-move-all-balls-to-each-box", "carry-balls-to-one-box", "All Balls into One Box", "arrays", "prefix-sum",
  "Boxes stand in a row. In the text `boxes`, 1 means a box with one ball and 0 an empty box. One step moves one ball into a box right beside it. For every box, return the smallest number of steps that brings all balls into it, starting from the same row each time.",
  '''
def f(boxes):
    steps = [0] * len(boxes)
    for order in (range(len(boxes)), range(len(boxes) - 1, -1, -1)):
        balls = moves = 0
        for i in order:
            # All balls so far had to come one box further.
            steps[i] += moves
            balls += boxes[i] == "1"
            moves += balls
    return steps''', '''
def f(boxes):
    places = [i for i, ball in enumerate(boxes) if ball == "1"]
    return [sum(abs(i - p) for p in places) for i in range(len(boxes))]''',
  [((", range(len(boxes) - 1, -1, -1)", ","), "misread"), (("            moves += balls", "            moves += 1"), "misread")],
  ["How many steps does one ball need to a box?", "The distance between both boxes.", "Add up the distances for each box. To be faster, walk from the left and carry two numbers: how many balls you have passed and how many steps they needed so far. Do the same from the right and add both."],
  [["1010"], ["000"]], ["For box 0 the ball in box 2 needs two steps.", "There are no balls."],
  lambda: [["1"], ["0"], ["11"], ["01"], ["111"], ["100001"]] + [[word(n, "01")] for n in (5, 9, 20, 60, 2000)],
  ["1 <= len(boxes) <= 2000"], "O(n)", "O(1) besides the answer")

E("find-the-minimum-and-maximum-number-of-nodes-between-critical-points", "peaks-and-valleys-trail", "Peaks and Valleys on the Trail", "linked-list", "rewire-links",
  "A trail is a linked list of heights. A node is a turning point if both neighbours are smaller, or if both are larger. The first and the last node are never turning points. Return `[smallest, largest]`: the smallest and the largest distance between any two different turning points, counted in nodes. If there are fewer than two, return `[-1, -1]`.",
  '''
def f(head):
    first = last = None
    smallest = inf
    place, before, node = 1, head, head.next
    while node.next:
        a, b, c = before.val, node.val, node.next.val
        if a < b > c or a > b < c:
            if last is None:
                first = place
            else:
                # The smallest distance lies between two neighbours.
                smallest = min(smallest, place - last)
            last = place
        before, node, place = node, node.next, place + 1
    if first == last:
        return [-1, -1]
    return [smallest, last - first]''', '''
def f(head):
    v = []
    while head:
        v.append(head.val)
        head = head.next
    turns = [i for i in range(1, len(v) - 1) if (v[i] - v[i - 1]) * (v[i] - v[i + 1]) > 0]
    gaps = [b - a for a, b in combinations(turns, 2)]
    return [min(gaps), max(gaps)] if gaps else [-1, -1]''',
  [(("a < b > c or a > b < c", "a < b > c"), "misread"), (("a < b > c or a > b < c", "a <= b >= c or a >= b <= c"), "off_by_one")],
  ["Which three nodes do you need to check one point?", "The node before, the node itself and the next one.", "Walk with two pointers and a counter. Remember the place of the first and of the last turning point. The largest distance is last minus first. The smallest one is always between two turning points that follow each other."],
  [[[4, 7, 3, 3, 1, 6, 5]], [[1, 2, 3]]], ["The turning points are at 1, 4 and 5.", "The trail only rises."],
  lambda: [[[1, 2]], [[1, 2, 1]], [[1, 3, 2, 4]], [[2, 2, 2, 2]], [[5, 3, 1, 2, 5, 1, 2]], [[1, 3, 3, 1, 2, 1]]] + [[ints(n, 1, m)] for n, m in ((6, 5), (10, 6), (25, 9), (80, 4), (9000, 100))],
  ["2 <= number of nodes <= 100000"], "O(n)", "O(1)", kinds=["list"])

E("maximum-difference-between-increasing-elements", "climb-between-photos", "The Largest Later Rise", "arrays", "one-pass",
  "Find two places i < j with heights[i] < heights[j]. Return the largest possible difference heights[j] - heights[i], or -1 if no later height is larger than an earlier one.",
  '''
def f(heights):
    best = -1
    lowest = heights[0]
    for height in heights[1:]:
        if height > lowest:
            best = max(best, height - lowest)
        lowest = min(lowest, height)
    return best''', '''
def f(heights):
    return max((b - a for a, b in combinations(heights, 2) if a < b), default=-1)''',
  [(("if height > lowest", "if height >= lowest"), "off_by_one"), '''
def f(heights):
    return max(heights) - min(heights) if max(heights) > min(heights) else -1'''],
  ["For a later height, which earlier one is the best partner?", "The lowest one so far.", "Walk through the list and carry the lowest height. If the new height is larger, compare the difference with the best one. Equal heights do not count."],
  [[[6, 2, 7, 1, 5]], [[9, 5, 5, 3]]], ["7 - 2 = 5 is more than 5 - 1.", "Nothing rises."],
  lambda: [[[1, 2]], [[2, 1]], [[3, 3]], [[1, 5, 2, 10]], [[10, 1, 2]]] + [[ints(n, 1, 60)] for n in (4, 7, 12, 40, 90)] + [[ints(1000, 1, 10**9)]],
  ["2 <= len(heights) <= 1000", "1 <= heights[i] <= 1000000000"], "O(n)", "O(1)")

E("repeated-string-match", "wallpaper-repeat-text", "The Repeating Wallpaper", "others", "text-matching",
  "A strip of wallpaper shows the text `strip`. You hang several strips side by side. Return the smallest number of strips so that the text `wish` can be read somewhere without a gap. If it is never possible, return -1.",
  '''
def f(strip, wish):
    # So many strips are at least as long as the wish.
    count = -(-len(wish) // len(strip))
    if wish in strip * count:
        return count
    # One more is needed if the wish starts in the middle of a strip.
    if wish in strip * (count + 1):
        return count + 1
    return -1''', '''
def f(strip, wish):
    n = len(strip)
    best = -1
    for start in range(n):
        if all(strip[(start + i) % n] == c for i, c in enumerate(wish)):
            need = (start + len(wish) + n - 1) // n
            best = need if best < 0 else min(best, need)
    return best''',
  [(("    if wish in strip * (count + 1):\n        return count + 1\n", ""), "off_by_one"), (("-(-len(wish) // len(strip))", "max(1, len(wish) // len(strip))"), "off_by_one")],
  ["How many strips do you need at least?", "Enough letters for the wish. How many more can help?", "Round len(wish) / len(strip) up. Test this number of strips and one more. The wish starts in the first strip, so more than one extra strip never helps."],
  [["abcd", "cdabcdab"], ["abc", "acb"]], ["In abcdabcdabcd the text starts at the c.", "The letters never come in this order."],
  lambda: [["a", "a"], ["a", "aa"], ["ab", "b"], ["ab", "ba"], ["abc", "cabcabca"], ["aaab", "aab"]] + [(lambda s, a, n: [s, (s * 9)[a:a + n]])(word(k, "ab"), r(0, k - 1), n) for k, n in ((4, 9), (6, 3), (9, 20), (20, 90))] + [[word(5, "ab"), word(12, "ab")], ["ab" * 1000, "ba" * 4000]],
  ["1 <= len(strip), len(wish) <= 10000"], "O(n * m) at worst, usually O(n + m)", "O(n + m)")

E("find-the-distance-value-between-two-arrays", "lonely-houses-far", "Far from Every Shop", "binary-search", "binary-search",
  "Houses stand at the places `houses` along a road, shops at the places `shops`. A house is far out if no shop is at a distance of `d` or less. Return the number of houses that are far out.",
  '''
def f(houses, shops, d):
    shops = sorted(shops)
    far = 0
    for house in houses:
        # The first shop that is not too far to the left.
        i = bisect_left(shops, house - d)
        if i == len(shops) or shops[i] > house + d:
            far += 1
    return far''', '''
def f(houses, shops, d):
    return sum(all(abs(house - shop) > d for shop in shops) for house in houses)''',
  [(("shops[i] > house + d", "shops[i] >= house + d"), "off_by_one"), '''
def f(houses, shops, d):
    return sum(any(abs(house - shop) > d for shop in shops) for house in houses)'''],
  ["Must one shop be far away, or all of them?", "All of them. So one shop nearby is enough to say no.", "The direct way checks every shop for every house. With sorted shops, a binary search finds the first shop from house - d on. The house is far out if this shop is beyond house + d."],
  [[[2, 9, 15], [5, 16], 2], [[1], [1], 0]], ["2 and 9 are 3 and 4 away from the shop at 5. 15 is close to 16.", "The shop is at the same place."],
  lambda: [[[1], [2], 0], [[1], [2], 1], [[-5, 5], [0], 4], [[1, 1], [9], 3]] + [[ints(n, -m, m), ints(k, -m, m), d] for n, k, m, d in ((4, 3, 10, 2), (8, 5, 30, 3), (20, 10, 60, 2), (60, 30, 300, 4), (500, 500, 1000, 1))],
  ["1 <= len(houses), len(shops) <= 500", "-1000 <= places <= 1000", "0 <= d <= 100"], "O((n + m) log m)", "O(m)")

E("minimum-string-length-after-removing-substrings", "fizzle-out-ab-cd", "AB and CD Fizzle Out", "stack", "matching-stack",
  "As long as `AB` or `CD` appears in the text of capital letters, you may remove one of them. The rest moves together. Return the smallest length that the text can reach.",
  '''
def f(text):
    stack = []
    for letter in text:
        if stack and stack[-1] + letter in ("AB", "CD"):
            stack.pop()
        else:
            stack.append(letter)
    return len(stack)''', '''
def f(text):
    while "AB" in text or "CD" in text:
        text = text.replace("AB", "").replace("CD", "")
    return len(text)''',
  ['''
def f(text):
    return len(text) - 2 * (text.count("AB") + text.count("CD"))''', (("return len(stack)", 'return "".join(stack)'), "wrong_return")],
  ["What can happen after you remove a pair?", "The letters on both sides meet and can form a new pair.", "Read the text letter by letter with a stack. If the top and the new letter form AB or CD, remove the top. Otherwise add the letter. The size of the stack is the answer."],
  [["XCABDY"], ["BA"]], ["AB goes, then C and D meet and go too.", "The order is wrong."],
  lambda: [["A"], ["AB"], ["CD"], ["AABB"], ["ACDB"], ["ACBD"]] + [[word(n, "ABCD")] for n in (6, 12, 30, 60, 100)],
  ["1 <= len(text) <= 100"], "O(n)", "O(n)")

E("minimum-difference-between-largest-and-smallest-value-in-three-moves", "three-free-changes", "Three Changes Are Free", "greedy", "sort-then-pick",
  "You may change at most three numbers of the list to any value. Return the smallest possible difference between the largest and the smallest number afterwards.",
  '''
def f(numbers):
    if len(numbers) <= 4:
        return 0
    numbers = sorted(numbers)
    # Change i of the smallest and 3 - i of the largest numbers.
    return min(numbers[-4 + i] - numbers[i] for i in range(4))''', '''
def f(numbers):
    if len(numbers) < 5:
        return 0
    low, high = nsmallest(4, numbers), nlargest(4, numbers)
    return min(b - a for a, b in zip(low, reversed(high)))''',
  [(("for i in range(4)", "for i in range(3)"), "off_by_one"), '''
def f(numbers):
    numbers = sorted(numbers)
    return numbers[-4] - numbers[0] if len(numbers) > 4 else 0'''],
  ["Which numbers would you like to change?", "The smallest or the largest ones. In which mix?", "Sort the list. There are only four mixes: 0, 1, 2 or 3 of the smallest, and the rest of the largest. Work out the difference for each and take the smallest. With up to 4 numbers the answer is 0."],
  [[[4, 20, 6, 5, 30, 9]], [[8, 1, 3]]], ["Change 9, 20 and 30: then 4, 5 and 6 are left.", "All can be made equal."],
  lambda: [[[5]], [[1, 2, 3, 4]], [[1, 2, 3, 4, 5]], [[1, 5, 0, 10, 14]], [[1, 1, 1, 9, 9, 9, 9]]] + [[ints(n, -50, 50)] for n in (5, 6, 8, 15, 60)] + [[ints(9000, -10**9, 10**9)]],
  ["1 <= len(numbers) <= 100000"], "O(n log n)", "O(n)")

E("longest-palindrome-by-concatenating-two-letter-words", "two-letter-dominoes", "Dominoes with Two Letters", "hashing", "counting",
  "Every domino shows two small letters. Choose some dominoes and lay them in a row in any order, without turning them round. The row must read the same from both sides. Return the largest number of letters that such a row can have, or 0.",
  '''
def f(dominoes):
    waiting = Counter()
    length = 0
    for domino in dominoes:
        partner = domino[::-1]
        if waiting[partner]:
            waiting[partner] -= 1
            length += 4
        else:
            waiting[domino] += 1
    # One domino like "gg" without a partner can stand in the middle.
    if any(n and d[0] == d[1] for d, n in waiting.items()):
        length += 2
    return length''', '''
def f(dominoes):
    count = Counter(dominoes)
    length = middle = 0
    for d, n in count.items():
        if d[0] == d[1]:
            length += n // 2 * 4
            middle |= n % 2
        elif d < d[::-1]:
            length += min(n, count[d[::-1]]) * 4
    return length + 2 * middle''',
  [(("    if any(n and d[0] == d[1] for d, n in waiting.items()):\n        length += 2\n", ""), "misread"), (("length += 2\n", "length += 2 * sum(n for d, n in waiting.items() if d[0] == d[1])\n"), "misread")],
  ["Which partner does the domino ab need?", "ba, on the other side of the row.", "Keep the dominoes that still wait for a partner. If the partner of a new one is there, both together add 4 letters. At the end, one double domino such as gg may stand in the middle and add 2."],
  [[["ab", "gg", "ba", "cd"]], [["ab", "ac"]]], ["ab gg ba.", "No partners and no doubles."],
  lambda: [[["aa"]], [["aa", "aa"]], [["aa", "aa", "aa"]], [["aa", "bb"]], [["ab", "ba", "ab", "ba"]]] + [[[word(2, "abc") for _ in range(n)]] for n in (4, 7, 12, 30, 90)] + [[[word(2, "abcdefghij") for _ in range(9000)]]],
  ["1 <= len(dominoes) <= 100000"], "O(n)", "O(1)")

E("count-the-number-of-fair-pairs", "fair-price-pairs", "Pairs in the Price Range", "two-pointers", "opposite-ends",
  "Return the number of pairs of different places in the list `prices` whose sum is at least `low` and at most `high`. The order in a pair does not count.",
  '''
def f(prices, low, high):
    prices = sorted(prices)
    def up_to(limit):
        # How many pairs have a sum of at most limit?
        pairs, left, right = 0, 0, len(prices) - 1
        while left < right:
            if prices[left] + prices[right] <= limit:
                pairs += right - left
                left += 1
            else:
                right -= 1
        return pairs
    return up_to(high) - up_to(low - 1)''', '''
def f(prices, low, high):
    return sum(low <= a + b <= high for a, b in combinations(prices, 2))''',
  [(("up_to(low - 1)", "up_to(low)"), "off_by_one"), (("pairs += right - left", "pairs += 1"), "misread")],
  ["The order does not matter. What does that allow?", "Sorting. Then count the pairs up to a limit with two pointers.", "Count all pairs with a sum of at most high, and subtract those with a sum below low. For one limit: if the smallest and the largest price fit together, the smallest also fits with everything in between."],
  [[[3, 8, 1, 6], 7, 9], [[5], 0, 99]], ["3 + 6, 8 + 1 and 1 + 6.", "One price gives no pair."],
  lambda: [[[1, 1], 2, 2], [[1, 1], 3, 9], [[0, 0, 0], 0, 0], [[-5, 5, 0], -5, 0]] + [[ints(n, -30, 30), *sorted(ints(2, -60, 60))] for n in (4, 7, 12, 30, 80)] + [[ints(9000, -10**6, 10**6), -1000, 90000]],
  ["1 <= len(prices) <= 100000", "low <= high"], "O(n log n)", "O(n)")

E("reordered-power-of-2", "shuffle-to-power", "Shuffle to a Power of Two", "others", "bit-tricks",
  "You may put the digits of `n` into any order, but the new number must not start with 0. Return True if you can get a power of two that way, such as 1, 2, 4, 8 or 16. Keeping the old order is allowed too.",
  '''
def f(n):
    digits = sorted(str(n))
    # Two numbers are shuffles of each other if their sorted digits are equal.
    return any(sorted(str(1 << i)) == digits for i in range(31))''', '''
def f(n):
    count = [0] * 10
    while n:
        n, d = divmod(n, 10)
        count[d] += 1
    power = 1
    while power < 10**10:
        have, p = [0] * 10, power
        while p:
            p, d = divmod(p, 10)
            have[d] += 1
        if have == count:
            return True
        power *= 2
    return False''',
  [(("sorted(str(1 << i)) == digits", "str(1 << i) == str(n)"), "misread"), (("range(31)", "range(20)"), "off_by_one"), '''
def f(n):
    return any(set(str(1 << i)) == set(str(n)) for i in range(31))'''],
  ["Do you have to try all orders of the digits?", "No. There are only about 30 powers of two in the range.", "Sort the digits of n. Sort the digits of every power of two up to a billion and compare. Zeros in front solve themselves, because the powers have none."],
  [[2150], [35]], ["2150 can become 0512, but that starts with 0. No power has these digits.", "53 is no power of two either."],
  lambda: [[1], [10], [16], [61], [46], [24], [125], [821], [4201], [679213], [218], [1000000000], [635356], [965387021], [845723800 + 1], [r(1, 10**6)]],
  ["1 <= n <= 1000000000"], "O(1)", "O(1)")

# ---------------------------------------------------------------- 16
E("power-of-four", "folded-paper-layers", "Folding in Four", "others", "bit-tricks",
  "Return True if `n` is a power of four: 1, 4, 16, 64 and so on. Otherwise return False. `n` can also be 0 or negative.",
  '''
def f(n):
    # One single 1 bit, and a rest of 1 when divided by 3.
    return n > 0 and n & (n - 1) == 0 and n % 3 == 1''', '''
def f(n):
    if n < 1:
        return False
    while n % 4 == 0:
        n //= 4
    return n == 1''',
  [((" and n % 3 == 1", ""), "misread"), (("n % 3 == 1", "n % 4 == 0"), "misread")],
  ["What happens if you divide a power of four by 4 again and again?", "You arrive at exactly 1.", "Exclude numbers below 1. Then divide by 4 as long as there is no rest. The answer is True if 1 is left. The bit way: only one 1 bit, and not one of the powers of two in between."],
  [[1024], [32]], ["4 * 4 * 4 * 4 * 4.", "32 is a power of two, but not of four."],
  lambda: [[1], [0], [2], [4], [8], [16], [-4], [-1], [4**15], [2**31 - 1], [2**29], [12], [100]],
  ["-2147483648 <= n <= 2147483647"], "O(1)", "O(1)")

E("maximum-product-of-three-numbers", "three-dice-product", "Three Numbers, Largest Product", "greedy", "sort-then-pick",
  "Choose three numbers from the list and multiply them. Return the largest possible product. Numbers can be negative.",
  '''
def f(numbers):
    numbers = sorted(numbers)
    # Two very negative numbers can also give a large product.
    return max(numbers[-1] * numbers[-2] * numbers[-3], numbers[0] * numbers[1] * numbers[-1])''', '''
def f(numbers):
    high, low = nlargest(3, numbers), nsmallest(3, numbers)
    return max(a * b * c for a, b, c in combinations(high + low, 3)) if len(numbers) > 5 else max(a * b * c for a, b, c in combinations(numbers, 3))''',
  [((", numbers[0] * numbers[1] * numbers[-1])", ", -inf)"), "misread")],
  ["When do negative numbers help?", "Two of them together give a positive product.", "Sort the list. Only two choices can win: the three largest numbers, or the two smallest together with the largest."],
  [[[-8, 3, 5, -7, 2]], [[4, 1, 6]]], ["-8 * -7 * 5 = 280.", "All three."],
  lambda: [[[-1, -2, -3]], [[0, 0, 0]], [[1, 2, 3, 4]], [[-5, -6, 1, 1]], [[-4, 0, 3, 2]], [[-1, -2, -3, -4]]] + [[ints(n, -30, 30)] for n in (4, 6, 10, 30)] + [[ints(9000, -1000, 1000)], [ints(300, -1000, -1)]],
  ["3 <= len(numbers) <= 10000", "-1000 <= numbers[i] <= 1000"], "O(n log n)", "O(n)")

E("custom-sort-string", "conductor-letter-order", "Letters in the Conductor's Order", "hashing", "counting",
  "`order` gives an order for some letters, each at most once. Sort the letters of `text`: first come all letters that are in `order`, arranged in this order. Then come all other letters, in the order in which they stand in `text`. Return the new text.",
  '''
def f(order, text):
    count = Counter(text)
    result = "".join(letter * count[letter] for letter in order)
    return result + "".join(letter for letter in text if letter not in order)''', '''
def f(order, text):
    place = {letter: i for i, letter in enumerate(order)}
    return "".join(sorted(text, key=lambda letter: place.get(letter, len(order))))''',
  [(("letter * count[letter] for letter in order", "letter for letter in order if letter in count"), "wrong_duplicates"), ((' + "".join(letter for letter in text if letter not in order)', ""), "misread")],
  ["How often must each letter of the order be written?", "As often as it is in the text.", "Count the letters of the text. Walk through order and write each letter count times. Then add the letters that are not in order."],
  [["tap", "patxat"], ["z", "abc"]], ["Both t, then both a, then p, and x at the end.", "No letter has a rule."],
  lambda: [["a", "a"], ["ba", "ab"], ["cba", "abcd"], ["kqep", "pekeq"]] + [["".join(random.sample("abcdef", k)), word(n, "abcdefg")] for k, n in ((2, 5), (3, 9), (5, 20), (6, 60), (4, 90), (6, 200))],
  ["1 <= len(order) <= 26", "1 <= len(text) <= 200"], "O(n)", "O(n)")

E("rank-transform-of-an-array", "medal-ranks-list", "From Points to Ranks", "greedy", "sort-then-pick",
  "Replace every number in the list by its rank. The smallest number has rank 1, the next larger one rank 2, and so on. Equal numbers have the same rank, and no rank is left out. Return the list of ranks.",
  '''
def f(points):
    rank = {}
    # A set removes copies, so no rank is skipped.
    for value in sorted(set(points)):
        rank[value] = len(rank) + 1
    return [rank[value] for value in points]''', '''
def f(points):
    different = sorted(set(points))
    return [bisect_left(different, value) + 1 for value in points]''',
  [(("sorted(set(points))", "sorted(points)"), "wrong_duplicates"), (("len(rank) + 1", "len(rank)"), "off_by_one")],
  ["What does the rank of a number depend on?", "On how many different smaller numbers there are.", "Take the different numbers, sort them and give them the ranks 1, 2, 3 in a dictionary. Then look up every number of the list."],
  [[[50, 20, 70, 20]], [[9, 9]]], ["20 has rank 1, 50 has 2 and 70 has 3.", "Both have rank 1."],
  lambda: [[[]], [[5]], [[1, 2, 3]], [[3, 2, 1]], [[-5, 0, -5, 9]]] + [[ints(n, -m, m)] for n, m in ((5, 4), (9, 10), (25, 12), (80, 30), (9000, 10**6))],
  ["0 <= len(points) <= 100000"], "O(n log n)", "O(n)")

def all_ways(n):
    return "".join(str(r(0, 12)) + random.choice("+-*") for _ in range(n)) + str(r(0, 12))

E("different-ways-to-add-parentheses", "brackets-everywhere", "Brackets Everywhere", "backtracking", "arrangements",
  "`text` is a calculation with numbers and the signs `+`, `-` and `*`, without brackets. You can put in brackets in many ways, so that any sign is worked out first. Return the results of all possible ways, in any order. The same result appears once for each way.",
  '''
def f(text):
    @cache
    def results(start, end):
        found = []
        for i in range(start, end):
            if text[i] in "+-*":
                # This sign is worked out last.
                for a in results(start, i):
                    for b in results(i + 1, end):
                        found.append(a + b if text[i] == "+" else a - b if text[i] == "-" else a * b)
        return found or [int(text[start:end])]
    return results(0, len(text))''', '''
def f(text):
    parts = re.split("([-+*])", text)
    numbers, signs = list(map(int, parts[::2])), parts[1::2]
    n = len(numbers)
    table = {(i, i): [v] for i, v in enumerate(numbers)}
    for size in range(1, n):
        for i in range(n - size):
            j = i + size
            table[i, j] = [{"+": a + b, "-": a - b, "*": a * b}[signs[k]] for k in range(i, j) for a in table[i, k] for b in table[k + 1, j]]
    return table[0, n - 1]''',
  [(("return found or [int(text[start:end])]", "return list(set(found)) or [int(text[start:end])]"), "wrong_duplicates")],
  ["Which sign is worked out last?", "It can be any of them. Then the text falls into a left and a right part.", "For each sign, find all results of the left part and all results of the right part, and combine each with each. A part without a sign is just a number. Remember the results of a part, because it comes up again."],
  [["7-3-2"], ["4*2+1"]], ["(7 - 3) - 2 = 2 and 7 - (3 - 2) = 6.", "4 * 2 + 1 = 9 and 4 * (2 + 1) = 12."],
  lambda: [["5"], ["12"], ["1+1"], ["2-1-1"], ["2*2*2"], ["0-0+0"]] + [[all_ways(n)] for n in (2, 3, 3, 4, 5, 6, 8)],
  ["1 <= len(text) <= 30", "At most 9 signs", "Numbers from 0 to 99"], "O(number of results)", "O(number of results)", compare="return_unordered")

E("unique-length-3-palindromic-subsequences", "mirror-words-of-three", "Mirror Words with Three Letters", "hashing", "hash-lookup",
  "Cross out letters of `text` until exactly three are left, without changing the order. Return how many different texts you can get this way that read the same from both sides, like `aba` or `ccc`.",
  '''
def f(text):
    total = 0
    for letter in set(text):
        # The widest frame holds every letter that can stand in the middle.
        first, last = text.find(letter), text.rfind(letter)
        total += len(set(text[first + 1:last]))
    return total''', '''
def f(text):
    left, right = set(), Counter(text)
    found = set()
    for middle in text:
        right[middle] -= 1
        found |= {(side, middle) for side in left if right[side]}
        left.add(middle)
    return len(found)''',
  [(("len(set(text[first + 1:last]))", "len(text[first + 1:last])"), "wrong_duplicates"), (("text.rfind(letter)", "text.find(letter, first + 1)"), "misread")],
  ["Such a word is fixed by two letters. Which ones?", "The letter at both ends and the one in the middle.", "For each letter find its first and its last place in the text. Every different letter between them gives one word. Add up these numbers."],
  [["abcab"], ["xyz"]], ["aba, aca and bcb, bab.", "No letter appears twice."],
  lambda: [["aaa"], ["aa"], ["aba"], ["abba"], ["aaaa"], ["bbcbaba"]] + [[word(n, "abcd")] for n in (6, 9, 15, 40, 90)] + [[word(20000, "abcdefghijklmnop")]],
  ["2 <= len(text) <= 100000, only lower-case letters"], "O(n)", "O(1)")

E("delete-nodes-from-linked-list-present-in-array", "remove-banned-wagons", "Remove the Banned Wagons", "linked-list", "dummy-head",
  "`banned` is a list of numbers. Remove every node from the linked list `head` whose number is in it. Return the head of the list that is left. It can be empty.",
  '''
def f(banned, head):
    bad = set(banned)
    # The extra node in front makes the first node a normal case.
    front = ListNode(0, head)
    node = front
    while node.next:
        if node.next.val in bad:
            node.next = node.next.next
        else:
            node = node.next
    return front.next''', '''
def f(banned, head):
    keep = []
    while head:
        if head.val not in banned[:]:
            keep.append(head.val)
        head = head.next
    for value in reversed(keep):
        head = ListNode(value, head)
    return head''',
  [(("            node.next = node.next.next\n        else:\n            node = node.next", "            node.next = node.next.next\n        node = node.next or node"), "pointer_not_moved"), (("return front.next", "return head"), "missed_empty")],
  ["What makes the first node special?", "Nothing stands before it. An extra node in front solves this.", "Put an extra node before the list. Look at the next node: if it is banned, link past it and stay, because the one behind it may be banned too. Otherwise move on. Use a set for the banned numbers."],
  [[[4, 9], [4, 4, 7, 9, 2]], [[1], [1]]], ["Both 4s and the 9 go.", "Nothing is left."],
  lambda: [[[1], [2]], [[2], [1, 2]], [[1], [1, 2]], [[1, 2], [1, 2, 1, 2]], [[5], [5, 5, 5, 1]]] + [[random.sample(range(1, 12), k), ints(n, 1, 12)] for k, n in ((3, 5), (4, 9), (6, 20), (3, 60))] + [[random.sample(range(1, 30000), 5000), ints(6000, 1, 30000)]],
  ["1 <= len(banned) <= 100000", "1 <= number of nodes <= 100000"], "O(n + m)", "O(m)", kinds=[None, "list"], nodes_out=True)

E("count-nodes-equal-to-average-of-subtree", "average-family-nodes", "Exactly Average", "trees", "tree-depth-first",
  "Look at a node of a binary tree together with everything below it. Work out the average of these numbers, rounded down to a whole number. Return how many nodes have a number equal to this average.",
  '''
def f(root):
    found = 0
    def look(node):
        # Returns the sum and the number of nodes of this part.
        nonlocal found
        if not node:
            return 0, 0
        left_sum, left_count = look(node.left)
        right_sum, right_count = look(node.right)
        total = left_sum + node.val + right_sum
        count = left_count + 1 + right_count
        found += node.val == total // count
        return total, count
    look(root)
    return found''', '''
def f(root):
    def values(node):
        return [node.val] + values(node.left) + values(node.right) if node else []
    good, stack = 0, [root]
    while stack:
        node = stack.pop()
        part = values(node)
        good += sum(part) // len(part) == node.val
        stack += [c for c in (node.left, node.right) if c]
    return good''',
  [(("total // count", "(left_sum + right_sum) // max(1, count - 1)"), "misread"), (("total // count", "total / count"), "misread")],
  ["Which two values does a node need from each side?", "The sum and the number of nodes.", "Let the function return both values. A node adds up the results of its sides and itself, divides and compares. A leaf is always its own average."],
  [[[5, 4, 7, 6, 2]], [[1, 3]]], ["The leaves 6, 2 and 7 count, and 4 is 12 // 3. At the root 24 // 5 is 4, not 5.", "3 is a leaf, but 1 is not 4 // 2."],
  lambda: [[[1]], [[2, 2, 2]], [[4, 8, 5, 0, 1, None, 6]], [[0, 0, 1]]] + [[tree(n, 0, m)] for n, m in ((5, 4), (8, 5), (14, 6), (40, 9), (90, 3), (900, 50))],
  ["1 <= number of nodes <= 1000", "0 <= value <= 1000"], "O(n)", "O(height)", kinds=T)

E("2-keys-keyboard", "copy-and-paste-only", "Only Copy and Paste", "others", "number-theory",
  "The screen shows one letter A. You have two keys: one copies everything on the screen, the other pastes what was copied last. Return the smallest number of key presses until exactly `n` letters are on the screen.",
  '''
def f(n):
    presses = 0
    d = 2
    while n > 1:
        # To make the text d times as long you need one copy and d - 1 pastes.
        while n % d == 0:
            presses += d
            n //= d
        d += 1
    return presses''', '''
def f(n):
    best = [0, 0] + [inf] * (n - 1)
    for size in range(2, n + 1):
        for part in range(1, size):
            if size % part == 0:
                best[size] = min(best[size], best[part] + size // part)
    return best[n]''',
  [(("            presses += d", "            presses += 1"), "misread"), (("while n % d == 0", "if n % d == 0"), "wrong_loop")],
  ["What does it cost to make the text 5 times as long?", "One copy and four pastes, so 5 presses.", "To reach n you multiply the length several times. Small factors are cheaper: a factor of 6 costs 6, but 2 and 3 cost only 5. So the answer is the sum of the prime factors of n."],
  [[12], [7]], ["2 + 2 + 3.", "One copy and six pastes."],
  lambda: [[1], [2], [3], [4], [6], [8], [9], [18], [97], [100], [512], [997], [1000]], ["1 <= n <= 1000"], "O(n)", "O(1)")

E("univalued-binary-tree", "one-colour-christmas-tree", "A Tree in One Colour", "trees", "tree-depth-first",
  "Every node of a binary tree has a colour number. Return True if all nodes have the same colour, otherwise False.",
  '''
def f(root):
    def same(node):
        return not node or node.val == root.val and same(node.left) and same(node.right)
    return same(root)''', '''
def f(root):
    colours, stack = set(), [root]
    while stack:
        node = stack.pop()
        if node:
            colours.add(node.val)
            stack += [node.left, node.right]
    return len(colours) == 1''',
  [((" and same(node.right)", ""), "misread"), '''
def f(root):
    return all(not child or child.val == root.val for child in (root.left, root.right))'''],
  ["With which colour do you compare each node?", "With the colour of the root.", "Walk through the whole tree. If one node differs from the root, the answer is False. A missing node is always fine."],
  [[[4, 4, 4, None, 4]], [[2, 2, 2, 5]]], ["Four nodes with colour 4.", "5 is different."],
  lambda: [[[1]], [[1, 1]], [[1, None, 2]], [[1, 1, 1, 1, 1, None, 1]], [[1, 1, 1, 1, 1, None, 2]]] + [[tree(n, 7, 7)] for n in (5, 20, 100)] + [[tree(n, 1, 2)] for n in (4, 6, 40)] + [[(lambda t: t[:-1] + [8])(tree(30, 7, 7))]],
  ["1 <= number of nodes <= 100"], "O(n)", "O(height)", kinds=T)

def flipped(t):
    if not t: return [t, t]
    nodes = [v if v is None else [v, None, None] for v in t]
    queue, i = [nodes[0]], 1
    for n in queue:
        for side in (1, 2):
            if i < len(nodes):
                if nodes[i]: n[side] = nodes[i]; queue.append(nodes[i])
                i += 1
    def mix(n):
        if not n: return None
        a, b = mix(n[1]), mix(n[2])
        return [n[0], b, a] if r(0, 1) else [n[0], a, b]
    out, row = [], [mix(nodes[0])]
    while any(row):
        out += [n and n[0] for n in row]
        row = [c for n in row if n for c in n[1:]]
    while out[-1] is None: out.pop()
    return [t, out]
def different(n): return (lambda t, v: [None if x is None else v.pop() for x in t])(tree(n), random.sample(range(1, 9 * n), n))

E("flip-equivalent-binary-trees", "mobiles-that-turn", "Two Hanging Mobiles", "trees", "tree-depth-first",
  "At any node of a tree you may swap the left and the right side, with everything on them. You may do this at as many nodes as you like. All numbers inside one tree are different. Return True if the tree `a` can become the tree `b` this way. Both can be empty.",
  '''
def f(a, b):
    if not a or not b:
        return a is b
    if a.val != b.val:
        return False
    # Compare the sides as they are, or swapped.
    return f(a.left, b.left) and f(a.right, b.right) or f(a.left, b.right) and f(a.right, b.left)''', '''
def f(a, b):
    def parents(root):
        links, stack = set(), [(root, None)]
        while stack:
            node, above = stack.pop()
            if node:
                links.add((above, node.val))
                stack += [(node.left, node.val), (node.right, node.val)]
        return links
    return parents(a) == parents(b)''',
  [((" or f(a.left, b.right) and f(a.right, b.left)", ""), "misread"), (("    if a.val != b.val:\n        return False\n", ""), "misread")],
  ["When are two nodes equal, no matter how often you swap?", "Same number, and their sides match directly or crosswise.", "If one tree is empty, both must be. If the numbers differ, the answer is False. Otherwise compare left with left and right with right, or left with right and right with left."],
  [[[6, 3, 8, 1], [6, 8, 3, None, None, None, 1]], [[1, 2], [2, 1]]], ["Swap at 6 and at 3.", "The roots differ."],
  lambda: [[[], []], [[], [1]], [[1], [1]], [[1, 2], [1, None, 2]], [[1, 2, 3], [1, 2, 4]]] + [flipped(different(n)) for n in (4, 7, 12, 40, 100)] + [[different(5), different(5)], (lambda p: [p[0], p[1][:-1] + [777]])(flipped(different(12)))],
  ["0 <= number of nodes <= 100"], "O(n)", "O(height)", kinds=["tree", "tree"])

E("walking-robot-simulation", "robot-in-the-warehouse", "The Robot in the Warehouse", "others", "simulation",
  "A robot stands at (0, 0) and looks north, in the direction of growing y. `commands` tells it what to do: -2 means turn left, -1 means turn right, and 1 to 9 means so many steps forward. `boxes` holds the places `[x, y]` of boxes. If the next step would hit a box, the robot stays there and goes on with the next command. Return the largest value of x * x + y * y that it reaches on its way, the start included. A box at (0, 0) does not matter while the robot stands there.",
  '''
def f(commands, boxes):
    blocked = {(x, y) for x, y in boxes}
    x = y = farthest = 0
    dx, dy = 0, 1
    for command in commands:
        if command == -2:
            dx, dy = -dy, dx
        elif command == -1:
            dx, dy = dy, -dx
        else:
            for _ in range(command):
                if (x + dx, y + dy) in blocked:
                    break
                x, y = x + dx, y + dy
            farthest = max(farthest, x * x + y * y)
    return farthest''', '''
def f(commands, boxes):
    place, direction, best = 0j, 1j, 0
    walls = [complex(*box) for box in boxes]
    for c in commands:
        if c < 0:
            direction *= 1j if c == -2 else -1j
            continue
        while c and place + direction not in walls:
            place += direction
            c -= 1
        best = max(best, int(place.real**2 + place.imag**2))
    return best''',
  [(("    return farthest", "    return x * x + y * y"), "misread"), (("            dx, dy = -dy, dx\n", "            dx, dy = dy, -dx\n"), "misread")],
  ["How do you turn a direction (dx, dy)?", "To the left it becomes (-dy, dx), to the right (dy, -dx).", "Put the boxes into a set. Walk one step at a time and stop in front of a box. After each command compare the distance with the largest one so far."],
  [[[3, -1, 4, -2, 2], [[2, 3]]], [[5, -1, -1, 5], []]], ["It stops at (1, 3) in front of the box, then goes to (1, 5): 1 + 25.", "It walks back, but the largest distance was 25."],
  lambda: [[[-1], []], [[1], [[0, 1]]], [[9, -2, 9], []], [[2, -2, 2, -2, 2, -2, 3], []], [[1, -1, -1, 5], [[0, 0]]]] + [[[random.choice([-2, -1, 1, 2, 3, 5, 9]) for _ in range(n)], [[r(-9, 9), r(-9, 9)] for _ in range(m)]] for n, m in ((5, 9), (9, 20), (20, 30), (60, 25), (90, 10), (3000, 100))],
  ["1 <= len(commands) <= 10000", "0 <= len(boxes) <= 10000"], "O(number of steps)", "O(number of boxes)")

E("most-profit-assigning-work", "helpers-and-jobs", "The Right Job for Everyone", "greedy", "sort-then-pick",
  "Job i needs the skill `difficulty[i]` and pays `profit[i]`. Each worker takes at most one job, whose difficulty is not above their skill in `workers`. Several workers can take the same job. Return the largest total profit.",
  '''
def f(difficulty, profit, workers):
    jobs = sorted(zip(difficulty, profit))
    total = best = i = 0
    for skill in sorted(workers):
        # Every job that was possible stays possible for a better worker.
        while i < len(jobs) and jobs[i][0] <= skill:
            best = max(best, jobs[i][1])
            i += 1
        total += best
    return total''', '''
def f(difficulty, profit, workers):
    return sum(max((p for d, p in zip(difficulty, profit) if d <= skill), default=0) for skill in workers)''',
  [(("best = max(best, jobs[i][1])", "best = jobs[i][1]"), "misread"), (("jobs[i][0] <= skill", "jobs[i][0] < skill"), "off_by_one"), (("sorted(workers)", "workers"), "wrong_order")],
  ["Does the hardest possible job always pay the most?", "No. An easier one can pay more.", "Sort the jobs by difficulty and the workers by skill. Carry the best profit of all jobs that are possible so far. Each worker adds this value."],
  [[[2, 6, 4], [30, 20, 50], [3, 7, 1]], [[5], [10], [5, 5]]], ["The worker with 3 earns 30, the one with 7 takes the job for 50, and 1 is too little.", "Both take the same job."],
  lambda: [[[1], [1], [0]], [[1, 1], [3, 9], [1]], [[1, 2, 3], [9, 5, 1], [3, 3]]] + [[ints(n, 1, 30), ints(n, 1, 99), ints(m, 1, 40)] for n, m in ((3, 4), (5, 5), (9, 7), (20, 30), (60, 50), (90, 90))] + [[ints(5000, 1, 10**5), ints(5000, 1, 10**5), ints(5000, 1, 10**5)]],
  ["1 <= len(difficulty) == len(profit), len(workers) <= 10000"], "O(n log n + m log m)", "O(n)")

E("minimum-penalty-for-a-shop", "best-closing-hour", "The Best Closing Hour", "arrays", "prefix-sum",
  "`visits` has one letter per hour: `Y` if customers came and `N` if nobody came. If the shop closes at hour j, it is open in the hours 0 to j - 1. Each open hour without customers costs 1, and each closed hour with customers costs 1. j can be 0 (never open) up to the number of hours (never closed). Return the earliest hour j with the smallest cost.",
  '''
def f(visits):
    # Compare with never opening. A Y saves 1, an N costs 1.
    gain = best = hour = 0
    for i, visit in enumerate(visits, 1):
        gain += 1 if visit == "Y" else -1
        if gain > best:
            best, hour = gain, i
    return hour''', '''
def f(visits):
    return min(range(len(visits) + 1), key=lambda j: visits[:j].count("N") + visits[j:].count("Y"))''',
  [(("gain > best", "gain >= best"), "off_by_one"), (("enumerate(visits, 1)", "enumerate(visits)"), "off_by_one")],
  ["What changes if the shop closes one hour later?", "One hour changes from closed to open. With customers you save 1, without them you pay 1.", "Start with closing at hour 0. Walk through the hours and add 1 for Y and subtract 1 for N. The first place with the largest sum is the best closing hour."],
  [["YNYYN"], ["NNY"]], ["Open for four hours: only one hour without customers.", "Closing at 0 costs 1. Staying open to the end costs 2."],
  lambda: [["Y"], ["N"], ["YN"], ["NY"], ["YYYY"], ["NNNN"], ["YYNY"]] + [[word(n, "YN")] for n in (6, 12, 40, 90)] + [[word(20000, "YN")]],
  ["1 <= len(visits) <= 100000"], "O(n)", "O(1)")

E("maximum-matrix-sum", "flip-pairs-of-signs", "Flip Two Neighbours", "greedy", "sort-then-pick",
  "In a square grid of numbers you may choose two fields that share an edge and change the sign of both. You may do this as often as you like. Return the largest possible sum of all numbers.",
  '''
def f(grid):
    values = [value for row in grid for value in row]
    total = sum(abs(value) for value in values)
    negative = sum(value < 0 for value in values)
    # Minus signs can only disappear in pairs. One that is left goes to the smallest number.
    if negative % 2:
        total -= 2 * min(abs(value) for value in values)
    return total''', '''
def f(grid):
    plus, minus = 0, -inf
    for row in grid:
        for v in row:
            # The best sums with an even and with an odd number of sign changes.
            plus, minus = max(plus + v, minus - v), max(plus - v, minus + v)
    return plus''',
  [(("    if negative % 2:\n        total -= 2 * min(abs(value) for value in values)\n", ""), "misread"), (("total -= 2 * min", "total -= min"), "off_by_one")],
  ["What happens to the number of minus signs in one step?", "It changes by 2 or not at all. So even stays even and odd stays odd.", "You can move a minus sign to any place, step by step. With an even number of them all disappear. With an odd number one is left, and it should stand at the smallest value. A 0 swallows it."],
  [[[[4, -2], [-7, -5]]], [[[-1, 3], [2, -6]]]], ["Three minus signs: 18 - 2 * 2 = 14.", "Two minus signs disappear: 12."],
  lambda: [[[[1, -1], [-1, 1]]], [[[0, -5], [3, 2]]], [[[-1, 2], [3, 4]]], [[[-3, -3], [-3, -3]]]] + [[grid(n, n, -20, 20)] for n in (2, 3, 4, 5, 9, 20)] + [[grid(90, 90, -10**5, 10**5)]],
  ["2 <= size <= 250", "-100000 <= value <= 100000"], "O(n * n)", "O(n * n)")

E("two-furthest-houses-with-different-colors", "far-colour-neighbours", "Far Apart and Different", "two-pointers", "opposite-ends",
  "Houses stand in a row, and `colours[i]` is the colour of house i. Return the largest distance between two houses of different colours. There are at least two colours.",
  '''
def f(colours):
    last = len(colours) - 1
    # One of the two houses is always at an end of the row.
    left = next(i for i in range(last, -1, -1) if colours[i] != colours[0])
    right = next(i for i in range(last + 1) if colours[i] != colours[-1])
    return max(left, last - right)''', '''
def f(colours):
    n = len(colours)
    return max(j - i for i in range(n) for j in range(i + 1, n) if colours[i] != colours[j])''',
  [(("max(left, last - right)", "left"), "misread"), '''
def f(colours):
    i, j = 0, len(colours) - 1
    while colours[i] == colours[j]:
        j -= 1
    return j'''],
  ["Can both houses of the best pair stand in the middle?", "No. If they differ, at least one of them differs from an end house, which is farther away.", "Look for the last house that differs from the first one, and for the first house that differs from the last one. The larger of the two distances is the answer."],
  [[[3, 3, 5, 3, 3, 3]], [[1, 8]]], ["The house with 5 is 3 away from the last one.", "Neighbours."],
  lambda: [[[1, 1, 2]], [[2, 1, 1]], [[1, 2, 1]], [[1, 8, 3, 8, 3]], [[0, 0, 0, 0, 1, 0]]] + [[(lambda a: a if len(set(a)) > 1 else a + [9])(ints(n, 1, m))] for n, m in ((4, 2), (7, 2), (20, 3), (60, 2), (100, 100))] + [[[4] * 60 + [5] + [4] * 30]],
  ["2 <= len(colours) <= 100"], "O(n)", "O(1)")

# ---------------------------------------------------------------- 17
E("reverse-words-in-a-string-iii", "mirror-every-word", "Mirror Every Word", "two-pointers", "opposite-ends",
  "The words of `sentence` are separated by single spaces. Reverse the letters of each word, but keep the words in their order. Return the new sentence.",
  '''
def f(sentence):
    return " ".join(word[::-1] for word in sentence.split(" "))''', '''
def f(sentence):
    chars = list(sentence)
    start = 0
    for end in range(len(chars) + 1):
        if end == len(chars) or chars[end] == " ":
            i, j = start, end - 1
            while i < j:
                chars[i], chars[j] = chars[j], chars[i]
                i, j = i + 1, j - 1
            start = end + 1
    return "".join(chars)''',
  ['''
def f(sentence):
    return sentence[::-1]''', '''
def f(sentence):
    return " ".join(sentence.split(" ")[::-1])'''],
  ["What stays, and what changes?", "The order of the words stays, the letters inside change.", "Split at the spaces, reverse every word with a slice and join the words with spaces again."],
  [["good tea now"], ["a"]], ["doog, aet and won.", "One letter stays the same."],
  lambda: [["ab"], ["a b"], ["ab cd"], ["abc a"]] + [[" ".join(words(n, 6, "abcd"))] for n in (2, 3, 5, 9, 20, 60, 2000)],
  ["1 <= len(sentence) <= 50000"], "O(n)", "O(n)")

E("transpose-matrix", "rows-become-columns", "Rows Become Columns", "arrays", "matrix-walk",
  "Turn a grid so that its first row becomes the first column, its second row the second column, and so on. Return the new grid.",
  '''
def f(grid):
    return [[row[c] for row in grid] for c in range(len(grid[0]))]''', '''
def f(grid):
    return [list(column) for column in zip(*grid)]''',
  [(("range(len(grid[0]))", "range(len(grid))"), "misread"), '''
def f(grid):
    return grid[::-1]'''],
  ["Which size does the new grid have?", "As many rows as the old one had columns.", "For every column c of the old grid, collect the value at c from every row. This is row c of the new grid."],
  [[[[5, 8, 1], [2, 9, 4]]], [[[7]]]], ["The first column 5, 2 becomes the first row.", "One field stays."],
  lambda: [[[[1, 2]]], [[[1], [2]]], [[[1, 2], [3, 4]]]] + [[grid(n, m, -9, 9)] for n, m in ((2, 3), (3, 2), (3, 3), (4, 7), (9, 5), (1, 20), (60, 40))],
  ["1 <= rows, columns <= 1000"], "O(rows * columns)", "O(rows * columns)")

E("duplicate-zeros", "double-the-zeros", "Every Zero Twice", "two-pointers", "opposite-ends",
  "Change the list `numbers` itself: write every 0 twice and push the numbers behind it to the right. The length stays the same, so numbers at the end fall out. The function returns nothing.",
  '''
def f(numbers):
    zeros = numbers.count(0)
    # Go from the back, so that no number is overwritten too early.
    for i in range(len(numbers) - 1, -1, -1):
        target = i + zeros
        if target < len(numbers):
            numbers[target] = numbers[i]
        if numbers[i] == 0:
            zeros -= 1
            if target - 1 < len(numbers):
                numbers[target - 1] = 0''', '''
def f(numbers):
    new = []
    for number in numbers:
        new += [0, 0] if number == 0 else [number]
    numbers[:] = new[:len(numbers)]''',
  ['''
def f(numbers):
    for i in range(len(numbers)):
        if numbers[i] == 0:
            numbers.insert(i, 0)
            numbers.pop()''', '''
def f(numbers):
    new = []
    for number in numbers:
        new += [0, 0] if number == 0 else [number]
    numbers = new[:len(numbers)]'''],
  ["Where does the number at place i end up?", "At i plus the number of zeros before it.", "Count the zeros. Walk from the back to the front and move every number to its new place, if this is still inside the list. A zero is written twice. An easy way uses a second list and copies it back with numbers[:] =."],
  [[[4, 0, 7, 0, 5]], [[1, 2]]], ["4 0 0 7 0, and the rest falls out.", "There is no zero."],
  lambda: [[[0]], [[0, 0]], [[1, 0]], [[0, 1]], [[0, 0, 0]], [[1, 0, 2, 3, 0, 4, 5, 0]]] + [[ints(n, 0, m)] for n, m in ((6, 2), (10, 3), (25, 4), (80, 5), (9000, 4))],
  ["1 <= len(numbers) <= 10000", "0 <= numbers[i] <= 9"], "O(n)", "O(1)", compare="mutated_first_arg")

E("integer-break", "best-rope-pieces", "The Best Pieces of Rope", "dynamic-programming", "linear-dp",
  "A rope of `n` metres must be cut into at least two pieces of whole metres. Multiply the lengths of all pieces. Return the largest possible product.",
  '''
def f(n):
    # best[k] is the largest product for k metres, cut at least once.
    best = [0] * (n + 1)
    for size in range(2, n + 1):
        for first in range(1, size):
            rest = size - first
            # The rest can stay in one piece or be cut again.
            best[size] = max(best[size], first * rest, first * best[rest])
    return best[n]''', '''
def f(n):
    if n < 4:
        return n - 1
    product = 1
    while n > 4:
        product *= 3
        n -= 3
    return product * n''',
  [(("first * rest, first * best[rest]", "first * best[rest]"), "misread"), (("first * rest, first * best[rest]", "first * rest"), "misread")],
  ["After you cut off the first piece, which two choices are there for the rest?", "Leave it whole or cut it again.", "Work out the best product for every length from 2 up. Try each first piece and take the larger of rest and best[rest]. Pieces of 3 turn out to be the best."],
  [[8], [3]], ["3 * 3 * 2.", "1 * 2, because one cut is a must."],
  lambda: [[n] for n in (2, 4, 5, 6, 7, 9, 10, 13, 20, 35, 58)], ["2 <= n <= 58"], "O(n * n)", "O(n)")

E("reverse-pairs", "twice-as-heavy-before", "More Than Twice as Heavy", "arrays", "rewrite-in-place",
  "Return the number of pairs of places i < j for which `weights[i]` is more than twice `weights[j]`. The list can be long, so checking every pair is too slow. Weights can be negative.",
  '''
def f(weights):
    def count(part):
        if len(part) < 2:
            return part, 0
        middle = len(part) // 2
        left, a = count(part[:middle])
        right, b = count(part[middle:])
        pairs, j = a + b, 0
        # Both halves are sorted, so j only moves forward.
        for weight in left:
            while j < len(right) and weight > 2 * right[j]:
                j += 1
            pairs += j
        return sorted(left + right), pairs
    return count(weights)[1]''', '''
def f(weights):
    seen, pairs = [], 0
    for weight in weights:
        pairs += len(seen) - bisect_right(seen, 2 * weight)
        insort(seen, weight)
    return pairs''',
  [(("weight > 2 * right[j]", "weight >= 2 * right[j]"), "off_by_one"), (("pairs, j = a + b, 0", "pairs, j = 0, 0"), "wrong_return")],
  ["If both halves of the list are done, which pairs are still missing?", "Those with one place in the left and one in the right half.", "Use merge sort. When both halves are sorted, walk through the left half and move a pointer in the right half as long as the rule holds. Add the pointer for each number. Then merge."],
  [[[9, 2, 5, 4, 1]], [[4, 2]]], ["9 with 2, 4 and 1, and 5 and 4 with 1.", "4 is exactly twice 2, not more."],
  lambda: [[[1]], [[3, 1]], [[1, 3]], [[-5, -5]], [[5, 4, 3, 2, 1]], [[2, 4, 3, 5, 1]]] + [[ints(n, -m, m)] for n, m in ((5, 9), (9, 20), (25, 30), (80, 50))] + [[ints(9000, -10**6, 10**6)], [list(range(9000, 0, -1))]],
  ["1 <= len(weights) <= 50000"], "O(n log n)", "O(n)")

E("lexicographical-numbers", "dictionary-page-numbers", "Numbers in Dictionary Order", "trees", "tree-depth-first",
  "Return all numbers from 1 to `n`, sorted like words in a dictionary: 1, 10, 11, 2 and so on. Try to do it without a sort function.",
  '''
def f(n):
    result = []
    number = 1
    for _ in range(n):
        result.append(number)
        if number * 10 <= n:
            # Go deeper: 1, 10, 100.
            number *= 10
        else:
            # Go to the next sibling, or up and then on.
            while number % 10 == 9 or number + 1 > n:
                number //= 10
            number += 1
    return result''', '''
def f(n):
    return sorted(range(1, n + 1), key=str)''',
  ['''
def f(n):
    return list(range(1, n + 1))''', (("while number % 10 == 9 or number + 1 > n", "while number % 10 == 9"), "misread")],
  ["Think of a tree: under 1 stand 10 to 19, under 10 stand 100 to 109. Which walk is the dictionary order?", "First the node, then everything below it, then the next one.", "From a number go to number * 10 if this is not too large. Otherwise add 1. If the last digit is 9 or n is reached, first go up by dividing by 10."],
  [[13], [4]], ["10, 11, 12 and 13 stand between 1 and 2.", "One digit each."],
  lambda: [[1], [9], [10], [11], [20], [25], [99], [100], [101], [230], [5000]], ["1 <= n <= 50000"], "O(n)", "O(1) besides the answer")

E("time-needed-to-buy-tickets", "ice-cream-queue-wait", "Waiting for the Last Ice Cream", "others", "simulation",
  "People stand in a queue for ice cream, and `wants[i]` is how many person i wants. Everybody can buy only one at a time, which takes one minute. Whoever wants more goes back to the end of the queue, the others leave. Return the number of minutes until the person who stands at place `k` at the start has all of theirs.",
  '''
def f(wants, k):
    minutes = 0
    for i, want in enumerate(wants):
        # People behind k do not buy any more after the last round of k.
        rounds = wants[k] if i <= k else wants[k] - 1
        minutes += min(want, rounds)
    return minutes''', '''
def f(wants, k):
    queue = deque(enumerate(wants))
    minutes = 0
    while True:
        i, want = queue.popleft()
        minutes += 1
        if want > 1:
            queue.append((i, want - 1))
        elif i == k:
            return minutes''',
  [(("wants[k] if i <= k else wants[k] - 1", "wants[k]"), "off_by_one"), (("i <= k", "i < k"), "off_by_one")],
  ["How often does each other person buy before person k is done?", "At most as often as k, and one time less if they stand behind k.", "Playing the queue works. Faster: for everybody up to k add min(want, wants[k]), and for everybody behind k add min(want, wants[k] - 1)."],
  [[[3, 1, 2, 4], 2], [[5], 0]], ["The first round takes 4 minutes, in the second one person 0 and then person 2 buy.", "Five minutes alone."],
  lambda: [[[1, 1], 0], [[1, 1], 1], [[2, 3, 2], 2], [[5, 1, 1, 1], 0], [[1, 9, 9], 0]] + [(lambda a: [a, r(0, len(a) - 1)])(ints(n, 1, m)) for n, m in ((4, 5), (6, 9), (12, 9), (40, 20), (100, 100))],
  ["1 <= len(wants) <= 100", "1 <= wants[i] <= 100", "0 <= k < len(wants)"], "O(n)", "O(1)")

E("find-words-that-can-be-formed-by-characters", "magnet-letters-fridge", "Words from Magnet Letters", "hashing", "counting",
  "On the fridge are the magnet letters `letters`. A word can be laid if there are enough magnets for it. After each word all magnets go back. Return the sum of the lengths of all entries of `words` that can be laid.",
  '''
def f(words, letters):
    have = Counter(letters)
    # Subtracting counters keeps only the letters that are missing.
    return sum(len(word) for word in words if not Counter(word) - have)''', '''
def f(words, letters):
    return sum(len(w) for w in words if all(w.count(c) <= letters.count(c) for c in w))''',
  ['''
def f(words, letters):
    return sum(len(w) for w in words if set(w) <= set(letters))''', (("sum(len(word) for", "sum(1 for"), "wrong_return")],
  ["What must be true for each letter of a word?", "It may not appear more often in the word than on the fridge.", "Count the magnets once. For each word count its letters and compare. Add the length if nothing is missing."],
  [[["tea", "eat", "tree", "at"], "aet"], [["zoo"], "zo"]], ["tree needs two e and an r.", "One o is missing."],
  lambda: [[["a"], "a"], [["a"], "b"], [["aa"], "a"], [["ab", "ba"], "ab"]] + [[words(n, 5, "abcd"), word(m, "abcd")] for n, m in ((4, 5), (7, 6), (15, 8), (40, 9), (90, 5))] + [[words(1000, 20, "abcdefgh"), word(60, "abcdefgh")]],
  ["1 <= len(words) <= 1000", "1 <= len(words[i]), len(letters) <= 100"], "O(total length)", "O(1)")

E("longest-strictly-increasing-or-strictly-decreasing-subarray", "one-way-slope", "The Longest One-Way Slope", "arrays", "one-pass",
  "Return the length of the longest piece of the list without gaps that only rises or only falls. Two equal neighbours end every slope. One number alone has length 1.",
  '''
def f(heights):
    longest = up = down = 1
    for before, now in zip(heights, heights[1:]):
        up = up + 1 if now > before else 1
        down = down + 1 if now < before else 1
        longest = max(longest, up, down)
    return longest''', '''
def f(heights):
    n = len(heights)
    def fine(part):
        return part == sorted(set(part)) or part == sorted(set(part), reverse=True)
    return max(j - i for i in range(n) for j in range(i + 1, n + 1) if fine(heights[i:j]))''',
  [(("longest = max(longest, up, down)", "longest = max(longest, up)"), "misread"), (("now > before", "now >= before"), "off_by_one")],
  ["Which two lengths can you carry at the same time?", "The current rise and the current fall.", "For each pair of neighbours, one of the two lengths grows and the other starts again at 1. With equal neighbours both start again. Keep the largest value."],
  [[[4, 6, 7, 5, 3, 1, 1]], [[2, 2]]], ["7, 5, 3, 1 are four numbers that fall.", "Equal neighbours."],
  lambda: [[[1]], [[1, 2]], [[2, 1]], [[1, 2, 3, 2]], [[3, 2, 1, 2]], [[3, 3, 3, 3]]] + [[ints(n, 1, 9)] for n in (5, 9, 20, 50)] + [[ints(50, 1, 50)]],
  ["1 <= len(heights) <= 50"], "O(n)", "O(1)")

E("string-matching-in-an-array", "words-inside-words", "Words Inside Other Words", "others", "text-matching",
  "All entries of `words` are different. Return those that are part of another entry without a gap, like `art` in `party`. Any order is fine.",
  '''
def f(words):
    found = []
    for i, small in enumerate(words):
        if any(small in large for j, large in enumerate(words) if i != j):
            found.append(small)
    return found''', '''
def f(words):
    # Between two signs that are in no word, every word can be found again.
    line = "#" + "#".join(words) + "#"
    return [w for w in words if line.count(w) > 1 or line.find(w, line.find(w) + 1) >= 0]''',
  [((" if i != j", ""), "misread"), (("small in large", "large.startswith(small)"), "misread")],
  ["How do you test if one word is inside another?", "With `in`. But every word is inside itself.", "Compare each word with all others, but not with itself. If one of them contains it, add it once."],
  [[["art", "party", "par", "tea"]], [["ab", "ba"]]], ["art and par are inside party.", "Neither is inside the other."],
  lambda: [[["a"]], [["a", "ab"]], [["abc", "b"]], [["a", "b", "c"]], [["a", "aa", "aaa"]]] + [[sorted({word(r(1, 4), "abc") for _ in range(n)}, key=lambda _: random.random())] for n in (4, 7, 12, 30)] + [[sorted({word(r(3, 9), "abcd") for _ in range(100)})]],
  ["1 <= len(words) <= 100", "1 <= len(words[i]) <= 30"], "O(n * n * length)", "O(n)", compare="return_unordered")

E("stone-game-ii", "growing-greedy-handfuls", "Handfuls That Grow", "dynamic-programming", "state-dp",
  "Alice and Bob take turns, and Alice begins. In front of them is a row of piles with coins. M is 1 at the start. In a turn a player takes the first X piles that are left, with 1 <= X <= 2 * M, and then M becomes the larger of M and X. Both play as well as possible. Return the largest number of coins that Alice can get.",
  '''
def f(piles):
    # left[i] is the number of coins from pile i to the end.
    left = [*accumulate(piles[::-1])][::-1] + [0]
    @cache
    def best(i, m):
        # The most coins for the player whose turn it is.
        if i + 2 * m >= len(piles):
            return left[i]
        return max(left[i] - best(i + x, max(m, x)) for x in range(1, 2 * m + 1))
    return best(0, 1)''', '''
def f(piles):
    n = len(piles)
    # lead[i][m] is how many coins more the player at pile i gets than the other one.
    lead = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for m in range(1, n + 1):
            lead[i][m] = max(sum(piles[i:i + x]) - lead[i + x][max(m, x)] for x in range(1, min(2 * m, n - i) + 1))
    return (sum(piles) + lead[0][1]) // 2''',
  [(("range(1, 2 * m + 1)", "range(1, m + 1)"), "misread"), (("best(i + x, max(m, x))", "best(i + x, x)"), "misread")],
  ["What does the rest of the game depend on?", "Only on the first pile that is left and on M.", "If a player takes X piles, the other one gets the best result of what is left. So the player gets all coins from here on minus this result. Try every X and remember the results."],
  [[[4, 6, 3, 8, 5]], [[7]]], ["Alice takes 4, Bob takes 6, Alice takes 3 and 8, and Bob gets the last 5.", "She takes everything."],
  lambda: [[[1, 2]], [[1, 1, 9]], [[2, 7, 9, 4, 4]], [[1, 2, 3, 4, 5, 100]]] + [[ints(n, 1, 30)] for n in (4, 6, 7, 9, 14, 30)] + [[ints(100, 1, 10**4)]],
  ["1 <= len(piles) <= 100", "1 <= piles[i] <= 10000"], "O(n * n * n)", "O(n * n)")

def park(n, m, walls):
    cells = random.sample(range(n * m), walls + 2)
    g = [[0] * m for _ in range(n)]
    for v, c in zip([1, 2] + [-1] * walls, cells): g[c // m][c % m] = v
    return [g]

E("unique-paths-iii", "mow-every-lawn-tile", "Over Every Tile Once", "backtracking", "constraint-search",
  "A small yard is a grid: 1 is the start, 2 is the end, 0 is grass and -1 is a tree. You walk up, down, left or right. Return the number of ways from the start to the end that cross every grass field exactly once and never touch a tree.",
  '''
def f(yard):
    rows, columns = len(yard), len(yard[0])
    fields = [(r, c) for r in range(rows) for c in range(columns)]
    start = next(p for p in fields if yard[p[0]][p[1]] == 1)
    grass = sum(yard[r][c] == 0 for r, c in fields)
    def walk(r, c, left):
        if not (0 <= r < rows and 0 <= c < columns) or yard[r][c] == -1:
            return 0
        if yard[r][c] == 2:
            return int(left == 0)
        old = yard[r][c]
        # Block this field while we go on, and free it afterwards.
        yard[r][c] = -1
        left -= old == 0
        ways = walk(r + 1, c, left) + walk(r - 1, c, left) + walk(r, c + 1, left) + walk(r, c - 1, left)
        yard[r][c] = old
        return ways
    return walk(*start, grass)''', '''
def f(yard):
    free = {(r, c) for r, row in enumerate(yard) for c, v in enumerate(row) if v >= 0}
    find = lambda v: next((r, c) for r, row in enumerate(yard) for c, x in enumerate(row) if x == v)
    end = find(2)
    states = Counter({(find(1), frozenset(free - {find(1)})): 1})
    for _ in range(len(free) - 1):
        new = Counter()
        for ((r, c), left), n in states.items():
            for p in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if p in left and (p != end or len(left) == 1):
                    new[p, left - {p}] += n
        states = new
    return sum(states.values())''',
  [(("int(left == 0)", "1"), "misread"), (("        yard[r][c] = old\n", ""), "changed_while_looping")],
  ["How do you know at the end that you have crossed every field?", "Count the grass before you start, and count down on the way.", "Try all four directions. Mark a field as blocked before you go on, and free it when you come back. At the end field, a way counts only if no grass is left."],
  [[[[1, 0, 0], [0, 0, 0], [0, 0, 2]]], [[[0, 1], [2, 0]]]], ["Two ways go through every row or every column in turn.", "No way crosses both grass fields."],
  lambda: [[[[1, 2]]], [[[1, 0, 2]]], [[[1, -1, 2]]], [[[1, 0], [0, 2]]], [[[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 2, -1]]]] + [park(n, m, k) for n, m, k in ((2, 3, 0), (3, 3, 1), (3, 4, 1), (4, 4, 3), (2, 7, 1), (4, 4, 0))],
  ["1 <= rows, columns", "rows * columns <= 20"], "O(3 to the power of the number of fields)", "O(rows * columns)")

E("number-of-subsequences-that-satisfy-the-given-sum-condition", "calm-song-choices", "Quiet and Loud Songs", "two-pointers", "opposite-ends",
  "Choose one or more songs from `volumes`. The quietest and the loudest of the chosen songs may add up to at most `limit`. If only one song is chosen, it counts as both. Return the number of possible choices modulo 1000000007. Choices with different places are different.",
  '''
def f(volumes, limit):
    mod = 1000000007
    volumes = sorted(volumes)
    left, right, total = 0, len(volumes) - 1, 0
    while left <= right:
        if volumes[left] + volumes[right] <= limit:
            # The quietest song is fixed. Each of the others may come or not.
            total = (total + pow(2, right - left, mod)) % mod
            left += 1
        else:
            right -= 1
    return total''', '''
def f(volumes, limit):
    volumes = sorted(volumes)
    total = 0
    for i, low in enumerate(volumes):
        end = bisect_right(volumes, limit - low)
        if end > i:
            total += 2 ** (end - i - 1)
    return total % (10**9 + 7)''',
  [(("while left <= right", "while left < right"), "off_by_one"), (("pow(2, right - left, mod)", "pow(2, right - left + 1, mod)"), "off_by_one")],
  ["Does the order of the songs matter for the quietest and the loudest?", "No. So you may sort them.", "Fix the quietest song with the left pointer. Move the right pointer until the loudest allowed song. All songs between them are free: each can be chosen or not, which gives 2 to the power of their number."],
  [[[4, 1, 6], 7], [[5], 9]], ["1 alone, 1 4, 1 6 and 1 4 6. 4 + 4 is already 8.", "5 + 5 is 10."],
  lambda: [[[1], 2], [[1], 1], [[2, 2], 4], [[3, 3, 6, 8], 10], [[2, 3, 3, 4, 6, 7], 12]] + [[ints(n, 1, 30), r(10, 55)] for n in (4, 6, 10, 30, 80)] + [[ints(9000, 1, 10**6), 10**6]],
  ["1 <= len(volumes) <= 100000", "1 <= volumes[i], limit <= 1000000"], "O(n log n)", "O(n)")

E("palindrome-pairs", "two-words-one-mirror", "Two Words Make a Mirror", "hashing", "hash-lookup",
  "All entries of `words` are different, and one of them can be empty. Return all pairs `[i, j]` with i != j for which `words[i] + words[j]` reads the same from both sides. The pairs may come in any order.",
  '''
def f(words):
    place = {word: i for i, word in enumerate(words)}
    pairs = []
    for i, word in enumerate(words):
        for cut in range(len(word) + 1):
            front, back = word[:cut], word[cut:]
            # The other word must be the mirror of one part, and the rest a mirror in itself.
            if back == back[::-1]:
                j = place.get(front[::-1], i)
                if j != i:
                    pairs.append([i, j])
            # With cut 0 this would find the same pair twice.
            if cut and front == front[::-1]:
                j = place.get(back[::-1], i)
                if j != i:
                    pairs.append([j, i])
    return pairs''', '''
def f(words):
    return [[i, j] for i, a in enumerate(words) for j, b in enumerate(words) if i != j and a + b == (a + b)[::-1]]''',
  [(("if cut and front", "if front"), "wrong_duplicates"), '''
def f(words):
    place = {word: i for i, word in enumerate(words)}
    return [[i, place[w[::-1]]] for i, w in enumerate(words) if place.get(w[::-1], i) != i]'''],
  ["If you know one word, what must the other one look like?", "It is the mirror of a part at the start or the end of the word, and the rest is a mirror itself.", "Store the place of each word in a dictionary. Cut every word at every place. If the back part is a mirror, look for the mirror of the front part, and the other way round. Take care that no pair is found twice."],
  [[["no", "on", "ono", ""]], [["ab", "cd"]]], ["no + on, on + no, on + ono and ono + no. ono also works with the empty word on both sides.", "No pair fits."],
  lambda: [[["a", ""]], [["a", "b"]], [["ab", "ba", "a"]], [["abc", "ba"]], [["", "aa", "ab"]]] + [[sorted({word(r(0, 4), "ab") for _ in range(n)}, key=lambda _: random.random())] for n in (4, 7, 12, 25)] + [[sorted({word(r(1, 6), "abc") for _ in range(80)})], [sorted({word(r(4, 9), "abcdef") for _ in range(3000)})]],
  ["1 <= len(words) <= 5000", "0 <= len(words[i]) <= 300"], "O(n * length * length)", "O(total length)", compare="return_unordered")

E("reduce-array-size-to-the-half", "clear-half-the-shelf", "Clear Half of the Shelf", "heap", "top-k",
  "The list has an even number of books, given by their kind. If you choose a kind, all books of this kind leave the shelf. Return the smallest number of kinds you must choose so that at least half of the books are gone.",
  '''
def f(books):
    gone = kinds = 0
    # The kinds with the most books first.
    for count in sorted(Counter(books).values(), reverse=True):
        gone += count
        kinds += 1
        if gone * 2 >= len(books):
            return kinds''', '''
def f(books):
    left, need = list(books), len(books) // 2
    kinds = 0
    while len(left) > need:
        kind = max(set(left), key=left.count)
        left = [b for b in left if b != kind]
        kinds += 1
    return kinds''',
  [((", reverse=True", ""), "wrong_order"), (("gone * 2 >= len(books)", "gone * 2 > len(books)"), "off_by_one")],
  ["Which kind would you remove first?", "The one with the most books.", "Count the books of each kind. Go through the counts from large to small and add them up until half of the books are gone."],
  [[[3, 3, 8, 8, 8, 1, 5, 2]], [[4, 4]]], ["8 and 3 remove five of eight books.", "One kind removes everything."],
  lambda: [[[1, 2]], [[1, 2, 3, 4]], [[1, 1, 2, 3]], [[7, 7, 7, 7, 7, 7]]] + [[ints(n, 1, m)] for n, m in ((6, 4), (10, 5), (20, 15), (60, 20), (90, 90), (9000, 3000))],
  ["2 <= len(books) <= 100000, an even number"], "O(n log n)", "O(n)")

def islands(n, m, p):
    a = [[int(random.random() < p) for _ in range(m)] for _ in range(n)]
    return [a, [[int(v and random.random() < .8 or random.random() < .06) for v in row] for row in a]]

E("count-sub-islands", "islands-on-old-map", "Islands on the Old Map", "graphs", "flood-fill",
  "`old` and `new` are two maps of the same sea, with 1 for land and 0 for water. Land fields that touch up, down, left or right form an island. Return how many islands of the new map lie completely on land of the old map.",
  '''
def f(old, new):
    rows, columns = len(new), len(new[0])
    new = [row[:] for row in new]
    found = 0
    for start in product(range(rows), range(columns)):
        if new[start[0]][start[1]] == 0:
            continue
        stack, inside = [start], True
        new[start[0]][start[1]] = 0
        while stack:
            r, c = stack.pop()
            # Go on even after a miss, so that the whole island is marked.
            if old[r][c] == 0:
                inside = False
            for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= a < rows and 0 <= b < columns and new[a][b]:
                    new[a][b] = 0
                    stack.append((a, b))
        found += inside
    return found''', '''
def f(old, new):
    land = {(r, c) for r, row in enumerate(new) for c, v in enumerate(row) if v}
    boss = {p: p for p in land}
    def find(p):
        while boss[p] != p:
            boss[p] = boss[boss[p]]
            p = boss[p]
        return p
    for r, c in land:
        for q in ((r + 1, c), (r, c + 1)):
            if q in land:
                boss[find(q)] = find((r, c))
    bad = {find((r, c)) for r, c in land if not old[r][c]}
    return len({find(p) for p in land} - bad)''',
  [(("            if old[r][c] == 0:\n                inside = False\n", "            inside = old[r][c] == 1\n"), "misread"), (("found += inside", "found += 1"), "misread")],
  ["When does an island of the new map count?", "If every one of its fields is land on the old map.", "Flood fill each island of the new map. For each field check the old map. One field in the water is enough to spoil the island, but keep on marking the rest."],
  [[[[1, 1, 0], [0, 1, 0], [1, 0, 0]], [[1, 1, 0], [0, 0, 0], [1, 0, 1]]], [[[0]], [[1]]]], ["The two on the left lie on old land, the one in the corner does not.", "Here was water before."],
  lambda: [[[[1]], [[1]]], [[[1]], [[0]]], [[[1, 0, 1]], [[1, 1, 1]]], [[[1, 1], [1, 1]], [[1, 0], [0, 1]]]] + [islands(n, m, p) for n, m, p in ((3, 4, .6), (5, 5, .6), (6, 8, .7), (12, 12, .7), (20, 20, .6), (90, 90, .75))],
  ["1 <= rows, columns <= 500"], "O(rows * columns)", "O(rows * columns)")

E("maximum-element-after-decreasing-and-rearranging", "steps-of-one-stairs", "Stairs without Big Steps", "greedy", "sort-then-pick",
  "You have blocks with the heights `blocks`. You may put them in any order and make any of them lower, but not below 1. The first block must have height 1, and neighbours may differ by at most 1. Return the largest height that any block can have in the end.",
  '''
def f(blocks):
    height = 0
    for block in sorted(blocks):
        # Go one step up if the block is high enough.
        if block > height:
            height += 1
    return height''', '''
def f(blocks):
    row = sorted(blocks)
    row[0] = 1
    for i in range(1, len(row)):
        row[i] = min(row[i], row[i - 1] + 1)
    return max(row)''',
  [(("sorted(blocks)", "blocks"), "wrong_order"), (("block > height", "block >= height"), "off_by_one"), '''
def f(blocks):
    return len(set(blocks))'''],
  ["In which order would you lay the blocks?", "From low to high, so that every block helps as much as possible.", "Sort the blocks. The first one becomes 1. Each next one becomes the smaller of its own height and one more than the block before. The last value is the answer."],
  [[[6, 2, 2, 9]], [[7]]], ["1, 2, 3, 4.", "The first block must be 1."],
  lambda: [[[1]], [[1, 1, 1]], [[2, 2, 1, 2, 1]], [[100, 1, 1000]], [[1, 2, 3, 4, 5]]] + [[ints(n, 1, m)] for n, m in ((5, 4), (9, 7), (20, 15), (60, 40), (90, 1000), (9000, 6000))],
  ["1 <= len(blocks) <= 100000", "1 <= blocks[i] <= 1000000000"], "O(n log n)", "O(n)")
