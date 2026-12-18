import os
from math import gcd
from random import Random

rng = Random(1442695040888963407)
WITNESSES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def small_primes(limit=1000):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * len(sieve[i * i::i])
    return [i for i, v in enumerate(sieve) if v]


PRIMES = small_primes()


def prime_test(n):
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in WITNESSES:
        a %= n
        if not a:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def find_factor(n):
    while True:
        y = rng.randrange(n)
        c = rng.randrange(1, n)
        g = r = q = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += 128
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g


def collect(n, bag):
    stack = [n]
    while stack:
        v = stack.pop()
        if v == 1:
            continue
        if prime_test(v):
            bag.append(v)
        else:
            d = find_factor(v)
            stack.append(d)
            stack.append(v // d)


def divisor_sum(n):
    counts = {}
    rest = n
    for p in PRIMES:
        if p * p > rest:
            break
        while rest % p == 0:
            counts[p] = counts.get(p, 0) + 1
            rest //= p
        if rest == 1:
            break
    if rest > 1:
        bag = []
        collect(rest, bag)
        for p in bag:
            counts[p] = counts.get(p, 0) + 1
    total = 1
    for p, e in counts.items():
        # geometric series 1 + p + ... + p**e, exact for any size
        total *= (pow(p, e + 1) - 1) // (p - 1)
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as f:
            tokens = f.read().split()
        if not tokens:
            continue
        n = int(tokens[0])
        answers = [str(divisor_sum(int(t))) for t in tokens[1:1 + n]]
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write("\n".join(answers) + ("\n" if answers else ""))


main()
