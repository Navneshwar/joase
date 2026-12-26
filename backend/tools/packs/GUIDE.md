# Writing problems for JOASE

A pack is a Python file here with a list `P` of dictionaries. `tools/build_pack.py` turns each one into `content/problems/<id>`.

```
cd backend
.venv/Scripts/python tools/build_pack.py <pack name>             # builds what is new
.venv/Scripts/python tools/build_pack.py <pack name> --replace   # builds all of it again
```

## Start of every pack
```python
import random
r = random.randint
P = []
def E(**k): P.append(k)
```

## Python problem
```python
E(id="shelf-gap", title="Shelf Gap", topic="arrays", method="one-pass", level="easy", leetcode="maximum-gap",
  statement="...", solution='''
def shelf_gap(sizes):
    ...''', second='''
def shelf_gap(sizes):
    ...''',
  wrong=[(("text in solution", "replacement"), "off_by_one")],
  hints=["a question", "the idea", "how it works"],
  shown=[[[3, 9, 4]], [[5]]], whys=["9 and 3 are 6 apart.", ""],
  more=lambda: [[[]]] + [[[r(1, 99) for _ in range(n)]] for n in (1, 2, 3, 5, 8, 12, 30, 200, 20000)],
  limits=["0 <= len(sizes) <= 20000"], time="O(n)", space="O(1)")
```
- `solution`, `second`, `wrong`: one plain top-level function with the same name (nested helpers and self-recursion are fine, no imports: `collections`, `heapq`, `bisect`, `functools`, `itertools`, `inf`, `gcd` and friends are ready). `solution` is what learners read: clear names, 1 or 2 short comments that say why.
- `second` must use a DIFFERENT approach, normally slow brute force that is obviously right. It may be too slow for the largest test only.
- `shown`: 2 or 3 example argument lists. `more`: a function giving the hidden ones. Together at least 10 different tests: smallest allowed input, edge cases (ties, duplicates, negatives, all equal, impossible), several mid sizes the second solution can check, and one or two big enough that a naive answer passes 5 seconds (keep each under 200 KB of JSON). A correct solution must finish all tests together in under 2 seconds.
- Every answer must be unique, or say exactly which one to return ("the smallest", "in the order they appear"). If any order of a list is fine, say so and set `compare="return_unordered"`. Changing the first input in place: `compare="mutated_first_arg"`.
- Linked lists and trees: `kinds=["list", None]` per argument (`"list"`, `"lists"`, `"tree"`, `None`) and `nodes_out=True` if the function returns a node. Tests hold plain lists: a tree is level order with None for gaps, like `[3, 9, 20, None, None, 15, 7]`. Nodes have `.val`, `.next`, `.left`, `.right`; the classes are `ListNode` and `TreeNode`.
- Values must survive JSON: lists not tuples, text keys in dictionaries, no sets, no infinity. Round floats, and say so in the statement.

## SQL problem (SQLite)
```python
E(id="rich-staff", title="Rich Staff", topic="sql-select", method="filter-rows", level="easy", leetcode="big-countries",
  tables=[dict(name="Staff", columns=[["id", "INT"], ["name", "TEXT"], ["pay", "INT"]], note="`id` is unique. `pay` can be NULL.")],
  columns=["name"], statement="...", solution="SELECT name\nFROM Staff\nWHERE pay > 50;",
  second="a query written another way", wrong=[(("> 50", ">= 50"), "off_by_one")], hints=[...3...],
  shown=[dict(Staff=[[1, "Ann", 50], [2, "Bo", 70]])], whys=["Only Bo earns more than 50."],
  more=lambda: [dict(Staff=[]), dict(Staff=[...]), ...])
```
- At least 6 datasets in all: empty tables, NULLs where allowed, ties, duplicates, no match, and a few random ones of 10 to 60 rows. Hidden data must catch the usual wrong answers for this question (INNER instead of LEFT JOIN, RANK instead of DENSE_RANK, NOT IN with NULL, ...).
- `compare="rows_in_order"` only when the statement asks for an order, and then the order must be complete: name a tie-breaker. Otherwise rows may come in any order.
- The statement says which columns to return, in which order, and how to round. Dates are TEXT like `2026-03-01`.
- DELETE and UPDATE questions: set `after="SELECT ... FROM ..."`, which reads the changed table.
- `columns` lists the names of the answer's columns.
- `second` must be written differently (join instead of subquery, window instead of self join ...).

## Words
- Simple English for a learner. Short sentences, active voice. Everyday scenes: shops, trains, gardens. The statement defines every rule: what counts, what to return, what happens with empty input or no answer.
- **Never copy text, story, names or example data from LeetCode, NeetCode, DataLemur, StrataScratch, HackerRank or any other site.** Only the underlying idea is shared, and `leetcode="slug"` (or `datalemur=`, `hackerrank=`, `stratascratch=`) links to the related question. The slug must be one that really exists, and its name and number and official level belong in `content/questions.json`, because learners look for a question by its real name. Every new problem must be a known interview question. The title must be our own, it is shown as the scene.
- Text may be adapted only from CSES (`cses=1234`, CC BY-NC-SA 4.0) and PostgreSQL Exercises (`pgexercises="joins/simplejoin"`, CC BY-SA 3.0).
- Hints go in steps and never give the code: 1 is a question, 2 names the idea, 3 explains the method in 2 to 4 sentences. Wrap names from the code in backticks in statements.
- `wrong`: 1 to 3 realistic mistakes, each with its type: off_by_one, missed_empty, wrong_start, wrong_loop, pointer_not_moved, changed_while_looping, wrong_structure, too_slow, misread, wrong_return, python_slip, sql_slip, missed_null, wrong_join, wrong_group, wrong_duplicates, wrong_order. It must fail a test, quickly unless it is too_slow.

## Methods
Each problem names the one method that solves it best:
- arrays: one-pass, prefix-sum, kadane, rewrite-in-place, matrix-walk, intervals
- hashing: hash-lookup, counting, group-by-key
- two-pointers: opposite-ends, same-direction, merge-sorted
- sliding-window: fixed-window, stretching-window
- binary-search: binary-search, search-the-answer
- linked-list: rewire-links, fast-and-slow, dummy-head
- stack: matching-stack, monotonic-stack
- heap: top-k, two-heaps, event-sweep, k-way-merge
- trees: tree-depth-first, tree-level-order, search-tree-order, tree-dp
- graphs: flood-fill, breadth-first-search, graph-depth-first, topological-sort, union-find, dijkstra, spanning-tree, all-pairs-paths
- backtracking: choose-or-skip, arrangements, constraint-search
- greedy: sort-then-pick, farthest-reach
- dynamic-programming: linear-dp, knapsack, grid-dp, two-text-dp, interval-dp, state-dp
- others: bit-tricks, number-theory, fast-power, text-matching, prefix-tree, simulation
- sql-select: filter-rows, sort-and-limit, case-labels, null-handling, set-operations
- sql-aggregate: group-rows, filter-groups, conditional-counting
- sql-joins: inner-join, left-join, anti-join, self-join
- sql-subqueries: scalar-subquery, exists-check, named-steps, recursive-query
- sql-windows: row-ranking, running-totals, neighbour-rows, top-per-group
- sql-dates-text: date-work, text-work
- sql-analytics: gaps-and-islands, retention, funnel-and-share, pivot, change-rows
