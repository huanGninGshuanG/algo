def build_sa(s):
    """返回后缀数组 sa，复杂度 O(n log n)"""
    n = len(s)
    if n == 1:
        return [0]

    # 初始排序：按单个字符，先离散化 rank 使其值域在 [0, n) 内
    sa = sorted(range(n), key=lambda i: ord(s[i]))
    rank = [0] * n
    rank[sa[0]] = 0
    for i in range(1, n):
        rank[sa[i]] = rank[sa[i - 1]] + (s[sa[i]] != s[sa[i - 1]])
    tmp = [0] * n
    k = 1

    while k < n:
        # 对 rank 做离散化/去重，方便接下来基数排序的值域是 O(n)
        # 第一关键字按 rank[i]，第二关键字按 rank[i+k]

        # ---------- 基数排序 ----------
        cnt = [0] * (n + 1)

        # 按第二关键字 (rank[i+k]) 排序
        for i in range(n):
            second = rank[i + k] + 1 if i + k < n else 0
            cnt[second] += 1
        for i in range(1, n + 1):
            cnt[i] += cnt[i - 1]
        for i in range(n - 1, -1, -1):
            second = rank[sa[i] + k] + 1 if sa[i] + k < n else 0
            cnt[second] -= 1
            tmp[cnt[second]] = sa[i]

        # 按第一关键字 (rank[i]) 排序
        cnt = [0] * (n + 1)
        for i in range(n):
            cnt[rank[i]] += 1
        for i in range(1, n + 1):
            cnt[i] += cnt[i - 1]
        for i in range(n - 1, -1, -1):
            cnt[rank[tmp[i]]] -= 1
            sa[cnt[rank[tmp[i]]]] = tmp[i]

        # ---------- 重新计算 rank ----------
        tmp[sa[0]] = 0
        for i in range(1, n):
            prev, cur = sa[i - 1], sa[i]
            r1_prev, r1_cur = rank[prev], rank[cur]
            r2_prev = rank[prev + k] if prev + k < n else -1
            r2_cur = rank[cur + k] if cur + k < n else -1
            tmp[cur] = tmp[prev] + ((r1_prev, r2_prev) != (r1_cur, r2_cur))

        rank, tmp = tmp, rank
        if rank[sa[-1]] == n - 1:  # 已经全部区分开
            break
        k <<= 1

    return sa


def build_rank(sa):
    """从 sa 构建 rank 数组"""
    n = len(sa)
    rank = [0] * n
    for i in range(n):
        rank[sa[i]] = i
    return rank


def build_height(s, sa, rank):
    """Kasai 算法，O(n) 求 height 数组"""
    n = len(s)
    height = [0] * n
    k = 0
    for i in range(n):
        if rank[i] == 0:
            k = 0
            continue
        j = sa[rank[i] - 1]
        while i + k < n and j + k < n and s[i + k] == s[j + k]:
            k += 1
        height[rank[i]] = k
        if k > 0:
            k -= 1
    return height


  # ============ RMQ 快速查询 LCP ============
import math

class RMQ:
    def __init__(self, arr):
        n = len(arr)
        K = n.bit_length()
        self.st = [arr[:]]
        for j in range(1, K):
            prev = self.st[-1]
            step = 1 << (j - 1)
            cur = [min(prev[i], prev[i + step]) for i in range(n - (1 << j) + 1)]
            self.st.append(cur)
        print(self.st)

    def query(self, l, r):  # [l, r] 闭区间
        k = (r - l + 1).bit_length() - 1
        return min(self.st[k][l], self.st[k][r - (1 << k) + 1])


def build_lcp_query(height):
    """用 height 构建 RMQ，支持 O(1) 查询任意两个后缀的 LCP"""
    return RMQ(height)


def lcp(rank, rmq, i, j):
    """查询后缀 s[i..] 和 s[j..] 的最长公共前缀"""
    if i == j:
        return len(rank) - i
    a, b = rank[i], rank[j]
    if a > b:
        a, b = b, a
    return rmq.query(a + 1, b)


# ============ 使用示例 ============
if __name__ == "__main__":
    s = "banana"
    sa = build_sa(s)
    rank = build_rank(sa)
    height = build_height(s, sa, rank)
    rmq = build_lcp_query(height)

    print("字符串:", s)
    for i in sa:
        print(f"  sa[{rank[i]:2d}] = {i:2d}  →  {s[i:]}")
    print("sa   :", sa)
    print("rank :", rank)
    print("height:", height)
    print("LCP(0,3) =", lcp(rank, rmq, 0, 3))  # s[0:]=banana vs s[3:]=ana → "a"? 不对，ana 和 ana → 3? 不，banana vs ana → LCP=0
    print("LCP(1,3) =", lcp(rank, rmq, 1, 3))  # anana vs ana → LCP=3