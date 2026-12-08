"""
Algoritmusok programozási feladatgyűjtemény — A-blokk (A1–A5) megoldások
Kódkiegészítéses ZH-felkészítő, teljes, futtatható Python 3 implementáció.
Minden ZH-kritikus sor `# [ZH-KRITIKUS]` jelöléssel ellátva.
"""

from __future__ import annotations

import heapq
import math
import random
import statistics
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple


# =============================================================================
# A1. SZÉLSŐÉRTÉKEK KERESÉSE (Minimum- és maximumkeresés, oszd meg és uralkodj)
# =============================================================================

def minmax_two_passes(arr: Sequence[int]) -> Tuple[int, int, int]:
    """
    1. módszer: Két egymástól független keresés.
    Összehasonlítások száma: mindig pontosan 2*(n - 1).
    Visszatér: (minimum, maximum, osszehasonlitasok_szama)
    """
    if not arr:
        raise ValueError("A tömb nem lehet üres.")

    comps = 0
    min_val = arr[0]
    for i in range(1, len(arr)):
        comps += 1
        # [ZH-KRITIKUS] Első bejárás: csak a minimumot frissítjük
        if arr[i] < min_val:
            min_val = arr[i]

    max_val = arr[0]
    for i in range(1, len(arr)):
        comps += 1
        # [ZH-KRITIKUS] Második bejárás: csak a maximumot frissítjük
        if arr[i] > max_val:
            max_val = arr[i]

    return min_val, max_val, comps


def minmax_single_loop(arr: Sequence[int]) -> Tuple[int, int, int]:
    """
    2. módszer: Egyetlen ciklusban, két független összehasonlítással.
    Összehasonlítások száma: mindig pontosan 2*(n - 1), de jobb a cache-kihasználtság.
    """
    if not arr:
        raise ValueError("A tömb nem lehet üres.")

    comps = 0
    min_val = arr[0]
    max_val = arr[0]
    for i in range(1, len(arr)):
        comps += 1
        # [ZH-KRITIKUS] Két független if (nem elif!): minden elemet összevetünk mindkét szélsőértékkel
        if arr[i] < min_val:
            min_val = arr[i]
        comps += 1
        if arr[i] > max_val:
            max_val = arr[i]

    return min_val, max_val, comps


def minmax_pairwise(arr: Sequence[int]) -> Tuple[int, int, int]:
    """
    3. módszer: Páronkénti összehasonlítás.
    Összehasonlítások száma: legfeljebb floor(3*n / 2) - 2 (páratlan n-nél 3*(n-1)/2).
    """
    n = len(arr)
    if n == 0:
        raise ValueError("A tömb nem lehet üres.")

    comps = 0
    # [ZH-KRITIKUS] Páros és páratlan elemszám eltérő inicializálása, hogy a maradék elemek párba állíthatók legyenek
    if n % 2 == 1:
        min_val = max_val = arr[0]
        start = 1
    else:
        comps += 1
        if arr[0] < arr[1]:
            min_val, max_val = arr[0], arr[1]
        else:
            min_val, max_val = arr[1], arr[0]
        start = 2

    # [ZH-KRITIKUS] Kettesével lépünk: 2 elemre 3 összehasonlítás jut (egymással + kisebb a minnel + nagyobb a maxszal)
    for i in range(start, n, 2):
        a, b = arr[i], arr[i + 1]
        comps += 1
        if a < b:
            small, large = a, b
        else:
            small, large = b, a

        comps += 1
        if small < min_val:
            min_val = small
        comps += 1
        if large > max_val:
            max_val = large

    return min_val, max_val, comps


def minmax_divide_and_conquer(arr: Sequence[int]) -> Tuple[int, int, int]:
    """
    4. módszer: Rekurzív, oszd meg és uralkodj megoldás.
    Összehasonlítások száma: kb. 3*n/2 - 2.
    """
    if not arr:
        raise ValueError("A tömb nem lehet üres.")

    def _solve(left: int, right: int) -> Tuple[int, int, int]:
        # [ZH-KRITIKUS] 1. alapeset: egyelemű résztömb -> 0 összehasonlítás
        if left == right:
            return arr[left], arr[left], 0
        # [ZH-KRITIKUS] 2. alapeset: kételemű résztömb -> 1 összehasonlítás (ez csökkenti 2n-ről 1.5n-re!)
        if right == left + 1:
            if arr[left] < arr[right]:
                return arr[left], arr[right], 1
            return arr[right], arr[left], 1

        mid = (left + right) // 2
        min_l, max_l, cmp_l = _solve(left, mid)
        min_r, max_r, cmp_r = _solve(mid + 1, right)

        # [ZH-KRITIKUS] Összefésülés: a két fél minimumának és maximumának összevetése (2 összehasonlítás)
        overall_min = min_l if min_l < min_r else min_r
        overall_max = max_l if max_l > max_r else max_r
        return overall_min, overall_max, cmp_l + cmp_r + 2

    return _solve(0, len(arr) - 1)


# =============================================================================
# A2. NAGY EGÉSZ SZÁMOK SZORZÁSA (Hagyományos, 4-részes rekurzív, Karacuba, Hibrid)
# =============================================================================

@dataclass
class MulStats:
    elem_muls: int = 0
    rec_calls: int = 0


# A számokat 10-es számrendszerbeli, legkisebb helyiértékkel kezdődő (LSD-first)
# számjegylistaként tároljuk: pl. 1234 -> [4, 3, 2, 1]. 0 -> [0].
# Előjeles szám: Tuple[int, List[int]], ahol sign in (+1, -1).

def _strip_zeros(digits: List[int]) -> List[int]:
    while len(digits) > 1 and digits[-1] == 0:
        digits.pop()
    return digits


def str_to_digits(s: str) -> List[int]:
    s = s.strip()
    if not s or not s.isdigit():
        raise ValueError("Csak nemnegatív egész számjegy-sorozat engedélyezett.")
    return _strip_zeros([int(ch) for ch in reversed(s)])


def digits_to_str(digits: Sequence[int]) -> str:
    d = _strip_zeros(list(digits))
    return "".join(str(x) for x in reversed(d))


def _compare_abs(a: Sequence[int], b: Sequence[int]) -> int:
    """Visszatér: -1 ha a < b, 0 ha a == b, +1 ha a > b."""
    if len(a) != len(b):
        return 1 if len(a) > len(b) else -1
    for i in range(len(a) - 1, -1, -1):
        if a[i] != b[i]:
            return 1 if a[i] > b[i] else -1
    return 0


def _add_abs(a: Sequence[int], b: Sequence[int]) -> List[int]:
    """Két nemnegatív számjegylista összeadása (átvitellel)."""
    n = max(len(a), len(b))
    res = []
    carry = 0
    for i in range(n):
        da = a[i] if i < len(a) else 0
        db = b[i] if i < len(b) else 0
        total = da + db + carry
        res.append(total % 10)
        carry = total // 10
    if carry:
        res.append(carry)
    return _strip_zeros(res)


def _sub_abs(a: Sequence[int], b: Sequence[int]) -> List[int]:
    """Két nemnegatív számjegylista kivonása, feltéve hogy a >= b."""
    res = []
    borrow = 0
    for i in range(len(a)):
        da = a[i] - borrow
        db = b[i] if i < len(b) else 0
        if da < db:
            da += 10
            borrow = 1
        else:
            borrow = 0
        res.append(da - db)
    return _strip_zeros(res)


def _signed_sub(a: List[int], b: List[int]) -> Tuple[int, List[int]]:
    """
    Két nemnegatív szám különbsége előjellel: (sign, |a - b|).
    [ZH-KRITIKUS] A köztes negatív értékek kezelése Karacuba-szorzásnál.
    """
    cmp = _compare_abs(a, b)
    if cmp >= 0:
        return 1, _sub_abs(a, b)
    return -1, _sub_abs(b, a)


def _signed_add(sa: int, a: List[int], sb: int, b: List[int]) -> Tuple[int, List[int]]:
    """Előjeles nagy egészek összeadása: (sa*a) + (sb*b)."""
    if sa == sb:
        return sa, _add_abs(a, b)
    cmp = _compare_abs(a, b)
    if cmp == 0:
        return 1, [0]
    if cmp > 0:
        return sa, _sub_abs(a, b)
    return sb, _sub_abs(b, a)


def _shift_left(a: List[int], k: int) -> List[int]:
    """Szorzás 10^k-val: k darab nulla beszúrása a lista elejére (LSD-first!)."""
    if len(a) == 1 and a[0] == 0:
        return [0]
    return [0] * k + a


def _is_zero(a: Sequence[int]) -> bool:
    return len(a) == 1 and a[0] == 0


def multiply_schoolbook_digits(a: List[int], b: List[int], stats: MulStats) -> List[int]:
    """1. módszer: Hagyományos (iskolai) számjegyenkénti szorzás O(n^2)."""
    if _is_zero(a) or _is_zero(b):
        return [0]
    res = [0] * (len(a) + len(b))
    for i, da in enumerate(a):
        carry = 0
        for j, db in enumerate(b):
            stats.elem_muls += 1
            # [ZH-KRITIKUS] i-edik és j-edik helyiérték szorzata az (i + j) pozícióba kerül
            prod = res[i + j] + da * db + carry
            res[i + j] = prod % 10
            carry = prod // 10
        res[i + len(b)] += carry
    return _strip_zeros(res)


def multiply_recursive_4_digits(a: List[int], b: List[int], stats: MulStats) -> List[int]:
    """2. módszer: Négy részszorzáson alapuló oszd meg és uralkodj szorzás O(n^2)."""
    stats.rec_calls += 1
    a = _strip_zeros(list(a))
    b = _strip_zeros(list(b))
    if _is_zero(a) or _is_zero(b):
        return [0]
    if len(a) == 1 and len(b) == 1:
        stats.elem_muls += 1
        p = a[0] * b[0]
        return [p % 10, p // 10] if p >= 10 else [p]

    n = max(len(a), len(b))
    m = n // 2  # [ZH-KRITIKUS] Felezési pont: a = a1 * 10^m + a0
    a0, a1 = _strip_zeros(a[:m] or [0]), _strip_zeros(a[m:] or [0])
    b0, b1 = _strip_zeros(b[:m] or [0]), _strip_zeros(b[m:] or [0])

    # [ZH-KRITIKUS] 4 rekurzív részszorzás: a1*b1, a1*b0, a0*b1, a0*b0
    z2 = multiply_recursive_4_digits(a1, b1, stats)
    z1a = multiply_recursive_4_digits(a1, b0, stats)
    z1b = multiply_recursive_4_digits(a0, b1, stats)
    z0 = multiply_recursive_4_digits(a0, b0, stats)

    mid = _add_abs(z1a, z1b)
    return _add_abs(_add_abs(_shift_left(z2, 2 * m), _shift_left(mid, m)), z0)


def multiply_karatsuba_digits(
    a: List[int], b: List[int], stats: MulStats, threshold: int = 1
) -> List[int]:
    """
    3. és 4. módszer: Karacuba-algoritmus (threshold=1 -> tiszta Karacuba,
    threshold>1 -> hibrid, ami threshold alatt hagyományos szorzásra vált).
    A (a1 - a0)*(b1 - b0) alakot használjuk, így kifejezetten kezeli a köztes negatív értékeket!
    """
    stats.rec_calls += 1
    a = _strip_zeros(list(a))
    b = _strip_zeros(list(b))
    if _is_zero(a) or _is_zero(b):
        return [0]

    # [ZH-KRITIKUS] Hibrid küszöbérték / alapeset: kis méretnél átváltunk hagyományos szorzásra
    if max(len(a), len(b)) <= threshold:
        return multiply_schoolbook_digits(a, b, stats)

    n = max(len(a), len(b))
    m = n // 2
    a0, a1 = _strip_zeros(a[:m] or [0]), _strip_zeros(a[m:] or [0])
    b0, b1 = _strip_zeros(b[:m] or [0]), _strip_zeros(b[m:] or [0])

    # [ZH-KRITIKUS] 3 részszorzás a 4 helyett:
    # z2 = a1 * b1, z0 = a0 * b0, diff_prod = (a1 - a0) * (b1 - b0)
    z2 = multiply_karatsuba_digits(a1, b1, stats, threshold)
    z0 = multiply_karatsuba_digits(a0, b0, stats, threshold)

    sign_da, da = _signed_sub(a1, a0)  # lehet negatív!
    sign_db, db = _signed_sub(b1, b0)  # lehet negatív!
    diff_sign = sign_da * sign_db
    diff_mag = multiply_karatsuba_digits(da, db, stats, threshold)

    # [ZH-KRITIKUS] Középső tag visszanyerése: a1*b0 + a0*b1 = z2 + z0 - (a1 - a0)*(b1 - b0)
    z2_plus_z0 = _add_abs(z2, z0)
    mid_sign, z1 = _signed_add(1, z2_plus_z0, -diff_sign, diff_mag)
    assert mid_sign == 1 or _is_zero(z1), "A középső tag nemnegatív operandusoknál nem lehet negatív!"

    return _add_abs(_add_abs(_shift_left(z2, 2 * m), _shift_left(z1, m)), z0)


def multiply_big_int(num1: str, num2: str, method: str = "karatsuba", threshold: int = 32) -> Tuple[str, MulStats]:
    """Kényelmi burkolófüggvény a 4 szorzási módszerhez."""
    a = str_to_digits(num1)
    b = str_to_digits(num2)
    stats = MulStats()
    if method == "schoolbook":
        res = multiply_schoolbook_digits(a, b, stats)
    elif method == "recursive4":
        res = multiply_recursive_4_digits(a, b, stats)
    elif method == "karatsuba":
        res = multiply_karatsuba_digits(a, b, stats, threshold=1)
    elif method == "hybrid":
        res = multiply_karatsuba_digits(a, b, stats, threshold=threshold)
    else:
        raise ValueError(f"Ismeretlen módszer: {method}")
    return digits_to_str(res), stats


# =============================================================================
# A3. RENDEZŐALGORITMUSOK ÖSSZEHASONLÍTÁSA
# =============================================================================

@dataclass
class SortStats:
    comparisons: int = 0
    moves: int = 0
    aux_memory: int = 0  # segédmemória elemek számában


def insertion_sort(arr: Sequence[int]) -> Tuple[List[int], SortStats]:
    """1. Beszúrásos rendezés — helyben, stabil, O(n^2), majdnem rendezettre O(n)."""
    a = list(arr)
    stats = SortStats(aux_memory=1)  # csak a 'key' változó
    for i in range(1, len(a)):
        key = a[i]
        stats.moves += 1
        j = i - 1
        # [ZH-KRITIKUS] Addig toljuk jobbra a nagyobb elemeket, amíg meg nem találjuk key helyét
        while j >= 0:
            stats.comparisons += 1
            if a[j] > key:
                a[j + 1] = a[j]
                stats.moves += 1
                j -= 1
            else:
                break
        a[j + 1] = key
        stats.moves += 1
    return a, stats


def merge_sort(arr: Sequence[int]) -> Tuple[List[int], SortStats]:
    """2. Összefésüléses rendezés — stabil, mindig O(n log n), O(n) segédtár."""
    a = list(arr)
    n = len(a)
    stats = SortStats(aux_memory=n)
    if n <= 1:
        return a, stats
    buf = [0] * n

    def _sort(left: int, right: int) -> None:
        if right - left <= 1:
            return
        mid = (left + right) // 2
        _sort(left, mid)
        _sort(mid, right)

        # [ZH-KRITIKUS] Összefésülés: két rendezett résztömb összevonása stabilitást megőrizve (<=)
        i, j, k = left, mid, left
        while i < mid and j < right:
            stats.comparisons += 1
            if a[i] <= a[j]:
                buf[k] = a[i]
                i += 1
            else:
                buf[k] = a[j]
                j += 1
            stats.moves += 1
            k += 1

        while i < mid:
            buf[k] = a[i]
            stats.moves += 1
            i += 1
            k += 1
        while j < right:
            buf[k] = a[j]
            stats.moves += 1
            j += 1
            k += 1

        for idx in range(left, right):
            a[idx] = buf[idx]
            stats.moves += 1

    _sort(0, n)
    return a, stats


def quick_sort(arr: Sequence[int]) -> Tuple[List[int], SortStats]:
    """
    3. Gyorsrendezés — Hoare-partícióval és középső pivottal.
    Átlagosan O(n log n), O(log n) veremtár; Hoare-partíció azonos elemeknél is egyensúlyban marad.
    """
    a = list(arr)
    stats = SortStats()
    max_depth = 0

    def _qsort(low: int, high: int, depth: int) -> None:
        nonlocal max_depth
        if depth > max_depth:
            max_depth = depth
        if low >= high:
            return

        # [ZH-KRITIKUS] Hoare-partíció: középső elem a pivot, i jobbra, j balra halad
        pivot = a[(low + high) // 2]
        i, j = low, high
        while i <= j:
            while True:
                stats.comparisons += 1
                if a[i] < pivot:
                    i += 1
                else:
                    break
            while True:
                stats.comparisons += 1
                if a[j] > pivot:
                    j -= 1
                else:
                    break
            # [ZH-KRITIKUS] Ha még nem keresztezték egymást, cserélünk és mindkettőt léptetjük
            if i <= j:
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    stats.moves += 3
                i += 1
                j -= 1

        if low < j:
            _qsort(low, j, depth + 1)
        if i < high:
            _qsort(i, high, depth + 1)

    if a:
        _qsort(0, len(a) - 1, 1)
    stats.aux_memory = max_depth  # rekurziós verem mélysége
    return a, stats


def _sift_up(a: List[int], idx: int, stats: SortStats) -> None:
    """Max-kupac tulajdonság helyreállítása felfelé (egyenkénti beszúráshoz)."""
    while idx > 0:
        parent = (idx - 1) // 2
        stats.comparisons += 1
        # [ZH-KRITIKUS] Ha a gyerek nagyobb a szülőnél, felfelé cseréljük
        if a[idx] > a[parent]:
            a[idx], a[parent] = a[parent], a[idx]
            stats.moves += 3
            idx = parent
        else:
            break


def _sift_down(a: List[int], start: int, heap_size: int, stats: SortStats) -> None:
    """Max-kupac tulajdonság helyreállítása lefelé (süllyesztés)."""
    idx = start
    while True:
        left = 2 * idx + 1
        right = 2 * idx + 2
        largest = idx

        # [ZH-KRITIKUS] Megkeressük a szülő és a két gyerek közül a legnagyobbat
        if left < heap_size:
            stats.comparisons += 1
            if a[left] > a[largest]:
                largest = left
        if right < heap_size:
            stats.comparisons += 1
            if a[right] > a[largest]:
                largest = right

        if largest != idx:
            a[idx], a[largest] = a[largest], a[idx]
            stats.moves += 3
            idx = largest
        else:
            break


def heap_sort(arr: Sequence[int], build_mode: str = "bottom_up") -> Tuple[List[int], SortStats]:
    """
    4. Kupacrendezés — helyben O(1) segédtárral, mindig O(n log n).
    build_mode:
      - "top_down": egyenkénti beszúrás (sift_up), O(n log n) építés
      - "bottom_up": alulról felfelé építés (Floyd, sift_down), O(n) építés
    """
    a = list(arr)
    n = len(a)
    stats = SortStats(aux_memory=1)
    if n <= 1:
        return a, stats

    # 1. fázis: Max-kupac felépítése
    if build_mode == "top_down":
        # [ZH-KRITIKUS] Egyenkénti kupacépítés: minden új elemet felúsztatunk
        for i in range(1, n):
            _sift_up(a, i, stats)
    elif build_mode == "bottom_up":
        # [ZH-KRITIKUS] Floyd-féle alulról felfelé építés: az utolsó belső csúcstól (n//2 - 1) visszafelé süllyesztünk
        for i in range(n // 2 - 1, -1, -1):
            _sift_down(a, i, n, stats)
    else:
        raise ValueError("build_mode csak 'top_down' vagy 'bottom_up' lehet.")

    # 2. fázis: Maximumok kivétele a tömb végére
    for end in range(n - 1, 0, -1):
        # [ZH-KRITIKUS] Gyökér (maximum) cseréje a kupac utolsó elemével, majd a kupac mérete 1-gyel csökken
        a[0], a[end] = a[end], a[0]
        stats.moves += 3
        _sift_down(a, 0, end, stats)

    return a, stats


def counting_sort(arr: Sequence[int]) -> Tuple[List[int], SortStats]:
    """
    5. Leszámláló rendezés — nem összehasonlítás-alapú, stabil, O(n + k) idő és O(n + k) segédtár.
    Negatív egészeket is kezel a min_val eltolással.
    """
    n = len(arr)
    if n <= 1:
        return list(arr), SortStats(aux_memory=n)

    min_val = min(arr)
    max_val = max(arr)
    k = max_val - min_val + 1
    stats = SortStats(comparisons=0, aux_memory=n + k)

    count = [0] * k
    for x in arr:
        count[x - min_val] += 1

    # [ZH-KRITIKUS] Prefix összeg: count[v] megadja, hány elem <= (v + min_val)
    for i in range(1, k):
        count[i] += count[i - 1]

    output = [0] * n
    # [ZH-KRITIKUS] HÁTULRÓL ELŐREFELÉ járjuk be a tömböt, hogy a rendezés STABIL maradjon!
    for x in reversed(arr):
        idx = x - min_val
        count[idx] -= 1
        output[count[idx]] = x
        stats.moves += 1

    return output, stats


# =============================================================================
# A4. A HÁTIZSÁKFELADAT MEGOLDÁSI MÓDSZEREI (0–1 Knapsack, 5 módszer)
# =============================================================================

def knapsack_bruteforce(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Tuple[int, List[int], int]:
    """
    1. módszer: Teljes felsorolás (minden 2^n részhalmaz vizsgálata).
    Visszatér: (elert_ertek, kivalasztott_indexek, bejart_allapotok)
    """
    n = len(weights)
    best_val = 0
    best_items: List[int] = []
    states = 0

    # [ZH-KRITIKUS] Bitmaszkos felsorolás: 0-tól (2^n - 1)-ig minden részhalmaz
    for mask in range(1 << n):
        states += 1
        cur_w = 0
        cur_v = 0
        for i in range(n):
            if mask & (1 << i):
                cur_w += weights[i]
                cur_v += values[i]
        if cur_w <= capacity and cur_v > best_val:
            best_val = cur_v
            best_items = [i for i in range(n) if mask & (1 << i)]

    return best_val, best_items, states


def knapsack_backtracking(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Tuple[int, List[int], int]:
    """
    2. módszer: Visszalépéses keresés (Branch & Bound metszéssel).
    Fajlagos érték szerinti rendezés + tört-hátizsák felső korlát a hatékony metszéshez.
    """
    n = len(weights)
    # Tárgyak rendezése fajlagos érték (v/w) szerint csökkenőbe az erős felső korlátért
    order = sorted(range(n), key=lambda i: values[i] / weights[i], reverse=True)
    w_ord = [weights[i] for i in order]
    v_ord = [values[i] for i in order]

    best_val = 0
    best_choice: List[int] = []
    current_choice: List[int] = []
    states = 0

    def _upper_bound(idx: int, cur_w: int, cur_v: int) -> float:
        """Tört hátizsák (relaxált) felső korlát az idx-től hátralévő tárgyakra."""
        rem = capacity - cur_w
        bound = float(cur_v)
        for j in range(idx, n):
            if w_ord[j] <= rem:
                rem -= w_ord[j]
                bound += v_ord[j]
            else:
                bound += v_ord[j] * (rem / w_ord[j])
                break
        return bound

    def _dfs(idx: int, cur_w: int, cur_v: int) -> None:
        nonlocal best_val, best_choice, states
        states += 1

        if cur_v > best_val:
            best_val = cur_v
            best_choice = list(current_choice)

        if idx == n:
            return

        # [ZH-KRITIKUS] Metszés (Bounding): ha még tördeléssel sem érhető el a jelenlegi optimum, visszalépünk
        if _upper_bound(idx, cur_w, cur_v) <= best_val:
            return

        # [ZH-KRITIKUS] 1. ág: bevesszük az idx-edik tárgyat, ha befér (súlytúllépés metszése)
        if cur_w + w_ord[idx] <= capacity:
            current_choice.append(order[idx])
            _dfs(idx + 1, cur_w + w_ord[idx], cur_v + v_ord[idx])
            current_choice.pop()  # visszalépés (backtrack)

        # [ZH-KRITIKUS] 2. ág: kihagyjuk az idx-edik tárgyat
        _dfs(idx + 1, cur_w, cur_v)

    _dfs(0, 0, 0)
    best_choice.sort()
    return best_val, best_choice, states


def knapsack_greedy_ratio(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Tuple[int, List[int], int]:
    """
    3. módszer: Fajlagos érték (v_i / w_i) szerinti mohó heurisztika.
    Nem mindig optimális, de gyors: O(n log n).
    """
    n = len(weights)
    # [ZH-KRITIKUS] Rendezés fajlagos érték (érték / súly) szerint csökkenő sorrendbe
    order = sorted(range(n), key=lambda i: values[i] / weights[i], reverse=True)
    cur_w = 0
    total_v = 0
    chosen: List[int] = []

    for idx in order:
        if cur_w + weights[idx] <= capacity:
            cur_w += weights[idx]
            total_v += values[idx]
            chosen.append(idx)

    chosen.sort()
    return total_v, chosen, n


def knapsack_2_approx(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Tuple[int, List[int], int]:
    """
    4. módszer: Garantált 2-approximáció.
    Összehasonlítja a fajlagos mohót a legértékesebb, önmagában beférő tárggyal,
    és a jobbikat adja vissza -> garantáltan >= OPT / 2.
    """
    greedy_v, greedy_items, steps = knapsack_greedy_ratio(weights, values, capacity)

    best_single_v = 0
    best_single_idx = -1
    for i, (w, v) in enumerate(zip(weights, values)):
        if w <= capacity and v > best_single_v:
            best_single_v = v
            best_single_idx = i

    # [ZH-KRITIKUS] A mohó és a legjobb egyetlen tárgy közül a nagyobb értékűt választjuk
    if best_single_idx != -1 and best_single_v > greedy_v:
        return best_single_v, [best_single_idx], steps + len(weights)
    return greedy_v, greedy_items, steps + len(weights)


def knapsack_dp(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Tuple[int, List[int], int]:
    """
    5. módszer: Dinamikus programozás (2D táblával az indexek visszakövetéséhez).
    Idő- és tárbonyolultság: O(n * capacity) (pszeudo-polinomiális).
    """
    n = len(weights)
    # dp[i][c] = az első i tárgyból legfeljebb c kapacitással elérhető maximális érték
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    states = 0

    for i in range(1, n + 1):
        w_i = weights[i - 1]
        v_i = values[i - 1]
        for c in range(capacity + 1):
            states += 1
            # [ZH-KRITIKUS] DP állapotátmenet: kihagyjuk (dp[i-1][c]) vs. bevesszük (dp[i-1][c-w_i] + v_i)
            dp[i][c] = dp[i - 1][c]
            if w_i <= c:
                take = dp[i - 1][c - w_i] + v_i
                if take > dp[i][c]:
                    dp[i][c] = take

    # [ZH-KRITIKUS] Visszakövetés (reconstruction): honnan jött az optimális érték?
    chosen: List[int] = []
    c = capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(i - 1)
            c -= weights[i - 1]
    chosen.reverse()

    return dp[n][capacity], chosen, states


# =============================================================================
# A5. LEGRÖVIDEBB UTAK KÜLÖNBÖZŐ ADATSZERKEZETEKKEL (Dijkstra)
# =============================================================================

@dataclass
class DijkstraStats:
    edges_examined: int = 0
    relaxations: int = 0
    memory_units: int = 0


def reconstruct_path(parent: Sequence[int], start: int, target: int) -> Optional[List[int]]:
    """Útvonal visszakeresése a parent tömbből. Ha nem elérhető, None-t ad vissza."""
    if target != start and parent[target] == -1:
        return None
    path: List[int] = []
    cur = target
    while cur != -1:
        path.append(cur)
        if cur == start:
            break
        cur = parent[cur]
    if not path or path[-1] != start:
        return None
    path.reverse()
    return path


def dijkstra_matrix(
    adj_matrix: Sequence[Sequence[float]], start: int
) -> Tuple[List[float], List[int], DijkstraStats]:
    """
    1. változat: Szomszédsági mátrix + lineáris minimumkeresés.
    Időbonyolultság: O(V^2) — sűrű gráfoknál (E ~ V^2) előnyös!
    """
    n = len(adj_matrix)
    dist = [math.inf] * n
    parent = [-1] * n
    visited = [False] * n
    dist[start] = 0.0
    stats = DijkstraStats(memory_units=n * n + 3 * n)

    for _ in range(n):
        # [ZH-KRITIKUS] Lineáris minimumkeresés a még nem véglegesített csúcsok között
        u = -1
        best_d = math.inf
        for v in range(n):
            if not visited[v] and dist[v] < best_d:
                best_d = dist[v]
                u = v

        if u == -1:  # a többi csúcs nem elérhető
            break
        visited[u] = True

        row = adj_matrix[u]
        for v in range(n):
            w = row[v]
            if w != math.inf and not visited[v]:
                stats.edges_examined += 1
                # [ZH-KRITIKUS] Él-relaxáció: ha u-n keresztül rövidebb út vezet v-be, frissítünk
                new_d = dist[u] + w
                if new_d < dist[v]:
                    dist[v] = new_d
                    parent[v] = u
                    stats.relaxations += 1

    return dist, parent, stats


class IndexedMinHeap:
    """
    Saját bináris min-kupac O(log V) kulcscsökkentéssel (decrease_key).
    A pos tömb minden csúcshoz tárolja az aktuális indexét a kupacban.
    """

    def __init__(self, n: int) -> None:
        self.heap: List[Tuple[float, int]] = []  # (prioritás/távolság, csúcs)
        self.pos: List[int] = [-1] * n

    def __len__(self) -> int:
        return len(self.heap)

    def _swap(self, i: int, j: int) -> None:
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        # [ZH-KRITIKUS] Csere után a pozíciótömböt is frissíteni kell!
        self.pos[self.heap[i][1]] = i
        self.pos[self.heap[j][1]] = j

    def _sift_up(self, i: int) -> None:
        while i > 0:
            p = (i - 1) // 2
            if self.heap[i][0] < self.heap[p][0]:
                self._swap(i, p)
                i = p
            else:
                break

    def _sift_down(self, i: int) -> None:
        n = len(self.heap)
        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            smallest = i
            if left < n and self.heap[left][0] < self.heap[smallest][0]:
                smallest = left
            if right < n and self.heap[right][0] < self.heap[smallest][0]:
                smallest = right
            if smallest != i:
                self._swap(i, smallest)
                i = smallest
            else:
                break

    def push_or_decrease(self, vertex: int, key: float) -> None:
        idx = self.pos[vertex]
        if idx == -1:
            idx = len(self.heap)
            self.heap.append((key, vertex))
            self.pos[vertex] = idx
            self._sift_up(idx)
        elif key < self.heap[idx][0]:
            # [ZH-KRITIKUS] Valódi decrease_key: helyben csökkentjük a kulcsot és felúsztatjuk
            self.heap[idx] = (key, vertex)
            self._sift_up(idx)

    def pop_min(self) -> Tuple[float, int]:
        min_item = self.heap[0]
        last_item = self.heap.pop()
        self.pos[min_item[1]] = -1
        if self.heap:
            self.heap[0] = last_item
            self.pos[last_item[1]] = 0
            self._sift_down(0)
        return min_item


def dijkstra_list_custom_heap(
    adj_list: Sequence[Sequence[Tuple[int, float]]], start: int
) -> Tuple[List[float], List[int], DijkstraStats]:
    """
    2. változat: Szomszédsági lista + saját bináris min-kupac (decrease_key-jel).
    Időbonyolultság: O((V + E) log V) — ritka gráfoknál sokkal gyorsabb.
    """
    n = len(adj_list)
    dist = [math.inf] * n
    parent = [-1] * n
    visited = [False] * n
    dist[start] = 0.0

    edge_count = sum(len(nbrs) for nbrs in adj_list)
    stats = DijkstraStats(memory_units=edge_count + 5 * n)

    pq = IndexedMinHeap(n)
    pq.push_or_decrease(start, 0.0)

    while len(pq) > 0:
        d_u, u = pq.pop_min()
        visited[u] = True

        for v, w in adj_list[u]:
            stats.edges_examined += 1
            if not visited[v]:
                new_d = d_u + w
                if new_d < dist[v]:
                    dist[v] = new_d
                    parent[v] = u
                    stats.relaxations += 1
                    # [ZH-KRITIKUS] Kulcscsökkentés a saját indexelt kupacban
                    pq.push_or_decrease(v, new_d)

    return dist, parent, stats


def dijkstra_list_heapq(
    adj_list: Sequence[Sequence[Tuple[int, float]]], start: int
) -> Tuple[List[float], List[int], DijkstraStats]:
    """
    3. változat (Kiegészítés): Szomszédsági lista + Python heapq (lusta törléssel).
    Kulcscsökkentés helyett új (távolság, csúcs) párt teszünk be, a régieket eldobva.
    """
    n = len(adj_list)
    dist = [math.inf] * n
    parent = [-1] * n
    dist[start] = 0.0

    edge_count = sum(len(nbrs) for nbrs in adj_list)
    pq: List[Tuple[float, int]] = [(0.0, start)]
    max_pq_size = 1
    stats = DijkstraStats()

    while pq:
        d_u, u = heapq.heappop(pq)
        # [ZH-KRITIKUS] Elavult kupacelem eldobása! Ha már találtunk rövidebb utat u-hoz, kihagyjuk
        if d_u > dist[u]:
            continue

        for v, w in adj_list[u]:
            stats.edges_examined += 1
            new_d = d_u + w
            if new_d < dist[v]:
                dist[v] = new_d
                parent[v] = u
                stats.relaxations += 1
                heapq.heappush(pq, (new_d, v))
                if len(pq) > max_pq_size:
                    max_pq_size = len(pq)

    stats.memory_units = edge_count + 2 * n + max_pq_size
    return dist, parent, stats


# =============================================================================
# MINIMALISTA MÉRÉSI SEGÉDFÜGGVÉNYEK ÉS TESZTKERET (assert-ekkel)
# =============================================================================

def measure_median_ms(fn, repeats: int = 5) -> float:
    """Azonos bemeneten `repeats` futás medián futásideje milliszekundumban."""
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000.0)
    return statistics.median(times)


def run_tests_and_benchmarks() -> None:
    rng = random.Random(42)

    # --- A1 tesztek ---
    print("=== A1: Szélsőértékek keresése ===")
    a1_cases = [
        [7],
        [3, 1],
        [1, 3],
        [5, 5, 5, 5],
        [1, 2, 3, 4, 5],
        [5, 4, 3, 2, 1],
        [rng.randint(-1000, 1000) for _ in range(101)],
        [rng.randint(-1000, 1000) for _ in range(100)],
    ]
    for case in a1_cases:
        exp_min, exp_max = min(case), max(case)
        for fn in (minmax_two_passes, minmax_single_loop, minmax_pairwise, minmax_divide_and_conquer):
            mn, mx, cmps = fn(case)
            assert mn == exp_min and mx == exp_max, f"A1 hiba: {fn.__name__}"
            if fn is minmax_pairwise and len(case) > 1:
                assert cmps <= (3 * len(case)) // 2
            if fn is minmax_divide_and_conquer and len(case) > 1:
                assert cmps <= (5 * len(case)) // 3

    sample_a1 = [rng.randint(-10**6, 10**6) for _ in range(20_000)]
    for fn in (minmax_two_passes, minmax_single_loop, minmax_pairwise, minmax_divide_and_conquer):
        _, _, cmps = fn(sample_a1)
        ms = measure_median_ms(lambda f=fn: f(sample_a1), repeats=5)
        print(f"  {fn.__name__:26s} | cmp={cmps:6d} | median={ms:6.2f} ms")

    # --- A2 tesztek ---
    print("\n=== A2: Nagy egész számok szorzása ===")
    a2_pairs = [
        ("0", "0"),
        ("0", "987654321"),
        ("9", "9"),
        ("1234", "5678"),
        ("99999999", "99999999"),
        ("1000000000000000", "999999999999999"),
    ]
    for digits_n in (8, 16, 32, 64):
        x = str(rng.randint(10 ** (digits_n - 1), 10**digits_n - 1))
        y = str(rng.randint(10 ** (digits_n - 1), 10**digits_n - 1))
        a2_pairs.append((x, y))

    for x, y in a2_pairs:
        expected = str(int(x) * int(y))
        for m in ("schoolbook", "recursive4", "karatsuba", "hybrid"):
            got, _ = multiply_big_int(x, y, method=m, threshold=16)
            assert got == expected, f"A2 hiba ({m}): {x} * {y} -> {got} != {expected}"

    big_x = "".join(str(rng.randint(1, 9)) for _ in range(128))
    big_y = "".join(str(rng.randint(1, 9)) for _ in range(128))
    for m in ("schoolbook", "recursive4", "karatsuba", "hybrid"):
        _, st = multiply_big_int(big_x, big_y, method=m, threshold=16)
        ms = measure_median_ms(lambda method=m: multiply_big_int(big_x, big_y, method=method, threshold=16), repeats=5)
        print(f"  {m:12s} (128 jegy) | elem_mul={st.elem_muls:6d} | rec={st.rec_calls:5d} | median={ms:6.2f} ms")

    # --- A3 tesztek ---
    print("\n=== A3: Rendezőalgoritmusok összehasonlítása ===")
    a3_cases = [
        [],
        [42],
        [2, 1],
        [5, 5, 5, 5, 5],
        [-3, 10, 0, -3, 7, 2, 10],
        list(range(50)),
        list(range(50, 0, -1)),
        [rng.randint(-50, 50) for _ in range(100)],
    ]
    sorters = [
        ("insertion", insertion_sort),
        ("merge", merge_sort),
        ("quick", quick_sort),
        ("heap_top_down", lambda a: heap_sort(a, "top_down")),
        ("heap_bottom_up", lambda a: heap_sort(a, "bottom_up")),
        ("counting", counting_sort),
    ]
    for case in a3_cases:
        expected = sorted(case)
        for name, fn in sorters:
            got, _ = fn(case)
            assert got == expected, f"A3 hiba: {name}"

    sample_a3 = [rng.randint(0, 500) for _ in range(600)]
    for name, fn in sorters:
        _, st = fn(sample_a3)
        ms = measure_median_ms(lambda f=fn: f(sample_a3), repeats=5)
        print(f"  {name:15s} | cmp={st.comparisons:6d} | moves={st.moves:6d} | aux={st.aux_memory:5d} | median={ms:6.2f} ms")

    # --- A4 tesztek ---
    print("\n=== A4: 0–1 Hátizsákfeladat ===")
    # Klasszikus csapda-példa a mohónak: cap=10, tárgyak: (6, 60) ratio=10, (5, 45) ratio=9, (5, 45) ratio=9
    # Mohó választja az 1. tárgyat (60), pedig a 2.+3. együtt 90!
    w_trap, v_trap, cap_trap = [6, 5, 5], [60, 45, 45], 10
    bf_v, bf_idx, _ = knapsack_bruteforce(w_trap, v_trap, cap_trap)
    bt_v, bt_idx, _ = knapsack_backtracking(w_trap, v_trap, cap_trap)
    dp_v, dp_idx, _ = knapsack_dp(w_trap, v_trap, cap_trap)
    gr_v, _, _ = knapsack_greedy_ratio(w_trap, v_trap, cap_trap)
    ap_v, _, _ = knapsack_2_approx(w_trap, v_trap, cap_trap)
    assert bf_v == bt_v == dp_v == 90
    assert sum(w_trap[i] for i in dp_idx) <= cap_trap and sum(v_trap[i] for i in dp_idx) == 90
    assert gr_v == 60 and ap_v >= dp_v / 2

    # Véletlen tesztsorozat a mohó pontosságának mérésére
    greedy_opt_hits = 0
    worst_q = 1.0
    trials = 20
    for _ in range(trials):
        n_items = 14
        ws = [rng.randint(1, 25) for _ in range(n_items)]
        vs = [rng.randint(5, 100) for _ in range(n_items)]
        cap = sum(ws) // 2
        v_bf, _, _ = knapsack_bruteforce(ws, vs, cap)
        v_bt, _, _ = knapsack_backtracking(ws, vs, cap)
        v_dp, idxs_dp, _ = knapsack_dp(ws, vs, cap)
        v_gr, _, _ = knapsack_greedy_ratio(ws, vs, cap)
        v_2a, _, _ = knapsack_2_approx(ws, vs, cap)
        assert v_bf == v_bt == v_dp
        assert sum(ws[i] for i in idxs_dp) <= cap and sum(vs[i] for i in idxs_dp) == v_dp
        assert v_2a >= v_dp / 2.0
        if v_gr == v_dp:
            greedy_opt_hits += 1
        if v_dp > 0:
            worst_q = min(worst_q, v_gr / v_dp)
    print(f"  {trials} véletlen teszten mohó optimum-találat: {100 * greedy_opt_hits / trials:.1f}% | legrosszabb Q={worst_q:.3f}")

    # --- A5 tesztek ---
    print("\n=== A5: Dijkstra-algoritmus ===")
    n_v = 80
    adj_list: List[List[Tuple[int, float]]] = [[] for _ in range(n_v)]
    adj_mat = [[math.inf] * n_v for _ in range(n_v)]
    for i in range(n_v):
        adj_mat[i][i] = 0.0
    # Ritka irányított gráf (utolsó csúcs szándékosan izolált -> inf teszt)
    for u in range(n_v - 1):
        for _ in range(4):
            v = rng.randint(0, n_v - 2)
            if u != v:
                w = float(rng.randint(1, 50))
                if w < adj_mat[u][v]:
                    adj_mat[u][v] = w
                    adj_list[u].append((v, w))

    d_mat, p_mat, st_mat = dijkstra_matrix(adj_mat, 0)
    d_cus, p_cus, st_cus = dijkstra_list_custom_heap(adj_list, 0)
    d_hq, p_hq, st_hq = dijkstra_list_heapq(adj_list, 0)

    assert d_mat == d_cus == d_hq, "A5 hiba: eltérő távolságok!"
    assert d_mat[n_v - 1] == math.inf and reconstruct_path(p_mat, 0, n_v - 1) is None
    for target in range(n_v - 1):
        if d_mat[target] < math.inf:
            path = reconstruct_path(p_cus, 0, target)
            assert path is not None and path[0] == 0 and path[-1] == target

    for label, fn, st in (
        ("matrix (linear)", lambda: dijkstra_matrix(adj_mat, 0), st_mat),
        ("list + custom heap", lambda: dijkstra_list_custom_heap(adj_list, 0), st_cus),
        ("list + heapq", lambda: dijkstra_list_heapq(adj_list, 0), st_hq),
    ):
        ms = measure_median_ms(fn, repeats=5)
        print(f"  {label:20s} | edges={st.edges_examined:4d} | relax={st.relaxations:3d} | mem={st.memory_units:5d} | median={ms:5.2f} ms")

    print("\nMinden A1–A5 teszt és assert sikeresen lefutott!")


if __name__ == "__main__":
    run_tests_and_benchmarks()
