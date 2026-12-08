"""
Algoritmusok programozási feladatgyűjtemény — C-blokk (C1–C5) megoldások
Kódkiegészítéses ZH-felkészítő, teljes, futtatható Python 3 implementáció.
Minden ZH-kritikus sor `# [ZH-KRITIKUS]` jelöléssel ellátva.
"""

from __future__ import annotations

import bisect
import heapq
import math
import os
import random
import struct
import tempfile
import time
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple


# =============================================================================
# C1. SZÖVEGES ÁLLOMÁNYOK TÖMÖRÍTÉSE (Huffman-kódolás, valódi bináris fájl)
# =============================================================================

@dataclass
class _HuffNode:
    freq: int
    symbol: Optional[int] = None  # 0..255 levélnél, None belső csúcsnál
    left: Optional[_HuffNode] = None
    right: Optional[_HuffNode] = None


def build_huffman_tree(freq_map: Dict[int, int]) -> Optional[_HuffNode]:
    """Huffman-fa felépítése prioritásos sorral (min-kupac)."""
    if not freq_map:
        return None
    # (gyakoriság, tie_breaker, csúcs) — a tie_breaker elkerüli a csúcsok közvetlen összehasonlítását
    heap: List[Tuple[int, int, _HuffNode]] = []
    uid = 0
    for sym, fr in sorted(freq_map.items()):
        heapq.heappush(heap, (fr, uid, _HuffNode(freq=fr, symbol=sym)))
        uid += 1

    # [ZH-KRITIKUS] Mindig a két legkisebb gyakoriságú fát vonjuk össze, amíg 1 gyökér marad
    while len(heap) > 1:
        f1, _, n1 = heapq.heappop(heap)
        f2, _, n2 = heapq.heappop(heap)
        merged = _HuffNode(freq=f1 + f2, symbol=None, left=n1, right=n2)
        heapq.heappush(heap, (merged.freq, uid, merged))
        uid += 1

    return heap[0][2]


def build_huffman_codes(root: Optional[_HuffNode]) -> Dict[int, str]:
    """Prefix-mentes kódszavak előállítása a Huffman-fa bejárásával."""
    if root is None:
        return {}
    codes: Dict[int, str] = {}

    # [ZH-KRITIKUS] Peremeset: ha csak 1 különböző bájt van, "0" kódszót adunk neki (nem ""-t!)
    if root.symbol is not None:
        codes[root.symbol] = "0"
        return codes

    def _walk(node: _HuffNode, prefix: str) -> None:
        if node.symbol is not None:
            codes[node.symbol] = prefix
            return
        if node.left is not None:
            _walk(node.left, prefix + "0")
        if node.right is not None:
            _walk(node.right, prefix + "1")

    _walk(root, "")
    return codes


def huffman_compress_bytes(data: bytes) -> Tuple[bytes, Dict[str, float]]:
    """
    Valódi bináris tömörített formátum:
      [4B orig_len][2B num_symbols][num_symbols * (1B sym + 4B freq)][1B padding][packed_bits]
    """
    orig_len = len(data)
    if orig_len == 0:
        header = struct.pack(">IHB", 0, 0, 0)
        return header, {"avg_code_len": 0.0, "payload_ratio": 0.0, "total_ratio": 0.0}

    freq_map = dict(Counter(data))
    root = build_huffman_tree(freq_map)
    codes = build_huffman_codes(root)

    # Bitfolyam összeállítása és valódi bájtokká csomagolása (8 bites csoportok)
    bit_chunks = [codes[b] for b in data]
    bitstream = "".join(bit_chunks)
    # [ZH-KRITIKUS] Bit-pótlás (padding): 8-cal osztható hosszra egészítjük ki jobbról nullákkal
    padding = (8 - (len(bitstream) % 8)) % 8
    bitstream_padded = bitstream + ("0" * padding)

    payload = bytearray()
    for i in range(0, len(bitstream_padded), 8):
        payload.append(int(bitstream_padded[i : i + 8], 2))

    # Fejléc: dekódoláshoz szükséges gyakoriságtábla + orig_len + padding
    header = bytearray(struct.pack(">IH", orig_len, len(freq_map)))
    for sym, fr in sorted(freq_map.items()):
        header.extend(struct.pack(">BI", sym, fr))
    header.extend(struct.pack(">B", padding))

    compressed = bytes(header) + bytes(payload)
    avg_len = len(bitstream) / orig_len
    metrics = {
        "avg_code_len": avg_len,
        "payload_ratio": len(payload) / orig_len,
        "total_ratio": len(compressed) / orig_len,
    }
    return compressed, metrics


def huffman_decompress_bytes(compressed: bytes) -> bytes:
    """Valódi bináris tömörített adat bájtpontos visszaállítása."""
    orig_len, num_symbols = struct.unpack_from(">IH", compressed, 0)
    offset = 6
    if orig_len == 0:
        return b""

    freq_map: Dict[int, int] = {}
    for _ in range(num_symbols):
        sym, fr = struct.unpack_from(">BI", compressed, offset)
        freq_map[sym] = fr
        offset += 5
    (padding,) = struct.unpack_from(">B", compressed, offset)
    offset += 1
    payload = compressed[offset:]

    root = build_huffman_tree(freq_map)
    assert root is not None

    # [ZH-KRITIKUS] Egyetlen különböző bájt peremesete: nem kell bitenként fát járni
    if root.symbol is not None:
        return bytes([root.symbol]) * orig_len

    # [ZH-KRITIKUS] Bitenkénti dekódolás a Huffman-fán, a padding bitek figyelmen kívül hagyásával
    total_valid_bits = len(payload) * 8 - padding
    out = bytearray()
    node = root
    bits_read = 0
    for byte_val in payload:
        for shift in range(7, -1, -1):
            if bits_read >= total_valid_bits:
                break
            bit = (byte_val >> shift) & 1
            node = node.right if bit else node.left  # type: ignore[assignment]
            assert node is not None
            if node.symbol is not None:
                out.append(node.symbol)
                node = root
            bits_read += 1

    return bytes(out)


def huffman_compress_file(in_path: str, out_path: str) -> Dict[str, float]:
    with open(in_path, "rb") as f:
        data = f.read()
    comp, metrics = huffman_compress_bytes(data)
    with open(out_path, "wb") as f:
        f.write(comp)
    return metrics


def huffman_decompress_file(in_path: str, out_path: str) -> None:
    with open(in_path, "rb") as f:
        comp = f.read()
    raw = huffman_decompress_bytes(comp)
    with open(out_path, "wb") as f:
        f.write(raw)


# =============================================================================
# C2. KONFERENCIAPROGRAM ÖSSZEÁLLÍTÁSA (Mohók + Súlyozott intervallum DP)
# =============================================================================

@dataclass(frozen=True)
class Talk:
    name: str
    start: int  # percben (pl. 9:30 -> 570)
    end: int
    score: int


def parse_time_to_min(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _greedy_select(talks: Sequence[Talk], key_fn, reverse: bool, min_break: int = 0) -> Tuple[int, List[Talk]]:
    """Általános mohó kiválasztás nem átfedő előadásokhoz (min_break szünettel)."""
    ordered = sorted(talks, key=key_fn, reverse=reverse)
    chosen: List[Talk] = []
    for t in ordered:
        # [ZH-KRITIKUS] Ütközésvizsgálat min_break perces kötelező szünettel
        conflict = any(
            not (c.end + min_break <= t.start or t.end + min_break <= c.start)
            for c in chosen
        )
        if not conflict:
            chosen.append(t)
    chosen.sort(key=lambda x: x.start)
    return sum(t.score for t in chosen), chosen


def schedule_greedy_earliest_finish(talks: Sequence[Talk], min_break: int = 0) -> Tuple[int, List[Talk]]:
    """
    1. mohó: Legkorábbi befejezés szerint (EDP / Earliest Finish Time).
    Ez az előadások DARABSZÁMÁRA bizonyítottan optimális!
    """
    ordered = sorted(talks, key=lambda t: (t.end, t.start))
    chosen: List[Talk] = []
    last_end = -10**9
    for t in ordered:
        # [ZH-KRITIKUS] Csak akkor választható, ha az előző vége + szünet <= mostani kezdet
        if last_end + min_break <= t.start:
            chosen.append(t)
            last_end = t.end
    return sum(t.score for t in chosen), chosen


def schedule_greedy_max_score(talks: Sequence[Talk], min_break: int = 0) -> Tuple[int, List[Talk]]:
    """2. mohó: Legnagyobb pontszám szerint csökkenő sorrendben."""
    return _greedy_select(talks, key_fn=lambda t: t.score, reverse=True, min_break=min_break)


def schedule_greedy_density(talks: Sequence[Talk], min_break: int = 0) -> Tuple[int, List[Talk]]:
    """3. mohó: Időegységre jutó legnagyobb pontszám (score / duration) szerint."""
    return _greedy_select(
        talks,
        key_fn=lambda t: t.score / max(1, t.end - t.start),
        reverse=True,
        min_break=min_break,
    )


def schedule_weighted_dp(talks: Sequence[Talk], min_break: int = 0) -> Tuple[int, List[Talk], int]:
    """
    Súlyozott intervallumütemezés dinamikus programozással.
    Visszatér: (max_pontszam, optimalis_program, optimalis_programok_szama)
    """
    n = len(talks)
    if n == 0:
        return 0, [], 1

    # [ZH-KRITIKUS] Rendezés befejezési idő szerint növekvő sorrendbe
    ordered = sorted(talks, key=lambda t: (t.end, t.start))
    ends = [t.end for t in ordered]

    # p[i] = az utolsó olyan előadás 0-alapú indexe (< i), amelynek vége + min_break <= ordered[i].start
    p = [-1] * n
    for i, t in enumerate(ordered):
        # [ZH-KRITIKUS] Bináris keresés az utolsó kompatibilis előadásra: end <= start - min_break
        idx = bisect.bisect_right(ends, t.start - min_break, 0, i) - 1
        p[i] = idx

    # dp[i] = az első i előadásból elérhető max pontszám; ways[i] = ennyi különböző program adja ezt
    dp = [0] * (n + 1)
    ways = [1] * (n + 1)

    for i in range(1, n + 1):
        t = ordered[i - 1]
        prev = p[i - 1]
        skip_val = dp[i - 1]
        take_val = t.score + (dp[prev + 1] if prev != -1 else 0)
        take_ways = ways[prev + 1] if prev != -1 else 1

        # [ZH-KRITIKUS] DP átmenet + optimális megoldások darabszámának összeadása egyenlőség esetén!
        if take_val > skip_val:
            dp[i] = take_val
            ways[i] = take_ways
        elif skip_val > take_val:
            dp[i] = skip_val
            ways[i] = ways[i - 1]
        else:
            dp[i] = skip_val
            ways[i] = ways[i - 1] + take_ways

    # Visszakövetés: egyik optimális program előállítása
    chosen: List[Talk] = []
    i = n
    while i > 0:
        t = ordered[i - 1]
        prev = p[i - 1]
        take_val = t.score + (dp[prev + 1] if prev != -1 else 0)
        if take_val == dp[i] and take_val > dp[i - 1]:
            chosen.append(t)
            i = prev + 1
        elif take_val == dp[i] and prev == -1 and dp[i] == t.score:
            chosen.append(t)
            break
        else:
            i -= 1
    chosen.reverse()
    return dp[n], chosen, ways[n]


# =============================================================================
# C3. FOLYAMATOSAN BŐVÜLŐ KOMMUNIKÁCIÓS HÁLÓZAT (4 Union-Find változat)
# =============================================================================

class UFQuickFind:
    """1. változat: Halmazazonosítókat tároló tömbös megoldás (Find O(1), Union O(n))."""

    def __init__(self, n: int) -> None:
        self.n = n
        self.comp_id = list(range(n))
        self.comp_size = [1] * n
        self.components = n
        self.largest = 1 if n > 0 else 0
        self.find_steps = 0

    def find(self, x: int) -> int:
        self.find_steps += 1
        return self.comp_id[x]

    def connect(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        # [ZH-KRITIKUS] Minden rb azonosítójú elemet átírunk ra-ra: O(n) művelet!
        for i in range(self.n):
            if self.comp_id[i] == rb:
                self.comp_id[i] = ra
        self.comp_size[ra] += self.comp_size[rb]
        self.comp_size[rb] = 0
        self.components -= 1
        if self.comp_size[ra] > self.largest:
            self.largest = self.comp_size[ra]
        return True

    def connected(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def size(self, a: int) -> int:
        return self.comp_size[self.find(a)]

    def max_height(self) -> int:
        return 1 if self.n > 0 else 0


class UFQuickUnion:
    """2. változat: Egyszerű szülőmutatós (méret szerinti egyesítés és útösszenyomás nélkül)."""

    def __init__(self, n: int) -> None:
        self.n = n
        self.parent = list(range(n))
        self.sz = [1] * n
        self.components = n
        self.largest = 1 if n > 0 else 0
        self.find_steps = 0

    def find(self, x: int) -> int:
        # [ZH-KRITIKUS] Felfelé lépkedés a gyökérig (rossz esetben O(n) lánc alakulhat ki!)
        while self.parent[x] != x:
            self.find_steps += 1
            x = self.parent[x]
        self.find_steps += 1
        return x

    def connect(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        self.parent[rb] = ra
        self.sz[ra] += self.sz[rb]
        self.components -= 1
        if self.sz[ra] > self.largest:
            self.largest = self.sz[ra]
        return True

    def connected(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def size(self, a: int) -> int:
        return self.sz[self.find(a)]

    def max_height(self) -> int:
        best = 0
        for i in range(self.n):
            h = 0
            cur = i
            while self.parent[cur] != cur:
                cur = self.parent[cur]
                h += 1
            if h > best:
                best = h
        return best


class UFWeighted(UFQuickUnion):
    """3. változat: Méret szerinti egyesítés (Union by Size), útösszenyomás nélkül -> O(log n)."""

    def connect(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        # [ZH-KRITIKUS] Mindig a KISEBB fát akasztjuk a NAGYOBB gyökere alá -> magasság <= log2(n)
        if self.sz[ra] < self.sz[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.sz[ra] += self.sz[rb]
        self.components -= 1
        if self.sz[ra] > self.largest:
            self.largest = self.sz[ra]
        return True


class UFWeightedPathCompression(UFWeighted):
    """4. változat: Méret szerinti egyesítés + útösszenyomás -> amortizált O(alpha(n))."""

    def find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            self.find_steps += 1
            root = self.parent[root]
        self.find_steps += 1
        # [ZH-KRITIKUS] Útösszenyomás (Path Compression): a bejárt csúcsok közvetlenül a gyökérre mutatnak
        while self.parent[x] != root:
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root


def simulate_network(
    n: int, commands: Sequence[Tuple], uf_cls
) -> Tuple[List, Optional[int], int, int]:
    """
    Hálózati utasítások feldolgozása:
      ("CONNECT", a, b), ("CONNECTED", a, b), ("SIZE", a), ("COMPONENTS",), ("LARGEST",)
    Visszatér: (valaszok, elso_teljes_osszefuggoseg_sorszama, find_steps, max_height)
    """
    uf = uf_cls(n)
    outputs = []
    first_full_step: Optional[int] = 0 if n <= 1 else None

    for step_idx, cmd in enumerate(commands, start=1):
        op = cmd[0]
        if op == "CONNECT":
            uf.connect(cmd[1], cmd[2])
            if first_full_step is None and uf.components == 1:
                first_full_step = step_idx
        elif op == "CONNECTED":
            outputs.append(uf.connected(cmd[1], cmd[2]))
        elif op == "SIZE":
            outputs.append(uf.size(cmd[1]))
        elif op == "COMPONENTS":
            outputs.append(uf.components)
        elif op == "LARGEST":
            outputs.append(uf.largest)
        else:
            raise ValueError(f"Ismeretlen utasítás: {op}")

    return outputs, first_full_step, uf.find_steps, uf.max_height()


# =============================================================================
# C4. ELOSZTOTT FELADATÜTEMEZŐ RENDSZER (Bináris, Binomiális, Halasztott kupac)
# =============================================================================

class BinaryTaskHeap:
    """1. változat: Bináris min-kupac O(log n) decrease_key-jel, O(n1+n2) merge-dzsel."""

    def __init__(self) -> None:
        self.heap: List[Tuple[int, int]] = []  # (priority, task_id)
        self.pos: Dict[int, int] = {}
        self.links = 0

    def _swap(self, i: int, j: int) -> None:
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        self.pos[self.heap[i][1]] = i
        self.pos[self.heap[j][1]] = j

    def _sift_up(self, i: int) -> None:
        while i > 0:
            p = (i - 1) // 2
            if self.heap[i] < self.heap[p]:
                self._swap(i, p)
                i = p
            else:
                break

    def _sift_down(self, i: int) -> None:
        n = len(self.heap)
        while True:
            l, r, s = 2 * i + 1, 2 * i + 2, i
            if l < n and self.heap[l] < self.heap[s]:
                s = l
            if r < n and self.heap[r] < self.heap[s]:
                s = r
            if s != i:
                self._swap(i, s)
                i = s
            else:
                break

    def insert(self, task_id: int, priority: int) -> None:
        idx = len(self.heap)
        self.heap.append((priority, task_id))
        self.pos[task_id] = idx
        self._sift_up(idx)

    def get_min(self) -> Optional[Tuple[int, int]]:
        return self.heap[0] if self.heap else None

    def extract_min(self) -> Optional[Tuple[int, int]]:
        if not self.heap:
            return None
        res = self.heap[0]
        last = self.heap.pop()
        del self.pos[res[1]]
        if self.heap:
            self.heap[0] = last
            self.pos[last[1]] = 0
            self._sift_down(0)
        return res

    def decrease_key(self, task_id: int, new_priority: int) -> None:
        idx = self.pos[task_id]
        if new_priority >= self.heap[idx][0]:
            return
        self.heap[idx] = (new_priority, task_id)
        self._sift_up(idx)

    def merge(self, other: BinaryTaskHeap) -> None:
        # [ZH-KRITIKUS] Bináris kupacok összevonása: összefűzés + O(n) Floyd-építés, other kiürítése
        if not other.heap:
            return
        self.heap.extend(other.heap)
        other.heap.clear()
        other.pos.clear()
        self.pos = {tid: i for i, (_, tid) in enumerate(self.heap)}
        for i in range(len(self.heap) // 2 - 1, -1, -1):
            self._sift_down(i)


class _BinomialNode:
    __slots__ = ("priority", "task_id", "degree", "parent", "child", "sibling")

    def __init__(self, priority: int, task_id: int) -> None:
        self.priority = priority
        self.task_id = task_id
        self.degree = 0
        self.parent: Optional[_BinomialNode] = None
        self.child: Optional[_BinomialNode] = None
        self.sibling: Optional[_BinomialNode] = None

    def key(self) -> Tuple[int, int]:
        return (self.priority, self.task_id)


class BinomialTaskHeap:
    """
    2. változat: Klasszikus binomiális kupac.
    A gyökérlista fokszám szerint szigorúan növekvő; INSERT és MERGE azonnal összevon (O(log n)).
    """

    def __init__(self) -> None:
        self.head: Optional[_BinomialNode] = None
        self.nodes: Dict[int, _BinomialNode] = {}
        self.links = 0

    def _link_trees(self, child_root: _BinomialNode, parent_root: _BinomialNode) -> None:
        """Két azonos fokszámú binomiális fa összekapcsolása (parent_root lesz a gyökér)."""
        # [ZH-KRITIKUS] Binomiális fa összekapcsolása: child_root a parent_root első gyereke lesz
        child_root.parent = parent_root
        child_root.sibling = parent_root.child
        parent_root.child = child_root
        parent_root.degree += 1
        self.links += 1

    @staticmethod
    def _merge_root_lists(h1: Optional[_BinomialNode], h2: Optional[_BinomialNode]) -> Optional[_BinomialNode]:
        """Két fokszám szerint rendezett gyökérlista összefésülése."""
        if h1 is None:
            return h2
        if h2 is None:
            return h1
        dummy = _BinomialNode(0, -1)
        tail = dummy
        while h1 is not None and h2 is not None:
            if h1.degree <= h2.degree:
                tail.sibling = h1
                h1 = h1.sibling
            else:
                tail.sibling = h2
                h2 = h2.sibling
            tail = tail.sibling
        tail.sibling = h1 if h1 is not None else h2
        return dummy.sibling

    def _union_heads(self, h1: Optional[_BinomialNode], h2: Optional[_BinomialNode]) -> Optional[_BinomialNode]:
        head = self._merge_root_lists(h1, h2)
        if head is None:
            return None
        prev: Optional[_BinomialNode] = None
        curr = head
        nxt = curr.sibling
        # [ZH-KRITIKUS] Binomiális összevonás (mint a bináris összeadás átvitele!)
        while nxt is not None:
            if curr.degree != nxt.degree or (nxt.sibling is not None and nxt.sibling.degree == curr.degree):
                prev = curr
                curr = nxt
            elif curr.key() <= nxt.key():
                curr.sibling = nxt.sibling
                self._link_trees(nxt, curr)
            else:
                if prev is None:
                    head = nxt
                else:
                    prev.sibling = nxt
                self._link_trees(curr, nxt)
                curr = nxt
            nxt = curr.sibling
        return head

    def insert(self, task_id: int, priority: int) -> None:
        node = _BinomialNode(priority, task_id)
        self.nodes[task_id] = node
        self.head = self._union_heads(self.head, node)

    def get_min(self) -> Optional[Tuple[int, int]]:
        if self.head is None:
            return None
        best = self.head
        cur = self.head.sibling
        while cur is not None:
            if cur.key() < best.key():
                best = cur
            cur = cur.sibling
        return best.key()

    def extract_min(self) -> Optional[Tuple[int, int]]:
        if self.head is None:
            return None
        min_prev: Optional[_BinomialNode] = None
        min_node = self.head
        prev = self.head
        cur = self.head.sibling
        while cur is not None:
            if cur.key() < min_node.key():
                min_node = cur
                min_prev = prev
            prev = cur
            cur = cur.sibling

        # Kivesszük min_node-ot a gyökérlistából
        if min_prev is None:
            self.head = min_node.sibling
        else:
            min_prev.sibling = min_node.sibling
        del self.nodes[min_node.task_id]

        # [ZH-KRITIKUS] min_node gyerekeit MEGFORDÍTVA (fokszám szerint növekvőre!) fűzzük vissza
        rev_children: Optional[_BinomialNode] = None
        ch = min_node.child
        while ch is not None:
            nxt = ch.sibling
            ch.parent = None
            ch.sibling = rev_children
            rev_children = ch
            ch = nxt

        self.head = self._union_heads(self.head, rev_children)
        return min_node.key()

    def decrease_key(self, task_id: int, new_priority: int) -> None:
        node = self.nodes[task_id]
        if new_priority >= node.priority:
            return
        node.priority = new_priority
        # [ZH-KRITIKUS] Felfelé buborékoltatás a szülőmutatón (az adatok és a nodes dict cseréjével)
        cur = node
        par = cur.parent
        while par is not None and cur.key() < par.key():
            cur.priority, par.priority = par.priority, cur.priority
            cur.task_id, par.task_id = par.task_id, cur.task_id
            self.nodes[cur.task_id] = cur
            self.nodes[par.task_id] = par
            cur = par
            par = cur.parent

    def merge(self, other: BinomialTaskHeap) -> None:
        if other.head is None:
            return
        self.nodes.update(other.nodes)
        self.head = self._union_heads(self.head, other.head)
        other.head = None
        other.nodes.clear()


class LazyBinomialTaskHeap:
    """
    3. változat: Halasztott összevonású (Lazy) binomiális kupac.
    INSERT és MERGE O(1) időben csak hozzáfűzi a fákat a gyökérlistához;
    a fokszám szerinti konszolidáció csak EXTRACT_MIN során történik!
    """

    def __init__(self) -> None:
        self.roots: List[_BinomialNode] = []
        self.min_node: Optional[_BinomialNode] = None
        self.nodes: Dict[int, _BinomialNode] = {}
        self.links = 0

    def _link_trees(self, child_root: _BinomialNode, parent_root: _BinomialNode) -> None:
        child_root.parent = parent_root
        child_root.sibling = parent_root.child
        parent_root.child = child_root
        parent_root.degree += 1
        self.links += 1

    def insert(self, task_id: int, priority: int) -> None:
        node = _BinomialNode(priority, task_id)
        self.nodes[task_id] = node
        # [ZH-KRITIKUS] Halasztott beszúrás: O(1) hozzáfűzés konszolidáció nélkül!
        self.roots.append(node)
        if self.min_node is None or node.key() < self.min_node.key():
            self.min_node = node

    def get_min(self) -> Optional[Tuple[int, int]]:
        return self.min_node.key() if self.min_node is not None else None

    def merge(self, other: LazyBinomialTaskHeap) -> None:
        if not other.roots:
            return
        # [ZH-KRITIKUS] Halasztott egyesítés: O(1) listaösszefűzés (amortizáltan olcsóbb!)
        self.roots.extend(other.roots)
        self.nodes.update(other.nodes)
        if self.min_node is None or (other.min_node is not None and other.min_node.key() < self.min_node.key()):
            self.min_node = other.min_node
        other.roots.clear()
        other.nodes.clear()
        other.min_node = None

    def _consolidate(self) -> None:
        """Azonos fokszámú gyökerek összevonása (vödrözéssel), majd új min_node megkeresése."""
        by_degree: Dict[int, _BinomialNode] = {}
        for root in self.roots:
            cur = root
            cur.parent = None
            cur.sibling = None
            # [ZH-KRITIKUS] Amíg létezik azonos fokszámú fa a vödörben, összekapcsoljuk őket
            while cur.degree in by_degree:
                other = by_degree.pop(cur.degree)
                if other.key() < cur.key():
                    cur, other = other, cur
                self._link_trees(other, cur)
            by_degree[cur.degree] = cur

        self.roots = list(by_degree.values())
        self.min_node = None
        for r in self.roots:
            if self.min_node is None or r.key() < self.min_node.key():
                self.min_node = r

    def extract_min(self) -> Optional[Tuple[int, int]]:
        if self.min_node is None:
            return None
        target = self.min_node
        self.roots.remove(target)
        del self.nodes[target.task_id]

        ch = target.child
        while ch is not None:
            nxt = ch.sibling
            ch.parent = None
            ch.sibling = None
            self.roots.append(ch)
            ch = nxt

        self._consolidate()
        return target.key()

    def decrease_key(self, task_id: int, new_priority: int) -> None:
        node = self.nodes[task_id]
        if new_priority >= node.priority:
            return
        node.priority = new_priority
        cur = node
        par = cur.parent
        while par is not None and cur.key() < par.key():
            cur.priority, par.priority = par.priority, cur.priority
            cur.task_id, par.task_id = par.task_id, cur.task_id
            self.nodes[cur.task_id] = cur
            self.nodes[par.task_id] = par
            cur = par
            par = cur.parent
        if self.min_node is None or cur.key() < self.min_node.key():
            self.min_node = cur


class DistributedScheduler:
    """Szerverek közötti feladatütemező az 5 előírt művelettel."""

    def __init__(self, num_servers: int, heap_cls) -> None:
        self.servers = [heap_cls() for _ in range(num_servers)]

    def execute(self, ops: Sequence[Tuple]) -> Tuple[List, int, float]:
        outputs = []
        max_op_ms = 0.0
        for op in ops:
            t0 = time.perf_counter()
            name = op[0]
            if name == "INSERT":
                self.servers[op[1]].insert(op[2], op[3])
            elif name == "MIN":
                outputs.append(self.servers[op[1]].get_min())
            elif name == "EXTRACT_MIN":
                outputs.append(self.servers[op[1]].extract_min())
            elif name == "DECREASE_KEY":
                self.servers[op[1]].decrease_key(op[2], op[3])
            elif name == "MERGE":
                self.servers[op[1]].merge(self.servers[op[2]])
            else:
                raise ValueError(f"Ismeretlen művelet: {name}")
            dt = (time.perf_counter() - t0) * 1000.0
            if dt > max_op_ms:
                max_op_ms = dt
        total_links = sum(s.links for s in self.servers)
        return outputs, total_links, max_op_ms


# =============================================================================
# C5. KÖZLEKEDÉSI ÉS INFRASTRUKTÚRA-HÁLÓZAT TERVEZÉSE (Kruskal, Prim, Dijkstra)
# =============================================================================

Edge = Tuple[int, int, float]  # (u, v, weight)


def build_adj_list(n: int, edges: Sequence[Edge]) -> List[List[Tuple[int, float]]]:
    adj: List[List[Tuple[int, float]]] = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def mst_kruskal(n: int, edges: Sequence[Edge]) -> Tuple[float, List[Edge]]:
    """Kruskal-algoritmus minimális feszítőfára Union-Finddal."""
    uf = UFWeightedPathCompression(n)
    mst_edges: List[Edge] = []
    total_cost = 0.0

    # [ZH-KRITIKUS] Élek rendezése súly szerint növekvőbe; csak kört nem alkotó élt veszünk fel
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if uf.connect(u, v):
            mst_edges.append((u, v, w))
            total_cost += w
            if len(mst_edges) == n - 1:
                break
    return total_cost, mst_edges


def mst_prim(n: int, adj: Sequence[Sequence[Tuple[int, float]]]) -> Tuple[float, List[Edge]]:
    """Prim-algoritmus minimális feszítőfára bináris min-kupaccal."""
    in_mst = [False] * n
    mst_edges: List[Edge] = []
    total_cost = 0.0
    # (súly, honnan, hova)
    pq: List[Tuple[float, int, int]] = [(0.0, -1, 0)]

    while pq and len(mst_edges) < n - 1:
        w, parent, u = heapq.heappop(pq)
        # [ZH-KRITIKUS] Ha u már a fában van, elavult él -> kihagyjuk!
        if in_mst[u]:
            continue
        in_mst[u] = True
        if parent != -1:
            mst_edges.append((parent, u, w))
            total_cost += w
        for v, ew in adj[u]:
            if not in_mst[v]:
                heapq.heappush(pq, (ew, u, v))

    return total_cost, mst_edges


def dijkstra_single_source(n: int, adj: Sequence[Sequence[Tuple[int, float]]], start: int) -> List[float]:
    dist = [math.inf] * n
    dist[start] = 0.0
    pq: List[Tuple[float, int]] = [(0.0, start)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def all_pairs_stats(n: int, adj: Sequence[Sequence[Tuple[int, float]]]) -> Tuple[List[List[float]], float, float]:
    """Összes településpár legrövidebb távolsága, átlagos és maximális távolság."""
    dists = [dijkstra_single_source(n, adj, u) for u in range(n)]
    pair_sum = 0.0
    pair_cnt = 0
    max_d = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            d = dists[i][j]
            pair_sum += d
            pair_cnt += 1
            if d > max_d:
                max_d = d
    return dists, (pair_sum / pair_cnt if pair_cnt else 0.0), max_d


def best_extra_edge_exact(
    n: int, mst_edges: Sequence[Edge], candidate_edges: Sequence[Edge]
) -> Optional[Tuple[Edge, float, float]]:
    """
    Egzakt keresés: minden feszítőfán kívüli élre kiszámítja, mennyivel csökkenti
    a településpárok közötti átlagos legrövidebb távolságot.
    Visszatér: (legjobb_el, uj_atlag_tavolsag, javulas) vagy None, ha nincs jelölt él.
    """
    if not candidate_edges:
        return None
    base_adj = build_adj_list(n, mst_edges)
    _, base_avg, _ = all_pairs_stats(n, base_adj)

    best_edge: Optional[Edge] = None
    best_avg = base_avg
    for e in candidate_edges:
        adj = build_adj_list(n, list(mst_edges) + [e])
        _, avg_d, _ = all_pairs_stats(n, adj)
        # [ZH-KRITIKUS] A legnagyobb átlagos távolságcsökkenést adó új élt tartjuk meg
        if avg_d < best_avg:
            best_avg = avg_d
            best_edge = e

    if best_edge is None:
        return candidate_edges[0], base_avg, 0.0
    return best_edge, best_avg, base_avg - best_avg


def best_extra_edge_heuristic(
    n: int, mst_edges: Sequence[Edge], candidate_edges: Sequence[Edge], top_k: int = 10
) -> Optional[Tuple[Edge, float, float]]:
    """
    Gyorsabb heurisztika nagy gráfokra:
    Előszűri a jelölt éleket a közvetlen rövidítés (tree_dist[u][v] - w) alapján,
    majd csak a top_k legígéretesebb élen számolja ki a pontos átlagos távolságot.
    """
    if not candidate_edges:
        return None
    base_adj = build_adj_list(n, mst_edges)
    tree_dists, base_avg, _ = all_pairs_stats(n, base_adj)

    # [ZH-KRITIKUS] Heurisztikus pontszám: mennyit rövidít az új él a két végpontja között a fában
    ranked = sorted(
        candidate_edges,
        key=lambda e: tree_dists[e[0]][e[1]] - e[2],
        reverse=True,
    )[:top_k]

    best_edge = ranked[0]
    best_avg = base_avg
    for e in ranked:
        u, v, w = e
        # Gyors O(n^2) frissítés a fában mért távolságokból egyetlen új (u,v,w) él hozzáadásakor!
        # [ZH-KRITIKUS] 1 új él hozzáadásakor bármely (i, j) pár új távolsága:
        # min(d(i,j), d(i,u) + w + d(v,j), d(i,v) + w + d(u,j))  --> nincs szükség n Dijkstrára!
        pair_sum = 0.0
        pair_cnt = 0
        for i in range(n):
            di_u = tree_dists[i][u]
            di_v = tree_dists[i][v]
            row_i = tree_dists[i]
            for j in range(i + 1, n):
                d_new = min(row_i[j], di_u + w + tree_dists[v][j], di_v + w + tree_dists[u][j])
                pair_sum += d_new
                pair_cnt += 1
        avg_d = pair_sum / pair_cnt
        if avg_d < best_avg:
            best_avg = avg_d
            best_edge = e

    return best_edge, best_avg, base_avg - best_avg


# =============================================================================
# MINIMALISTA MÉRÉSI SEGÉDFÜGGVÉNYEK ÉS TESZTKERET (assert-ekkel)
# =============================================================================

def run_tests_and_benchmarks() -> None:
    rng = random.Random(42)

    # --- C1 tesztek (beleértve üres, 1-bájtos, és valódi bináris fájl tesztet) ---
    print("=== C1: Huffman-kódolás (valódi bináris tömörítés) ===")
    c1_samples = [
        ("üres", b""),
        ("1 bájt", b"A" * 50),
        ("magyar szöveg", "Árvíztűrő tükörfúrógép! Algoritmusok és adatszerkezetek ZH felkészülés. " * 20),
        ("ismétlődő", b"AAAABBBCCD" * 100),
    ]
    for label, sample in c1_samples:
        raw = sample.encode("utf-8") if isinstance(sample, str) else sample
        comp, metrics = huffman_compress_bytes(raw)
        dec = huffman_decompress_bytes(comp)
        assert dec == raw, f"C1 hiba: {label}"
        print(f"  {label:14s} | eredeti={len(raw):4d} B | tömör={len(comp):4d} B | avg_bit={metrics['avg_code_len']:.2f} | arány={metrics['total_ratio']:.2f}")

    # Valódi fájlművelet teszt ideiglenes könyvtárban
    with tempfile.TemporaryDirectory() as tmpdir:
        src = os.path.join(tmpdir, "in.txt")
        arc = os.path.join(tmpdir, "out.huff")
        dst = os.path.join(tmpdir, "restored.txt")
        with open(src, "wb") as f:
            f.write(("Hello Huffman! " * 100).encode("utf-8"))
        huffman_compress_file(src, arc)
        huffman_decompress_file(arc, dst)
        assert open(src, "rb").read() == open(dst, "rb").read()

    # --- C2 tesztek ---
    print("\n=== C2: Konferenciaprogram összeállítása ===")
    pdf_talks = [
        Talk("A", parse_time_to_min("9:00"), parse_time_to_min("10:30"), 5),
        Talk("B", parse_time_to_min("9:30"), parse_time_to_min("11:00"), 8),
        Talk("C", parse_time_to_min("10:30"), parse_time_to_min("12:00"), 4),
        Talk("D", parse_time_to_min("11:30"), parse_time_to_min("13:00"), 9),
        Talk("E", parse_time_to_min("12:00"), parse_time_to_min("13:30"), 6),
        Talk("F", parse_time_to_min("13:30"), parse_time_to_min("14:30"), 7),
    ]
    dp_score, dp_prog, dp_ways = schedule_weighted_dp(pdf_talks, min_break=0)
    ef_score, ef_prog = schedule_greedy_earliest_finish(pdf_talks, min_break=0)
    ms_score, _ = schedule_greedy_max_score(pdf_talks, min_break=0)
    dn_score, _ = schedule_greedy_density(pdf_talks, min_break=0)
    assert dp_score == 24 and [t.name for t in dp_prog] == ["B", "D", "F"]
    dp_score_10, dp_prog_10, dp_ways_10 = schedule_weighted_dp(pdf_talks, min_break=10)
    print(f"  0 perc szünet  | DP={dp_score} ({[t.name for t in dp_prog]}, db={dp_ways}) | EF={ef_score} (db={len(ef_prog)}) | MaxScore={ms_score} | Density={dn_score}")
    print(f"  10 perc szünet | DP={dp_score_10} ({[t.name for t in dp_prog_10]}, db={dp_ways_10})")

    # --- C3 tesztek ---
    print("\n=== C3: Folyamatosan bővülő kommunikációs hálózat (Union-Find) ===")
    n_net = 200
    cmds = []
    for _ in range(400):
        a, b = rng.randrange(n_net), rng.randrange(n_net)
        cmds.append(("CONNECT", a, b))
        if rng.random() < 0.25:
            cmds.append(("CONNECTED", rng.randrange(n_net), rng.randrange(n_net)))
        if rng.random() < 0.1:
            cmds.append(("SIZE", rng.randrange(n_net)))
    cmds.append(("COMPONENTS",))
    cmds.append(("LARGEST",))

    ref_out = None
    for cls in (UFQuickFind, UFQuickUnion, UFWeighted, UFWeightedPathCompression):
        t0 = time.perf_counter()
        out, full_step, f_steps, max_h = simulate_network(n_net, cmds, cls)
        ms = (time.perf_counter() - t0) * 1000.0
        if ref_out is None:
            ref_out = (out, full_step)
        else:
            assert (out, full_step) == ref_out, f"C3 eltérés: {cls.__name__}"
        print(f"  {cls.__name__:26s} | find_steps={f_steps:5d} | max_h={max_h:2d} | full_step={full_step} | {ms:5.2f} ms")

    # --- C4 tesztek ---
    print("\n=== C4: Elosztott feladatütemező (Bináris, Binomiális, Halasztott kupac) ===")
    num_srv = 5
    ops: List[Tuple] = []
    # Érvényes műveletsorozat generálása: szerverenként nyilvántartjuk az aktív (id -> prio) feladatokat
    active: List[Dict[int, int]] = [{} for _ in range(num_srv)]
    next_tid = 1
    for _ in range(400):
        r = rng.random()
        s = rng.randrange(num_srv)
        if r < 0.50:
            p = rng.randint(10, 500)
            ops.append(("INSERT", s, next_tid, p))
            active[s][next_tid] = p
            next_tid += 1
        elif r < 0.75:
            ops.append(("EXTRACT_MIN", s))
            if active[s]:
                best_tid = min(active[s], key=lambda k: (active[s][k], k))
                del active[s][best_tid]
        elif r < 0.90:
            if active[s]:
                tid = rng.choice(list(active[s].keys()))
                new_p = active[s][tid] - rng.randint(1, 20)
                ops.append(("DECREASE_KEY", s, tid, new_p))
                active[s][tid] = new_p
        else:
            s2 = (s + rng.randint(1, num_srv - 1)) % num_srv
            ops.append(("MERGE", s, s2))
            active[s].update(active[s2])
            active[s2].clear()
        if rng.random() < 0.2:
            ops.append(("MIN", s))

    ref_c4 = None
    for cls in (BinaryTaskHeap, BinomialTaskHeap, LazyBinomialTaskHeap):
        sched = DistributedScheduler(num_srv, cls)
        t0 = time.perf_counter()
        out, links, max_op = sched.execute(ops)
        ms = (time.perf_counter() - t0) * 1000.0
        if ref_c4 is None:
            ref_c4 = out
        else:
            assert out == ref_c4, f"C4 eltérés: {cls.__name__}"
        print(f"  {cls.__name__:22s} | links={links:4d} | max_op={max_op:5.3f} ms | total={ms:5.2f} ms")

    # --- C5 tesztek ---
    print("\n=== C5: Közlekedési és infrastruktúra-hálózat tervezése ===")
    n_city = 16
    edge_map: Dict[Tuple[int, int], float] = {}
    # Összefüggő alaphálózat (véletlen feszítőfa) + további utak
    for v in range(1, n_city):
        u = rng.randrange(0, v)
        edge_map[(min(u, v), max(u, v))] = float(rng.randint(5, 40))
    for _ in range(30):
        u, v = rng.sample(range(n_city), 2)
        key = (min(u, v), max(u, v))
        if key not in edge_map:
            edge_map[key] = float(rng.randint(5, 50))
    all_edges: List[Edge] = [(u, v, w) for (u, v), w in edge_map.items()]
    full_adj = build_adj_list(n_city, all_edges)

    k_cost, k_mst = mst_kruskal(n_city, all_edges)
    p_cost, p_mst = mst_prim(n_city, full_adj)
    assert math.isclose(k_cost, p_cost), "C5 hiba: Kruskal és Prim összsúlya eltér!"

    mst_set = {(min(u, v), max(u, v)) for u, v, _ in k_mst}
    candidates = [e for e in all_edges if (min(e[0], e[1]), max(e[0], e[1])) not in mst_set]

    _, orig_avg, orig_max = all_pairs_stats(n_city, full_adj)
    _, mst_avg, mst_max = all_pairs_stats(n_city, build_adj_list(n_city, k_mst))

    t0 = time.perf_counter()
    ex_res = best_extra_edge_exact(n_city, k_mst, candidates)
    t1 = time.perf_counter()
    he_res = best_extra_edge_heuristic(n_city, k_mst, candidates, top_k=10)
    t2 = time.perf_counter()
    assert ex_res is not None and he_res is not None
    assert he_res[2] <= ex_res[2] + 1e-9
    print(f"  MST költség={k_cost:.1f} | eredeti avg={orig_avg:.2f} (max={orig_max:.1f}) | MST avg={mst_avg:.2f} (max={mst_max:.1f})")
    print(f"  Egzakt +1 él:     {ex_res[0]} -> javulás={ex_res[2]:.2f} ({(t1-t0)*1000:.2f} ms)")
    print(f"  Heurisztika +1 él:{he_res[0]} -> javulás={he_res[2]:.2f} ({(t2-t1)*1000:.2f} ms)")

    print("\nMinden C1–C5 teszt és assert sikeresen lefutott!")


if __name__ == "__main__":
    run_tests_and_benchmarks()
