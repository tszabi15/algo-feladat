# Algoritmusok ZH-felkészítő tananyag — B-blokk (B1–B5)

Ez a dokumentum a [megoldasok_B.py](file:///c:/Users/tszabi/Desktop/algo/megoldasok_B.py) forráskódhoz tartozó, **nulla előismeretre építő** magyarázatokat, kézi levezetéseket és ZH-csapdákat tartalmazza a **B1–B5** feladatokhoz.

---

## B1. Növekvő és zsugorodó dinamikus tömb (Amortizált elemzés)

### 1. Mi a probléma lényege? (Konyhanyelven)
Képzelj el egy könyvespolcot, aminek fix a mérete. Ha megtelik, nagyobb polcot kell venned és **minden régi könyvet át kell pakolnod**. Ha csak +1 hellyel nagyobbat veszel mindig, szinte minden könyvnél költöznöd kell; ha viszont **megduplázod** a polc méretét, akkor nagyon ritkán kell pakolni, így átlagosan (amortizáltan) egyetlen könyv elrakása csak konstans munka. Ugyanígy, ha túl üres a polc, érdemes kisebbre cserélni — de nem túl hamar!

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Nézzük meg a **thrashing (oda-vissza átméretezési csapda)** jelenséget `min_capacity = 4`, `2x` növelés mellett:
- **Rossz küszöb (`shrink_threshold = 0.5` — felére csökkenésnél zsugorít):**
  1. `size = 4, cap = 4` (tele).
  2. `append(x)`: tele van → **duplázás (`cap = 8`, 4 másolás)**, `size = 5`.
  3. `pop()`: `size = 4 <= 8 * 0.5` → **felezés (`cap = 4`, 4 másolás)**!
  4. `append(x)`: ismét tele van → **duplázás (`cap = 8`, 4 másolás)**!
  5. Minden egyes `append`-`pop` pár **teljes tömbmásolást** okoz ($\Theta(n)$ műveletenként)!
- **Jó küszöb (`shrink_threshold = 0.25` — negyedére csökkenésnél felez):**
  1. `size = 4, cap = 4` → `append` → `size = 5, cap = 8`.
  2. `pop` → `size = 4` (még > 2, **nem zsugorít!**).
  3. Csak ha `size` lemegy `2`-re (`<= 8 * 0.25`), akkor felez `cap = 4`-re, így a felezés után még mindig félig tele van, nem lesz azonnal újabb átméretezés!

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
```python
def append(self, value: int) -> None:
    if self._size == self._capacity:
        self._resize(self._next_capacity())  # constant / 1.5x / 2x
    self._data[self._size] = value
    self._size += 1

def pop(self) -> int:
    self._size -= 1
    val = self._data[self._size]
    self._data[self._size] = None
    if self._capacity > self.min_capacity and self._size <= int(self._capacity * self.shrink_threshold):
        self._resize(max(self.min_capacity, self._capacity // 2))
    return val
```
- **Miért amortizált $\mathcal{O}(1)$ a 2× / 0.25 stratégia?** Mert minden átméretezés (akár duplázás, akár felezés) után a tömb pontosan **félig van tele**, így a következő átméretezésig legalább $n/2$ darab `append` vagy `pop` műveletnek kell történnie, ami „kifizeti” a másolás költségét.

### 4. Tipikus hibák és ZH-csapdák
- **`shrink_threshold = 0.5` választása `2x` növelés mellé:** A klasszikus ZH-csapda (thrashing) — 100× több másolást okoz!
- **Állandó (+k) növelés:** $n$ beszúrásnál a másolások összege $k + 2k + 3k + \dots + n = \Theta(n^2 / k)$, tehát **nem** amortizált $\mathcal{O}(1)$, hanem $\Theta(n)$ műveletenként!
- **Törölt elem referenciájának bent hagyása:** `self._data[self._size] = None` azért jó szokás, hogy ne tartsunk fenn felesleges memóriát.
- **`min_capacity` alá zsugorítás:** Ha `cap = 1`-re vagy `0`-ra zsugorítanád, `0 * 2 = 0` végtelen hibát okozna!

### 5. Idő- és tárbonyolultság
| Stratégia | Egy `append` (legrosszabb) | Egy `append` (amortizált) | Összes másolás $n$ elemre | Memóriapazarlás |
| :--- | :--- | :--- | :--- | :--- |
| Állandó (`+k`) | $\mathcal{O}(n)$ | $\mathcal{O}(n)$ | $\Theta(n^2)$ | Nagyon kicsi ($\le k$) |
| `1.5x` növelés + `0.25` zsugor | $\mathcal{O}(n)$ | $\mathcal{O}(1)$ | $\Theta(n)$ (kb. $2n$) | Kisebb (max ~50% üres) |
| `2x` növelés + `0.25` zsugor | $\mathcal{O}(n)$ | $\mathcal{O}(1)$ | $\Theta(n)$ (kb. $n$) | Nagyobb (max 75% üres) |

---

## B2. A legjobb $k$ elem folyamatos meghatározása (Online Top-$k$)

### 1. Mi a probléma lényege? (Konyhanyelven)
Folyamatosan érkeznek egy játék pontszámai (akár milliószámra), és bármikor rá akarunk kérdezni a **Top-$k$ legmagasabb pontszámra**. Ha minden új pontszámot elteszünk és mindig újrarendezzük az egész történelmet, elfogy a memória és az idő. Ehelyett csak a **jelenlegi Top-$k$-t** tartjuk meg egy kis „VIP-klubban”, aminek az ajtajánál a **legkisebb VIP-tag** (a min-kupac gyökere!) áll őrt: aki nála kisebb, be se jöhet!

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Példa a feladatból: $k = 3$, érkező számok: `4, 7, 2, 9, 6, 12` (**min-kupaccal**):
1. Érkezik `4` (méret < 3): betesszük → kupac: `[4]` (gyökér: `4`). Top-3: `[4]`.
2. Érkezik `7` (méret < 3): betesszük → kupac: `[4, 7]` (gyökér: `4`). Top-3: `[7, 4]`.
3. Érkezik `2` (méret < 3): betesszük → kupac: `[2, 7, 4]` (gyökér: `2`). Top-3: `[7, 4, 2]`.
4. Érkezik `9` (méret == 3): `9 > gyökér (2)` → **`2`-t kidobjuk, `9`-et betesszük (`heapreplace`)** → kupac: `[4, 7, 9]` (gyökér: `4`). Top-3: `[9, 7, 4]`.
5. Érkezik `6` (méret == 3): `6 > gyökér (4)` → `4` ki, `6` be → kupac: `[6, 7, 9]` (gyökér: `6`). Top-3: `[9, 7, 6]`.
6. Érkezik `12` (méret == 3): `12 > gyökér (6)` → `6` ki, `12` be → kupac: `[7, 12, 9]` (gyökér: `7`). Top-3: `[12, 9, 7]`.

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
```python
def add(self, x: int) -> None:
    if len(self.heap) < self.k:
        heapq.heappush(self.heap, x)
    elif x > self.heap[0]:             # a gyökér a legkisebb a top-k közül!
        heapq.heapreplace(self.heap, x) # 1 lépésben pop_min + push(x)

def top_k(self) -> List[int]:
    return sorted(self.heap, reverse=True)
```
- **Miért MIN-kupac, ha a $k$ LEGAGYOBB elemet keressük?** Mert a gyökérben lévő elemet kell kidobnunk, amikor egy jobb érkezik — a Top-$k$-ból pedig a **legkisebb** esik ki először!

### 4. Tipikus hibák és ZH-csapdák
- **Max-kupac használata:** Ha max-kupacot használnál, csak a legnagyobbat látnád $\mathcal{O}(1)$-ben, a $k$-adik legnagyobbat nem tudnád gyorsan kidobni!
- **A kupac listájának közvetlen visszaadása rendezés nélkül:** `self.heap` csak kupac-rendben van (pl. `[7, 12, 9]`), nem csökkenő sorrendben! Lekérdezéskor `sorted(self.heap, reverse=True)` kell.
- **Ismétlődések kiszűrése (`set` használata):** A feladat kifejezetten kéri, hogy az ismétlődéseket is vegyük figyelembe (`[9, 9, 7]`), tehát ne használj halmazt!
- **$k = 0$ vagy kevesebb mint $k$ elem:** Kezeld, ha `k == 0`, illetve ha `len < k`.

### 5. Idő- és tárbonyolultság ($n$ érkező elem, $k$ méretű Top-$k$)
| Megoldás | Egy `add(x)` | Egy `top_k()` lekérdezés | Tárolt elemek (tár) | Mikor jobb? |
| :--- | :--- | :--- | :--- | :--- |
| Összes elem újrarendezése | $\mathcal{O}(1)$ | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ | Soha nagy folyamnál (elfogy a RAM) |
| $k$ elemű rendezett lista | $\mathcal{O}(k)$ (beszúrás/eltolás) | $\mathcal{O}(k)$ (másolás) | $\mathcal{O}(k)$ | Nagyon kicsi $k$ ($k \le 20$) vagy nagyon gyakori `top_k()` |
| **$k$ elemű min-kupac** | $\mathcal{O}(\log k)$ (sőt, elutasítás $\mathcal{O}(1)$!) | $\mathcal{O}(k \log k)$ | $\mathcal{O}(k)$ | **Nagy $n$ és nagy $k$ esetén egyértelműen a legjobb** |

---

## B3. Két dokumentum egységesítése (LCS és súlyozott törlési költség)

### 1. Mi a probléma lényege? (Konyhanyelven)
Két szövegverziód van, és csak **karakterek törlésével** (átrendezés nélkül) akarod őket teljesen azonossá tenni. Az alapfeladatban a legkevesebb törlést keressük — ez pontosan ekvivalens azzal, hogy megtaláljuk a **leghosszabb közös részsorozatot (LCS)**, amit megtartunk! A súlyozott változatban viszont például egy számjegy törlése 3× drágább, mint egy betűé, ezért közvetlenül a minimális törlési összköltséget számoljuk dinamikus programozással.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Nézzük a súlyozott esetet: `s1 = "9A"`, `s2 = "A9"`, betű törlése = `1`, számjegy törlése = `3`.
Készítsük el a `dp[i][j]` költségtáblát (`i` = `s1` hossza, `j` = `s2` hossza):

| `dp[i][j]` | `""` (`j=0`) | `"A"` (`j=1`, költség 1) | `"A9"` (`j=2`, költség 3) |
| :--- | :---: | :---: | :---: |
| **`""` (`i=0`)** | `0` | `1` (töröl `A`) | `1 + 3 = 4` (töröl `A, 9`) |
| **`"9"` (`i=1`, költség 3)** | `3` | `min(3+1, 1+3) = 4` | `dp[0][1] = 1` (egyezik `9 == 9`!) |
| **`"9A"` (`i=2`, költség 1)** | `3 + 1 = 4` | `dp[1][0] = 3` (`A == A`) | `min(dp[1][2]+1 = 2, dp[2][1]+3 = 6) = 2` |

- **Eredmény:** `dp[2][2] = 2`! A visszakövetés: `(2,2)`-ből felfelé `(1,2)`-be (töröljük `s1[1] = 'A'`, költség 1), onnan átlósan `(0,1)`-be (megtartjuk `'9'`), onnan balra `(0,0)`-ba (töröljük `s2[0] = 'A'`, költség 1).
- Közös sztring: **`"9"`**, összköltség: **`2`** (míg ha `"A"`-t tartottuk volna meg, két `'9'`-est kellett volna törölni, ami `6` lett volna!).

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
1. **Alap LCS átmenet:**
```python
if s1[i - 1] == s2[j - 1]:
    dp[i][j] = dp[i - 1][j - 1] + 1
else:
    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
```
2. **Súlyozott törlési DP peremfeltételei és átmenete:**
```python
for i in range(1, n + 1): dp[i][0] = dp[i - 1][0] + cost_fn(s1[i - 1])
for j in range(1, m + 1): dp[0][j] = dp[0][j - 1] + cost_fn(s2[j - 1])

if s1[i - 1] == s2[j - 1]:
    dp[i][j] = dp[i - 1][j - 1]
else:
    dp[i][j] = min(dp[i - 1][j] + c1, dp[i][j - 1] + c2)
```

### 4. Tipikus hibák és ZH-csapdák
- **Nulladik sor/oszlop nullán hagyása a súlyozott DP-ben:** Az LCS-nél `dp[i][0] = 0` jó, mert a közös hossz 0; de a **költség-minimalizáló** DP-nél `dp[i][0]` az első `i` karakter törlési költségének összege! Ha nullán hagyod, az egész tábla 0 marad!
- **A maradék karakterek kihagyása visszakövetéskor:** A `while i > 0 and j > 0:` ciklus után még lehet, hogy `i > 0` vagy `j > 0` — ezeket a karaktereket is bele kell tenni a `del1` / `del2` listába!
- **Törlésszám képlete LCS-ből:** Nem `n - LCS`, hanem **`(n - LCS) + (m - LCS) = n + m - 2 * LCS`**, mert mindkét sztringből törlünk!

### 5. Idő- és tárbonyolultság
- **Időbonyolultság:** $\mathcal{O}(n \cdot m)$ mind az alap, mind a súlyozott változatnál.
- **Tárbonyolultság:** $\mathcal{O}(n \cdot m)$ a teljes táblával (ez kell az egyszerű visszakövetéshez; ha csak a szám kéne, $\mathcal{O}(\min(n, m))$ is elég lenne).

---

## B4. Feladatok egyenletes elosztása (Makespan minimalizálás)

### 1. Mi a probléma lényege? (Konyhanyelven)
Van $m$ azonos pénztáros (processzor) és $n$ vásárló (feladat), akiknél tudjuk, hány percig tart a fizetés. A feladatokat nem lehet kettévágni. Úgy akarjuk beosztani őket a pénztárakhoz, hogy az **utolsóként végző pénztáros** (a maximális terhelés, ún. *makespan*) minél hamarabb végezzen.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Példa a feladatból: `m = 3` processzor, feladatok: `[8, 7, 6, 5, 4, 3, 2]` (összidő = 35, tehát elméleti alsó korlát: $\lceil 35 / 3 \rceil = 12$).
- **LPT mohó algoritmus (hosszabbak előre, mindig a legkevésbé terheltre):**
  1. `8` → P1 (`[8]`, terhelések: `8, 0, 0`)
  2. `7` → P2 (`[7]`, terhelések: `8, 7, 0`)
  3. `6` → P3 (`[6]`, terhelések: `8, 7, 6`)
  4. `5` → P3 (`[6, 5]`, terhelések: `8, 7, 11`)
  5. `4` → P2 (`[7, 4]`, terhelések: `8, 11, 11`)
  6. `3` → P1 (`[8, 3]`, terhelések: `11, 11, 11`)
  7. `2` → P1 (`[8, 3, 2]`, terhelések: **`13, 11, 11`**) → **Makespan = 13**.
- **Egzakt keresés (visszalépéssel):** Kipróbálja a finomabb párosításokat és megtalálja a **`12`-es optimumot**: `P1: [8, 4] = 12`, `P2: [7, 3, 2] = 12`, `P3: [6, 5] = 11`. Mivel $12 = \lceil 35/3 \rceil$, ennél jobb biztosan nem létezik!

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
1. **LPT mohó min-kupaccal:**
```python
order = sorted(range(len(tasks)), key=lambda i: tasks[i], reverse=True)
pq = [(0, p) for p in range(m)]
for idx in order:
    cur_load, p = heapq.heappop(pq)
    loads[p] = cur_load + tasks[idx]
    heapq.heappush(pq, (loads[p], p))
```
2. **Egzakt keresés metszése és szimmetriatörése:**
```python
seen_loads = set()
for p in range(m):
    if loads[p] in seen_loads:  # két egyformán terhelt (pl. üres) gép felcserélhető!
        continue
    seen_loads.add(loads[p])
    if loads[p] + t_val < best_makespan:
        ...
```

### 4. Tipikus hibák és ZH-csapdák
- **Szimmetriatörés bekapcsolva hagyása az optimális kiosztások megszámlálásakor!** Az optimum *megkeresésénél* óriásit gyorsít, ha kihagyod az azonos terhelésű processzorokat (`seen_loads`), de ha a feladat kéri az **összes optimális kiosztás számát a processzorokat megkülönböztetve**, akkor a számláláskor **NEM** szabad szimmetriát törni (különben pl. $m!$-szor kevesebbet kapsz)!
- **Alsó korlát elfelejtése:** `lower_bound = max(max(tasks), math.ceil(sum(tasks) / m))`. Ha az LPT már eléri ezt, meg sem kell hívni a keresést!
- **Minőségmutató iránya minimalizálásnál:** Mivel itt **minimalizálunk**, a PDF képlete alapján $Q = \text{OPT} / H$ (nem $H / \text{OPT}$!), hogy $Q \le 1$ legyen és $Q = 1$ jelentse az optimumot!

### 5. Idő- és tárbonyolultság
| Módszer | Időbonyolultság | Minőségi garancia | Mikor jó? |
| :--- | :--- | :--- | :--- |
| Beérkezési mohó (List) | $\mathcal{O}(n \log m)$ | $\le (2 - 1/m) \cdot \text{OPT}$ | Online érkezéskor, ha nem ismerjük előre a feladatokat |
| Hosszabbak előre (LPT) | $\mathcal{O}(n \log n + n \log m)$ | $\le \left(\frac{4}{3} - \frac{1}{3m}\right) \cdot \text{OPT}$ | **Gyakorlatban kiváló, villámgyors közelítés** |
| Egzakt visszalépéses | Legrosszabb $\mathcal{O}(m^n)$ | $\text{OPT}$ (pontos) | Kis $n$ ($n \le 15..20$) esetén (NP-nehéz probléma!) |

---

## B5. Logikai formulák kielégítő értékeléseinek keresése (CNF-SAT)

### 1. Mi a probléma lényege? (Konyhanyelven)
Van egy rakás „VAGY” szabályod (klóz), amiknek **mindegyikének egyszerre teljesülnie kell** (ÉS kapcsolat, ez a CNF). Például: *(Péter VAGY Anna jön) ÉS (NEM Péter VAGY Béla jön)*. Azt keressük, létezik-e olyan IGAZ/HAMIS kiosztás a változókra, amivel minden szabály teljesül, illetve **hány ilyen jó kiosztás** van összesen.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Formula: $(p \lor q) \land (\neg p \lor r)$, azaz `clauses = [[1, 2], [-1, 3]]` (`1=p, 2=q, 3=r`).
- **Visszalépéses keresés (`sat_backtracking`):**
  1. `p = True`:
     - Klóz 1 `(p v q)`: már **IGAZ** (`+1`).
     - Klóz 2 `(~p v r)`: `~p` hamis, de `r` még ismeretlen (`0`) → mehet tovább.
     - `q = True` → `r = True`: mindkét klóz igaz → **1. megoldás** (`T, T, T`).
     - `q = True` → `r = False`: Klóz 2 minden literálja hamis (`-1`) → **METSZÉS!**
     - `q = False` → `r = True`: **2. megoldás** (`T, F, T`).
     - `q = False` → `r = False`: Klóz 2 hamis (`-1`) → **METSZÉS!**
  2. `p = False`:
     - Klóz 2 `(~p v r)`: már **IGAZ** (`+1`).
     - `q = True`: Klóz 1 is **IGAZ** → `r = True` (**3. megoldás**) és `r = False` (**4. megoldás**).
     - `q = False`: **Klóz 1 `(p v q)` MINDEN literálja hamis (`-1`)!** → **AZONNALI METSZÉS!** Meg sem próbálja `r = True` és `r = False` ágakat (a teljes részfát levágja!).
- **Eredmény:** Kielégíthető, összesen **4 megoldás**.

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
```python
def _clause_status(clause, assign) -> int:
    has_unassigned = False
    for lit in clause:
        var = abs(lit)
        if var not in assign:
            has_unassigned = True
        elif (lit > 0 and assign[var]) or (lit < 0 and not assign[var]):
            return 1  # legalább 1 igaz literál -> a klóz kielégített
    return 0 if has_unassigned else -1  # -1: minden literál hamis!
```
```python
def _dfs(var: int) -> bool:
    for cl in clauses:
        if _clause_status(cl, assign) == -1:
            return False  # METSZÉS: innen már sosem lehet igaz a formula!
    if var > num_vars:
        sol_count += 1
        return not find_all
    for val in (True, False):
        assign[var] = val
        if _dfs(var + 1):
            del assign[var]
            return True
    del assign[var]  # visszalépéskor kötelező törölni!
    return False
```

### 4. Tipikus hibák és ZH-csapdák
- **`del assign[var]` elfelejtése visszalépéskor:** Ha bent marad a `dict`-ben a régi érték, a testvérágaknál `_clause_status` azt fogja hinni, hogy a változó már ki van értékelve, és rossz metszést csinál!
- **Klóz-állapot tévesztése:** Ha egy klózban egy literál hamis, a klóz **még lehet igaz** egy másik, még értékadatlan literáltól! Csak akkor szabad metszeni (`-1`), ha **egyik literál sem igaz ÉS nincs már értékadatlan literál sem**.
- **Üres klóz `[]` vs. üres formula `[]`:** Üres klóz (`[]`) sosem elégíthető ki (azonnal `-1`), míg üres formula (`clauses = []`) mindig kielégíthető ($2^n$ megoldás).
- **Fázisátmenet jelenség (kísérleti vizsgálat):** 3-SAT esetén a klóz/változó arány $m/n \approx 4.26$ körül ugrásszerűen átvált majdnem mindig kielégíthetőből majdnem mindig kielégíthetetlenné — pont itt a legnehezebb a keresés!

### 5. Idő- és tárbonyolultság ($n$ változó, $m$ klóz)
| Módszer | Legrosszabb idő | Tár | Megjegyzés |
| :--- | :--- | :--- | :--- |
| Teljes felsorolás | $\mathcal{O}(2^n \cdot m \cdot k)$ | $\mathcal{O}(n)$ | Mindig végigjárja mind a $2^n$ levelet |
| Visszalépéses keresés | $\mathcal{O}(2^n \cdot m \cdot k)$ | $\mathcal{O}(n)$ | A korai metszés gyakorlatban nagyságrendekkel (sokszor 10–1000×) kevesebb csúcsot jár be (NP-teljes probléma) |
