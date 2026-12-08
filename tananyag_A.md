# Algoritmusok ZH-felkészítő tananyag — A-blokk (A1–A5)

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
