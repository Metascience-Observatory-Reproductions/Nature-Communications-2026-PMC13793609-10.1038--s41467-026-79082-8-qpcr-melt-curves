# Reproducing data in "Platelet-engineered AAV silencing of myocardial CD36 reprograms fatty acid metabolism to promote cardiac regeneration in male mice" with a random number generator

**Summary**

- The whole melt-curve sheet of the Figure 7 source data (`Figure 7.xlsx`, sheet "7A Melt Curve") is reproduced: all **30,956** Fluorescence and Derivative cells of its 120 wells equal the output of NumPy's legacy normal generator, rounded to 2 decimals as printed.
- Each well has its own seed (120 wells, 118 distinct seeds between 30 and 9961). In every well, Derivative = 55000 + 1400·z plus a Gaussian peak of height 130000 and width 1.15 °C at the well's melt temperature, and Fluorescence = 440000 − 2200 per reading + 1900·z plus a logistic step of 280000 at the same temperature. The melt temperature is the only per-well number fitted to the data; it sits near 83.2 °C in the CD36 wells and near 82.5 °C in the Actin wells of the sheet's plate map.
- The sheet is headed "Melt Curve for Figure 7A" and carries QuantStudio instrument metadata. Fig. 7A is "RT-qPCR analysis of CD36 mRNA expression in mouse hearts subjected to I/R and indicated treatments (*n* = 5)". The paper does not say any of the source data were simulated.
- In every well the Fluorescence rises by about 200,000 across the readings where the Derivative peaks, and the Derivative column follows +dF/dT, not −dF/dT (correlation with −dF/dT −0.96 to −0.98).

**Paper.** Zhang N., Ting M. H., Liu S., Jiao X., Li X., Wang P., Fu G., Li H., Ge J., Sun Y., Zhao S., Zhou B., Zhang W. "Platelet-engineered AAV silencing of myocardial CD36 reprograms fatty acid metabolism to promote cardiac regeneration in male mice." *Nature Communications* 2026; 17: 11957.
[doi:10.1038/s41467-026-79082-8](https://doi.org/10.1038/s41467-026-79082-8) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13793609).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at [doi:10.1038/s41467-026-79082-8](https://doi.org/10.1038/s41467-026-79082-8) and download its Source Data file (`41467_2026_79082_MOESM4_ESM.zip`; also listed under the supplementary files on [Europe PMC](https://europepmc.org/article/PMC/PMC13793609)). Inside it, open `Figure 7.xlsx`, sheet `7A Melt Curve`. Row 49 holds the headers `Well`, `Well Position`, `Reading`, `Temperature`, `Fluorescence` and `Derivative`; the data are cells A50:F15527, 120 wells with one row per reading. `melt_curve.csv` in this repository is a transcription of those cells, with the sheet row of each.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13793609-10.1038--s41467-026-79082-8-qpcr-melt-curves.git
   cd Nature-Communications-2026-PMC13793609-10.1038--s41467-026-79082-8-qpcr-melt-curves
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed` / `np.random.normal`), whose stream has not changed between NumPy versions. SciPy is used only by `checks.py`.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   wells: 120, sheet rows: 15478
   Derivative: 15478 of 15478 cells reproduced (rounded to 2 decimals)
   Fluorescence: 15478 of 15478 cells reproduced (rounded to 2 decimals)
   Temperature (no random draws): 15478 of 15478 cells equal linspace(60.1522, 94.9011, 129) to 6 decimals

   30956 of 30956 Derivative and Fluorescence cells reproduced by NumPy RandomState(seed).standard_normal.
   ```
   Success is the last line `30956 of 30956 ...` and exit status 0. It writes `compare.csv` with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into Python (well A18, readings 1–5; the melt peak adds nothing measurable at these temperatures):
   ```python
   import numpy as np
   np.random.seed(2026)                      # well A18
   z = np.random.normal(0, 1, 258)           # 129 draws for Derivative, then 129 for Fluorescence
   print(np.round(55000 + 1400 * z[0:5], 2))                                 # Derivative, readings 1-5
   print(np.round(440000 - 2200 * np.arange(5) + 1900 * z[129:134], 2))      # Fluorescence, readings 1-5
   ```
   It prints:
   ```
   [54395.59 53049.98 55436.2  54981.47 57029.59]
   [439742.59 438644.89 435451.36 431668.1  433445.98]
   ```
   These are sheet `7A Melt Curve`, well A18, readings 1–5: Derivative cells F1338:F1342 (54395.59, 53049.98, 55436.2, 54981.47, 57029.59) and Fluorescence cells E1338:E1342 (439742.59, 438644.89, 435451.36, 431668.1, 433445.98).

## Dataset

`Figure 7.xlsx` is one of the Source Data files. The Data availability statement says "All other data supporting the findings of this study are available within the article and its Supplementary Information. Source data are provided with this paper."

The workbook has four sheets: "7A Ct Values", "7A Stats", "7A Melt Curve" and "7B WB + Stats". The melt-curve sheet is headed "Melt Curve for Figure 7A", followed by instrument metadata ("Instrument Type: QuantStudio(TM) 6 Flex System", "Chemistry: SYBR_GREEN", "Experiment File Name: D:\ABI DATA\lsy\2024-04-14.eds", a 384-well block and calibration dates). The table has 129 readings from 60.15 to 94.90 °C for each of 120 wells: rows A–J, plate columns 2–4, 7–9, 12–14 and 17–19. The plate map in sheet "7A Ct Values" assigns columns 2–9 to CD36 and 12–19 to Actin, and rows A–E and F–J to the four treatment groups.

The figure legend (Fig. 7) reads: "A RT-qPCR analysis of CD36 mRNA expression in mouse hearts subjected to I/R and indicated treatments (*n* = 5)." The Methods say: "Quantitative PCR was performed with SYBR Green Master Mix (Yeasen, China) on a QuantStudio real-time PCR system (Thermo Fisher Scientific, USA), with gene expression normalized to Actb and calculated using the 2−ΔΔCt method". The software paragraph adds: "No custom software, algorithms or proprietary code were developed for this study." No passage mentions simulated, synthetic or generated values.

## Finding

The complete program is 161 lines, because it lists all 120 wells; `generate.py` is the full program and writes `melt_curve_generated.csv`, which equals the published sheet cell for cell. Its first part:

```python
import csv
import numpy as np

# Sheet "7A Melt Curve" of the Figure 7 source data (Figure 7.xlsx): 120 wells x 129 readings.
TEMPERATURE = np.linspace(60.1522, 94.9011, 129)   # the Temperature column, the same in every well


def melt_curve(well, seed, tm):
    """The 129 rows of one well. Each well has its own seed and its own melt temperature tm."""
    np.random.seed(seed)
    z_derivative = np.random.normal(0, 1, 129)      # draws 0-128
    z_fluorescence = np.random.normal(0, 1, 129)    # draws 129-257
    rows = []
    for k in range(129):
        t = TEMPERATURE[k]
        # Derivative: flat baseline 55000 with noise SD 1400, plus a Gaussian peak of height 130000 at tm
        peak = 130000 * np.exp(-0.5 * ((t - tm) / 1.15) ** 2)
        derivative = 55000 + 1400 * z_derivative[k] + peak
        # Fluorescence: starts at 440000 and falls by 2200 per reading, noise SD 1900,
        # plus a logistic step of 280000 at tm
        step = 280000 / (1 + np.exp(-1.7 * (t - tm)))
        fluorescence = 440000 - 2200 * k + 1900 * z_fluorescence[k] + step
        rows.append([well, k + 1, f"{t:.6f}", f"{fluorescence:.2f}", f"{derivative:.2f}"])
    return rows


# (well, seed, tm) for the 120 wells in sheet order; seed and tm as found by find_parameters.py
WELLS = [
    ("A2", 7133, 83.229243793343),
    ("A3", 5862, 83.245775355182),
    ("A4", 3463, 83.21151496669899),
    ("A7", 9961, 83.19139688065201),
    ("A8", 1339, 83.200469500421),
# first 32 of 161 lines; the full program is generate.py
```

- **Draws.** Each well seeds NumPy's legacy generator once and takes 258 standard normal draws: draws 0–128 go to the Derivative column, draws 129–257 to the Fluorescence column, one per reading. Well A2 is published from reading 3, so its draws 0–1 and 129–130 do not appear.
- **Constants.** Every well uses the same constants: baseline 55000 and noise SD 1400 for Derivative; start 440000, slope −2200 per reading and noise SD 1900 for Fluorescence; peak height 130000 and width 1.15 °C; step height 280000 and steepness 1.7 per °C. Temperature is `linspace(60.1522, 94.9011, 129)`, printed to 6 decimals, and takes no draws.
- **Melt temperature (Tm).** Tm is the only number fitted per well. `find_parameters.py` finds, for each well, the range of Tm at which all of the well's Derivative and Fluorescence cells (258; 254 for A2) round to the printed values. The range is 3e-10 to 3e-8 °C wide. Tm averages 83.203 °C (SD 0.056) in the 60 CD36 wells and 82.509 °C (SD 0.056) in the 60 Actin wells. How these Tm values were chosen is not explained.
- **Seeds.** `find_parameters.py` tries every seed from 0 to 99,999 against the first three Derivative readings of each well and finds exactly one per well. Two seeds are used twice: 5175 (A19 and I12) and 7282 (B3 and J17).
- **The screen's hit.** The detector matched 90 Derivative cells of well A18 (seed 2026, draws 0–64 and 101–128). Its replay kit ("Generator details" below) fits those blocks as `a + b·z` alone and so reproduces none of them at the printed precision; with the peak term and the well's Tm, all of them reproduce (see Technical notes).
- The paper does not say that any source data were simulated.

Run and check it as described in "How to reproduce".

## Published vs generated values

Selected rows; the generated values are rounded to 2 decimals as printed (built from `compare.csv` by `readme_tables.py`). `compare.csv` holds every cell with the unrounded generated value and the difference.

<table>
<tr><th rowspan=2>sheet row</th><th rowspan=2>Well Position</th><th rowspan=2>Reading</th><th rowspan=2>Temperature</th><th colspan=2>Fluorescence</th><th colspan=2>Derivative</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1338</td><td>A18</td><td>1</td><td>60.1522</td><td>439742.59</td><td>439742.59</td><td>54395.59</td><td>54395.59</td></tr>
<tr><td>1339</td><td>A18</td><td>2</td><td>60.423676</td><td>438644.89</td><td>438644.89</td><td>53049.98</td><td>53049.98</td></tr>
<tr><td>1340</td><td>A18</td><td>3</td><td>60.695152</td><td>435451.36</td><td>435451.36</td><td>55436.20</td><td>55436.20</td></tr>
<tr><td>1419</td><td>A18</td><td>82</td><td>82.141738</td><td>361236.07</td><td>361236.07</td><td>179725.95</td><td>179725.95</td></tr>
<tr><td>1420</td><td>A18</td><td>83</td><td>82.413214</td><td>391246.70</td><td>391246.70</td><td>186161.96</td><td>186161.96</td></tr>
<tr><td>1421</td><td>A18</td><td>84</td><td>82.68469</td><td>421531.47</td><td>421531.47</td><td>181460.94</td><td>181460.94</td></tr>
<tr><td>1464</td><td>A18</td><td>127</td><td>94.358148</td><td>446263.68</td><td>446263.68</td><td>55254.71</td><td>55254.71</td></tr>
<tr><td>1465</td><td>A18</td><td>128</td><td>94.629624</td><td>442056.90</td><td>442056.90</td><td>57296.52</td><td>57296.52</td></tr>
<tr><td>1466</td><td>A18</td><td>129</td><td>94.9011</td><td>439154.73</td><td>439154.73</td><td>54778.17</td><td>54778.17</td></tr>
<tr><td>50</td><td>A2</td><td>3</td><td>60.695152</td><td>432940.32</td><td>432940.32</td><td>56539.42</td><td>56539.42</td></tr>
<tr><td>176</td><td>A2</td><td>129</td><td>94.9011</td><td>440932.58</td><td>440932.58</td><td>54851.93</td><td>54851.93</td></tr>
<tr><td>15399</td><td>J19</td><td>1</td><td>60.1522</td><td>442093.62</td><td>442093.62</td><td>55657.78</td><td>55657.78</td></tr>
<tr><td>15527</td><td>J19</td><td>129</td><td>94.9011</td><td>439584.83</td><td>439584.83</td><td>54340.16</td><td>54340.16</td></tr>
</table>

## Blocks by seed

One generator, NumPy's legacy `RandomState` (normal draws), with 118 seeds; each well is one block of 258 draws (two columns).

| seed | generator | wells (blocks) | cells | draws used | where (well: sheet rows) |
|---|---|---|---|---|---|
| 30 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E9: 6885-7013 |
| 86 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F17: 8949-9077 |
| 454 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C18: 4434-4562 |
| 471 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E12: 7014-7142 |
| 555 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I17: 13593-13721 |
| 660 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D17: 5853-5981 |
| 730 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C7: 3531-3659 |
| 732 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C3: 3273-3401 |
| 737 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F12: 8562-8690 |
| 960 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I13: 13335-13463 |
| 995 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F8: 8304-8432 |
| 1173 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F9: 8433-8561 |
| 1278 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G3: 9465-9593 |
| 1339 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A8: 564-692 |
| 1415 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D7: 5079-5207 |
| 1437 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E19: 7659-7787 |
| 1439 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G4: 9594-9722 |
| 1449 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I2: 12432-12560 |
| 1627 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D12: 5466-5594 |
| 1647 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B13: 2499-2627 |
| 1712 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D2: 4692-4820 |
| 1720 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G19: 10755-10883 |
| 1885 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C8: 3660-3788 |
| 1962 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F7: 8175-8303 |
| 2026 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A18: 1338-1466 |
| 2052 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C17: 4305-4433 |
| 2108 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E17: 7401-7529 |
| 2253 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J9: 14625-14753 |
| 2314 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E8: 6756-6884 |
| 2370 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F4: 8046-8174 |
| 2494 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G14: 10368-10496 |
| 2687 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G17: 10497-10625 |
| 2760 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B9: 2241-2369 |
| 2793 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D14: 5724-5852 |
| 2861 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C12: 3918-4046 |
| 2928 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J18: 15270-15398 |
| 3035 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B19: 3015-3143 |
| 3374 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E14: 7272-7400 |
| 3423 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J19: 15399-15527 |
| 3430 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J2: 13980-14108 |
| 3463 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A4: 306-434 |
| 3480 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C19: 4563-4691 |
| 3497 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G12: 10110-10238 |
| 3561 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C14: 4176-4304 |
| 3579 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G8: 9852-9980 |
| 3729 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H18: 12174-12302 |
| 3736 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E3: 6369-6497 |
| 3874 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E13: 7143-7271 |
| 3952 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A14: 1080-1208 |
| 4028 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E7: 6627-6755 |
| 4175 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E4: 6498-6626 |
| 4416 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E2: 6240-6368 |
| 4471 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H14: 11916-12044 |
| 4541 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J12: 14754-14882 |
| 4615 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G9: 9981-10109 |
| 4782 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I18: 13722-13850 |
| 4921 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B17: 2757-2885 |
| 4951 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J14: 15012-15140 |
| 5045 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C13: 4047-4175 |
| 5059 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H2: 10884-11012 |
| 5117 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A13: 951-1079 |
| 5120 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G7: 9723-9851 |
| 5123 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A12: 822-950 |
| 5175 | NumPy `RandomState` normal | 2 | 516 | 0-128, 129-257 | A19: 1467-1595; I12: 13206-13334 |
| 5245 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J7: 14367-14495 |
| 5324 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H19: 12303-12431 |
| 5417 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H17: 12045-12173 |
| 5758 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B14: 2628-2756 |
| 5769 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I8: 12948-13076 |
| 5772 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J13: 14883-15011 |
| 5774 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D18: 5982-6110 |
| 5788 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H13: 11787-11915 |
| 5828 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C4: 3402-3530 |
| 5862 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A3: 177-305 |
| 6011 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I14: 13464-13592 |
| 6031 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H12: 11658-11786 |
| 6206 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D19: 6111-6239 |
| 6290 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G2: 9336-9464 |
| 6385 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J3: 14109-14237 |
| 6457 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D8: 5208-5336 |
| 6497 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F14: 8820-8948 |
| 6522 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D3: 4821-4949 |
| 6548 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B12: 2370-2498 |
| 6595 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G13: 10239-10367 |
| 6633 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H7: 11271-11399 |
| 6836 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J8: 14496-14624 |
| 6938 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A9: 693-821 |
| 6996 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I4: 12690-12818 |
| 7019 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D4: 4950-5078 |
| 7089 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H4: 11142-11270 |
| 7133 | NumPy `RandomState` normal | 1 | 254 | 2-128, 131-257 | A2: 50-176 |
| 7210 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H9: 11529-11657 |
| 7211 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C9: 3789-3917 |
| 7215 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | J4: 14238-14366 |
| 7282 | NumPy `RandomState` normal | 2 | 516 | 0-128, 129-257 | B3: 1725-1853; J17: 15141-15269 |
| 7495 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B7: 1983-2111 |
| 7517 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F19: 9207-9335 |
| 7560 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B8: 2112-2240 |
| 7579 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B18: 2886-3014 |
| 7677 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | G18: 10626-10754 |
| 7750 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I3: 12561-12689 |
| 7966 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F18: 9078-9206 |
| 7990 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | C2: 3144-3272 |
| 8118 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B4: 1854-1982 |
| 8453 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D13: 5595-5723 |
| 8727 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H3: 11013-11141 |
| 8873 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A17: 1209-1337 |
| 9151 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | H8: 11400-11528 |
| 9213 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I9: 13077-13205 |
| 9239 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | E18: 7530-7658 |
| 9379 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I19: 13851-13979 |
| 9509 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | I7: 12819-12947 |
| 9754 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | D9: 5337-5465 |
| 9760 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F3: 7917-8045 |
| 9805 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F2: 7788-7916 |
| 9834 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | B2: 1596-1724 |
| 9960 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | F13: 8691-8819 |
| 9961 | NumPy `RandomState` normal | 1 | 258 | 0-128, 129-257 | A7: 435-563 |
| **total: 118 seeds** | | **120** | **30956** | | |

Each well restarts its own seed at draw 0, so the two wells that share a seed (5175: A19 and I12; 7282: B3 and J17) use the same draws. Well A2 does not use draws 0–1 and 129–130 (readings 1–2 are not in the sheet). The seeds do not follow the sheet order.


## Supporting observations (`python checks.py`)

1. **One layout for every well.** 119 wells have 129 readings; A2 has 127 (readings 3–129). All 120 wells share one Temperature sequence, evenly spaced by 0.271475–0.271476 °C and within 5e-7 of `linspace(60.1522, 94.9011, 129)`.
2. **The Derivative column runs opposite to the Fluorescence column.** In every well the Fluorescence rises across the melt peak, by +200,992 to +212,211 from 5 readings before to 5 readings after the Derivative maximum (120 of 120 wells). The Derivative correlates with −dF/dT at −0.96 to −0.98 per well, so it follows +dF/dT.
3. **The same curve shape in every well.** Away from the peak (readings 1–50 and 115–129) the Derivative averages 54,653 to 55,526 per well, with SD 1,074 to 1,703. The Derivative maximum is 182,317 to 188,317 in every well. The Fluorescence slope over readings 1–50 is −2,243 to −2,157 per reading.
4. **The melt temperature follows the gene in the plate map.** Fitted Tm: CD36 wells 83.085–83.297 °C (mean 83.203), Actin wells 82.382–82.644 °C (mean 82.509), each SD 0.056.
5. **Wells with the same seed share their noise.** A19 and I12 (seed 5175) have 80 of 129 identical Derivative cells; B3 and J17 (seed 7282) have 77. In both pairs the Fluorescence changes from one reading to the next are equal to within 0.01 over readings 1–50.
6. **The Ct values and the "7A Stats" sheet agree with each other.** ΔCt (CD36 minus Actin, means of three technical replicates) gives group means of 4.815, 4.853, 5.734 and 7.134, and a Welch's ANOVA of W = 31.17 (3, 8.325), p = 7.2e-5. The sheet prints the same means, "31.17 (3.000, 8.325)" and "<0.0001". The relative-expression column subtracts the constant 4.8 from each ΔCt (formula `=G30-4.8`); the Sham mean ΔCt is 4.8153.

## Figure comparison

The melt-curve values are not plotted in any figure of the article, so there is no figure overlay. The Fig. 7A legend describes an "RT-qPCR analysis of CD36 mRNA expression" and mentions no melt curve; the workbook computes relative expression from the Ct values (sheet "7A Ct Values", column "Rel. Exp"). The article is licensed CC BY-NC-ND 4.0.

## Not explained

- **How the 120 seeds and Tm values were chosen.** The seeds range from 30 to 9961 and two are repeated. `rngdetect screen` (version 0.6.1, default mode, 34,246 streams from 1,105 seeds) found no match for the seed list (`screen/seeds.csv`) or for the Tm values and their offsets from 83.2 / 82.5 °C (`screen/tm_rowmajor.csv`, `screen/tm_colmajor.csv`), each in sheet order and in plate-column order.
- **The Ct values.** The same screen found no match for the Ct values in sheet "7A Ct Values", which the workbook uses to compute relative expression: Actin and CD36 in sheet order, 60 values each (`screen/ct_by_gene.csv`), and three technical-replicate columns (`screen/ct_by_tech_rep.csv`). This repository makes no claim about them.
- **Readings 1–2 of well A2** are not in the sheet.

## Open checks

- Whether the authors hold the QuantStudio run file named in the sheet ("D:\ABI DATA\lsy\2024-04-14.eds") and the melt curves exported from it.
- The other Source Data workbooks of the article were not screened in this repository.
- An earlier version of the work (preprint or thesis) was not found or checked.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- The detector's own fit (the replay kit) modelled each matched block as `a + b·z` only and so missed by up to about 10 on values near 55,000; those misses are the tails of the Gaussian peak. With the peak term and each well's Tm added, every cell reproduces.
- `np.random.normal(0, 1, n)` and `RandomState.standard_normal(n)` give the same values. The legacy generator keeps the second value of each polar-method pair for the next call, so two calls of 129 draws (`generate.py`) give the same 258 values as one call of 258 (`replay.py`).
- The printed Temperature at reading 109 is stored in the workbook as 89.47158400000001.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Figure 7.xlsx [7A Melt Curve] Derivative, well A18 | `np.random.seed(2026)`, then `np.random.normal(55001.946987491065, 1400.0002040248964, 65)` | — | 0–64 | 0 of 64 |
| F1B2 | Figure 7.xlsx [7A Melt Curve] Derivative, well A18 | `np.random.seed(2026)`, then `np.random.normal(55003.9472597335, 1399.9977324767215, 129)` | — | 101–128 | 0 of 26 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `melt_curve.csv` | sheet "7A Melt Curve", A50:F15527, transcribed with sheet rows |
| `well_parameters.csv` | per well: plate-map gene and group, seed, Tm and the Tm range that reproduces the well |
| `ct_values.csv` | sheet "7A Ct Values", Ct values of Actin (rows 6–25) and CD36 (rows 30–49) |
| `generate.py` | the complete generating program (writes `melt_curve_generated.csv`) |
| `replay.py` | regenerates every cell, writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | published, generated and diff for Temperature, Fluorescence and Derivative, every row |
| `find_parameters.py` | finds each well's seed and Tm from the published cells and writes `well_parameters.csv` |
| `checks.py` | supporting observations 1–6 |
| `readme_tables.py` | builds the two tables in this README from `compare.csv` and `well_parameters.csv` |
| `screen/` | `rngdetect screen` inputs (CSV) and outputs (JSON, no hits) for the seeds, Tm values and Ct values |
| `requirements.txt` | NumPy, SciPy |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python find_parameters.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was partially supported by the National Natural Science Foundation of China (82300565, N.Z.; 8217020192, B.Z.), and by the Natural Science Foundation of Zhejiang Province (LQ24H020005, N.Z.), Medical Science and Technology Project of Zhejiang Province (2024KY108, N.Z.), Zhejiang Province Postdoctoral Special Research Project of China (ZJ2023069, N.Z.). Data deposition to the National Metabolomics Data Repository (Metabolomics Workbench) is supported by NIH grant U2C-DK119886 and OT2-OD030544."
