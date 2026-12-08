# Algoritmusok ZH-felkészítő tananyag — C-blokk (C1–C5)

Ez a dokumentum a [megoldasok_C.py](file:///c:/Users/tszabi/Desktop/algo/megoldasok_C.py) forráskódhoz tartozó, **nulla előismeretre építő** magyarázatokat, kézi levezetéseket és ZH-csapdákat tartalmazza a **C1–C5** feladatokhoz.

---

## C1. Szöveges állományok tömörítése (Huffman-kódolás)

### 1. Mi a probléma lényege? (Konyhanyelven)
Számítógépen alapból minden karakter (bájt) pontosan **8 bit** helyet foglal — a ritka `Q` betű ugyanannyit, mint a leggyakoribb `E` vagy szóköz. **Huffman ötlete** olyan, mint a Morse-kód: a gyakori karaktereknek **nagyon rövid** (1–3 bites), a ritkáknak hosszabb bit-kódot adunk úgy, hogy egyetlen kódszó se legyen egy másik eleje (**prefix-mentes kód**), így elválasztójel nélkül is egyértelműen visszafejthető a valódi bináris állomány.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Szöveg: `"AAAABBBCCD"` → gyakoriságok: `A: 4, B: 3, C: 2, D: 1`.
1. **Min-kupac indulás:** `[(1, D), (2, C), (3, B), (4, A)]`.
2. **1. összevonás:** kivesszük a két legkisebbet (`D:1` és `C:2`) → új belső csúcs `CD:3` (bal `D`, jobb `C`). Kupac: `[(3, B), (3, CD), (4, A)]`.
3. **2. összevonás:** kivesszük `B:3` és `CD:3` → új csúcs `BCD:6`. Kupac: `[(4, A), (6, BCD)]`.
4. **3. összevonás:** kivesszük `A:4` és `BCD:6` → gyökér `ABCD:10`.
5. **Kódszavak (balra `0`, jobbra `1`):**
   - `A` → `0` (1 bit!)
   - `B` → `10` (2 bit)
   - `D` → `110` (3 bit)
   - `C` → `111` (3 bit)
6. **Kódolás:** `"AAAABBBCCD"` → `0 0 0 0 10 10 10 111 111 110` (19 bit).
7. **Bit-pótlás (padding):** 19 nem osztható 8-cal → jobbról `5` darab `0` bitet teszünk hozzá (`24` bit = **3 bájt**), és a fejlécbe elmentjük `padding = 5`-öt!

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
```python
# 1. Huffman-fa építése: mindig a 2 legkisebb gyakoriságú fát vonjuk össze
while len(heap) > 1:
    f1, _, n1 = heapq.heappop(heap)
    f2, _, n2 = heapq.heappop(heap)
    merged = _HuffNode(freq=f1 + f2, left=n1, right=n2)
    heapq.heappush(heap, (merged.freq, uid, merged))
    uid += 1

# 2. Valódi bájtokká csomagolás + padding
padding = (8 - (len(bitstream) % 8)) % 8
bitstream_padded = bitstream + ("0" * padding)
payload = bytearray(int(bitstream_padded[i:i+8], 2) for i in range(0, len(bitstream_padded), 8))

# 3. Dekódolásnál a padding bitek levágása:
total_valid_bits = len(payload) * 8 - padding
```

### 4. Tipikus hibák és ZH-csapdák
- **Egyetlen különböző bájt peremesete (pl. `"AAAAA"`):** A fának csak 1 gyökere van (nincs bal/jobb gyereke), ezért a rekurzív bejárás üres sztringet (`""`) adna kódszónak! Ilyenkor **kötelező** külön kezelni: `codes[root.symbol] = "0"`, dekódoláskor pedig `bytes([root.symbol]) * orig_len`.
- **Üres fájl (`b""`):** A `heap[0]` `IndexError`-t dobna, ha nem kezeled külön az `orig_len == 0` esetet!
- **Szöveges `"010110"` fájl mentése bináris helyett:** Az 8× nagyobb lenne az eredetinél! Mindig 8 bites csoportokat csomagolj `bytearray`-be.
- **Mikor lesz nagyobb a tömörített fájl az eredetinél?** Nagyon rövid fájloknál vagy egyenletes véletlen (nagy entrópiájú) bájtoknál, mert a **fejléc (gyakoriságtábla)** nagyobb többletet ad, mint amennyit a kódolás megspórol.
- **`heapq` összehasonlítási hiba azonos gyakoriságnál:** Ha `(freq, node)` párt teszel a kupacba, azonos `freq`-nél Python megpróbálja a két `_HuffNode`-ot összehasonlítani (`TypeError`) — ezért kell a középső `uid` tie-breaker!

### 5. Idő- és tárbonyolultság ($N$ bájt, $|\Sigma| \le 256$ különböző szimbólum)
- **Faépítés:** $\mathcal{O}(|\Sigma| \log |\Sigma|)$ (konstans, mivel $|\Sigma| \le 256$).
- **Kódolás és dekódolás:** $\mathcal{O}(N)$ (lineáris a fájl méretében).
- **Tár:** $\mathcal{O}(N)$ (vagy blokkos olvasással $\mathcal{O}(|\Sigma|)$).

---

## C2. Konferenciaprogram összeállítása (Intervallumütemezés + súlyozott DP)

### 1. Mi a probléma lényege? (Konyhanyelven)
Egy konferencián párhuzamosan mennek az előadások, te egyszerre csak egyen ülhetsz.
- Ha a cél a **legtöbb előadás** (darabszám): a **legkorábban befejeződő** mohó stratégia mindig optimális!
- Ha viszont minden előadásnak van egy **érdeklődési pontszáma**, a mohó már elbukhat (egy rövid, 1 pontos előadás kiszoríthat egy kicsit hosszabb, 100 pontosat). Ilyenkor **súlyozott intervallumütemezés (DP)** kell — ráadásul meg kell számolnunk azt is, hány különböző program adja ugyanazt a maximális pontszámot, és kezelnünk kell a 10 perces szünetet is!

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
A feladat példája (befejezés szerint már rendezve):
`A (9:00–10:30, 5)`, `B (9:30–11:00, 8)`, `C (10:30–12:00, 4)`, `D (11:30–13:00, 9)`, `E (12:00–13:30, 6)`, `F (13:30–14:30, 7)`.

1. **Utolsó nem ütköző előadás (`p[i]`, `min_break = 0`):**
   - `A (9:00)` → `p = -1`
   - `B (9:30)` → `p = -1`
   - `C (10:30)` → `A` vége 10:30 $\le$ 10:30 → `p = 0 (A)`
   - `D (11:30)` → `B` vége 11:00 $\le$ 11:30 → `p = 1 (B)`
   - `E (12:00)` → `C` vége 12:00 $\le$ 12:00 → `p = 2 (C)`
   - `F (13:30)` → `E` vége 13:30 $\le$ 13:30 → `p = 4 (E)`
2. **DP tábla (`dp[i]` = max pont, `ways[i]` = hány program éri el):**
   - `i=0`: `dp=0, ways=1`
   - `i=1 (A, 5)`: `max(skip=0, take=5+0=5) = 5` (`ways=1`)
   - `i=2 (B, 8)`: `max(skip=5, take=8+0=8) = 8` (`ways=1`)
   - `i=3 (C, 4, prev=A)`: `max(skip=8, take=4+dp[1]=9) = 9` (`ways=1`: `A, C`)
   - `i=4 (D, 9, prev=B)`: `max(skip=9, take=9+dp[2]=17) = 17` (`ways=1`: `B, D`)
   - `i=5 (E, 6, prev=C)`: `max(skip=17, take=6+dp[3]=15) = 17` (`ways=1`: `B, D`)
   - `i=6 (F, 7, prev=E)`: `max(skip=17, take=7+dp[5]=24) = 24` (`ways=1`: **`B, D, F`**)
- **Eredmény:** max pont = **`24`**, program = **`[B, D, F]`**, optimális programok száma = **`1`**.

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
```python
ordered = sorted(talks, key=lambda t: (t.end, t.start))
ends = [t.end for t in ordered]

# Bináris keresés: utolsó előadás, aminek end <= t.start - min_break
p[i] = bisect.bisect_right(ends, t.start - min_break, 0, i) - 1

# DP + optimális megoldások számának nyilvántartása:
if take_val > skip_val:
    dp[i], ways[i] = take_val, take_ways
elif skip_val > take_val:
    dp[i], ways[i] = skip_val, ways[i - 1]
else:
    dp[i], ways[i] = skip_val, ways[i - 1] + take_ways  # mindkét irány optimális!
```

### 4. Tipikus hibák és ZH-csapdák
- **Kezdési idő szerinti rendezés befejezési idő helyett:** A súlyozott DP és a darabszám-mohó is **befejezési idő szerint** kell rendezzen!
- **`bisect_left` vs `bisect_right` a `p[i]` keresésénél:** Mivel `end + min_break <= start` (egyenlőség megengedett!), a **`bisect_right(..., t.start - min_break) - 1`** a helyes! A `bisect_left` kizárná a pontosan `start`-kor végződő előadásokat!
- **A `ways[i]` összeadása egyenlőségnél:** Ha `take_val == skip_val`, akkor a kihagyós és a felvevős programok mind különbözőek (hiszen az egyikben benne van `ordered[i-1]`, a másikban nincs), ezért a darabszámuk **összeadódik**!
- **10 perces szünet beépítése:** Elég mindenhol az `end + min_break <= start` feltételt használni (a bináris keresésnél `t.start - min_break`).

### 5. Idő- és tárbonyolultság ($n$ előadás)
| Megközelítés | Időbonyolultság | Tár | Optimális? |
| :--- | :--- | :--- | :--- |
| Mohó (legkorábbi befejezés) | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ | Csak **darabszámra** (pontszámra nem!) |
| Mohó (pontszám / sűrűség) | $\mathcal{O}(n \log n + n^2)$ (ütközésvizsgálattal) | $\mathcal{O}(n)$ | Nem |
| **Súlyozott intervallum DP** | $\mathcal{O}(n \log n)$ (rendezés + $n$ bináris keresés) | $\mathcal{O}(n)$ | **Igen, mindig optimális!** |

---

## C3. Folyamatosan bővülő kommunikációs hálózat (Union–Find 4 változata)

### 1. Mi a probléma lényege? (Konyhanyelven)
$n$ számítógép közé folyamatosan húzunk új kábeleket (`CONNECT a b`), és közben villámgyorsan válaszolni kell: *„Eléri-e A gép B gépet?”*, *„Mekkora A hálózata?”*, *„Hány különálló hálózat van?”*. A **Union–Find (diszjunkt halmazok)** adatszerkezet minden hálózatot egy fával ábrázol, ahol a fa gyökere a hálózat „főnöke”.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Legyen $n = 4$ gép (`0, 1, 2, 3`), induláskor `parent = [0, 1, 2, 3]`, `sz = [1, 1, 1, 1]`, `components = 4`, `largest = 1`.
1. `CONNECT 0 1`: `sz[0] == sz[1]` → `1` gyökere lesz `0`. `parent = [0, 0, 2, 3]`, `sz[0] = 2`, `components = 3`, `largest = 2`.
2. `CONNECT 2 3`: `3` gyökere lesz `2`. `parent = [0, 0, 2, 2]`, `sz[2] = 2`, `components = 2`, `largest = 2`.
3. `CONNECT 0 1` (**ismételt él!**): `find(0) == 0 == find(1)` → **nem csinálunk semmit!** (`components` marad 2!).
4. `CONNECT 1 3`: `find(1) = 0`, `find(3) = 2`. `sz[0] == sz[2]` → `2`-t `0` alá akasztjuk. `parent = [0, 0, 0, 2]`, `sz[0] = 4`, `components = 1` → **itt válik először teljesen összefüggővé (`step = 4`)!**
5. Következő `find(3)` **útösszenyomással**: `3 → 2 → 0` (gyökér `0`), majd visszafelé átállítja `parent[3] = 0`, így a fa ellaposodik!

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
```python
def find(self, x: int) -> int:
    root = x
    while self.parent[root] != root:
        root = self.parent[root]
    # Útösszenyomás (Path Compression): minden érintett csúcs közvetlenül a gyökérre mutat
    while self.parent[x] != root:
        nxt = self.parent[x]
        self.parent[x] = root
        x = nxt
    return root

def connect(self, a: int, b: int) -> bool:
    ra, rb = self.find(a), self.find(b)
    if ra == rb:
        return False  # ismételt kapcsolat -> ne csökkentsd a components-et!
    # Méret szerinti egyesítés (Union by Size): kisebbet a nagyobb alá!
    if self.sz[ra] < self.sz[rb]:
        ra, rb = rb, ra
    self.parent[rb] = ra
    self.sz[ra] += self.sz[rb]
    self.components -= 1
    self.largest = max(self.largest, self.sz[ra])
    return True
```

### 4. Tipikus hibák és ZH-csapdák
- **Ismételt él (`ra == rb`) lekezelésének elmulasztása:** Ha `ra == rb` esetén is csökkented a `components`-et vagy összeadod a `sz[ra] += sz[rb]`-t, megduplázódik a méret és 0 alá megy a komponensszám!
- **Csak `parent[b] = a` írása `parent[rb] = ra` helyett:** Mindig a **gyökereket** (`ra`, `rb`) szabad összekötni, különben kettészakítod a fát!
- **Rekurzív `find` Pythonban nagy láncnál:** Egyszerű szülőmutatós (Quick-Union) változatnál kialakulhat 10 000 mély lánc, amin a rekurzív `find` `RecursionError`-t dob — iteratív `while` ciklussal sosem száll el!
- **$n = 1$ peremeset:** 1 gép már a 0. lépésben teljesen összefüggő!

### 5. Idő- és tárbonyolultság ($m$ művelet, $n$ csúcs)
| Változat | `FIND` | `CONNECT` (Union) | Max famagasság | Megjegyzés |
| :--- | :--- | :--- | :--- | :--- |
| Tömbös (Quick-Find) | $\mathcal{O}(1)$ | $\mathcal{O}(n)$ | $1$ | Sok `CONNECT`-nél lassú ($\mathcal{O}(m \cdot n)$) |
| Egyszerű szülőmutatós | $\mathcal{O}(n)$ | $\mathcal{O}(n)$ | $n - 1$ | Elkorcsosulhat lánccá |
| Méret szerinti egyesítés | $\mathcal{O}(\log n)$ | $\mathcal{O}(\log n)$ | $\le \lfloor \log_2 n \rfloor$ | Már nagyon gyors |
| **Méret + útösszenyomás** | $\mathcal{O}(\alpha(n)) \approx \mathcal{O}(1)$ | $\mathcal{O}(\alpha(n)) \approx \mathcal{O}(1)$ | gyakorlatban 1–2 | **Optimális** ($\alpha$ az inverz Ackermann-fgv., $\le 4$) |

---

## C4. Elosztott feladatütemező rendszer (Bináris, Binomiális és Halasztott kupac)

### 1. Mi a probléma lényege? (Konyhanyelven)
Több szervernek saját sürgősségi feladatsora van. Új feladatokat veszünk fel (`INSERT`), kivesszük a legsürgősebbet (`EXTRACT_MIN`), előrébb sorolunk egy feladatot (`DECREASE_KEY`), és **két szerver teljes sorát egybeolvasztjuk (`MERGE`)**. A sima bináris kupacnál a `MERGE` lassú (újra kell építeni az egészet), ezért találta ki a számítástudomány a **binomiális kupacot** (ahol a `MERGE` olyan, mint két bináris szám összeadása!) és a **halasztott (lazy) binomiális kupacot** (ahol a `MERGE` és `INSERT` $\mathcal{O}(1)$!).

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Hogyan egyesít két **binomiális kupacot** a `_union_heads`?
- Tegyük fel, `s1`-ben 3 elem van ($3 = 11_2 \implies$ egy $B_0$ és egy $B_1$ fa).
- `s2`-ben 2 elem van ($2 = 10_2 \implies$ egy $B_1$ fa).
- Összeadás binárisan: $11_2 + 10_2 = 101_2$ (5 elem = egy $B_0$ és egy $B_2$ fa):
  1. Összefésüljük a gyökérlistát fokszám szerint: `[B_0, B_1, B_1]`.
  2. A két `B_1` fát **összekapcsoljuk (`_link_trees`)**: a nagyobb gyökerű fa lesz a kisebb gyökerű első gyereke → létrejön egy `B_2` fa!
  3. Végeredmény: `[B_0, B_2]`.
- **Halasztott (Lazy) kupacnál:** A `MERGE` csak egymás mellé dobja a gyökereket: `[B_0, B_1, B_1]` ($\mathcal{O}(1)$!), és csak a következő `EXTRACT_MIN` hívja meg a `_consolidate()`-et, ami vödrözéssel összevonja az azonos fokszámú fákat!

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
1. **Két binomiális fa összekapcsolása:**
```python
def _link_trees(self, child_root, parent_root):
    child_root.parent = parent_root
    child_root.sibling = parent_root.child
    parent_root.child = child_root
    parent_root.degree += 1
```
2. **Gyereklista megfordítása `EXTRACT_MIN`-nél (klasszikus binomiális kupac):**
```python
rev_children = None
ch = min_node.child
while ch is not None:
    nxt = ch.sibling
    ch.parent = None          # már gyökér lesz!
    ch.sibling = rev_children # megfordítás: csökkenőből növekvő fokszámú lista!
    rev_children = ch
    ch = nxt
self.head = self._union_heads(self.head, rev_children)
```
3. **`DECREASE_KEY` felfelé buborékoltatásnál a `nodes` szótár frissítése:**
```python
cur.priority, par.priority = par.priority, cur.priority
cur.task_id, par.task_id = par.task_id, cur.task_id
self.nodes[cur.task_id] = cur   # KÖTELEZŐ frissíteni, különben a későbbi decrease_key rossz csúcsot talál!
self.nodes[par.task_id] = par
```

### 4. Tipikus hibák és ZH-csapdák
- **Azonos prioritás kezelése:** A feladat előírja, hogy egyenlő kulcs esetén az **egyedi `id`** dönt! Ezért minden összehasonlításnál a `(priority, task_id)` párt kell hasonlítani!
- **`MERGE(s1, s2)` után `s2` kiürítése:** Ne felejtsd el törölni `s2` gyökereit, `nodes` szótárát és `min_node`-ját!
- **`DECREASE_KEY` után `min_node` frissítése a halasztott kupacban:** Ha a csökkentett elem felért a gyökérbe és kisebb lett a jelenlegi `min_node`-nál, frissíteni kell `self.min_node`-ot!
- **Gyereklista megfordításának elmulasztása:** A binomiális fában a gyerekek fokszáma **csökkenő** sorrendben van (`k-1, k-2, ..., 0`), a gyökérlistában viszont **növekvő** kell (`0, 1, ..., k-1`)!

### 5. Idő- és tárbonyolultság ($n$ feladat)
| Művelet | Bináris kupac | Klasszikus binomiális | Halasztott (Lazy) binomiális |
| :--- | :--- | :--- | :--- |
| `INSERT` | $\mathcal{O}(\log n)$ | $\mathcal{O}(\log n)$ (amortizált $\mathcal{O}(1)$) | **$\mathcal{O}(1)$** |
| `MIN` | $\mathcal{O}(1)$ | $\mathcal{O}(\log n)$ | **$\mathcal{O}(1)$** |
| `EXTRACT_MIN` | $\mathcal{O}(\log n)$ | $\mathcal{O}(\log n)$ | $\mathcal{O}(\log n)$ amortizált (legrosszabb $\mathcal{O}(n)$) |
| `DECREASE_KEY` | $\mathcal{O}(\log n)$ | $\mathcal{O}(\log n)$ | $\mathcal{O}(\log n)$ |
| `MERGE` | $\mathcal{O}(n_1 + n_2)$ | **$\mathcal{O}(\log n)$** | **$\mathcal{O}(1)$** |

---

## C5. Közlekedési és infrastruktúra-hálózat tervezése (Kruskal, Prim, Dijkstra + 1 új él)

### 1. Mi a probléma lényege? (Konyhanyelven)
$n$ várost akarunk a lehető **legolcsóbban** összekötni utakkal — ez a **minimális feszítőfa (MST)**, amit Kruskal és Prim algoritmusával találunk meg. Viszont egy fában nincs kerülőút, ezért két közeli város között is hatalmasat kell kerülni! Ezért megvizsgáljuk (Dijkstrával) a városok közötti átlagos utazási távolságot, és megkeressük azt az **egyetlen plusz utat**, amelynek megépítése a legnagyobb mértékben csökkenti az átlagos távolságot.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
4 város (`0, 1, 2, 3`) egy négyzetben, élek: `0-1 (10)`, `1-2 (10)`, `2-3 (10)`, `3-0 (15)`.
1. **Kruskal (élek rendezve: `10, 10, 10, 15`):**
   - Felveszi `0-1 (10)`, `1-2 (10)`, `2-3 (10)`. Összköltség = **`30`**, megvan a $4 - 1 = 3$ él!
   - `3-0 (15)` már kört zárna (`find(3) == find(0)`), kimarad.
2. **Prim (`0`-ból indulva):**
   - `0`-ból legolcsóbb: `0-1 (10)` → `1`-ből `1-2 (10)` → `2`-ből `2-3 (10)`. Összköltség = **`30`** (egyezik Kruskallal!).
3. **Átlagos távolság az MST-ben (lánc: `0–1–2–3`):**
   - Párok: `(0,1)=10, (0,2)=20, (0,3)=30, (1,2)=10, (1,3)=20, (2,3)=10`. Átlag: `100 / 6 = 16.67`.
4. **+1 él (`3-0`, súly `15`) hozzáadása:**
   - `d(0,3)` `30`-ról `15`-re csökken! Új átlag: `85 / 6 = 14.17` (**javulás: `2.50`**).
   - **Gyors frissítési képlet 1 új `(u, v, w)` élnél:** bármely `(i, j)` párra az új távolság egyszerűen `min(d(i, j), d(i, u) + w + d(v, j), d(i, v) + w + d(u, j))` — nem kell $n$-szer újrafuttatni Dijkstrát!

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
1. **Kruskal Union-Finddal:**
```python
for u, v, w in sorted(edges, key=lambda e: e[2]):
    if uf.connect(u, v):  # csak ha nem alkot kört!
        mst_edges.append((u, v, w))
        total_cost += w
        if len(mst_edges) == n - 1:
            break
```
2. **Prim elavult él eldobása:**
```python
w, parent, u = heapq.heappop(pq)
if in_mst[u]:
    continue
in_mst[u] = True
```
3. **1 új él pontos hatása $\mathcal{O}(n^2)$-ben (és a heurisztikus rangsorolás):**
```python
# Heurisztikus előszűrés: melyik él rövidít legtöbbet a két végpontja között a fában?
ranked = sorted(candidate_edges, key=lambda e: tree_dists[e[0]][e[1]] - e[2], reverse=True)[:top_k]

# Pontos új távolság bármely (i, j) párra (u, v, w) hozzáadása után:
d_new = min(tree_dists[i][j], tree_dists[i][u] + w + tree_dists[v][j], tree_dists[i][v] + w + tree_dists[u][j])
```

### 4. Tipikus hibák és ZH-csapdák
- **Kruskal vs. Prim eltérő fák, de AZONOS összsúly:** Egyenlő élsúlyoknál Kruskal és Prim különböző feszítőfát találhat, ezért az **összsúly egyezését** (`math.isclose`) ellenőrizd, ne az éllisták azonosságát!
- **Nincs feszítőfán kívüli él (a bemeneti gráf már maga is fa):** `candidate_edges` üres — ezt külön le kell kezelni (`None` visszatérés és jelzés)!
- **Irányítatlan élek kétirányú hozzáadása:** A szomszédsági listában mindkét irányba (`adj[u].append((v, w))` és `adj[v].append((u, w))`) fel kell venni az élt, és a jelölt élek szűrésénél a `(min(u, v), max(u, v))` kanonikus párt használd!
- **Primnél a kezdőcsúcs `(0.0, -1, 0)` élének beleszámítása az `mst_edges`-be:** Csak `if parent != -1:` esetén vedd fel az élt!

### 5. Idő- és tárbonyolultság ($V$ csúcs, $E$ él)
| Lépés / Algoritmus | Időbonyolultság | Tárbonyolultság |
| :--- | :--- | :--- |
| Kruskal (Union-Finddal) | $\mathcal{O}(E \log E)$ | $\mathcal{O}(V + E)$ |
| Prim (bináris kupaccal) | $\mathcal{O}((V + E) \log V)$ | $\mathcal{O}(V + E)$ |
| Összes pár távolsága ($V \times$ Dijkstra) | $\mathcal{O}(V (V + E) \log V)$ | $\mathcal{O}(V^2)$ |
| +1 él (egzakt, minden jelöltre APSP) | $\mathcal{O}(E \cdot V (V + E) \log V)$ (vagy gyors frissítéssel $\mathcal{O}(E \cdot V^2)$) | $\mathcal{O}(V^2)$ |
| **+1 él (heurisztika: top-$k$ jelölt + $\mathcal{O}(V^2)$ frissítés)** | $\mathcal{O}(E \log E + k \cdot V^2)$ | $\mathcal{O}(V^2)$ |
