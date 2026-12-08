# Algoritmusok ZH-felkészítő tananyag — Teljes gyűjtemény (A1–C5)

Összevont, nulla előismeretre építő ZH-felkészítő jegyzet mind a 15 feladathoz.

**Kapcsolódó futtatható forráskódok:**
- A-blokk (A1–A5): [megoldasok_A.py](file:///c:/Users/tszabi/Desktop/algo/megoldasok_A.py)
- B-blokk (B1–B5): [megoldasok_B.py](file:///c:/Users/tszabi/Desktop/algo/megoldasok_B.py)
- C-blokk (C1–C5): [megoldasok_C.py](file:///c:/Users/tszabi/Desktop/algo/megoldasok_C.py)

## Tartalomjegyzék
- **A-blokk — Implementálás és vizsgálat:** A1 (Szélsőértékek), A2 (Nagy egész szorzás / Karacuba), A3 (Rendezések + kupacépítés), A4 (0–1 Hátizsák), A5 (Dijkstra)
- **B-blokk — Algoritmustervezés:** B1 (Dinamikus tömb), B2 (Online Top-k), B3 (Dokumentum-egységesítés / LCS), B4 (Feladatok elosztása), B5 (CNF-SAT)
- **C-blokk — Összetett alkalmazások:** C1 (Huffman-tömörítés), C2 (Konferenciaprogram), C3 (Union–Find hálózat), C4 (Elosztott kupacok), C5 (Kruskal, Prim, Dijkstra + 1 új él)

---

# A-blokk — Implementálás és vizsgálat (A1–A5)

Ez a dokumentum a [megoldasok_A.py](file:///c:/Users/tszabi/Desktop/algo/megoldasok_A.py) forráskódhoz tartozó, **nulla előismeretre építő** magyarázatokat, kézi levezetéseket és ZH-csapdákat tartalmazza az **A1–A5** feladatokhoz.

---

## A1. Szélsőértékek keresése (Minimum és maximum egyidejűleg)

### 1. Mi a probléma lényege? (Konyhanyelven)
Van egy pakli összekevert számozott kártyád, és egyszerre akarod megtalálni a **legkisebb** és a **legnagyobb** számot úgy, hogy a lehető legkevesebbszer kelljen két kártyát összehasonlítanod. Ha külön megkeresed a legkisebbet, majd újra végigmész a paklin a legnagyobbért, kétszer annyi munkát végzel, mint ha okosan, **párosával** versenyzel a kártyákkal.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Legyen a bemenet: `arr = [7, 2, 9, 4, 1]` ($n = 5$, páratlan elemszám).

- **Páronkénti módszer (`minmax_pairwise`):**
  1. Mivel $n = 5$ **páratlan**, az első elem lesz kezdetben mindkét szélsőérték: `min_val = 7`, `max_val = 7`, `start = 1`, `comps = 0`.
  2. **1. pár `(2, 9)`:**
     - Összehasonlítjuk őket egymással (`2 < 9` → 1. cmp): `small = 2`, `large = 9`.
     - `small < min_val` (`2 < 7` → 2. cmp): igaz → `min_val = 2`.
     - `large > max_val` (`9 > 7` → 3. cmp): igaz → `max_val = 9`.
  3. **2. pár `(4, 1)`:**
     - Egymással (`4 < 1` → 4. cmp): hamis → `small = 1`, `large = 4`.
     - `small < min_val` (`1 < 2` → 5. cmp): igaz → `min_val = 1`.
     - `large > max_val` (`4 > 9` → 6. cmp): hamis → marad `max_val = 9`.
  - **Eredmény:** `min = 1, max = 9`, összesen **6 összehasonlítás** (a sima kétciklusos módszer $2 \cdot (5 - 1) = 8$-at használt volna!).

- **Oszd meg és uralkodj (`minmax_divide_and_conquer`):**
  1. `[7, 2, 9, 4, 1]` → kettévágjuk: `[7, 2, 9]` és `[4, 1]`.
  2. `[4, 1]` (2 elem → 1 cmp): `min = 1, max = 4`.
  3. `[7, 2, 9]` → `[7, 2]` (1 cmp → `min = 2, max = 7`) és `[9]` (0 cmp → `min = 9, max = 9`). Összefésülés (2 cmp): `min = 2, max = 9`.
  4. Végső összefésülés `(2, 9)` és `(1, 4)` (2 cmp): `min = 1, max = 9`. Összesen $1 + 1 + 0 + 2 + 2 = 6$ összehasonlítás.

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
```python
# Páronkénti módszer inicializálása és kettesével léptetése:
if n % 2 == 1:
    min_val = max_val = arr[0]
    start = 1
else:
    min_val, max_val = (arr[0], arr[1]) if arr[0] < arr[1] else (arr[1], arr[0])
    start = 2

for i in range(start, n, 2):
    small, large = (arr[i], arr[i + 1]) if arr[i] < arr[i + 1] else (arr[i + 1], arr[i])
    if small < min_val: min_val = small
    if large > max_val: max_val = large
```
- **Miért ez a lényeg?** Két elem feldolgozásához nem $2 \times 2 = 4$, hanem csak **3 összehasonlítás** kell, mert a két elem kisebbike sosem lehet új maximum, a nagyobbika pedig sosem lehet új minimum.
- **Rekurzív változatban:** A `if right == left + 1:` (2 elemű alapeset) **elengedhetetlen**! Ha csak az 1 elemű alapesetet írnád meg, a rekurzió visszaromlana $2n - 2$ összehasonlításra.

### 4. Tipikus hibák és ZH-csapdák
- **Páratlan elemszám elfelejtése `range(0, n, 2)` esetén:** Ha `start`-ot rosszul állítod be, `arr[i + 1]` `IndexError`-t dob az utolsó elemnél!
- **Egyetlen ciklusban `elif` használata:** A feladat két *független* összehasonlítást kér; `if ... elif ...` esetén csökkenő tömbnél minden elem csak 1 összehasonlítást végezne, de nem független a két ág.
- **Kezdőértéknek `0` vagy `float('inf')`:** Ha minden szám negatív (pl. `[-10, -5]`), a `max_val = 0` hibás eredményt adna! Mindig az `arr[0]`-ból indulj ki.
- **Valós futásidő vs. összehasonlításszám:** Pythonban a rekurzív változat kevesebb összehasonlítást végez, mint az egyciklusos, mégis **lassabb** a függvényhívási többletköltség (overhead) miatt!

### 5. Idő- és tárbonyolultság
| Módszer | Összehasonlítások száma | Idő | Segédtár | Mikor jó? |
| :--- | :--- | :--- | :--- | :--- |
| Két független keresés | $2n - 2$ | $\mathcal{O}(n)$ | $\mathcal{O}(1)$ | Egyszerű, de feleslegesen járja be 2× a tömböt |
| Egy ciklus, két `if` | $2n - 2$ | $\mathcal{O}(n)$ | $\mathcal{O}(1)$ | Jobb cache-használat, egyszerű kód |
| Páronkénti | $\lfloor 3n/2 \rfloor - 2$ (páratlannál $\frac{3(n-1)}{2}$) | $\mathcal{O}(n)$ | $\mathcal{O}(1)$ | **Legjobb általánosan** (kevés cmp + nincs rekurzió) |
| Oszd meg és uralkodj | $\approx 3n/2 - 2$ ($2^k$-nál pontos, egyébként $\le 5n/3$) | $\mathcal{O}(n)$ | $\mathcal{O}(\log n)$ | Párhuzamosításnál jó, Pythonban lassabb |

---

## A2. Nagy egész számok szorzása (Hagyományos, 4-részes rekurzív, Karacuba, Hibrid)

### 1. Mi a probléma lényege? (Konyhanyelven)
Két hatalmas (akár több ezer számjegyű) számot akarunk összeszorozni. Az általános iskolában tanult „alászorzásnál” minden számjegyet minden számjeggyel össze kell szorozni ($n^2$ művelet). **Karacuba trükkje** az, hogy kettévágja a számokat, és egy ügyes algebrai átalakítással **4 kisebb szorzás helyett csak 3-at** végez el — ez nagy számoknál drasztikusan felgyorsítja a számítást.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Szorozzuk össze: $a = 1234$ és $b = 5678$ ($n = 4$, felezés $m = 2$, tehát $10^2 = 100$ mentén vágunk):
- $a = 12 \cdot 10^2 + 34 \implies a_1 = 12,\; a_0 = 34$
- $b = 56 \cdot 10^2 + 78 \implies b_1 = 56,\; b_0 = 78$

**Karacuba 3 részszorzása (előjeles különbség-alakkal):**
1. $z_2 = a_1 \cdot b_1 = 12 \cdot 56 = 672$
2. $z_0 = a_0 \cdot b_0 = 34 \cdot 78 = 2652$
3. Különbségek (itt jönnek elő a **köztes negatív értékek**!):
   - $a_1 - a_0 = 12 - 34 = -22$ (előjel: `-1`, abszolút érték: `22`)
   - $b_1 - b_0 = 56 - 78 = -22$ (előjel: `-1`, abszolút érték: `22`)
   - Szorzatuk: $(-22) \cdot (-22) = +484$ (előjel: `(-1)*(-1) = +1`)
4. **Középső tag visszanyerése:**
   $$z_1 = z_2 + z_0 - (a_1 - a_0)(b_1 - b_0) = 672 + 2652 - 484 = 2840$$
   *(Ellenőrzés: $a_1 b_0 + a_0 b_1 = 12 \cdot 78 + 34 \cdot 56 = 936 + 1904 = 2840$. Pontos!)*
5. **Összerakás (eltolás + összeadás):**
   $$z_2 \cdot 10^4 + z_1 \cdot 10^2 + z_0 = 6\,720\,000 + 284\,000 + 2\,652 = 7\,006\,652$$

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
```python
# Hibrid küszöbérték: kis számoknál gyorsabb a sima szorzás
if max(len(a), len(b)) <= threshold:
    return multiply_schoolbook_digits(a, b, stats)

m = max(len(a), len(b)) // 2
a0, a1 = _strip_zeros(a[:m] or [0]), _strip_zeros(a[m:] or [0])
b0, b1 = _strip_zeros(b[:m] or [0]), _strip_zeros(b[m:] or [0])

z2 = multiply_karatsuba_digits(a1, b1, stats, threshold)
z0 = multiply_karatsuba_digits(a0, b0, stats, threshold)
sign_da, da = _signed_sub(a1, a0)
sign_db, db = _signed_sub(b1, b0)
diff_mag = multiply_karatsuba_digits(da, db, stats, threshold)

# Középső tag: z1 = z2 + z0 - (sign_da * sign_db) * diff_mag
_, z1 = _signed_add(1, _add_abs(z2, z0), -(sign_da * sign_db), diff_mag)
return _add_abs(_add_abs(_shift_left(z2, 2 * m), _shift_left(z1, m)), z0)
```
- **Miért tároljuk fordítva (LSD-first) a számjegyeket?** Mert így az `a[0]` az egyesek helyiértéke, ezért az összeadás/kivonás `i = 0`-tól indul, és a $10^k$-val való szorzás csak `[0]*k + a`!
- **Miért gyorsabb a hibrid változat?** Mert kis számjegyszámnál (Pythonban kb. `threshold = 16..64`) a Karacuba rekurziós függvényhívásai és listamásolásai többe kerülnek, mint a pár darab elemi szorzás.

### 4. Tipikus hibák és ZH-csapdák
- **Vezető nullák (`[0, 0, 0]`) bent hagyása:** Ha nem hívsz `_strip_zeros()`-t minden részművelet után, a `len(a)` hamis marad, és végtelen rekurzióba kerülhetsz!
- **Különböző hosszúságú operandusok felezése:** Ha `a` 10 jegyű, `b` 2 jegyű, akkor `b[m:]` üres lista `[]` lesz — ezt kötelező `[0]`-ra cserélni (`b[m:] or [0]`).
- **Előjel-hiba a `z1` képletben:** Mivel $z_1 = z_2 + z_0 - (a_1 - a_0)(b_1 - b_0)$, a `diff_mag` előjelét **meg kell fordítani** (`-diff_sign`) a `_signed_add`-ban!
- **Eltolás nullánál:** `0 * 10^k` nem `[0, 0, ..., 0]`, hanem `[0]`.

### 5. Idő- és tárbonyolultság
| Módszer | Időbonyolultság | Rekurziós egyenlet | Mikor a legjobb? |
| :--- | :--- | :--- | :--- |
| Hagyományos (iskolai) | $\mathcal{O}(n^2)$ | — | Kis számoknál ($n \le 32$) |
| 4-részes rekurzív | $\mathcal{O}(n^2)$ | $T(n) = 4T(n/2) + \mathcal{O}(n)$ | Soha (csak elméleti összehasonlításra, lassabb a hagyományosnál) |
| Tiszta Karacuba | $\mathcal{O}(n^{\log_2 3}) \approx \mathcal{O}(n^{1.585})$ | $T(n) = 3T(n/2) + \mathcal{O}(n)$ | Nagyon nagy számoknál, de alul sok a rekurziós overhead |
| **Hibrid Karacuba** | $\mathcal{O}(n^{1.585})$ | alul $\mathcal{O}(n^2)$ küszöbbel | **Gyakorlatban a leggyorsabb** minden nagyobb $n$-re |

---

## A3. Rendezőalgoritmusok összehasonlítása

### 1. Mi a probléma lényege? (Konyhanyelven)
Egy összekevert számlistát szeretnénk növekvő sorrendbe rakni 5 különböző stratégiával:
- **Beszúrásos (`insertion_sort`):** Mint amikor kártyát rendezel a kezedben — egyenként a helyére csúsztatod az új lapot.
- **Összefésüléses (`merge_sort`):** Két félbe osztod a paklit, külön rendezed őket, majd összecipzárazod a két rendezett kupacot.
- **Gyorsrendezés (`quick_sort`):** Választasz egy vezérelemet (pivot), a kisebbeket balra, a nagyobbakat jobbra dobálod, és ezt ismétled.
- **Kupacrendezés (`heap_sort`):** Építesz egy „bajnokság-fát” (max-kupac), ahol mindig a legnagyobb elem van a csúcson; ezt leveszed a végére, és újraépíted a csúcsot.
- **Leszámláló (`counting_sort`):** Összehasonlítás nélkül egyszerűen megszámolod, melyik számból hány darab van, majd sorban kiírod őket.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Nézzük a **kupacépítés** két módját a `[3, 1, 6, 5, 2]` tömbön (max-kupac):
- **Egyenkénti beszúrás (`top_down`, `sift_up`):**
  1. `[3]` (kész)
  2. Beszúr `1` (index 1, szülő `3`): `1 < 3`, marad → `[3, 1]`
  3. Beszúr `6` (index 2, szülő `3`): `6 > 3`, csere → `[6, 1, 3]`
  4. Beszúr `5` (index 3, szülő `1`): `5 > 1`, csere → `[6, 5, 3, 1]`
  5. Beszúr `2` (index 4, szülő `5`): `2 < 5`, marad → `[6, 5, 3, 1, 2]`
- **Alulról felfelé építés (`bottom_up` / Floyd, `sift_down`):**
  - Az utolsó belső csúcs indexe `n // 2 - 1 = 5 // 2 - 1 = 1` (a levelek önmagukban már kupacok!).
  1. `i = 1` (érték `1`, gyerekei `5` és `2`): `5`-tel cserél → `[3, 5, 6, 1, 2]`
  2. `i = 0` (érték `3`, gyerekei `5` és `6`): `6`-tal cserél → `[6, 5, 3, 1, 2]`
  - Sokkal kevesebb művelet, mert az elemek fele levél (0 süllyesztés), és csak 1 elem (a gyökér) süllyedhet végig a fán!

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
1. **Floyd-féle kupacépítés és kivétel:**
```python
for i in range(n // 2 - 1, -1, -1):  # utolsó belső csúcstól a gyökérig
    _sift_down(a, i, n, stats)

for end in range(n - 1, 0, -1):
    a[0], a[end] = a[end], a[0]      # max elem a helyére kerül
    _sift_down(a, 0, end, stats)     # kupacméret már csak 'end'!
```
2. **Leszámláló rendezés stabil kiírása:**
```python
for i in range(1, k):
    count[i] += count[i - 1]         # prefix összeg: pozíciók kiszámítása
for x in reversed(arr):              # HÁTULRÓL előre -> stabilitás!
    idx = x - min_val
    count[idx] -= 1
    output[count[idx]] = x
```
3. **Merge sort stabil összefésülés:** `if a[i] <= a[j]:` (az egyenlőségjel miatt marad stabil!).

### 4. Tipikus hibák és ZH-csapdák
- **Kupacrendezésnél a `heap_size` elfelejtése:** A 2. fázisban `_sift_down(a, 0, end)` kell, NEM `n` — különben visszahúzod a már rendezett elemeket a kupacba!
- **Gyorsrendezésnél rossz pivot / partíció:** Ha az első elemet választod pivotnak egy már rendezett tömbön, a gyorsrendezés $\mathcal{O}(n^2)$-re romlik és `RecursionError`-t dob! A középső pivot + Hoare-partíció ezt kivédi.
- **Leszámláló rendezésnél nagy értéktartomány ($k \gg n$):** Ha a tömb `[1, 10_000_000]`, a `counting_sort` 10 milliós tömböt foglal 2 szám miatt! Csak kis $k$-ra való.
- **Leszámláló rendezésnél elölről bejárás:** Elölről bejárva a rendezés megfordítja az azonos kulcsú elemek sorrendjét (nem lesz stabil).

### 5. Idő- és tárbonyolultság
| Algoritmus | Legjobb | Átlagos | Legrosszabb | Segédtár | Stabil? | Mikor előnyös? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Beszúrásos | $\mathcal{O}(n)$ | $\mathcal{O}(n^2)$ | $\mathcal{O}(n^2)$ | $\mathcal{O}(1)$ | Igen | Kis vagy majdnem rendezett tömb |
| Összefésüléses | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ | Igen | Ha garantált $\mathcal{O}(n \log n)$ és stabilitás kell |
| Gyorsrendezés | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n^2)$ | $\mathcal{O}(\log n)$ | Nem | Általános célra gyakorlatban a leggyorsabb |
| Kupac (top-down / bottom-up) | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n \log n)$ | $\mathcal{O}(1)$ | Nem | Garantált $\mathcal{O}(n \log n)$ és $\mathcal{O}(1)$ tár (építés: $\mathcal{O}(n \log n)$ vs. $\mathcal{O}(n)$) |
| Leszámláló | $\mathcal{O}(n + k)$ | $\mathcal{O}(n + k)$ | $\mathcal{O}(n + k)$ | $\mathcal{O}(n + k)$ | Igen | Egész számok szűk tartományban ($k = \mathcal{O}(n)$) |

---

## A4. A hátizsákfeladat megoldási módszerei (0–1 Knapsack)

### 1. Mi a probléma lényege? (Konyhanyelven)
Elindulsz túrázni egy hátizsákkal, ami legfeljebb $C$ kilogrammot bír el. Előtted van $n$ tárgy, mindegyiknek van egy súlya és egy értéke, és egy tárgyat vagy **egészben elviszel (1)**, vagy **otthagysz (0)** (nem vághatod félbe). A cél, hogy a lehető legértékesebb csomagot rakd össze a teherbírás túllépése nélkül.

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
Klasszikus csapda-bemenet: `capacity = 10`, tárgyak:
- 0. tárgy: súly = `6`, érték = `60` (fajlagos érték: `10.0`)
- 1. tárgy: súly = `5`, érték = `45` (fajlagos érték: `9.0`)
- 2. tárgy: súly = `5`, érték = `45` (fajlagos érték: `9.0`)

- **Mohó algoritmus:** A legjobb fajlagos értékűt (`10.0`) veszi be először → 0. tárgy (súly 6, érték 60). Maradt 4 kg hely, már egyik másik tárgy sem fér be. **Eredmény: 60** (szuboptimális!).
- **2-approximáció:** Összeveti a mohót (`60`) a legértékesebb egyedüli tárggyal (`60`) → `60`, ami $\ge 90 / 2 = 45$ (a 2-szeres garancia mindig teljesül!).
- **Dinamikus programozás (`dp[i][c]` tábla):**
  - `i = 0` sor: minden `c`-re `0`.
  - `i = 1` (tárgy 0: `w=6, v=60`): `c < 6`-ra `0`, `c >= 6`-ra `60`.
  - `i = 2` (tárgy 1: `w=5, v=45`): `c=5`-re `45`, `c=6..10`-re `max(60, 45) = 60`.
  - `i = 3` (tárgy 2: `w=5, v=45`): `c=10`-re `max(dp[2][10]=60, dp[2][5]+45 = 45+45 = 90) = 90`!
  - **Visszakövetés `c = 10`-ről:**
    - `dp[3][10] (90) != dp[2][10] (60)` → 2. tárgyat bevittük! `c = 10 - 5 = 5`.
    - `dp[2][5] (45) != dp[1][5] (0)` → 1. tárgyat bevittük! `c = 5 - 5 = 0`.
    - `dp[1][0] (0) == dp[0][0] (0)` → 0. tárgyat kihagytuk.
  - **Optimális eredmény:** érték = `90`, indexek = `[1, 2]`.

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
1. **DP állapotátmenet és visszakövetés:**
```python
dp[i][c] = dp[i - 1][c]
if w_i <= c:
    take = dp[i - 1][c - w_i] + v_i
    if take > dp[i][c]:
        dp[i][c] = take
```
```python
c = capacity
for i in range(n, 0, -1):
    if dp[i][c] != dp[i - 1][c]:
        chosen.append(i - 1)
        c -= weights[i - 1]
```
2. **Visszalépéses keresés (Branch & Bound) metszése:**
```python
if _upper_bound(idx, cur_w, cur_v) <= best_val:
    return  # innen már biztosan nem javíthatunk az eddigi legjobb megoldáson
```
3. **2-approximáció garanciája:** `max(greedy_val, max(v for w, v in items if w <= capacity))` — egyetlen nagy, értékes tárgy el tudja rontani a sima mohót (pl. `cap=100`, tárgyak: `(1, 2)` és `(100, 100)` → a mohó 2-t ad, a 2-approx 100-at!).

### 4. Tipikus hibák és ZH-csapdák
- **1D DP esetén rossz ciklusirány:** Ha helytakarékosságból 1D tömböt (`dp[c]`) használsz, a kapacitásciklusnak **csökkenőnek** (`range(capacity, w_i - 1, -1)`) kell lennie! Növekvő ciklussal ugyanazt a tárgyat többször is betennéd (korlátlan hátizsák)!
- **Index-eltolódás a 2D DP-ben:** `dp[i]` az első `i` tárgyat jelenti, ami a 0-indexelt listában a `weights[i - 1]` és `values[i - 1]` elemhez tartozik!
- **Backtrackingnél a `current_choice.pop()` elhagyása:** Ha nem veszed ki a tárgyat a listából visszalépéskor, az összes későbbi ágba belekerülnek a régi tárgyak.
- **2-approximációnál olyan tárgy választása, ami nem fér be:** Mindig ellenőrizd a `w <= capacity` feltételt!

### 5. Idő- és tárbonyolultság
| Módszer | Időbonyolultság | Tárbonyolultság | Pontos? | Mikor jó? |
| :--- | :--- | :--- | :--- | :--- |
| Teljes felsorolás | $\mathcal{O}(n \cdot 2^n)$ | $\mathcal{O}(n)$ | Igen | Csak nagyon kis $n \le 20$ esetén, referenciának |
| Visszalépés + metszés | Legrosszabb $\mathcal{O}(2^n)$, gyakorlatban sokkal kevesebb | $\mathcal{O}(n)$ | Igen | Ha nagy a kapacitás ($C$), de közepes $n$ |
| Mohó (fajlagos érték) | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ | Nem | Nagyon gyors közelítés, de nincs hiba-garanciája |
| 2-approximáció | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ | Nem ($\ge \text{OPT}/2$) | Gyors, és garantáltan legalább az optimum felét adja |
| Dinamikus programozás | $\mathcal{O}(n \cdot C)$ | $\mathcal{O}(n \cdot C)$ | Igen | Ha $C$ nem túl nagy (pszeudo-polinomiális!) |

---

## A5. Legrövidebb utak különböző adatszerkezetekkel (Dijkstra-algoritmus)

### 1. Mi a probléma lényege? (Konyhanyelven)
Egy úthálózaton (ahol minden útszakasznak nemnegatív hossza van) elindulsz egy kezdővárosból, és meg akarod tudni a **legrövidebb távolságot az összes többi városba** (és magát az útvonalat is). Dijkstra algoritmusa mindig a még le nem zárt városok közül a **jelenleg legközelebbit** véglegesíti, majd megnézi, hogy azon keresztül rövidíthető-e a szomszédok távolsága (ezt hívjuk **relaxációnak**).

### 2. Hogyan működik? (Lépésről lépésre kézi levezetés)
4 csúcsú irányított gráf, kezdőcsúcs `0`. Élek: `0→1 (4)`, `0→2 (1)`, `2→1 (2)`, `1→3 (1)`, `2→3 (5)`.

1. **Kezdet:** `dist = [0, ∞, ∞, ∞]`, `parent = [-1, -1, -1, -1]`, kupac: `[(0, 0)]`.
2. **Kivesszük `(0, 0)`-t** (véglegesítve: `0`):
   - `0→1 (4)`: `0 + 4 < ∞` → `dist[1] = 4, parent[1] = 0`.
   - `0→2 (1)`: `0 + 1 < ∞` → `dist[2] = 1, parent[2] = 0`.
   - Kupac: `[(1, 2), (4, 1)]`.
3. **Kivesszük `(1, 2)`-t** (véglegesítve: `2`):
   - `2→1 (2)`: `1 + 2 = 3 < 4` → **sikeres relaxáció!** `dist[1] = 3, parent[1] = 2`.
     - *Saját kupacban:* helyben frissítjük `1` kulcsát `4`-ről `3`-ra (`decrease_key`).
     - *`heapq`-ban:* betesszük a `(3, 1)` párt; a régi `(4, 1)` bent marad, majd később eldobjuk!
   - `2→3 (5)`: `1 + 5 = 6 < ∞` → `dist[3] = 6, parent[3] = 2`.
4. **Kivesszük `(3, 1)`-et** (véglegesítve: `1`):
   - `1→3 (1)`: `3 + 1 = 4 < 6` → `dist[3] = 4, parent[3] = 1`.
5. **Kivesszük `(4, 1)`-et** *(csak `heapq` esetén)*: `4 > dist[1] (3)` → **elavult, eldobjuk (`continue`)!**
6. **Kivesszük `(4, 3)`-at** (véglegesítve: `3`): nincs kimenő él.
- **Eredmény:** `dist = [0, 3, 1, 4]`. Útvonal `0`-ból `3`-ba `parent` alapján visszafejtve: `3 ← 1 ← 2 ← 0`, megfordítva: `[0, 2, 1, 3]`.

### 3. A kód lelke (Mit hagynak ki a ZH-n?)
1. **Él-relaxáció (mindhárom változat szíve):**
```python
new_d = dist[u] + w
if new_d < dist[v]:
    dist[v] = new_d
    parent[v] = u
    # itt frissítjük a kupacot (decrease_key vagy heappush)
```
2. **Elavult bejegyzés eldobása `heapq` esetén:**
```python
d_u, u = heapq.heappop(pq)
if d_u > dist[u]:  # NÉLKÜLE lassú / feleslegesen újra feldolgozza u éleit!
    continue
```
3. **Saját bináris kupac `pos` tömbje cserekor:**
```python
self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
self.pos[self.heap[i][1]] = i
self.pos[self.heap[j][1]] = j
```
Enélkül nem tudnánk $\mathcal{O}(1)$ időben megtalálni a csúcsot a kupacban `decrease_key`-hez!

### 4. Tipikus hibák és ZH-csapdák
- **Negatív élsúly:** Dijkstra **nem működik** negatív élekkel, mert feltételezi, hogy egy véglegesített csúcs távolsága már nem csökkenhet!
- **`if d_u > dist[u]: continue` kihagyása `heapq`-nál:** Ha kihagyod, a gráf minden elavult bejegyzésénél újra végigjárod a szomszédokat, ami rossz esetben exponenciálisan/négyzetesen lassítja a futást.
- **Elérhetetlen csúcsok kezelése:** A mátrixos változatban, ha `u == -1` (minden maradék csúcs távolsága `math.inf`), **ki kell lépni `break`-kel**, különben `adj_matrix[-1]`-et (az utolsó sort!) kezdenéd feldolgozni Pythonban!
- **Útvonal visszakeresése fordított sorrendben:** A `parent` tömb a célból a start felé mutat, a végén ne felejtsd el a `path.reverse()`-t!

### 5. Idő- és tárbonyolultság
| Megvalósítás | Időbonyolultság | Tárbonyolultság | Mikor a jobb? |
| :--- | :--- | :--- | :--- |
| Mátrix + lineáris minimumkeresés | $\mathcal{O}(V^2)$ | $\mathcal{O}(V^2)$ | **Sűrű gráfoknál** ($E \approx V^2$), mert nincs $\log V$ szorzó és kupac-overhead |
| Lista + saját bináris kupac (`decrease_key`) | $\mathcal{O}((V + E) \log V)$ | $\mathcal{O}(V + E)$ | **Ritka gráfoknál** ($E \ll V^2$); a kupac mérete legfeljebb $V$ |
| Lista + Python `heapq` (lusta törlés) | $\mathcal{O}((V + E) \log E)$ | $\mathcal{O}(V + E)$ | Ritka gráfoknál Pythonban a **leggyorsabb** (a `heapq` C-ben van megírva!), bár a kupacban lehetnek duplikátumok |

---

# B-blokk — Algoritmustervezés (B1–B5)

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

---

# C-blokk — Összetett alkalmazások (C1–C5)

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
