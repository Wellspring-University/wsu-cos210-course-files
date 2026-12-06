# WSU-COS 210 LabBook | Practical 4: count the comparisons made by merge sort and by the two searches
# Run from the project folder:  python -m tools.sort_experiment
import math
import random

from labbook.algorithms import Counter, linear_search, lower_bound, merge_sort


def main():
    rng = random.Random(210)
    print(f"{'n':>7} | {'merge sort':>10} {'n log2 n':>9} | {'linear':>7} {'binary':>6} {'log2 n':>6}")
    for n in (10, 100, 1000, 10000, 100000):
        data = [rng.randint(0, 10 * n) for _ in range(n)]
        c = Counter()
        s = merge_sort(data, counter=c)
        targets = [rng.choice(s) for _ in range(20)]
        lin, bin_ = Counter(), Counter()
        for t in targets:
            assert linear_search(s, t, counter=lin) == lower_bound(s, t, counter=bin_)
        print(f"{n:>7} | {c.n:>10} {round(n * math.log2(n)):>9} | {lin.n // 20:>7} {bin_.n // 20:>6} {math.log2(n):>6.1f}")


if __name__ == "__main__":
    main()
