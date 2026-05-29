def find_primes(n: int) -> list[int]:
    """
    找出1到n之间（包含n）所有的素数。

    Args:
        n: 搜索范围的上限。

    Returns:
        包含1到n之间所有素数的列表。
    """
    if n < 2:
        return []

    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False

    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            for j in range(i * i, n + 1, i):
                sieve[j] = False

    return [num for num, is_prime in enumerate(sieve) if is_prime]
if __name__ == '__main__':
    print(find_primes(99999999))