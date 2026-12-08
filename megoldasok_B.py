"""
Algoritmusok programozási feladatgyűjtemény — B-blokk (B1–B5) megoldások
Kódkiegészítéses ZH-felkészítő, teljes, futtatható Python 3 implementáció.
Minden ZH-kritikus sor `# [ZH-KRITIKUS]` jelöléssel ellátva.
"""

from __future__ import annotations

import bisect
import heapq
import math
import random
import statistics
import time
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence, Tuple


# =============================================================================
# B1. NÖVEKVŐ ÉS ZSUGORODÓ DINAMIKUS TÖMB (Amortizált elemzés)
# =============================================================================

class DynamicArray:
    """
    Saját kapacitáskezelésű dinamikus tömb (fix méretű háttértömb szimulációval).
    Támogatott növelési stratégiák:
      - "constant": +step
      - "1.5x":     max(cap + 1, cap * 3 // 2)
      - "2x":       cap * 2
    Támogatott zsugorítás: ha size <= cap * shrink_threshold (és cap > min_capacity),
    akkor a kapacitást felére csökkenti (vagy min_capacity-re).
    """

    def __init__(
        self,
        grow_strategy: str = "2x",
        grow_step: int = 8,
        shrink_threshold: float = 0.25,
        min_capacity: int = 4,
    ) -> None:
        if grow_strategy not in ("constant", "1.5x", "2x"):
            raise ValueError("Ismeretlen növelési stratégia.")
        self.grow_strategy = grow_strategy
        self.grow_step = grow_step
        self.shrink_threshold = shrink_threshold
        self.min_capacity = min_capacity

        self._size = 0
        self._capacity = min_capacity
        self._data: List[Optional[int]] = [None] * self._capacity

        # Mérési számlálók
        self.resizes = 0
        self.copies = 0
        self.max_capacity = self._capacity
        self.ops = 0

    def __len__(self) -> int:
        return self._size

    def capacity(self) -> int:
        return self._capacity

    def get(self, idx: int) -> int:
        if idx < 0 or idx >= self._size:
            raise IndexError("Index kívül esik a tömb határain.")
        val = self._data[idx]
        assert val is not None
        return val

    def _resize(self, new_cap: int) -> None:
        """Új fix méretű tömb foglalása és az összes meglévő elem átmásolása."""
        new_cap = max(self.min_capacity, new_cap)
        if new_cap == self._capacity:
            return
        new_data: List[Optional[int]] = [None] * new_cap
        # [ZH-KRITIKUS] Minden meglévő elem átmásolása az új tárterületre: O(size) költség
        for i in range(self._size):
            new_data[i] = self._data[i]
        self.copies += self._size
        self.resizes += 1
        self._data = new_data
        self._capacity = new_cap
        if self._capacity > self.max_capacity:
            self.max_capacity = self._capacity

    def _next_capacity(self) -> int:
        if self.grow_strategy == "constant":
            return self._capacity + self.grow_step
        if self.grow_strategy == "1.5x":
            return max(self._capacity + 1, (self._capacity * 3) // 2)
        return self._capacity * 2

    def append(self, value: int) -> None:
        self.ops += 1
        # [ZH-KRITIKUS] Ha megtelt a tömb, átméretezünk a választott növelési stratégia szerint
        if self._size == self._capacity:
            self._resize(self._next_capacity())
        self._data[self._size] = value
        self._size += 1

    def pop(self) -> int:
        if self._size == 0:
            raise IndexError("Üres tömbből nem lehet törölni.")
        self.ops += 1
        self._size -= 1
        val = self._data[self._size]
        self._data[self._size] = None
        assert val is not None

        # [ZH-KRITIKUS] Zsugorítási feltétel: 0.25-nél amortizált O(1), 0.5-nél thrashing veszély!
        if (
            self.shrink_threshold > 0
            and self._capacity > self.min_capacity
            and self._size <= int(self._capacity * self.shrink_threshold)
        ):
            new_cap = max(self.min_capacity, self._capacity // 2)
            if new_cap >= self._size:
                self._resize(new_cap)
        return val

    def avg_copies_per_op(self) -> float:
        return self.copies / self.ops if self.ops else 0.0


# =============================================================================
# B2. A LEGJOBB k ELEM FOLYAMATOS MEGHATÁROZÁSA (Online Top-k)
# =============================================================================

class TopKResort:
    """1. megoldás: Minden elemet tárolunk, lekérdezéskor újrarendezzük az összeset."""

    def __init__(self, k: int) -> None:
        self.k = k
        self.items: List[int] = []

    def add(self, x: int) -> None:
        self.items.append(x)

    def top_k(self) -> List[int]:
        # [ZH-KRITIKUS] O(n log n) újrarendezés minden lekérdezéskor; O(n) tár
        return sorted(self.items, reverse=True)[: self.k]

    def stored_count(self) -> int:
        return len(self.items)


class TopKSortedList:
    """2. megoldás: Legfeljebb k elemű csökkenő (vagy növekvő) rendezett lista karbantartása."""

    def __init__(self, k: int) -> None:
        self.k = k
        # Növekvő sorrendben tároljuk, így items[0] a legkisebb a top-k közül (gyors elutasítás)
        self.items: List[int] = []

    def add(self, x: int) -> None:
        if self.k == 0:
            return
        if len(self.items) < self.k:
            bisect.insort(self.items, x)
        # [ZH-KRITIKUS] Csak akkor szúrjuk be, ha nagyobb a jelenlegi k-adik legnagyobbnál (items[0])
        elif x > self.items[0]:
            self.items.pop(0)  # O(k) eltolás
            bisect.insort(self.items, x)

    def top_k(self) -> List[int]:
        return list(reversed(self.items))

    def stored_count(self) -> int:
        return len(self.items)


class TopKMinHeap:
    """
    3. megoldás: Legfeljebb k elemű MINIMUM-kupac használata!
    Azért min-kupac (és nem max-kupac!), mert a gyökérben van a top-k legkisebb eleme
    (a 'küszöb'), így O(1) időben eldönthető, hogy az új elem befér-e, és O(log k) a csere.
    """

    def __init__(self, k: int) -> None:
        self.k = k
        self.heap: List[int] = []

    def add(self, x: int) -> None:
        if self.k == 0:
            return
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, x)
        # [ZH-KRITIKUS] Ha az új elem nagyobb a min-kupac gyökerénél, lecseréljük (heapreplace = pop+push 1 lépésben)
        elif x > self.heap[0]:
            heapq.heapreplace(self.heap, x)

    def top_k(self) -> List[int]:
        # [ZH-KRITIKUS] A kupac önmagában nem rendezett, a kimenethez rendezzük a k elemet: O(k log k)
        return sorted(self.heap, reverse=True)

    def stored_count(self) -> int:
        return len(self.heap)


# =============================================================================
# B3. KÉT DOKUMENTUM EGYSÉGESÍTÉSE (LCS és súlyozott törlési költség)
# =============================================================================

def unify_documents_lcs(s1: str, s2: str) -> Tuple[str, List[int], List[int], int]:
    """
    Alapfeladat: Minimális számú törléssel azonos sztring előállítása (LCS-re visszavezetve).
    Visszatér: (kozos_sztring, torlendo_indexek_s1, torlendo_indexek_s2, min_torlesszam)
    """
    n, m = len(s1), len(s2)
    # dp[i][j] = s1[:i] és s2[:j] leghosszabb közös részsorozatának hossza
    dp = [[0] * (m + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            # [ZH-KRITIKUS] LCS állapotátmenet: egyezésnél átlósan +1, egyébként a két irány maximuma
            if s1[i - 1] == s2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = dp[i - 1][j] if dp[i - 1][j] >= dp[i][j - 1] else dp[i][j - 1]

    # [ZH-KRITIKUS] Visszakövetés: megmaradó karakterek és törlendő indexek kigyűjtése
    common_chars: List[str] = []
    del1: List[int] = []
    del2: List[int] = []
    i, j = n, m
    while i > 0 and j > 0:
        if s1[i - 1] == s2[j - 1]:
            common_chars.append(s1[i - 1])
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            del1.append(i - 1)
            i -= 1
        else:
            del2.append(j - 1)
            j -= 1
    while i > 0:
        del1.append(i - 1)
        i -= 1
    while j > 0:
        del2.append(j - 1)
        j -= 1

    common_chars.reverse()
    del1.reverse()
    del2.reverse()
    min_deletions = (n - dp[n][m]) + (m - dp[n][m])
    return "".join(common_chars), del1, del2, min_deletions


def default_char_cost(ch: str) -> int:
    """Példa karakterköltség: számjegy törlése 3, minden más (betű) 1 egység."""
    return 3 if ch.isdigit() else 1


def unify_documents_weighted(
    s1: str, s2: str, cost_fn: Callable[[str], int] = default_char_cost
) -> Tuple[str, List[int], List[int], int]:
    """
    Módosított probléma: Karakterenként eltérő törlési költség minimalizálása.
    Visszatér: (kozos_sztring, torlendo_indexek_s1, torlendo_indexek_s2, min_osszköltség)
    """
    n, m = len(s1), len(s2)
    # dp[i][j] = s1[:i] és s2[:j] egységesítésének minimális törlési összköltsége
    dp = [[0] * (m + 1) for _ in range(n + 1)]

    # [ZH-KRITIKUS] Peremfeltételek: ha az egyik sztring üres, a másik összes karakterét törölni kell!
    for i in range(1, n + 1):
        dp[i][0] = dp[i - 1][0] + cost_fn(s1[i - 1])
    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] + cost_fn(s2[j - 1])

    for i in range(1, n + 1):
        c1 = cost_fn(s1[i - 1])
        for j in range(1, m + 1):
            c2 = cost_fn(s2[j - 1])
            # [ZH-KRITIKUS] Ha egyezik a két karakter, megtartjuk (0 költség), különben az olcsóbb törlést választjuk
            if s1[i - 1] == s2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                del_from_1 = dp[i - 1][j] + c1
                del_from_2 = dp[i][j - 1] + c2
                dp[i][j] = del_from_1 if del_from_1 <= del_from_2 else del_from_2

    common_chars: List[str] = []
    del1: List[int] = []
    del2: List[int] = []
    i, j = n, m
    while i > 0 and j > 0:
        if s1[i - 1] == s2[j - 1]:
            common_chars.append(s1[i - 1])
            i -= 1
            j -= 1
        elif dp[i][j] == dp[i - 1][j] + cost_fn(s1[i - 1]):
            del1.append(i - 1)
            i -= 1
        else:
            del2.append(j - 1)
            j -= 1
    while i > 0:
        del1.append(i - 1)
        i -= 1
    while j > 0:
        del2.append(j - 1)
        j -= 1

    common_chars.reverse()
    del1.reverse()
    del2.reverse()
    return "".join(common_chars), del1, del2, dp[n][m]


# =============================================================================
# B4. FELADATOK EGYENLETES ELOSZTÁSA (Makespan minimalizálás m processzoron)
# =============================================================================

def schedule_greedy_list(tasks: Sequence[int], m: int) -> Tuple[int, List[List[int]]]:
    """
    1. mohó változat: Beérkezési sorrendben, mindig a legkevésbé terhelt processzorhoz.
    """
    if m <= 0:
        raise ValueError("Legalább 1 processzor szükséges.")
    loads = [0] * m
    bins: List[List[int]] = [[] for _ in range(m)]
    # Min-kupac: (aktuális_terhelés, processzor_index)
    pq = [(0, p) for p in range(m)]
    heapq.heapify(pq)

    for idx, t in enumerate(tasks):
        # [ZH-KRITIKUS] Mindig a legkisebb összterhelésű processzort választjuk
        cur_load, p = heapq.heappop(pq)
        bins[p].append(idx)
        loads[p] = cur_load + t
        heapq.heappush(pq, (loads[p], p))

    return max(loads) if loads else 0, bins


def schedule_greedy_lpt(tasks: Sequence[int], m: int) -> Tuple[int, List[List[int]]]:
    """
    2. mohó változat (LPT - Longest Processing Time first):
    Előbb csökkenő sorrendbe rendezzük a feladatokat, majd mindig a legkevésbé terhelt
    processzorhoz rendeljük őket. (Garantáltan <= 4/3 * OPT!)
    """
    if m <= 0:
        raise ValueError("Legalább 1 processzor szükséges.")
    # [ZH-KRITIKUS] Csökkenő sorrendbe rendezés az eredeti indexek megőrzésével
    order = sorted(range(len(tasks)), key=lambda i: tasks[i], reverse=True)
    loads = [0] * m
    bins: List[List[int]] = [[] for _ in range(m)]
    pq = [(0, p) for p in range(m)]
    heapq.heapify(pq)

    for idx in order:
        cur_load, p = heapq.heappop(pq)
        bins[p].append(idx)
        loads[p] = cur_load + tasks[idx]
        heapq.heappush(pq, (loads[p], p))

    return max(loads) if loads else 0, bins


def schedule_exact(
    tasks: Sequence[int], m: int, count_all_optimal: bool = True
) -> Tuple[int, List[List[int]], int, int]:
    """
    3. egzakt algoritmus: Teljes keresés visszalépéssel és metszéssel.
    Visszatér: (opt_makespan, pelda_kiosztas, optimalis_kiosztasok_szama, bejart_csucsok)
    A processzorokat és feladatokat megkülönböztetve számolja az optimális kiosztásokat!
    """
    if m <= 0:
        raise ValueError("Legalább 1 processzor szükséges.")
    n = len(tasks)
    if n == 0:
        return 0, [[] for _ in range(m)], 1, 1

    # LPT ad egy nagyon jó felső korlátot (kezdő best_makespan)
    best_makespan, best_bins = schedule_greedy_lpt(tasks, m)
    # Elméleti alsó korlát: max(legnagyobb feladat, ceil(összidő / m))
    lower_bound = max(max(tasks), math.ceil(sum(tasks) / m))

    # 1. fázis: gyors optimum-keresés csökkenő sorrendben + szimmetria-metszéssel
    order = sorted(range(n), key=lambda i: tasks[i], reverse=True)
    loads = [0] * m
    cur_bins: List[List[int]] = [[] for _ in range(m)]
    nodes = 0

    def _find_opt(k: int, cur_max: int) -> None:
        nonlocal best_makespan, best_bins, nodes
        nodes += 1
        # [ZH-KRITIKUS] Metszés: ha a jelenlegi max terhelés már elérte a best_makespan-t, nem javíthat
        if cur_max >= best_makespan:
            return
        if k == n:
            best_makespan = cur_max
            best_bins = [list(b) for b in cur_bins]
            return

        t_idx = order[k]
        t_val = tasks[t_idx]
        seen_loads = set()
        for p in range(m):
            # [ZH-KRITIKUS] Szimmetriatörés: azonos aktuális terhelésű processzorok közül elég egyet kipróbálni
            if loads[p] in seen_loads:
                continue
            seen_loads.add(loads[p])
            new_load = loads[p] + t_val
            if new_load < best_makespan:
                loads[p] = new_load
                cur_bins[p].append(t_idx)
                _find_opt(k + 1, max(cur_max, new_load))
                cur_bins[p].pop()
                loads[p] -= t_val

    if best_makespan > lower_bound:
        _find_opt(0, 0)

    # 2. fázis: az összes optimális kiosztás megszámlálása (processzorokat megkülönböztetve!)
    opt_count = 0
    if count_all_optimal:
        loads_c = [0] * m

        def _count_opt(k: int) -> None:
            nonlocal opt_count, nodes
            nodes += 1
            if k == n:
                opt_count += 1
                return
            t_val = tasks[order[k]]
            for p in range(m):
                # [ZH-KRITIKUS] Szimmetriatörés NÉLKÜL számlálunk, csak a <= best_makespan korláttal metszünk!
                if loads_c[p] + t_val <= best_makespan:
                    loads_c[p] += t_val
                    _count_opt(k + 1)
                    loads_c[p] -= t_val

        _count_opt(0)

    return best_makespan, best_bins, opt_count, nodes


def processor_utilization(tasks: Sequence[int], bins: Sequence[Sequence[int]]) -> List[float]:
    """Processzorok kihasználtsága (terhelés / makespan)."""
    loads = [sum(tasks[i] for i in b) for b in bins]
    mk = max(loads) if loads else 0
    return [ld / mk if mk > 0 else 1.0 for ld in loads]


# =============================================================================
# B5. LOGIKAI FORMULÁK KIELÉGÍTŐ ÉRTÉKELÉSEINEK KERESÉSE (CNF-SAT)
# =============================================================================

# Egy CNF-formula klózok listája, minden klóz előjeles egészek (literálok) listája.
# Pl. (p v q) ^ (~p v r)  -->  [[1, 2], [-1, 3]]  (változók: 1..num_vars)

def _clause_status(clause: Sequence[int], assign: Dict[int, bool]) -> int:
    """
    Klóz állapota részleges értékadás mellett:
      +1 : kielégített (van legalább egy igaz literálja)
      -1 : meghamisított (minden literálja ki van értékelve és hamis -> METSZÉS!)
       0 : még eldöntetlen (van még értékadatlan literál, és egyelőre egyik sem igaz)
    """
    has_unassigned = False
    for lit in clause:
        var = abs(lit)
        if var not in assign:
            has_unassigned = True
        else:
            val = assign[var]
            if (lit > 0 and val) or (lit < 0 and not val):
                return 1
    return 0 if has_unassigned else -1


def sat_bruteforce(
    num_vars: int, clauses: Sequence[Sequence[int]], find_all: bool = True
) -> Tuple[bool, Optional[Dict[int, bool]], int, int]:
    """
    1. módszer: Teljes felsorolás (mind a 2^num_vars értékadás kipróbálása).
    Visszatér: (kielegitheto, elso_ertekeles, osszes_megoldas_szama, bejart_csucsok)
    """
    first_sol: Optional[Dict[int, bool]] = None
    sol_count = 0
    nodes = 0

    for mask in range(1 << num_vars):
        nodes += 1
        assign = {v: bool(mask & (1 << (v - 1))) for v in range(1, num_vars + 1)}
        # [ZH-KRITIKUS] A CNF akkor igaz, ha MINDEN klózban van legalább egy igaz literál
        if all(_clause_status(cl, assign) == 1 for cl in clauses):
            sol_count += 1
            if first_sol is None:
                first_sol = assign
                if not find_all:
                    return True, first_sol, 1, nodes

    return first_sol is not None, first_sol, sol_count, nodes


def sat_backtracking(
    num_vars: int, clauses: Sequence[Sequence[int]], find_all: bool = True
) -> Tuple[bool, Optional[Dict[int, bool]], int, int]:
    """
    2. módszer: Visszalépéses keresés (korai klóz-meghamisításos metszéssel).
    Nem folytatja azokat az ágakat, ahol valamely klóz minden literálja már hamis!
    """
    assign: Dict[int, bool] = {}
    first_sol: Optional[Dict[int, bool]] = None
    sol_count = 0
    nodes = 0

    def _dfs(var: int) -> bool:
        """True-val tér vissza, ha find_all=False és megvan az első megoldás (korai leállás)."""
        nonlocal first_sol, sol_count, nodes
        nodes += 1

        # [ZH-KRITIKUS] Metszési feltétel: ha BÁRMELY klóz már teljesen hamis (-1), visszalépünk!
        for cl in clauses:
            if _clause_status(cl, assign) == -1:
                return False

        if var > num_vars:
            sol_count += 1
            if first_sol is None:
                first_sol = dict(assign)
            return not find_all

        # [ZH-KRITIKUS] Két ág kipróbálása: var = True, majd var = False, végül visszalépés (del)
        for val in (True, False):
            assign[var] = val
            if _dfs(var + 1):
                del assign[var]
                return True
        del assign[var]
        return False

    _dfs(1)
    return first_sol is not None, first_sol, sol_count, nodes


# =============================================================================
# MINIMALISTA MÉRÉSI SEGÉDFÜGGVÉNYEK ÉS TESZTKERET (assert-ekkel)
# =============================================================================

def run_tests_and_benchmarks() -> None:
    rng = random.Random(42)

    # --- B1 tesztek ---
    print("=== B1: Növekvő és zsugorodó dinamikus tömb ===")
    for strat in ("constant", "1.5x", "2x"):
        da = DynamicArray(grow_strategy=strat, grow_step=16, shrink_threshold=0.25)
        for i in range(500):
            da.append(i)
        assert len(da) == 500 and da.get(0) == 0 and da.get(499) == 499
        for i in range(499, -1, -1):
            assert da.pop() == i
        assert len(da) == 0
        print(f"  {strat:8s} (500 push+pop) | resizes={da.resizes:3d} | copies={da.copies:6d} | avg_copy={da.avg_copies_per_op():.2f} | max_cap={da.max_capacity}")

    # Thrashing demonstráció: shrink_threshold=0.5 vs 0.25 a kapacitáshatáron!
    for thr in (0.5, 0.25):
        da = DynamicArray(grow_strategy="2x", shrink_threshold=thr, min_capacity=4)
        for i in range(128):
            da.append(i)
        # Most size == 128, cap == 128. Egy append -> cap=256; két pop -> size=127 <= 128 -> 0.5-nél ZSUGORÍT!
        for _ in range(100):
            da.append(1)
            da.pop()
            da.pop()
            da.append(1)
        print(f"  thrashing teszt (shrink={thr:.2f}) | resizes={da.resizes:3d} | copies={da.copies:6d} | avg_copy={da.avg_copies_per_op():.2f}")

    # --- B2 tesztek ---
    print("\n=== B2: A legjobb k elem folyamatos meghatározása ===")
    stream_example = [4, 7, 2, 9, 6, 12]
    expected_steps = [[4], [7, 4], [7, 4, 2], [9, 7, 4], [9, 7, 6], [12, 9, 7]]
    for cls in (TopKResort, TopKSortedList, TopKMinHeap):
        tracker = cls(3)
        for x, exp in zip(stream_example, expected_steps):
            tracker.add(x)
            assert tracker.top_k() == exp, f"B2 hiba: {cls.__name__}"

    big_stream = [rng.randint(-10**6, 10**6) for _ in range(10_000)]
    for k in (10, 100):
        ref = sorted(big_stream, reverse=True)[:k]
        for cls in (TopKResort, TopKSortedList, TopKMinHeap):
            tr = cls(k)
            t0 = time.perf_counter()
            for x in big_stream:
                tr.add(x)
            t1 = time.perf_counter()
            res = tr.top_k()
            t2 = time.perf_counter()
            assert res == ref
            print(f"  k={k:3d} {cls.__name__:15s} | add={(t1-t0)*1000:5.2f} ms | query={(t2-t1)*1000:5.2f} ms | stored={tr.stored_count()}")

    # --- B3 tesztek ---
    print("\n=== B3: Két dokumentum egységesítése ===")
    common, d1, d2, min_del = unify_documents_lcs("ABCDEF", "ABXDYF")
    assert common == "ABDF" and min_del == 4
    assert "".join(c for i, c in enumerate("ABCDEF") if i not in d1) == common
    assert "".join(c for i, c in enumerate("ABXDYF") if i not in d2) == common

    # Súlyozott eset: számjegy törlése 3, betűé 1.
    # "9A" és "A9" -> sima LCS-nél "A" és "9" is 2 törlés, de súlyozottnál "9"-et TARTJUK meg (költség 2, nem 6)!
    w_common, wd1, wd2, w_cost = unify_documents_weighted("9A", "A9", default_char_cost)
    assert w_common == "9" and w_cost == 2
    print(f"  LCS('ABCDEF','ABXDYF') -> '{common}' (törlések={min_del})")
    print(f"  Weighted('9A','A9')    -> '{w_common}' (összköltség={w_cost}, törölt idx: {wd1}, {wd2})")

    # --- B4 tesztek ---
    print("\n=== B4: Feladatok egyenletes elosztása ===")
    tasks_ex = [8, 7, 6, 5, 4, 3, 2]
    opt_mk, opt_bins, opt_cnt, opt_nodes = schedule_exact(tasks_ex, 3, count_all_optimal=True)
    list_mk, _ = schedule_greedy_list(tasks_ex, 3)
    lpt_mk, lpt_bins = schedule_greedy_lpt(tasks_ex, 3)
    assert opt_mk == 12
    assert lpt_mk >= opt_mk and list_mk >= opt_mk
    print(f"  Példa [8..2], m=3 | OPT={opt_mk} (opt_kiosztások={opt_cnt}, csúcs={opt_nodes}) | List={list_mk} | LPT={lpt_mk} | Q_LPT={opt_mk/lpt_mk:.3f}")

    # --- B5 tesztek ---
    print("\n=== B5: CNF-SAT kielégíthetőség ===")
    # (p v q) ^ (~p v r)  -->  változók: 1=p, 2=q, 3=r
    f_ex = [[1, 2], [-1, 3]]
    sat_bf, sol_bf, cnt_bf, n_bf = sat_bruteforce(3, f_ex, find_all=True)
    sat_bt, sol_bt, cnt_bt, n_bt = sat_backtracking(3, f_ex, find_all=True)
    assert sat_bf == sat_bt is True and cnt_bf == cnt_bt == 4
    assert sol_bt is not None and all(_clause_status(cl, sol_bt) == 1 for cl in f_ex)

    # Kielégíthetetlen formula: (p) ^ (~p)
    f_unsat = [[1], [-1]]
    assert sat_backtracking(1, f_unsat)[0] is False

    # Véletlen 3-SAT összehasonlítás (12 változó, 45 klóz)
    rand_clauses = []
    for _ in range(45):
        vs = rng.sample(range(1, 13), 3)
        rand_clauses.append([v if rng.random() < 0.5 else -v for v in vs])
    s1, _, c1, nb1 = sat_bruteforce(12, rand_clauses, find_all=True)
    s2, _, c2, nb2 = sat_backtracking(12, rand_clauses, find_all=True)
    assert s1 == s2 and c1 == c2
    print(f"  Véletlen 3-SAT (n=12, m=45) | SAT={s2} | megoldások={c2} | bruteforce_csucs={nb1} vs backtrack_csucs={nb2}")

    print("\nMinden B1–B5 teszt és assert sikeresen lefutott!")


if __name__ == "__main__":
    run_tests_and_benchmarks()
