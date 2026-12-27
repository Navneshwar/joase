import random
r = random.randint
P = []
def E(**k): P.append(k)


def problem(id, slug, method, level, args, statement, primary, reference, mutation,
            examples, reasons, extra, hints, limits, time, space, **options):
    signature = "def " + id.replace("-", "_") + "(" + args + "):\n"
    E(id=id, title=id.replace("-", " ").title(), topic=topic, method=method, level=level,
      leetcode=slug, statement=statement, solution=signature + primary.strip("\n"),
      second=signature + reference.strip("\n"), wrong=[(mutation[:2], mutation[2])],
      shown=examples, whys=reasons, more=extra, hints=hints, limits=[limits],
      time=time, space=space, **options)


def grid(rows, cols, lo, hi):
    return [[r(lo, hi) for _ in range(cols)] for _ in range(rows)]


def grids(lo, hi):
    return [[grid(a, b, lo, hi)] for a, b in
            [(1, 4), (5, 1), (2, 3), (3, 2), (4, 5), (6, 6), (9, 4), (16, 20), (90, 100)]]


topic = "graphs"
steps = """    def neighbors(i, j):
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < rows and 0 <= b < cols:
                yield a, b
"""
dims = "    rows, cols = len(tiles), len(tiles[0])\n"
sets = """    parent = list(range(n))
    def root(x):
        while x != parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
"""


problem("clover-patch", "max-area-of-island", "flood-fill", "medium", "tiles",
"A gardener marks clover with 1 and bare soil with 0 in a rectangular map called `tiles`. Squares sharing a side belong to the same patch if both hold clover. Return the number of squares in the largest connected patch, or 0 if there is no clover.",
dims + steps + """    seen = set()
    largest = 0
    for i in range(rows):
        for j in range(cols):
            if not tiles[i][j] or (i, j) in seen:
                continue
            pending = [(i, j)]
            seen.add((i, j))
            area = 0
            while pending:
                cell = pending.pop()
                area += 1
                for a, b in neighbors(*cell):
                    if tiles[a][b] and (a, b) not in seen:
                        seen.add((a, b))
                        pending.append((a, b))
            largest = max(largest, area)
    return largest""",
dims + "    n = rows * cols\n" + sets + """    counts = Counter()
    for i in range(rows):
        for j in range(cols):
            if tiles[i][j]:
                cell = i * cols + j
                if i and tiles[i-1][j]:
                    parent[root(cell-cols)] = root(cell)
                if j and tiles[i][j-1]:
                    parent[root(cell-1)] = root(cell)
    for i in range(rows):
        for j in range(cols):
            if tiles[i][j]:
                counts[root(i*cols+j)] += 1
    return max(counts.values(), default=0)""",
("largest = max(largest, area)", "largest += area", "misread"),
[[[[1,0,1],[1,1,0]]], [[[0]]]], ["Three clover squares meet by sides. The top right square stands alone.", "There is only soil."],
lambda: [[[[1]]], [[[1,0],[0,1]]]] + grids(0,1),
["Can you mark every square of one patch before counting another?", "Flood-fill from each unseen clover square.", "Count squares as you visit them. Keep the largest completed count."],
"1 to 100 rows and columns.", "O(rows * cols)", "O(rows * cols)")

problem("quilt-binding", "island-perimeter", "flood-fill", "easy", "tiles",
"A quilter lays out fabric squares (1) and gaps (0) on a rectangular board. Return the total length of binding needed for all the fabric in `tiles`. Count one unit for each fabric side facing a gap or the outside, including sides around enclosed gaps.",
dims + """    length = 0
    for i in range(rows):
        for j in range(cols):
            if tiles[i][j]:
                length += 4
                # Each shared seam removes two exposed sides.
                if i and tiles[i-1][j]:
                    length -= 2
                if j and tiles[i][j-1]:
                    length -= 2
    return length""",
dims + steps + """    return sum(4 - sum(tiles[a][b] for a, b in neighbors(i, j))
               for i in range(rows) for j in range(cols) if tiles[i][j])""",
("length -= 2","length -= 1","misread"), [[[[1,1],[0,1]]], [[[0,1,0,1]]]],
["The three squares have two shared seams, leaving eight exposed sides.", "Each separate square needs four units."],
lambda: [[[[0]]], [[[1]]], [[[1,1,1],[1,0,1],[1,1,1]]]] + grids(0,1),
["How much binding do two squares save when they touch?", "Count four sides per fabric square and subtract shared sides.", "Check only the square above and the one to the left. Each seam found this way removes two units."],
"1 to 100 rows and columns.", "O(rows * cols)", "O(1)")

def arcs(n, chance, directed=True):
    return [[a,b] for a in range(n) for b in range(n) if
            (a != b if directed else a < b) and r(1,100) <= chance]


def net_cases():
    return [[n,arcs(n,p)] for n,p in [(2,0),(2,100),(3,20),(4,40),(5,8),(6,10),(8,15),(12,5)]]


problem("kiln-checklist","course-schedule-ii","topological-sort","medium","n, before",
"A potter must finish each of the `n` jobs numbered 0 through `n - 1` once. Each pair [a, b] in `before` means finish a before starting b. Return the lexicographically smallest valid list of job numbers: at the first differing position prefer the smaller number. Return [] if the rules form a cycle.",
"""    after = [[] for _ in range(n)]
    need = [0] * n
    for a, b in before:
        after[a].append(b)
        need[b] += 1
    ready = [i for i in range(n) if need[i] == 0]
    order = []
    while ready:
        a = heappop(ready)
        order.append(a)
        for b in after[a]:
            need[b] -= 1
            if need[b] == 0:
                heappush(ready, b)
    return order if len(order) == n else []""",
"""    needs = [set() for _ in range(n)]
    for a, b in before:
        needs[b].add(a)
    done = set()
    order = []
    while len(done) < n:
        for b in range(n):
            if b not in done and needs[b] <= done:
                done.add(b)
                order.append(b)
                break
        else:
            return []
    return order""",
("a = heappop(ready)","a = ready.pop()","wrong_order"), [[4,[[1,0],[0,3]]],[3,[[1,2],[2,1]]]],
["Jobs 1 and 2 start ready. Finishing 1 makes 0 the smallest ready job.", "Jobs 1 and 2 each wait for the other."],
lambda: [[1,[]],[2400,[[i,i-1] for i in range(1,2400)]]] + net_cases(),
["Which jobs may legally go next?", "Use a topological sort with a min-heap.", "Release a job when its last prerequisite finishes. If the heap empties early, a cycle remains."],
"1 <= n <= 3000. Pairs are distinct.", "O((n + edges) log(n + 1))","O(n + edges)")

problem("nearest-drain","01-matrix","breadth-first-search","medium","tiles",
"On a rectangular floor, 0 marks a drain and 1 marks an ordinary tile. From any tile you can move one step to a tile sharing a side. Return a grid the same shape as `tiles`, giving the fewest steps from each tile to any drain. There is at least one drain.",
dims + steps + """    distance = [[-1] * cols for _ in range(rows)]
    queue = deque()
    for i in range(rows):
        for j in range(cols):
            if tiles[i][j] == 0:
                distance[i][j] = 0
                queue.append((i, j))
    while queue:
        i, j = queue.popleft()
        for a, b in neighbors(i, j):
            if distance[a][b] == -1:
                distance[a][b] = distance[i][j] + 1
                queue.append((a, b))
    return distance""",
dims + """    drains = [(i,j) for i in range(rows) for j in range(cols) if not tiles[i][j]]
    return [[min(abs(i-a) + abs(j-b) for a,b in drains) for j in range(cols)] for i in range(rows)]""",
("i, j = queue.popleft()","i, j = queue.pop()","wrong_structure"), [[[[1,1,0],[0,1,1]]], [[[0,1,1,1]]]],
["The two middle tiles each touch a drain on one side.", "Distances grow by one at each step to the right."],
lambda: [[[[0]]], [[[0,1,1,1,0]]]] + [[[[0]+g[0][0][1:]]+g[0][1:]] for g in grids(0,1)],
["Where is the distance known before taking any steps?", "Start a breadth-first search at every drain together.", "Set each drain to zero. Give each new neighbor one more than the distance of the tile that reached it."],
"1 to 100 rows and columns.","O(rows * cols)","O(rows * cols)")

def contact(n):
    links = arcs(n,25,False)
    links = {tuple(pair) for pair in links}
    return [[int(i == j or (min(i,j),max(i,j)) in links) for j in range(n)] for i in range(n)]


problem("radio-circles","number-of-provinces","union-find","medium","contact",
"A square table `contact` lists the radios at a fair. Entry [i][j] is 1 if radios i and j can talk directly and 0 otherwise. Contact works both ways, and each radio can reach itself. Radios belong to one circle if a message can pass between them through any number of radios. Return the number of circles.",
"    n = len(contact)\n" + sets + """    circles = n
    for i in range(n):
        for j in range(i):
            if contact[i][j] and root(i) != root(j):
                parent[root(i)] = root(j)
                circles -= 1
    return circles""",
"""    unseen = set(range(len(contact)))
    count = 0
    while unseen:
        count += 1
        stack = [unseen.pop()]
        while stack:
            row = contact[stack.pop()]
            found = {j for j in unseen if row[j]}
            stack.extend(found)
            unseen -= found
    return count""",
(" and root(i) != root(j)","","wrong_duplicates"), [[[[1,0,1],[0,1,0],[1,0,1]]], [[[1]]]],
["Two radios share one circle and the middle radio stands alone.", "A lone radio forms one circle."],
lambda: [[[[1]*3 for _ in range(3)]]] + [[contact(n)] for n in (2,3,4,5,6,7,10,16,100)],
["When does a direct contact reduce the number of circles?", "Use disjoint sets to represent circles.", "Start with one set per radio. Subtract one only when a contact joins different sets."],
"1 to 100 radios.","O(n² log(n + 1))","O(n)")

problem("bell-relays","network-delay-time","dijkstra","medium","n, wires, start",
"A bell signal leaves post `start` at time zero. Posts are numbered 0 through `n - 1`. Each [a, b, t] in `wires` carries the signal from a to b in t seconds. Each post forwards the signal along all outgoing wires as soon as it hears it. Return the first time all posts have heard the signal, or -1 if some never hear it.",
"""    outgoing = [[] for _ in range(n)]
    for a, b, t in wires:
        outgoing[a].append((b, t))
    queue = [(0, start)]
    heard = {}
    while queue:
        time, a = heappop(queue)
        if a in heard:
            continue
        heard[a] = time
        for b, t in outgoing[a]:
            if b not in heard:
                heappush(queue, (time + t, b))
    return max(heard.values()) if len(heard) == n else -1""",
"""    times = [inf] * n
    times[start] = 0
    for _ in range(n-1):
        changed = False
        for a,b,t in wires:
            if times[a]+t < times[b]:
                times[b] = times[a]+t
                changed = True
        if not changed:
            break
    return -1 if inf in times else max(times)""",
("max(heard.values())","sum(heard.values())","wrong_return"),
[[3,[[2,0,8],[2,1,2],[1,0,3]],2],[2,[[0,1,4]],1]],
["Post 0 hears the relay after five seconds, before the direct signal arrives.", "The wire leads toward the starting post."],
lambda: [[1,[],0],[1800,[[i-1,i,1] for i in range(1799,0,-1)],0]] + [[n,[e+[r(1,20)] for e in edges],r(0,n-1)] for n,edges in net_cases()],
["Can the earliest signal at a post arrive by an indirect route?", "Use Dijkstra's algorithm from the starting post.", "Process arrivals in increasing time. The last first arrival gives the time all posts have heard."],
"1 <= n <= 2000. At most 5000 wires, with integer delays from 1 to 100.","O((n + wires) log(wires + 2))","O(n + wires)")


def crossing(id, slug, statement, initial, weight, examples, reasons, mistake):
    primary = dims + steps + f"""    queue = [({initial}, 0, 0)]
    settled = set()
    while queue:
        cost, i, j = heappop(queue)
        if (i, j) in settled:
            continue
        if (i, j) == (rows-1, cols-1):
            return cost
        settled.add((i, j))
        for a, b in neighbors(i, j):
            if (a, b) not in settled:
                heappush(queue, (max(cost, {weight}), a, b))"""
    second = dims + steps + f"""    def possible(limit):
        if {initial} > limit:
            return False
        stack = [(0,0)]
        seen = set(stack)
        while stack:
            i,j = stack.pop()
            if (i,j) == (rows-1,cols-1):
                return True
            for a,b in neighbors(i,j):
                if (a,b) not in seen and {weight} <= limit:
                    seen.add((a,b))
                    stack.append((a,b))
        return False
    low, high = 0, max(map(max, tiles))
    while low < high:
        mid = (low + high) // 2
        if possible(mid):
            high = mid
        else:
            low = mid + 1
    return low"""
    problem(id,slug,"dijkstra","medium", "tiles",statement,primary,second,mistake,examples,reasons,
            lambda: [[[[0]]], [[[12]]], [[[5,5],[5,5]]]] + grids(0,90),
            ["How does one more step change the worst cost so far?", "Use a priority queue ordered by the lowest feasible route cost.",
             "Extend a route by taking the larger of its cost and the new requirement. The first time the destination comes out, its cost is minimal."],
            "1 to 100 rows and columns. Heights are integers from 0 to 10000.","O(rows * cols * log(rows * cols + 1))","O(rows * cols)")


crossing("gentle-trolley","path-with-minimum-effort",
"A trolley crosses the rectangular height map `tiles` from the top left to the bottom right. Each move goes to a square sharing a side. A route's effort is the largest absolute height change in a single move. Return the least possible effort, or 0 if no move is needed.",
"0","abs(tiles[i][j] - tiles[a][b])", [[[[7,2,5],[6,4,4]]], [[[8,3,1]]]],
["The route through 6 and 4 has no change larger than two.", "The first drop is five units."],
("max(cost, abs(tiles[i][j] - tiles[a][b]))","cost + abs(tiles[i][j] - tiles[a][b])","misread"))

crossing("flooded-mosaic","swim-in-rising-water",
"A rectangular mosaic slowly floods. At minute t you can enter any square whose height in `tiles` is at most t. Moving between flooded squares that share a side takes no time. Return the earliest nonnegative integer minute you can travel from the top left to the bottom right, including both endpoints.",
"tiles[0][0]","tiles[a][b]", [[[[8,2],[6,3]]], [[[1,9,2],[4,5,2]]]],
["The starting square first floods at minute eight.", "Minute five opens the lower route past the tall square."],
("queue = [(tiles[0][0], 0, 0)]","queue = [(0, 0, 0)]","wrong_start"))

problem("orchard-cabling","min-cost-to-connect-all-points","spanning-tree","medium","posts",
"Each orchard post in `posts` has integer coordinates [x, y]. A cable between two posts costs the absolute difference of their x coordinates plus the absolute difference of their y coordinates. Return the least total cost of cables that connect every post, possibly through other posts. Cable crossings create no connections.",
"""    n = len(posts)
    used = [False] * n
    price = [inf] * n
    price[0] = 0
    total = 0
    for _ in posts:
        a = min((i for i in range(n) if not used[i]), key=price.__getitem__)
        total += price[a]
        used[a] = True
        x,y = posts[a]
        for i,(u,v) in enumerate(posts):
            price[i] = min(price[i], abs(x-u) + abs(y-v))
    return total""",
"    n = len(posts)\n" + sets + """    edges = sorted((abs(x-u)+abs(y-v),i,j) for i,(x,y) in enumerate(posts)
                   for j,(u,v) in enumerate(posts[:i]))
    total = 0
    for cost,i,j in edges:
        if root(i) != root(j):
            total += cost
            parent[root(i)] = root(j)
    return total""",
("abs(x-u) + abs(y-v)","max(abs(x-u), abs(y-v))","misread"),
[[[[2,3],[-1,3],[1,5]]], [[[8,-2]]]], ["Two cables costing three each connect all three posts.","One post needs no cable."],
lambda: [[[[0,0],[0,0]]]] + [[grid(n,2,-80,80)] for n in (2,3,4,5,8,12,20,40,700)],
["How cheaply can one outside post join the connected posts?", "Grow a minimum spanning tree with Prim's algorithm.", "Keep the cheapest connection seen for every outside post. Add the cheapest one and update the remaining prices."],
"1 to 800 posts. Coordinates range from -10000 to 10000 and may repeat.","O(n²)","O(n)")

problem("cupboard-keys","keys-and-rooms","graph-depth-first","medium","keys",
"A caretaker can open cupboard 0. Cupboards are numbered by their position in `keys`. Inside cupboard i, `keys[i]` lists the cupboards its keys open. Keys are reusable. Return True if the caretaker can open every cupboard and False otherwise.",
"""    opened = {0}
    queue = deque([0])
    while queue:
        for door in keys[queue.popleft()]:
            if door not in opened:
                opened.add(door)
                queue.append(door)
    return len(opened) == len(keys)""",
"""    opened = {0}
    while True:
        reachable = opened.union(*(keys[i] for i in opened))
        if reachable == opened:
            return len(opened) == len(keys)
        opened = reachable""",
("return len(opened) == len(keys)","return all(i in opened or any(i in row for row in keys) for i in range(len(keys)))","misread"),
[[[[2],[],[1]]], [[[0],[2],[1]]]], ["Cupboard 2 provides the key to 1.","The keys for 1 and 2 are both behind locked doors."],
lambda:
    [[[[]]], [[[1,1],[]]]] + [[[[r(0,n-1) for _ in range(r(0,3))] for _ in range(n)]] for n in (2,3,4,5,6,10,20)] + [[[[i+1] for i in range(2499)]+[[]]]],
["Which keys can the caretaker actually pick up?", "Search outward from cupboard zero.", "Open each newly reached cupboard once. Compare the number opened with the number in the building."],
"1 to 2500 cupboards, at most 10000 keys.","O(cupboards + keys)","O(cupboards)")


def digraph(n, acyclic=False):
    return [[j for j in range(i+1 if acyclic else 0,n) if r(0,3)==0] for i in range(n)]


problem("gallery-walks","all-paths-from-source-to-target","backtracking" if False else "graph-depth-first","medium","doors",
"A gallery has rooms numbered from 0 to the last index of `doors`. From room i you may walk directly to any room listed in `doors[i]`. The one-way doors form no cycle and no door is repeated. Return every route from 0 to the last room, each as a list of room numbers in walking order. Routes may appear in any order. Return [] if none exists.",
"""    queue = deque([[0]])
    walks = []
    while queue:
        path = queue.popleft()
        if path[-1] == len(doors)-1:
            walks.append(path)
        else:
            for room in doors[path[-1]]:
                queue.append(path + [room])
    return walks""",
"""    @cache
    def suffix(room):
        if room == len(doors)-1:
            return [[room]]
        return [[room] + tail for nxt in doors[room] for tail in suffix(nxt)]
    return suffix(0)""",
("for room in doors[path[-1]]:", "for room in doors[path[-1]][:1]:","wrong_loop"),
[[[[2,1],[3],[1,3],[]]], [[[],[],[]]]], ["One route uses both middle rooms. The other two use one middle room each.","Room 0 has no exit."],
lambda: [[[[]]], [[[2],[3],[1],[]]]] + [[digraph(n,True)] for n in range(3,11)] + [[[[i+1] for i in range(249)]+[[]]]],
["If two routes meet, do they still have different histories?", "Queue complete paths as you explore.", "Extend each unfinished path by each outgoing door. Save it when it reaches the last room."],
"1 to 250 rooms. At most 3000 path prefixes start at 0.","O(n * prefixes)","O(n * prefixes)",compare="return_unordered")

problem("ending-chutes","find-eventual-safe-states","graph-depth-first","medium","exits",
"A parcel at chute i must take one of the chutes in `exits[i]`, unless that list is empty and the parcel stops. Return, in increasing order, the chute numbers from which every possible journey eventually stops. A journey may use the same chute repeatedly.",
"""    n = len(exits)
    incoming = [[] for _ in exits]
    remaining = list(map(len, exits))
    for a,row in enumerate(exits):
        for b in row:
            incoming[b].append(a)
    queue = deque(i for i in range(n) if not remaining[i])
    while queue:
        b = queue.popleft()
        for a in incoming[b]:
            remaining[a] -= 1
            if remaining[a] == 0:
                queue.append(a)
    return [i for i in range(n) if remaining[i] == 0]""",
"""    safe = set()
    while True:
        new = {i for i, row in enumerate(exits) if all(j in safe for j in row)}
        if new == safe:
            return sorted(safe)
        safe = new""",
("if remaining[a] == 0:", "if remaining[a] == 1:","off_by_one"),
[[[[1,2],[0],[],[2]]], [[[0]]]], ["Only chutes 2 and 3 guarantee a stop. Chute 0 has an exit but can keep cycling.","The parcel must keep circling."],
lambda: [[[]], [[[]]]] + [[digraph(n)] for n in range(2,10)] + [[[[i+1] for i in range(2999)]+[[]]]],
["Which chutes guarantee a stop without any further choices?", "Work backward from terminal chutes.", "Remove an exit once its destination is known to stop. A chute becomes safe when all its exits have been removed."],
"0 to 3000 chutes numbered by index, at most 10000 exits.","O(chutes + exits)","O(chutes + exits)")

def slips(n):
    return [["Mira",f"tag{i}",f"tag{i+1}"] for i in range(n)]


problem("studio-signups","accounts-merge","union-find","medium","slips",
"Each studio signup in `slips` lists a display name followed by one or more contact tags. Two slips belong to the same person if they share a tag, directly or through a chain of slips. People may share a name. All slips for one person have the same name. Return one row per person with the name first and the distinct tags in alphabetical order. Rows may appear in any order. An empty box gives [].",
"    n = len(slips)\n" + sets + """    owner = {}
    for i,slip in enumerate(slips):
        for tag in slip[1:]:
            if tag in owner:
                parent[root(i)] = root(owner[tag])
            owner[tag] = i
    groups = defaultdict(list)
    for tag,i in owner.items():
        groups[root(i)].append(tag)
    return [[slips[i][0]] + sorted(tags) for i,tags in groups.items()]""",
"""    graph = defaultdict(set)
    names = {}
    for name, first, *rest in slips:
        names[first] = name
        graph[first].update(rest)
        for tag in rest:
            names[tag] = name
            graph[tag].add(first)
    rows = []
    while names:
        start = next(iter(names))
        name = names.pop(start)
        stack = [start]
        tags = []
        while stack:
            tag = stack.pop()
            tags.append(tag)
            for other in graph[tag]:
                if other in names:
                    del names[other]
                    stack.append(other)
        rows.append([name] + sorted(tags))
    return rows""",
("sorted(tags)","tags","wrong_order"),
[[[["Pia","fern","ash"],["Pia","mint"],["Pia","ash","elm"]]], [[]]],
["The ash tag joins two slips. The mint slip stays separate despite the shared name.","There are no people to list."],
lambda: [[[["Ko","z","z"],["Al","x"]]]] + [[slips(n)[::2]+slips(n)[1::2]] for n in (1,2,3,4,7,12,40,1600)],
["Which field actually connects two slips?", "Union slips that mention the same tag.", "Remember one owner per tag. After processing all links, collect tags by their owner's representative and sort each group."],
"0 to 2000 slips, at most 6000 tag entries. Names and tags contain only ASCII letters or digits. Sort tags by ordinary character order.","O(t log(t + 1)) for t tag entries","O(t)",compare="return_unordered")

def undirected_cases():
    return [[n,arcs(n,30,False)] for n in range(2,11)]


problem("rewire-the-booths","number-of-operations-to-make-network-connected","union-find","medium","n, cords",
"A fair has `n` booths numbered from 0. A cord [a, b] in `cords` links two booths in both directions. In one move you can unplug a cord at both ends and use it to link any two distinct booths. Return the fewest moves needed so every booth can reach every other through cords, or -1 if the fair has too few cords.",
"    if len(cords) < n-1:\n        return -1\n" + sets + """    groups = n
    for a,b in cords:
        if root(a) != root(b):
            parent[root(a)] = root(b)
            groups -= 1
    return groups - 1""",
"""    graph = [set() for _ in range(n)]
    for a,b in cords:
        graph[a].add(b)
        graph[b].add(a)
    unseen = set(range(n))
    groups = 0
    spare = 0
    while unseen:
        groups += 1
        stack = [unseen.pop()]
        degree = size = 0
        while stack:
            a = stack.pop()
            size += 1
            degree += len(graph[a])
            new = graph[a] & unseen
            stack.extend(new)
            unseen -= new
        spare += degree//2 - size + 1
    return groups-1 if spare >= groups-1 else -1""",
("len(cords) < n-1","len(cords) <= n-1","off_by_one"),
[[5,[[0,1],[1,2],[2,0],[3,4]]],[3,[[1,2]]]], ["A cord from the triangle can connect the two groups.","Two booths share the only cord."],
lambda: [[1,[]],[2800,[[0,i] for i in range(1,2800)]]] + undirected_cases(),
["How many cords does a connected group really need?", "Count connected components with disjoint sets.", "A connected network needs at least one fewer cord than booths. Given enough cords, each move can merge two components."],
"1 to 3000 booths. At most 6000 distinct undirected cords between different booths.","O((n + cords) log(n + 1))","O(n)")

def tree(n):
    return [[i,r(0,i-1)] for i in range(1,n)]


problem("shortest-call-tree","minimum-height-trees","breadth-first-search","medium","n, lines",
"A village has `n` houses numbered from 0 and a tree of two-way phone lines `lines` (pairs of house numbers). From a chosen caller, news takes one minute per line and spreads along all branches at once. Return the house numbers that minimize the time until everyone hears, in increasing order.",
"""    if n == 1:
        return [0]
    graph = [set() for _ in range(n)]
    for a,b in lines:
        graph[a].add(b)
        graph[b].add(a)
    leaves = [i for i in range(n) if len(graph[i]) == 1]
    left = n
    # Peel whole layers so the center stays in place.
    while left > 2:
        left -= len(leaves)
        fresh = []
        for a in leaves:
            b = graph[a].pop()
            graph[b].remove(a)
            if len(graph[b]) == 1:
                fresh.append(b)
        leaves = fresh
    return sorted(leaves)""",
"""    graph = [[] for _ in range(n)]
    for a,b in lines:
        graph[a].append(b)
        graph[b].append(a)
    heights = []
    for start in range(n):
        stack = [(start,-1,0)]
        height = 0
        while stack:
            a,parent,d = stack.pop()
            height = max(height,d)
            stack.extend((b,a,d+1) for b in graph[a] if b != parent)
        heights.append(height)
    best = min(heights)
    return [i for i,h in enumerate(heights) if h == best]""",
("return sorted(leaves)","return sorted(leaves)[:1]","wrong_return"),
[[4,[[2,0],[0,3],[3,1]]],[1,[]]], ["Houses 0 and 3 both reach the ends within two minutes.","The only house hears immediately."],
lambda: [[n,tree(n)] for n in (2,3,4,5,6,8,13,40)] + [[2800,[[i-1,i] for i in range(1,2800)]]],
["What happens to the middle of a tree if all its tips disappear?", "Peel leaves in simultaneous layers.", "Track degrees as you remove a layer. The final one or two houses minimize the largest distance."],
"1 to 3000 houses. Lines connect all houses without a cycle.","O(n)","O(n)")

problem("arrows-to-depot","reorder-routes-to-make-all-paths-lead-to-the-city-zero","breadth-first-search","medium","n, lanes",
"A depot stands at junction 0. The `n` junctions are numbered from 0, and ignoring directions the lanes form a tree. Each [a, b] in `lanes` currently permits travel only from a to b. Return the fewest lanes whose directions must be reversed so that every junction can reach the depot.",
"""    graph = [[] for _ in range(n)]
    for a,b in lanes:
        graph[a].append((b,1))
        graph[b].append((a,0))
    total = 0
    queue = deque([(0,-1)])
    while queue:
        a,parent = queue.popleft()
        for b,reverse in graph[a]:
            if b != parent:
                total += reverse
                queue.append((b,a))
    return total""",
"""    graph = [[] for _ in range(n)]
    for a,b in lanes:
        graph[a].append(b)
        graph[b].append(a)
    depth = {0:0}
    stack = [0]
    while stack:
        a = stack.pop()
        for b in graph[a]:
            if b not in depth:
                depth[b] = depth[a]+1
                stack.append(b)
    return sum(depth[a] < depth[b] for a,b in lanes)""",
("total += reverse","total += 1 - reverse","misread"), [[5, [[0, 1], [2, 1], [1, 3], [4, 3]]],[2,[[0,1]]]],
["The lanes from 0 to 1 and from 1 to 3 point away from the depot.","Junction 1 needs the lane reversed."],
lambda: [[1,[]]] + [[n,[pair[::random.choice((-1,1))] for pair in tree(n)]] for n in (2,3,4,6,7,12,80,3000)],
["How many undirected paths lead from each junction to the depot?", "Traverse the tree outward from junction zero.", "Mark which way each lane points relative to that traversal. Count lanes that point from parent to child."],
"1 to 3000 junctions.","O(n)","O(n)")


dial_neighbors = """    def turns(code):
        for i,digit in enumerate(code):
            for step in (-1, 1):
                yield code[:i] + str((int(digit) + step) % 10) + code[i+1:]
"""

problem("archive-dials","open-the-lock","breadth-first-search","medium","blocked, goal",
"An archive cabinet starts at the four-digit code 0000. In one turn you move one dial up or down by one, wrapping between 0 and 9. You may never occupy a code in `blocked`, including at the start or finish. Return the fewest turns to the four-character string `goal`, or -1 if it is unreachable.",
dial_neighbors + """    seen = set(blocked)
    if '0000' in seen:
        return -1
    queue = deque([('0000', 0)])
    seen.add('0000')
    while queue:
        code, distance = queue.popleft()
        if code == goal:
            return distance
        for other in turns(code):
            if other not in seen:
                seen.add(other)
                queue.append((other,distance+1))
    return -1""",
"""    banned = set(map(int, blocked))
    target = int(goal)
    if 0 in banned or target in banned:
        return -1
    left, right = {0}, {target}
    used = banned | left | right
    distance = 0
    while left and right:
        if left & right:
            return distance
        if len(left) > len(right):
            left,right = right,left
        fresh = set()
        for x in left:
            for place in (1,10,100,1000):
                digit = x // place % 10
                for new in ((digit-1)%10,(digit+1)%10):
                    y = x + (new-digit)*place
                    if y in right or y not in used:
                        fresh.add(y)
        left = fresh
        used.update(left)
        distance += 1
    return -1""",
("(-1, 1)","(1,)","misread"), [[["9000"],"8000"],[["0000"],"0000"]],
["The direct two-turn route is blocked. A detour on another dial takes four turns.","The starting code itself is forbidden."],
lambda: [[[],"0000"],[[],"0009"],[["1234"],"1234"],[["0001","0009","0010","0090","0100","0900","1000","9000"],"1111"]] + [[[],s] for s in ("0002","1010","8888","5555","7777")] + [[[f"{v:04}" for v in random.sample(range(1,9999),2000)],"9999"]],
["What does a single step between two codes look like?", "Search the graph of codes by breadth first.", "Start with the initial code unless it is blocked. Mark a code the first time you reach it so each level costs exactly one more turn."],
"All codes have four decimal digits. Up to 10000 distinct blocked codes.","O(10000 + blocked codes)","O(10000)")

def track(n):
    return [-1]+[random.choice([-1,-1,r(0,n-1)]) for _ in range(n-2)]+[-1]


problem("fairground-hops","snakes-and-ladders","breadth-first-search","medium","track",
"A fairground path is numbered from 0 to the last index of `track`. Start at 0. Each turn, choose a hop of 1 through 6 spaces forward, landing within the path. If the landing space holds a number other than -1, immediately move to that numbered space for free. Use at most one such jump per turn. Return the fewest turns to finish on the last space, or -1 if that is impossible. The first and last spaces have no jump.",
"""    end = len(track)-1
    queue = deque([(0,0)])
    seen = {0}
    while queue:
        a, turns = queue.popleft()
        if a == end:
            return turns
        for landing in range(a+1,min(end,a+6)+1):
            b = landing if track[landing] == -1 else track[landing]
            if b not in seen:
                seen.add(b)
                queue.append((b,turns+1))
    return -1""",
"""    n = len(track)
    turns = [inf]*n
    turns[-1] = 0
    for _ in range(n):
        changed = False
        for a in range(n-2,-1,-1):
            best = 1 + min(turns[k if track[k] == -1 else track[k]]
                           for k in range(a+1,min(a+7,n)))
            if best < turns[a]:
                turns[a] = best
                changed = True
        if not changed:
            break
    return -1 if turns[0] == inf else turns[0]""",
("range(a+1,min(end,a+6)+1)","range(a+1,min(end,a+5)+1)","off_by_one"),
[[[ -1,7,0,0,0,0,0,0,-1]], [[-1,0,0,0,0,0,0,-1]]],
["Land on 1 and jump to 7. Its jump does not fire, so the next hop can finish.","Every legal first hop sends you back to 0."],
lambda: [[[-1]],[[-1]*7]] + [[track(n)] for n in (2,4,6,9,13,27,80,2000)],
["Which space ends the turn after a jump?", "Use breadth-first search on end-of-turn positions.", "Try each legal hop and apply its landing instruction once. A position first reached this way uses the fewest turns."],
"1 to 2000 spaces. Each entry is -1 or a valid index.","O(n)","O(n)")

problem("join-the-reeds","shortest-bridge","breadth-first-search","medium","tiles",
"A rectangular pond map `tiles` contains water (0) and reeds (1). Exactly two patches of reeds are present, where squares connect only by a shared side. Return the fewest water squares you must plant with reeds so the two patches become one.",
dims + steps + """    first = next((i,j) for i in range(rows) for j in range(cols) if tiles[i][j])
    patch = {first}
    stack = [first]
    while stack:
        for a,b in neighbors(*stack.pop()):
            if tiles[a][b] and (a,b) not in patch:
                patch.add((a,b))
                stack.append((a,b))
    queue = deque((i,j,0) for i,j in patch)
    while queue:
        i,j,water = queue.popleft()
        for a,b in neighbors(i,j):
            if (a,b) not in patch:
                if tiles[a][b]:
                    return water
                patch.add((a,b))
                queue.append((a,b,water+1))""",
dims + steps + """    unseen = {(i,j) for i in range(rows) for j in range(cols) if tiles[i][j]}
    first = [unseen.pop()]
    for cell in first:
        for other in neighbors(*cell):
            if other in unseen:
                unseen.remove(other)
                first.append(other)
    return min(abs(i-a)+abs(j-b)-1 for i,j in first for a,b in unseen)""",
("return water","return water+1","off_by_one"), [[[[1,0],[0,1]]], [[[1,1,0,0,1]]]],
["Either water square can join the diagonal patches.","Both water squares lie between the patches."],
lambda: [[[[1,0,0,1],[1,0,1,1]]], [[[1,1,1],[1,0,0],[1,0,1]]]] + [[[[1]*a+[0]*b+[1]*c for _ in range(h)]] for a,b,c,h in [(1,1,1,1),(2,3,1,2),(1,4,3,1),(1,1,2,7),(3,2,3,4),(1,8,1,8),(2,3,4,8),(35,30,35,100)]],
["Which squares could be the start of the bridge?", "Flood-fill one patch, then search outward from every square in it.", "Count each water layer once. Stop when a neighbor belongs to the other patch."],
"1 to 100 rows and columns; exactly two patches.","O(rows * cols)","O(rows * cols)")

problem("market-script","alien-dictionary","topological-sort","hard","words",
"A market stall lists `words` in dictionary order under an unknown alphabet. In that order, the first differing letter decides which word comes first, and a proper prefix comes before its extension. Return a string containing every distinct letter seen exactly once in an order consistent with the list. Of all valid strings choose the lexicographically smallest under ordinary English a-to-z order. Return the empty string if no order works or no letters occur.",
"""    letters = set(''.join(words))
    after = {ch:set() for ch in letters}
    degree = dict.fromkeys(letters,0)
    for first,second in zip(words,words[1:]):
        for a,b in zip(first,second):
            if a != b:
                if b not in after[a]:
                    after[a].add(b)
                    degree[b] += 1
                break
        else:
            if len(first) > len(second):
                return ''
    ready = sorted(ch for ch in letters if not degree[ch])
    order = []
    while ready:
        a = heappop(ready)
        order.append(a)
        for b in after[a]:
            degree[b] -= 1
            if not degree[b]:
                heappush(ready,b)
    return ''.join(order) if len(order) == len(letters) else ''""",
"""    letters = sorted(set(''.join(words)))
    for trial in permutations(letters):
        rank = {ch:i for i,ch in enumerate(trial)}
        keys = [[rank[ch] for ch in word] for word in words]
        if keys == sorted(keys):
            return ''.join(trial)
    return ''""",
("if len(first) > len(second):","if False:","misread"),
[[["mu","ma","su"]],[["tea","te"]]], ["The clues put u before a and m before s. The smallest valid string is msua.","An extension cannot come before its prefix."],
lambda: [[[]],[[""]],[["z"]],[["bb","bb"]],[["a","b","a"]],[["ca","cb","da","db"]],[["","yx"]],[["zz","aa"]],[["ax","ba"]],[["x","y","z"]],[["a"*2000+"b","a"*2000+"c"]]],
["Which pair of letters decides the order of two neighboring words?", "Build precedence rules and topologically sort the letters.", "Use only the first mismatch, checking prefixes when there is none. Always take the smallest available letter and reject cycles."],
"at most 5000 lowercase English letters in all words together","O(total letters + words + alphabet²)","O(alphabet²)")


problem("irreplaceable-footpaths","critical-connections-in-a-network","graph-depth-first","hard","n, paths",
"A park's `n` clearings are numbered from 0. Each pair in `paths` is a two-way footpath between different clearings, with no duplicate paths. All clearings are connected. Return every path whose closure alone would disconnect some clearings. Write each pair with its smaller number first. The pairs may appear in any order.",
"""    graph = [[] for _ in range(n)]
    for a,b in paths:
        graph[a].append(b)
        graph[b].append(a)
    entered = [-1]*n
    low = [0]*n
    entered[0] = 0
    tick = 0
    bridges = []
    stack = [(0,-1,iter(graph[0]))]
    while stack:
        a,parent,edges = stack[-1]
        b = next(edges,None)
        if b is None:
            stack.pop()
            if parent != -1:
                # No edge from this subtree reaches the parent or an ancestor.
                if low[a] > entered[parent]:
                    bridges.append(sorted([parent,a]))
                low[parent] = min(low[parent],low[a])
        elif entered[b] == -1:
            tick += 1
            low[b] = entered[b] = tick
            stack.append((b,a,iter(graph[b])))
        elif b != parent:
            low[a] = min(low[a],entered[b])
    return bridges""",
"""    graph = [set() for _ in range(n)]
    for a,b in paths:
        graph[a].add(b)
        graph[b].add(a)
    result = []
    for a,b in paths:
        graph[a].remove(b)
        graph[b].remove(a)
        seen = {a}
        stack = [a]
        while stack and b not in seen:
            fresh = graph[stack.pop()] - seen
            seen.update(fresh)
            stack.extend(fresh)
        if b not in seen:
            result.append(sorted([a,b]))
        graph[a].add(b)
        graph[b].add(a)
    return result""",
("low[a] > entered[parent]","low[a] >= entered[parent]","off_by_one"),
[[5,[[2,0],[1,2],[0,1],[3,2],[3,4]]],[1,[]]], ["Closing either path along the branch to 4 cuts it off. The triangle has a detour.","There are no paths to close."],
lambda: [[n,tree(n)+[[a,b] for a in range(n) for b in range(a+2,n) if False]] for n in ()] + [[n,[[i-1,i] for i in range(1,n)]+[[a,b] for a in range(n) for b in range(a+2,n) if r(0,5)==0]] for n in (2,3,4,5,6,7,11,25)] + [[4000,[[i,i-1] for i in range(1,4000)]]],
["Can a subtree get back to an earlier clearing without its entry path?", "Track the earliest discovery reachable during depth-first search.", "Combine children's earliest reachable times as they finish. A child whose time stays above its parent's discovery time depends on their connecting path."],
"1 to 4000 clearings, at most 9000 paths.","O(n + paths)","O(n + paths)",compare="return_unordered")

problem("shuttle-changes","bus-routes","breadth-first-search","hard","loops, start, finish",
"A shuttle repeatedly visits every stop on its loop in the order listed, then starts the loop again. The rows of `loops` describe different shuttles. You can wait as long as needed and change shuttles at a shared stop. Return the fewest shuttles you must board to get from `start` to `finish`, or -1 if you cannot get there. Starting at the finish costs zero boardings.",
"""    if start == finish:
        return 0
    serving = defaultdict(list)
    for bus,stops in enumerate(loops):
        for stop in stops:
            serving[stop].append(bus)
    queue = deque([(start,0)])
    seen = {start}
    taken = set()
    while queue:
        stop,count = queue.popleft()
        for bus in serving[stop]:
            if bus in taken:
                continue
            taken.add(bus)
            for other in loops[bus]:
                if other == finish:
                    return count+1
                if other not in seen:
                    seen.add(other)
                    queue.append((other,count+1))
    return -1""",
"""    reached = {start}
    count = 0
    while finish not in reached:
        fresh = set(reached)
        for stops in loops:
            if not reached.isdisjoint(stops):
                fresh.update(stops)
        if fresh == reached:
            return -1
        reached = fresh
        count += 1
    return count""",
("return count+1","return count","off_by_one"),
[[[[8,4,9],[5,9],[2,7]],4,5],[[],11,11]], ["Ride to 9, then board the loop serving 5.","No ride is needed."],
lambda: [[[],0,1],[[[2,1]],1,2],[[[1,2],[3,4]],1,4]] + [[[[i,i+1] for i in range(n)],0,n] for n in (2,3,4,6,9,50,2400)],
["Once aboard a shuttle, which of its stops can you reach?", "Search in layers of boardings.", "Index the shuttles serving each stop. Expand a shuttle only the first time you board it."],
"At most 2500 loops and 12000 stop entries. Stop IDs are nonnegative integers. Each loop is nonempty with distinct stops.","O(total stop entries + 1)","O(total stop entries + 1)")

problem("courier-stubs","reconstruct-itinerary","graph-depth-first","hard","stubs, start",
"A courier begins at `start` with a bundle of one-use travel stubs. Each [a, b] in `stubs` pays for a trip from station a to station b. Identical stubs are separate tickets. Return the sequence of station names, starting at `start`, that uses every stub exactly once. A complete trip is guaranteed. If several work, choose the lexicographically smallest sequence, comparing whole station names at the first difference.",
"""    outgoing = defaultdict(list)
    for a,b in sorted(stubs,reverse=True):
        outgoing[a].append(b)
    stack = [start]
    reverse_trip = []
    while stack:
        a = stack[-1]
        if outgoing[a]:
            stack.append(outgoing[a].pop())
        else:
            # Fix the end of a trail when no departures remain.
            reverse_trip.append(stack.pop())
    return reverse_trip[::-1]""",
"""    choices = defaultdict(Counter)
    for a,b in stubs:
        choices[a][b] += 1
    trip = [start]
    def finish():
        if len(trip) == len(stubs)+1:
            return True
        a = trip[-1]
        for b in sorted(choices[a]):
            if choices[a][b]:
                choices[a][b] -= 1
                trip.append(b)
                if finish():
                    return True
                trip.pop()
                choices[a][b] += 1
        return False
    finish()
    return trip""",
("sorted(stubs,reverse=True)","sorted(stubs)","wrong_order"), [[[["Bay","Ash"],["Bay","Elm"],["Elm","Bay"]],"Bay"],[[],"Dock"]],
["Ash has no departure, so that stub must come last.","The trip contains only its starting station."],
lambda: [[[[a,b] for a,b in zip(route,route[1:])][::-1],route[0]] for route in
         (["Ax","Ax"],["Z","A"],list("CACBC"),list("TATAT"),list("FEFDFCF"),list("PQPR"),list("ABCBADB"),list("KLMKM"),["Dock","Depot","Dock","D","Dock"],["U","V"]*350)],
["Which part of the route can you fix when you run out of departures?", "Build an Euler trail, taking smaller destinations first.", "Append a station to the reverse route after exhausting its stubs. Reverse the finished list to splice the detours into travel order."],
"0 to 900 stubs. Station names contain 1 to 12 ASCII letters, compared by ordinary character order.","O((stubs + 1) log(stubs + 2))","O(stubs + 1)")

problem("fragile-delivery","path-with-maximum-probability","dijkstra","medium","n, links, start, finish",
"A parcel travels between depots numbered 0 through `n - 1`. Each [a, b, p] in `links` is a two-way crossing with success probability p percent. Crossings succeed independently. Return the largest probability of a successful trip from `start` to `finish` as a number from 0 to 1, rounded to six decimal places (ties to even). Return 0 if unreachable. Staying at the starting depot succeeds with probability 1.",
"""    graph = [[] for _ in range(n)]
    for a,b,p in links:
        graph[a].append((b,p/100))
        graph[b].append((a,p/100))
    best = [0.0]*n
    best[start] = 1.0
    queue = [(-1.0,start)]
    while queue:
        negative,a = heappop(queue)
        chance = -negative
        if a == finish:
            return round(chance,6)
        if chance < best[a]:
            continue
        for b,factor in graph[a]:
            value = chance*factor
            if value > best[b]:
                best[b] = value
                heappush(queue,(-value,b))
    return 0.0""",
"""    best = [0.0]*n
    best[start] = 1.0
    for _ in range(n-1):
        changed = False
        for a,b,p in links:
            factor = p/100
            if best[b] < best[a]*factor:
                best[b] = best[a]*factor
                changed = True
            if best[a] < best[b]*factor:
                best[a] = best[b]*factor
                changed = True
        if not changed:
            break
    return round(best[finish],6)""",
("value = chance*factor","value = min(chance,factor)","misread"),
[[3,[[0,1,75],[1,2,75],[0,2,50]],0,2],[2,[],0,1]], ["Two 75 percent crossings give 0.5625, better than the direct crossing.","There is no crossing."],
lambda: [[1,[],0,0],[2,[[0,1,0]],0,1],[20,[[i,i+1,50] for i in range(19)],0,19],[2200,[[i-1,i,100] for i in range(2199,0,-1)],0,2199]] + [[n,[p+[random.choice([0,25,50,75,100])] for p in pairs],0,n-1] for n,pairs in undirected_cases()],
["How do independent crossing probabilities combine?", "Use a highest-probability-first version of Dijkstra's algorithm.", "Multiply the chance so far by the crossing's probability. A later extension cannot improve a route's chance."],
"1 to 2500 depots, at most 6000 crossings. Percentages are 0, 25, 50, 75 or 100.","O((n + links) log(links + 2))","O(n + links)")

problem("silent-referee","find-the-town-judge","counting","easy","n, votes",
"A club has members numbered 1 through `n`. A pair [a, b] in `votes` means a nominated b. A referee must nominate nobody and receive a nomination from every other member. Return the referee's number, or -1 if nobody qualifies. Nobody nominates themselves and a pair never appears twice.",
"""    score = [0]*(n+1)
    for a,b in votes:
        score[a] -= 1
        score[b] += 1
    for person in range(1,n+1):
        if score[person] == n-1:
            return person
    return -1""",
"""    outgoing = {a for a,b in votes}
    pairs = set(map(tuple,votes))
    for b in range(1,n+1):
        if b not in outgoing and all((a,b) in pairs for a in range(1,n+1) if a != b):
            return b
    return -1""",
("score[a] -= 1","score[a] -= 0","misread"), [[4, [[1, 2], [3, 2], [4, 2], [4, 1]]],[2,[[1,2],[2,1]]]],
["Member 2 received a nomination from everyone else and gave none.","Both members nominated someone."],
lambda: [[1,[]],[3,[]],[3000,[[i,3000] for i in range(1,3000)]]] + [[n,[[a+1,b+1] for a,b in arcs(n,35)]] for n in range(2,10)],
["How many nominations must the referee receive and give?", "Track incoming nominations minus outgoing ones.", "A member can receive at most n minus one nominations. Only a member with all of them and no outgoing nomination can reach that score."],
"1 to 3000 members, at most 8000 nominations.","O(n + votes)","O(n)")

problem("quietest-hostel","find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance","all-pairs-paths","medium","n, trails, budget",
"A walking guide lists `n` hostels numbered from 0. Each [a, b, d] in `trails` is a two-way trail of length d. Count, for each hostel, the other hostels reachable by walking at most `budget` units in total. Return the number of the hostel with the smallest count. For a tie return the largest hostel number.",
"""    distance = [[inf]*n for _ in range(n)]
    for i in range(n):
        distance[i][i] = 0
    for a,b,d in trails:
        distance[a][b] = distance[b][a] = min(distance[a][b],d)
    for k in range(n):
        for row in distance:
            via = row[k]
            if via <= budget:
                for j in range(n):
                    row[j] = min(row[j],via+distance[k][j])
    return min(range(n),key=lambda i: (sum(d <= budget for d in distance[i]),-i))""",
"""    graph = [[] for _ in range(n)]
    for a,b,d in trails:
        graph[a].append((b,d))
        graph[b].append((a,d))
    best = n+1
    answer = 0
    for i in range(n):
        queue = [(0,i)]
        seen = set()
        while queue:
            d,a = heappop(queue)
            if a in seen:
                continue
            seen.add(a)
            for b,cost in graph[a]:
                if b not in seen and d+cost <= budget:
                    heappush(queue,(d+cost,b))
        if len(seen) <= best:
            best,answer = len(seen),i
    return answer""",
("distance[i]),-i","distance[i]),i","wrong_order"),
[[4,[[0,1,2],[1,2,2],[2,3,3]],4],[3,[],9]], ["Hostel 3 can reach only hostel 2 within four units.","All counts are zero, so choose 2."],
lambda: [[1,[],0],[3,[[0,1,2],[0,1,6],[1,2,2]],2]] + [[n,[pair+[r(1,8)] for pair in arcs(n,35,False)],r(0,15)] for n in (2,3,4,5,6,7,9,20,85)],
["Does counting only direct trails miss any hostels?", "Compute shortest distances between all pairs.", "Allow one more hostel as an intermediate at each stage. Count distances within budget and apply the tie rule."],
"1 to 90 hostels, up to 4000 trails. Lengths are positive integers. The budget is a nonnegative integer.","O(n³ + trails)","O(n²)")

problem("scenery-workshop","parallel-courses-iii","topological-sort","hard","hours, before",
"A theater must complete every job numbered by its index in `hours`. Job i takes `hours[i]` hours once started. Each [a, b] in `before` requires job a to finish before job b can start. The rules have no cycle. Any number of jobs can run at once, starting at time zero or later. Return the fewest hours to complete all jobs.",
"""    after = [[] for _ in hours]
    need = [0]*len(hours)
    finish = hours[:]
    for a,b in before:
        after[a].append(b)
        need[b] += 1
    queue = deque(i for i in range(len(hours)) if not need[i])
    while queue:
        a = queue.popleft()
        for b in after[a]:
            finish[b] = max(finish[b],finish[a]+hours[b])
            need[b] -= 1
            if not need[b]:
                queue.append(b)
    return max(finish,default=0)""",
"""    end = hours[:]
    while True:
        old = end[:]
        for a,b in before:
            end[b] = max(end[b],old[a]+hours[b])
        if old == end:
            return max(end,default=0)""",
("max(finish[b],finish[a]+hours[b])","finish[a]+hours[b]","wrong_order"),
[[[6,2,3,1],[[0,2],[1,2],[2,3]]],[[5,7],[]]], ["Job 2 waits six hours, then jobs 2 and 3 need four more.","Both jobs start together."],
lambda: [[[],[]],[[1],[]]] + [[[r(1,15) for _ in range(n)],[[a,b] for a,b in arcs(n,30,False)]] for n in (2,3,4,5,6,12,20)] + [[[1]*2200,[[i,i-1] for i in range(1,2200)]]],
["Which prerequisite determines when a job can start?", "Propagate finish times in topological order.", "Use the latest finish among all prerequisites as the start time. The final answer is the latest finish among all jobs."],
"0 to 2500 jobs, each taking 1 to 1000 hours. At most 8000 distinct rules.","O(jobs + rules)","O(jobs + rules)")

problem("lantern-relays","detonate-the-maximum-bombs","breadth-first-search","medium","lamps",
"A light display consists of lamps [x, y, r] in `lamps`. When a lamp lights, it lights every other lamp within Euclidean distance r of its center, including exactly r. Each newly lit lamp sends its own signal once. Choose one starting lamp and return the largest total number that can light, counting the starter. Return 0 for an empty display.",
"""    n = len(lamps)
    graph = [[] for _ in lamps]
    for i,(x,y,radius) in enumerate(lamps):
        for j,(u,v,_) in enumerate(lamps):
            if i != j and (x-u)**2 + (y-v)**2 <= radius**2:
                graph[i].append(j)
    best = 0
    for i in range(n):
        seen = {i}
        queue = deque([i])
        while queue:
            for j in graph[queue.popleft()]:
                if j not in seen:
                    seen.add(j)
                    queue.append(j)
        best = max(best,len(seen))
        if best == n:
            break
    return best""",
"""    reach = []
    for x,y,radius in lamps:
        reach.append(sum(1 << j for j,(u,v,_) in enumerate(lamps)
                         if (x-u)**2 + (y-v)**2 <= radius**2))
    for k,row in enumerate(reach):
        for i,bits in enumerate(reach):
            if bits & (1 << k):
                reach[i] |= row
    return max((bits.bit_count() for bits in reach),default=0)""",
("<= radius**2","< radius**2","off_by_one"), [[[[0,0,5],[3,4,2],[5,4,0]]], [[[1,0,0],[1,0,0],[3,0,9]]]],
["The first lamp reaches the second exactly, and the second reaches the third.","The last lamp reaches both lamps at the shared position."],
lambda: [[[]],[[[0,0,0]]],[[[0,0,1],[2,0,1]]]] + [[[[r(-15,15),r(-15,15),r(0,12)] for _ in range(n)]] for n in (2,3,4,5,8,14,30,160)],
["Does a signal reaching another lamp guarantee a signal back?", "Build a directed graph, then search from each possible starter.", "Compare squared distances with the sender's squared radius. Count distinct lamps reached from each start and take the maximum."],
"0 to 160 lamps. Coordinates are integers between -10000 and 10000; radii are integers from 0 to 10000.","O(n³)","O(n²)")


topic = "linked-list"
read_values = """    values = []
    while head:
        values.append(head.val)
        head = head.next
"""
make_chain = """    head = None
    for value in reversed(result):
        head = ListNode(value,head)
    return head"""


def chains(transform, sizes=(0,1,2,3,5,8,14,30,90,18000)):
    return [transform([r(-8,8) for _ in range(n)]) for n in sizes]


def chain(id, slug, method, level, args, statement, primary, reference, mutation,
          examples, reasons, extra, hints, limits, time="O(n)", space="O(1)", node=True):
    problem(id,slug,method,level,args,statement,primary,read_values+reference,mutation,
            examples,reasons,extra,hints,limits,time,space,
            kinds=["list"]+[None]*args.count(","),nodes_out=node)


chain("turn-the-ribbon","reverse-linked-list-ii","rewire-links","medium","head, left, right",
"A ribbon sample hangs from each node of the singly linked chain `head`. Positions start at 1. Reverse the run from `left` through `right`, including both ends, and return the head of the resulting chain. Keep all other samples in place.",
"""    dummy = ListNode(0,head)
    before = dummy
    for _ in range(left-1):
        before = before.next
    tail = before.next
    # Move each following node to the front of the run.
    for _ in range(right-left):
        moved = tail.next
        tail.next = moved.next
        moved.next = before.next
        before.next = moved
    return dummy.next""",
"""    result = values[:left-1] + values[left-1:right][::-1] + values[right:]
""" + make_chain,
("range(right-left)","range(right-left-1)","off_by_one"),
[[[8,1,4,6,3],2,4],[[9,3],1,1]], ["The interior run 1, 4, 6 becomes 6, 4, 1.","A run of one keeps its position."],
lambda: [[[2],1,1],[[1,2,3],1,3],[[4,7,5],2,3]] + chains(lambda v:[v,1+r(0,len(v)//2-1),len(v)],(4,5,7,10,20,70,17000)),
["Which node precedes the part you want to reverse?", "Use a dummy head and reverse links inside the chosen run.", "Leave the original first node at the tail of the growing reversal. Move the next unprocessed node just after the predecessor."],
"1 <= left <= right <= chain length <= 18000. Node values are integers.")

chain("unrepeated-labels","remove-duplicates-from-sorted-list-ii","dummy-head","medium","head",
"A printer feeds integer labels in nondecreasing order through a singly linked chain `head`. Discard every label whose value occurs more than once, including its first copy. Return the head of the surviving chain in its original order, or an empty chain if nothing survives.",
"""    dummy = ListNode(0,head)
    kept = dummy
    while head:
        first = head
        while head and head.val == first.val:
            head = head.next
        if first.next is head:
            kept = first
        else:
            kept.next = head
    return dummy.next""",
"""    counts = Counter(values)
    result = [v for v in values if counts[v] == 1]
""" + make_chain,
("kept.next = head","kept.next = first\n            first.next = head\n            kept = first","wrong_duplicates"),
[[[-2,-2,0,3,3,9]],[[4,4,4]]], ["Only 0 and 9 occur once.","Even the first 4 is discarded."],
lambda: [[[1,1,2,3,3]],[[2,5,5]]] + chains(lambda v:[sorted(v)]),
["How can you tell where one equal-valued run ends?", "Scan complete runs with a dummy predecessor.", "Keep a one-node run. For a longer run, link the last survivor straight to the next different value."],
"0 to 18000 nodes, sorted by integer value.")

chain("loading-line","partition-list","rewire-links","medium","head, cutoff",
"Crates form a singly linked loading line `head`. Each node stores an integer weight. Move every crate lighter than `cutoff` before all crates weighing at least `cutoff`. Preserve arrival order within each group. Return the head of the resulting line, which may be empty.",
"""    light = ListNode()
    heavy = ListNode()
    first,second = light,heavy
    while head:
        if head.val < cutoff:
            first.next = head
            first = head
        else:
            second.next = head
            second = head
        head = head.next
    second.next = None
    first.next = heavy.next
    return light.next""",
"""    result = sorted(values,key=lambda weight: weight >= cutoff)
""" + make_chain,
("head.val < cutoff","head.val <= cutoff","off_by_one"),
[[[6,3,5,1,3],3],[[2,5,1],9]], ["Only 1 moves to the light group. The heavier group keeps the order 6, 3, 5, 3.","All crates are light already."],
lambda: [[[3,4,2,3],3]] + chains(lambda v:[v,r(-4,4)]),
["Can you collect each group without reversing it?", "Build two chains with tail pointers.", "Append each crate to its group's tail. End the heavy chain and attach it after the light chain."],
"0 to 18000 nodes. Weights and cutoff are integers.")

chain("order-the-swatches","sort-list","rewire-links","medium","head",
"Fabric swatches on a singly linked chain `head` carry integer shade codes. Return the head of a chain containing all those codes in nondecreasing order. Keep every copy of a repeated code. An empty chain stays empty.",
"""    def sort(first):
        if not first or not first.next:
            return first
        slow,fast = first,first.next
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        right = slow.next
        slow.next = None
        a,b = sort(first),sort(right)
        tail = dummy = ListNode()
        while a and b:
            if a.val <= b.val:
                tail.next,a = a,a.next
            else:
                tail.next,b = b,b.next
            tail = tail.next
        tail.next = a or b
        return dummy.next
    return sort(head)""",
"""    heapify(values)
    result = [heappop(values) for _ in range(len(values))]
""" + make_chain,
("a.val <= b.val","a.val >= b.val","wrong_order"),
[[[7,-1,4,-1]], [[]]], ["Both copies of -1 precede 4 and 7.","There are no swatches."],
lambda: [[[8,8,8]],[[5,4,3,2,1]]] + chains(lambda v:[v]),
["How can two already sorted chains be joined in order?", "Merge-sort the chain.", "Split it near the middle and sort each half. Repeatedly link the smaller front node, then attach the remaining tail."],
"0 to 18000 nodes with integer codes.","O(n log(n + 1))","O(log(n + 1))")

chain("flip-full-bundles","reverse-nodes-in-k-group","rewire-links","hard","head, k",
"Tags form a singly linked chain `head`. Starting at the front, split them into consecutive bundles of `k` tags. Reverse each full bundle in place in the sequence. Leave a final bundle with fewer than `k` tags in its original order. Return the resulting head, or an empty chain if there are no tags.",
"""    dummy = ListNode(0,head)
    before = dummy
    while True:
        last = before
        for _ in range(k):
            last = last.next
            if not last:
                return dummy.next
        after = last.next
        previous,current = after,before.next
        old_first = current
        while current is not after:
            following = current.next
            current.next = previous
            previous,current = current,following
        before.next = last
        before = old_first""",
"""    result = []
    for i in range(0,len(values),k):
        part = values[i:i+k]
        result.extend(reversed(part) if len(part) == k else part)
""" + make_chain,
("return dummy.next","tail = before.next\n                prev = None\n                while tail:\n                    tail.next,prev,tail = prev,tail,tail.next\n                before.next = prev\n                return dummy.next","misread"),
[[[6,8,2,5,4],3],[[4,9],3]], ["Only the first three tags form a full bundle.","The whole chain is too short to flip."],
lambda: [[[1,2,3,4],2],[[3,4,2],1]] + chains(lambda v:[v,r(1,7)]),
["How can you check that an entire bundle exists before changing links?", "Locate the last node of each full bundle first.", "Reverse links up to the next bundle's boundary. The old first node becomes the predecessor for the next bundle."],
"0 to 18000 nodes with integer values. 1 <= k <= 18000.")

chain("lift-the-middle-card","delete-the-middle-node-of-a-linked-list","fast-and-slow","medium","head",
"Cards form a singly linked chain `head` in dealing order. Remove the middle card and return the head of the remaining chain in order. For an even number of cards remove the later of the two middle cards. An empty chain stays empty.",
"""    dummy = ListNode(0,head)
    before,fast = dummy,head
    while fast and fast.next:
        before = before.next
        fast = fast.next.next
    if before.next:
        before.next = before.next.next
    return dummy.next""",
"""    if values:
        values.pop(len(values)//2)
    result = values
""" + make_chain,
("while fast and fast.next:","while fast and fast.next and fast.next.next:","off_by_one"),
[[[4,7,3,8]],[[9]]], ["The later middle card carries 3.","Removing the only card leaves an empty chain."],
lambda: [[[4,4,2,4]],[[7,1]]] + chains(lambda v:[v]),
["Where is a half-speed pointer when the fast pointer reaches the end?", "Advance a predecessor once for every two fast steps.", "Start the predecessor at a dummy node. After the paired steps it sits just before the card to unlink."],
"0 to 18000 nodes with integer values.")

chain("paired-counterweights","maximum-twin-sum-of-a-linked-list","fast-and-slow","medium","head",
"An even number of counterweights hang in a singly linked chain `head`. Pair the first with the last, the second with the next to last, and so on. Each node holds a signed integer reading. Return the largest sum of the readings in any one pair.",
"""    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    last = None
    while slow:
        slow.next,last,slow = last,slow,slow.next
    best = -inf
    while last:
        best = max(best,head.val+last.val)
        head,last = head.next,last.next
    return best""",
"""    return max(a+b for a,b in zip(values[:len(values)//2],reversed(values)))""",
("best = -inf","best = 0","wrong_start"),
[[[8,4,7,1]],[[-6,-2]]], ["The inner pair sums to 11 and the outer pair to 9.","There is one pair and its sum is -8."],
lambda: [[[0,0]],[[5,5,5,5]]] + chains(lambda v:[v],(2,4,6,8,12,24,60,18000)),
["How can you read the second half backward?", "Find the midpoint, then reverse the second half.", "Walk the front and the reversed half together. Compare each pair sum with the best seen so far."],
"Even chain length from 2 to 18000.",node=False)

chain("exchange-end-tags","swapping-nodes-in-a-linked-list","rewire-links","medium","head, k",
"A singly linked chain `head` holds numbered tags. Exchange the values on the `k`th tag from the front and the `k`th tag from the back, counting from 1 at each end. Return the head. If both positions name the same tag, its value stays the same.",
"""    front = head
    for _ in range(k-1):
        front = front.next
    lead,back = front,head
    while lead.next:
        lead = lead.next
        back = back.next
    front.val,back.val = back.val,front.val
    return head""",
"""    values[k-1],values[-k] = values[-k],values[k-1]
    result = values
""" + make_chain,
("lead,back = front,head","lead,back = head,head","wrong_start"),
[[[9,2,3,6,1],2],[[7,5,8],2]], ["Exchange 2 and 6.","Both counts reach the tag marked 5."],
lambda: [[[2],1],[[3,7,1],3],[[1,8,3,2],2]] + chains(lambda v:[v,r(1,len(v))],(2,3,4,5,8,18,70,18000)),
["Can a second pointer locate the matching tag without measuring the chain?", "Keep a fixed gap between two pointers.", "Start the leader at the chosen front tag and the follower at the head. When the leader reaches the tail, swap the chosen tag's value with the follower's."],
"1 <= k <= chain length <= 18000. Tag values are integers.")

chain("recall-a-batch","remove-linked-list-elements","dummy-head","easy","head, recalled",
"A singly linked shipping line `head` stores an integer batch number on each parcel. Remove every parcel whose number equals `recalled`. Return the head of the surviving parcels in their original order, or an empty chain if none remain.",
"""    dummy = ListNode(0,head)
    previous = dummy
    while previous.next:
        if previous.next.val == recalled:
            previous.next = previous.next.next
        else:
            previous = previous.next
    return dummy.next""",
"""    result = [v for v in values if v != recalled]
""" + make_chain,
("previous.next = previous.next.next","previous.next = previous.next.next\n            if previous.next:\n                previous = previous.next","pointer_not_moved"),
[[[4,4,7,4,9],4],[[6,6],6]], ["Both leading parcels and the later parcel numbered 4 are recalled.","No parcel survives."],
lambda: [[[2,3,4],7],[[6,1,1],1]] + chains(lambda v:[v,r(-2,2)]),
["Which link has to change when two recalled parcels are adjacent?", "Scan with a dummy node before the first parcel.", "When removing a parcel, keep its predecessor in place. Advance only after keeping the next parcel."],
"0 to 18000 nodes. Batch numbers are integers.")

chain("double-the-meter","double-a-number-represented-as-a-linked-list","rewire-links","medium","head",
"A mechanical meter stores a nonnegative integer as a singly linked chain `head` of decimal digits, most significant first. Return the head of a digit chain for twice that number, also most significant first. Use no leading zero except for the number zero itself.",
"""    if head.val >= 5:
        head = ListNode(0,head)
    digit = head
    while digit:
        # A carry arrives exactly when the next digit is at least five.
        carry = int(digit.next is not None and digit.next.val >= 5)
        digit.val = (2*digit.val + carry) % 10
        digit = digit.next
    return head""",
"""    carry = 0
    result = []
    for v in reversed(values):
        carry,digit = divmod(2*v+carry,10)
        result.append(digit)
    if carry:
        result.append(carry)
    result.reverse()
""" + make_chain,
("digit.next.val >= 5","digit.next.val > 5","off_by_one"),
[[[3,5,8]],[[7,0,2]]], ["Twice 358 is 716.","The leading 7 creates a new digit in 1404."],
lambda: [[[0]],[[5]],[[9,9,9]],[[1,0,0]]] + [[[r(1,9)]+[r(0,9) for _ in range(n-1)]] for n in (2,3,4,5,9,60,18000)],
["What can the digit to the right tell you about its carry?", "Look ahead one digit while walking left to right.", "A digit of at least five sends one to its left when doubled. Add a leading node when the first digit sends a carry."],
"1 to 18000 decimal digits. The input has no leading zero except for zero.")


chain("keep-the-skyline","remove-nodes-from-linked-list","rewire-links","medium","head",
"A model street is a singly linked chain `head` of building heights, ordered from left to right. Remove each building that has a strictly taller building anywhere to its right in the original street. Return the surviving heights as a linked chain in their original order. Equal heights do not hide one another. An empty street stays empty.",
"""    reverse = None
    while head:
        head.next,reverse,head = reverse,head,head.next
    kept = None
    while reverse:
        following = reverse.next
        if kept is None or reverse.val >= kept.val:
            reverse.next = kept
            kept = reverse
        reverse = following
    return kept""",
"""    result = []
    for height in values:
        while result and result[-1] < height:
            result.pop()
        result.append(height)
""" + make_chain,
("reverse.val >= kept.val","reverse.val > kept.val","wrong_duplicates"),
[[[6,3,5,5,2]],[[1,4,8]]], ["The 3 is hidden by a 5. Both buildings of height 5 survive.","Only the final building survives."],
lambda: [[[4,4,4]],[[5,4,3,2]]] + chains(lambda v:[[abs(x) for x in v]]),
"Can you decide a building's fate if you have already seen all buildings on its right?|Reverse the chain and keep a running maximum.|Prepend each building that matches or exceeds that maximum. This restores the original order of survivors.".split("|"),
"0 to 18000 nodes with nonnegative integer heights.")

chain("read-the-switches","convert-binary-number-in-a-linked-list-to-integer","rewire-links","easy","head",
"A row of switches forms a singly linked chain `head`. Each switch holds 0 or 1, and the first switch is the most significant bit. Return the nonnegative integer shown in binary by the row. Leading zeroes are allowed and an empty row represents 0.",
"""    number = 0
    while head:
        number = 2*number + head.val
        head = head.next
    return number""",
"""    return sum(bit << i for i,bit in enumerate(reversed(values)))""",
("2*number + head.val","number + head.val","misread"),
[[[0,1,1,0]],[[1,0,0,1,1]]], ["The set bits have weights four and two.","The set bits have weights sixteen, two and one."],
lambda: [[[]],[[0]],[[1]],[[1,0]],[[0,0,1]]] + [[[r(0,1) for _ in range(n)]] for n in (3,5,8,12,20,30)],
["What happens to the current value when you append a binary digit?", "Accumulate the value from the most significant bit.", "Double the running value to make room. Add the next switch value and advance."],
"0 to 30 switches.",node=False)

chain("cancel-ledger-runs","remove-zero-sum-consecutive-nodes-from-linked-list","dummy-head","medium","head",
"A singly linked ledger `head` holds signed integer entries in posting order. Repeatedly remove a nonempty consecutive run whose sum is zero. If several runs qualify, remove the one starting earliest in the current chain; among runs starting there, remove the longest. Stop when no such run remains. Return the head of the remaining ledger in order, possibly empty.",
"""    dummy = ListNode(0,head)
    last = {}
    total = 0
    node = dummy
    while node:
        total += node.val
        last[total] = node
        node = node.next
    total = 0
    node = dummy
    while node:
        total += node.val
        # Equal prefix totals enclose a zero-sum run.
        node.next = last[total].next
        node = node.next
    return dummy.next""",
"""    result = values
    i = 0
    while i < len(result):
        total = 0
        end = i
        for j in range(i,len(result)):
            total += result[j]
            if total == 0:
                end = j+1
        if end > i:
            del result[i:end]
        else:
            i += 1
""" + make_chain,
("last[total] = node","last.setdefault(total,node)","wrong_duplicates") if False else
("node.next = last[total].next","if node.next and node.next.val == 0:\n            node.next = node.next.next","misread"),
[[[2,3,-5,4,1]],[[4,-4,1,3,-4,7]]],
["The first three entries cancel, leaving 4 and 1.","Two runs start at the first 4. The longer one leaves just 7."],
lambda: [[[1,2,-3,3,4]],[[0,0,0]],[[3,1,-1,-3]],[[3,2,-3,1]]] + chains(lambda v:[v],(0,1,2,5,8,15,40)) + [[[1]*16000]],
["What do equal running totals tell you about the entries between them?", "Record the last node at each prefix sum.", "Walk again from a dummy zero. At each surviving prefix, skip to the successor of its last matching total to remove the longest possible run there."],
"0 to 18000 nodes with integer values.",space="O(n)")

topic = "backtracking"

problem("quiet-rooks-and-diagonals","n-queens","constraint-search","hard","n",
"A tile maker wants one star in each row of an `n` by `n` panel. No two stars may share a column or a diagonal of either slope. Return all valid panels in any order. Represent a panel by a list whose entry at row i is the zero-based column of that row's star, reading rows top to bottom. Reflections and rotations count separately when their lists differ. The empty panel has one placement, [].",
"""    panels = []
    columns,down,up = set(),set(),set()
    path = []
    def place(row):
        if row == n:
            panels.append(path[:])
            return
        for col in range(n):
            if col in columns or row-col in down or row+col in up:
                continue
            path.append(col)
            columns.add(col)
            down.add(row-col)
            up.add(row+col)
            place(row+1)
            columns.remove(col)
            down.remove(row-col)
            up.remove(row+col)
            path.pop()
    place(0)
    return panels""",
"""    result = []
    for cols in permutations(range(n)):
        if len({i-c for i,c in enumerate(cols)}) == n and len({i+c for i,c in enumerate(cols)}) == n:
            result.append(list(cols))
    return result""",
("or row+col in up","or False","misread") if False else ("or row+col in up","or -(row+col+1) in up","misread"),
[[4],[2]], ["There are two placements. Reflect either one left to right to get the other.","The two stars would share a column or a diagonal."],
lambda: [[n] for n in range(10)],
["How can a partial panel tell you that a column is already unsafe?", "Backtrack by row and track occupied diagonal and column numbers.", "One diagonal family has constant row minus column and the other has constant row plus column. Undo all three marks before trying the next choice."],
"0 <= n <= 9.","O(n * n! + output size)","O(n + output size)",compare="return_unordered")

problem("tasting-flight","combinations","choose-or-skip","medium","n, k",
"A shop numbers its tea tins from 1 through `n`. Return every way to pick exactly `k` different tins for a tasting. Write the tin numbers within each choice in increasing order. Choices may appear in any order. Picking zero tins gives one empty choice; picking more tins than exist gives no choices.",
"""    choices = []
    path = []
    def pick(first):
        if len(path) == k:
            choices.append(path[:])
            return
        # Leave enough higher numbers for the rest of the flight.
        last = n - (k-len(path)) + 1
        for tin in range(first,last+1):
            path.append(tin)
            pick(tin+1)
            path.pop()
    pick(1)
    return choices""",
"""    return [list(row) for row in combinations(range(1,n+1),k)]""",
("range(first,last+1)","range(first,last)","off_by_one"),
[[4,3],[2,0]], ["A flight of three leaves out exactly one of the four tins.","There is one way to pick nothing."],
lambda: [[0,0],[0,2],[1,1],[4,5],[7,7],[8,2],[10,3],[13,1],[16,15],[40,39],[90,90],[15,4]],
["Which tin numbers remain available after your last pick?", "Build an increasing choice by backtracking.", "Try each feasible next tin once. Stop a loop early when there would be too few higher numbers to finish."],
"0 <= n, k <= 100. At most 2000 choices.","O(1 + (k + 1) * number of choices)","O(k + output size)",compare="return_unordered")

problem("button-samplers","subsets-ii","choose-or-skip","medium","buttons",
"Each integer in `buttons` is the color code of one button. Return every distinct sampler you can take, including the empty sampler. Buttons of the same color are interchangeable, and you cannot use more copies than you have. List the codes inside each sampler in nondecreasing order. The samplers themselves may appear in any order.",
"""    stock = sorted(Counter(buttons).items())
    samplers = []
    path = []
    def choose(i):
        if i == len(stock):
            samplers.append(path[:])
            return
        color,count = stock[i]
        choose(i+1)
        for _ in range(count):
            path.append(color)
            choose(i+1)
        del path[-count:]
    choose(0)
    return samplers""",
"""    found = {()}
    for color in sorted(buttons):
        found |= {s+(color,) for s in found}
    return list(map(list,found))""",
("range(count):","range(1):","wrong_duplicates"),
[[[4,1,4]],[[]]], ["A sampler may contain zero, one or two 4s, each with or without a 1.","The only sampler uses no buttons."],
lambda: [[[0]],[[2,2]],[[-1,2,-1]],[[4,4,4,4]],[[1,2,3]],[[5,3,5,3]],[[0,0,1,1,2]],[[1]*40],[list(range(10))]],
["What distinguishes two samplers made from the same colors?", "Choose a count for each distinct color.", "Process colors in sorted order. For each color try every count from zero through its stock and restore the path afterward."],
"0 to 40 buttons with integer codes. At most 1500 distinct samplers.","O(n log(n + 1) + total output entries and rows)","O(n + output size)",compare="return_unordered")

problem("marquee-orders","permutations-ii","arrangements","medium","tiles",
"A marquee has one numbered tile for each integer in `tiles`. Arrange all the tiles in a row. Return every distinct left-to-right sequence in any order. Tiles with equal numbers look identical. With no tiles there is one empty arrangement.",
"""    counts = Counter(tiles)
    rows = []
    path = []
    def fill():
        if len(path) == len(tiles):
            rows.append(path[:])
            return
        for value in counts:
            if counts[value]:
                counts[value] -= 1
                path.append(value)
                fill()
                path.pop()
                counts[value] += 1
    fill()
    return rows""",
"""    rows = {()}
    for tile in tiles:
        rows = {row[:i]+(tile,)+row[i:] for row in rows for i in range(len(row)+1)}
    return list(map(list,rows))""",
("if counts[value]:","if value not in path:","wrong_duplicates"),
[[[7,7,2]],[[]]], ["The single 2 can occupy any of three positions.","One arrangement has length zero."],
lambda: [[[2]],[[5,5]],[[-1,0]],[[1,1,2,2]],[[4,2,3]],[[3]*22],[[0,0,0,1,2]],[[1]*9+[2,3]],[list(range(6))]],
["Should two identical tiles lead to separate branches at the same position?", "Track the remaining count of each number.", "Choose a number with stock left, reduce its count and fill the next position. Restore the stock when that branch finishes."],
"0 to 22 tiles with integer values. At most 1500 distinct arrangements.","O((n + 1)² * number of arrangements)","O(n + output size)",compare="return_unordered")

problem("nine-drawer-tally","combination-sum-iii","choose-or-skip","medium","k, total",
"A cabinet has nine drawers numbered 1 through 9. Return all ways to open exactly `k` different drawers whose numbers add up to `total`. Write each choice in increasing order and return the choices in any order. If none work, return []. Opening no drawers has total zero.",
"""    answers = []
    path = []
    def choose(first,remaining):
        if len(path) == k:
            if remaining == 0:
                answers.append(path[:])
            return
        for drawer in range(first, min(9,remaining)+1):
            path.append(drawer)
            choose(drawer+1,remaining-drawer)
            path.pop()
    choose(1,total)
    return answers""",
"""    result = []
    for mask in range(512):
        row = [i+1 for i in range(9) if mask & (1 << i)]
        if len(row) == k and sum(row) == total:
            result.append(row)
    return result""",
("choose(drawer+1,remaining-drawer)","choose(drawer,remaining-drawer)","wrong_duplicates"),
[[2,14],[3,5]], ["The pairs are 5 with 9 and 6 with 8.","The three smallest distinct drawer numbers already sum to six."],
lambda: [[0,0],[0,5],[1,9],[1,0],[2,4],[3,12],[4,25],[5,42],[8,40],[9,45],[9,44],[2,100]],
["What information do you need after choosing the smallest drawer?", "Backtrack over increasing drawer numbers.", "Subtract each chosen number from the outstanding total. Save a choice only when both its length and its sum match."],
"0 <= k <= 9. 0 <= total <= 100.","O(9 * 2⁹)","O(9 + output size)",compare="return_unordered")

problem("case-stamps","letter-case-permutation","choose-or-skip","easy","stamp",
"A label machine reads `stamp`, a string of ASCII letters and decimal digits. Each letter position can independently print in uppercase or lowercase. Digits print as given. Return all distinct printed strings in any order, including the original spelling. An empty stamp produces one empty string.",
"""    result = []
    letters = list(stamp)
    def print_from(i):
        if i == len(letters):
            result.append(''.join(letters))
            return
        ch = letters[i]
        if ch.isalpha():
            for form in (ch.lower(),ch.upper()):
                letters[i] = form
                print_from(i+1)
        else:
            print_from(i+1)
    print_from(0)
    return result""",
"""    choices = [(ch.lower(),ch.upper()) if ch.isalpha() else (ch,) for ch in stamp]
    return [''.join(row) for row in product(*choices)]""",
("if ch.isalpha():","if ch.islower():","misread"), [["K4p"],["80"]],
["The K and p each have two forms, giving four strings.","The digits have only one form."],
lambda: [[s] for s in ("","M","b","8","00Z","aa","AB","0z0Z","plum2","pass12CODE","1234567890"*8,"abcdefghijk")],
["Which positions actually offer a choice?", "Branch on each letter's case.", "Keep digits fixed as you advance. Emit the completed string when all positions are filled."],
"At most 100 characters including at most 11 letters.","O((n + 1) * 2^letters)","O(n + output size)",compare="return_unordered")


def word_cases():
    cases = []
    for n in (2,3,4,5,6,8,12):
        board = [''.join(random.choice('moss') for _ in range(n)) for _ in range(3)]
        words = [board[0],board[1][::-1]] + [''.join(random.choice('mos') for _ in range(r(1,6))) for _ in range(15)]
        cases.append([board,words])
    board = ['a'*70 for _ in range(60)]
    # Many dictionary entries share an impossible prefix.
    words = ['aab'+''.join(s) for s in product_letters(8)]
    return cases + [[board,words+['a','aaaa']]]


def product_letters(length):
    from itertools import product
    return product('cd',repeat=length)


problem("letter-trails","word-search-ii","constraint-search","hard","board, words",
"A sign painter has a rectangular `board` given as rows of lowercase letters and a list of candidate `words`. A word can start at any square. Each following letter must come from a square sharing a side with the previous square, and a trail cannot reuse a square. Different words may reuse the same squares. Return each distinct candidate that can be read, once, in any order. An empty board or candidate list gives [].",
"""    trie = {}
    for word in words:
        branch = trie
        for ch in word:
            branch = branch.setdefault(ch,{})
        branch['!'] = word
    result = []
    used = set()
    def visit(i,j,parent):
        ch = board[i][j]
        branch = parent.get(ch)
        if branch is None or (i,j) in used:
            return
        if '!' in branch:
            result.append(branch.pop('!'))
        used.add((i,j))
        for a,b in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
            if branch and 0 <= a < len(board) and 0 <= b < len(board[0]):
                visit(a,b,branch)
        used.remove((i,j))
        # A spent prefix cannot produce another requested word.
        if not branch:
            del parent[ch]
    for i,row in enumerate(board):
        for j in range(len(row)):
            visit(i,j,trie)
    return result""",
"""    cells = {(i,j):ch for i,row in enumerate(board) for j,ch in enumerate(row)}
    stock = Counter(cells.values())
    def exists(word):
        if Counter(word) - stock:
            return False
        stack = [(pos,1,{pos}) for pos,ch in cells.items() if ch == word[0]]
        while stack:
            (i,j),k,used = stack.pop()
            if k == len(word):
                return True
            for pos in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
                if pos not in used and cells.get(pos) == word[k]:
                    stack.append((pos,k+1,used | {pos}))
        return False
    return [word for word in set(words) if exists(word)]""",
("result.append(branch.pop('!'))","result.append(branch['!'])","wrong_duplicates"),
[[["ink","pad"],["ink","in","kid","in","ipi"]],[["aa"],["a","aa","aaa"]]],
["Read in and ink along the top row. Neither kid nor ipi has a legal trail.","There are two squares, so the three-letter word needs a forbidden reuse."],
lambda: [[[],["a"]],[["s"],[]],[["ab","cd"],["ad","ac","bd","bc"]],[["ab","dc"],["abcda","abcd","dcba"]]] + word_cases(),
["Can one trail check several candidates that begin alike?", "Build a prefix tree and backtrack through adjacent squares.", "Stop when a prefix is absent or a square is already on the trail. Remove a completed word's marker so other trails cannot report it again."],
"0 to 70 rows of equal length, each with 1 to 70 letters. At most 2000 candidates, each 1 to 12 lowercase letters.","O(dictionary size + board area * 4 * 3^(longest word length))","O(dictionary size + longest word length + output size)",compare="return_unordered")

problem("receipt-equations","expression-add-operators","constraint-search","hard","digits, target",
"A till prints a nonempty string `digits` of decimal digits. Keep them all in their original order. In each gap insert +, -, *, or nothing to form an expression. Each operand must be a nonnegative integer written without a leading zero, except for 0 itself. Multiplication comes first; addition and subtraction then run left to right. Return all expression strings equal to the integer `target`, in any order, with no spaces or parentheses. Return [] if none work.",
"""    result = []
    def extend(i,expression,value,last):
        if i == len(digits):
            if value == target:
                result.append(expression)
            return
        for end in range(i+1,len(digits)+1):
            if end > i+1 and digits[i] == '0':
                break
            token = digits[i:end]
            number = int(token)
            if i == 0:
                extend(end,token,number,number)
            else:
                extend(end,expression+'+'+token,value+number,number)
                extend(end,expression+'-'+token,value-number,-number)
                # Replace the last signed term by its product.
                extend(end,expression+'*'+token,value-last+last*number,last*number)
    extend(0,'',0,0)
    return result""",
"""    found = []
    for gaps in product(('', '+', '-', '*'),repeat=len(digits)-1):
        numbers = [digits[0]]
        ops = []
        for op,ch in zip(gaps,digits[1:]):
            if op:
                ops.append(op)
                numbers.append(ch)
            else:
                numbers[-1] += ch
        if any(len(s)>1 and s.startswith('0') for s in numbers):
            continue
        terms = [int(numbers[0])]
        for op,s in zip(ops,numbers[1:]):
            number = int(s)
            if op == '*':
                terms[-1] *= number
            else:
                terms.append(number if op == '+' else -number)
        if sum(terms) == target:
            found.append(digits[0]+''.join(op+ch for op,ch in zip(gaps,digits[1:])))
    return found""",
("value-last+last*number","value*number","misread"),
[["234",14],["08",8]], ["Only 2+3*4 makes 14.","0+8 works. The two-character operand 08 is forbidden."],
lambda: [[s,t] for s,t in [("0",0),("7",2),("00",0),("42",42),("321",-5),("832",2),("212",0),("405",20),("9004",5),("27163",12),("37216984",25),("314276589",43)]],
["When you append a multiplication, which part of the running value changes?", "Backtrack over operand boundaries and remember the last signed term.", "Addition and subtraction start a fresh term. For multiplication, take the old term out of the total and put its product back."],
"1 to 9 digits. -1000000000 <= target <= 1000000000.","O(n * 4^n)","O(n² + output size)",compare="return_unordered")

problem("divisible-pegs","beautiful-arrangement","arrangements","medium","n",
"A rack has pegs numbered 1 through `n` and one tile with each of those numbers. Place one tile on every peg, using each tile once. A tile fits if its number divides the peg number evenly or the peg number divides the tile number evenly. Return the number of different complete placements. There is one way to fill an empty rack.",
"""    fits = [[v for v in range(1,n+1) if pos % v == 0 or v % pos == 0]
            for pos in range(1,n+1)]
    # Fill restrictive pegs first to cut off impossible placements early.
    fits.sort(key=len)
    used = set()
    def count(i):
        if i == n:
            return 1
        total = 0
        for v in fits[i]:
            if v not in used:
                used.add(v)
                total += count(i+1)
                used.remove(v)
        return total
    return count(0)""",
"""    ways = [0]*(1 << n)
    ways[0] = 1
    for mask in range(1,1 << n):
        peg = mask.bit_count()
        for tile in range(1,n+1):
            bit = 1 << (tile-1)
            if mask & bit and (peg % tile == 0 or tile % peg == 0):
                ways[mask] += ways[mask ^ bit]
    return ways[-1]""",
("or v % pos == 0","and v % pos == 0","misread"), [[3],[0]],
["Besides the numbered order, tile 1 can trade pegs with either 2 or 3.","The empty placement uses every tile."],
lambda: [[n] for n in range(1,16)],
["Which pegs accept the fewest different tiles?", "Backtrack through the pegs, using a set of occupied tile numbers.", "Try each fitting unused tile, then release it after counting the completions. Filling restrictive pegs first reduces the number of partial placements."],
"0 <= n <= 15.","O(n * n!)","O(n²)")

problem("berry-trail","path-with-maximum-gold","constraint-search","medium","tiles",
"A rectangular berry plot `tiles` shows how many berries grow on each square. A picker may start on any positive square and walk to positive squares sharing a side. No square may be visited twice in one walk. The picker collects all berries on every visited square and may stop at any time. Return the most berries one walk can collect, or 0 if there are none.",
dims + steps + """    def pick(i,j):
        berries = tiles[i][j]
        tiles[i][j] = 0
        extra = max((pick(a,b) for a,b in neighbors(i,j) if tiles[a][b]),default=0)
        tiles[i][j] = berries
        return berries+extra
    return max((pick(i,j) for i in range(rows) for j in range(cols) if tiles[i][j]),default=0)""",
"""    locations = [(i,j) for i,row in enumerate(tiles) for j,v in enumerate(row) if v]
    if not locations:
        return 0
    adjacent = [sum(1 << k for k,(a,b) in enumerate(locations) if abs(i-a)+abs(j-b)==1)
                for i,j in locations]
    # For each subset, store all possible last squares of a walk using exactly it.
    ends = [0]*(1 << len(locations))
    totals = [0]*len(ends)
    best = 0
    for mask in range(1,len(ends)):
        bit = mask & -mask
        i,j = locations[bit.bit_length()-1]
        totals[mask] = totals[mask^bit]+tiles[i][j]
        if mask == bit:
            ends[mask] = bit
        else:
            bits = mask
            while bits:
                last = bits & -bits
                if ends[mask^last] & adjacent[last.bit_length()-1]:
                    ends[mask] |= last
                bits -= last
        if ends[mask]:
            best = max(best,totals[mask])
    return best""",
("tiles[i][j] = berries","tiles[i][j] = 0","changed_while_looping"),
[[[[0,7,0],[4,2,9],[0,6,0]]], [[[0,0]]]], ["Walk from 9 through 2 to 7 for 18 berries. A third arm would require returning to the center.","No square has berries."],
lambda: [[[[5]]],[[[2,0],[0,8]]],[[[1,1],[1,1]]],[[[8,0,1,1]]]] + [[grid(a,b,0,5)] for a,b in [(1,5),(6,1),(2,4),(3,3),(3,4)]] + [[[[1]*4 for _ in range(4)]], [[[7 if i == 15 and j < 12 else 0 for j in range(80)] for i in range(80)]]],
["Which squares should become available again after trying a branch?", "Backtrack over simple paths starting at every positive square.", "Mark the current square empty while exploring its neighbors. Restore it before returning so another route may collect it."],
"1 to 80 rows and columns. At most 16 positive squares. Each square holds 0 to 100 berries.","O(rows * cols + p * 3^p) for p positive squares","O(p + 1)")

