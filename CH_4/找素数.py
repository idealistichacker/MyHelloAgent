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

    # 使用 bytearray 替代 list[bool] 以降低内存开销并提升缓存命中率
    # 初始值 1 表示素数，0 表示合数
    is_prime = bytearray([1]) * (n + 1)
    is_prime[0] = 0
    is_prime[1] = 0

    primes = []
    for i in range(2, n + 1):
        if is_prime[i]:
            primes.append(i)
        for p in primes:
            if i * p > n:
                break
            is_prime[i * p] = 0
            if i % p == 0:
                break

    return primes

if __name__ == '__main__':
    print(find_primes(99999999))