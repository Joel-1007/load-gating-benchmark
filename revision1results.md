# Results, revision 1

**Run:** 15 December 2026 on lidcns, 17:36 to 18:13. **Written:** 17 December 2026.
**Status:** for review by the project lead. This is the one confirmatory run, on data, protocol and code frozen beforehand (`freeze-1`).

All errors are the mean of daily mean absolute errors (MAE), and lower is better. France and Italy are in MW; the US data are in the dataset's own load units. "Stress days" are test days whose forecast temperature is unusually low or high (section 2).

## 1. Verdict

**The hypothesis is not supported.** The gate did not improve forecasts on stress days.

- The rule needed all 12 comparisons for France and Italy to pass. **One passed.** All six on stress days failed.
- On stress days the real gate's error was 3.6% higher than with no gate in France and 6.3% higher in Italy.
- On stress days the real gate was not measurably better than a gate fed shuffled values of the signal. So the timing of the signal made no detectable difference.
- The US replication shows no benefit either.
- Over all test days, the network without a gate had the lowest error of our models in all three datasets.

## 2. Data and settings

|  | France | Italy | US |
|---|---|---|---|
| Test period | 2024-2025 | 2024-2025 | 2010-2011 |
| Training days before the test | 2,462 | 2,517 | 1,065 |
| Validation days | 362 (2023) | 365 (2023) | 365 (2009) |
| Test days | 727 | 730 | 730 |
| Stress days (cold / hot) | 85 (32 / 53) | 56 (11 / 45) | 128 (64 / 64) |
| Calendar weeks with stress days | 30 | 18 | 38 |
| Cold / hot threshold | 1.4 / 28.8 °C | 4.2 / 32.1 °C | -1.6 / 32.2 °C |
| Temperature used | Forecast | Forecast | Observed (oracle) |
| Epochs chosen (limit 200) | 160 | 193 | 185 |

Each test month was forecast by networks retrained on all days complete before it, validation days included. Every network forecast is the mean of ten random seeds. The networks have about 8,700 parameters; the gate adds 64.

## 3. The confirmatory comparisons

Difference = real gate minus control, so **a positive number means the gate is worse**. The upper bound is one-sided 95%. A comparison passes if the upper bound is below the limit: zero on stress days, and 1% of the control's error on all days. The 90% range is descriptive and comes from a separate calculation, so its upper end can differ slightly from the upper bound.

### France

| Days | Control | Real gate | Control's error | Difference | Change | Upper bound | Limit | 90% range | Passed |
|---|---|---|---|---|---|---|---|---|---|
| Stress | No gate | 1,129 | 1,089 | +39.4 | +3.6% | 66.7 | 0.0 | 15.5 to 66.8 | No |
| Stress | Shuffled gate | 1,129 | 1,131 | -2.5 | -0.2% | 22.4 | 0.0 | -30.6 to 23.1 | No |
| Stress | Signal as input | 1,129 | 1,077 | +51.8 | +4.8% | 108.6 | 0.0 | -2.6 to 107.2 | No |
| All | No gate | 1,069 | 1,050 | +19.1 | +1.8% | 31.4 | 10.5 | 6.6 to 31.3 | No |
| All | Shuffled gate | 1,069 | 1,066 | +3.2 | +0.3% | 12.1 | 10.7 | -5.2 to 11.8 | No |
| All | Signal as input | 1,069 | 1,055 | +14.3 | +1.4% | 29.3 | 10.5 | -0.8 to 29.4 | No |

### Italy

| Days | Control | Real gate | Control's error | Difference | Change | Upper bound | Limit | 90% range | Passed |
|---|---|---|---|---|---|---|---|---|---|
| Stress | No gate | 776 | 730 | +45.9 | +6.3% | 84.3 | 0.0 | 5.7 to 86.0 | No |
| Stress | Shuffled gate | 776 | 759 | +17.4 | +2.3% | 54.7 | 0.0 | -17.1 to 56.1 | No |
| Stress | Signal as input | 776 | 769 | +6.7 | +0.9% | 39.5 | 0.0 | -26.6 to 40.3 | No |
| All | No gate | 693 | 685 | +8.6 | +1.3% | 17.7 | 6.8 | 0.0 to 17.8 | No |
| All | Shuffled gate | 693 | 699 | -6.0 | -0.9% | 1.8 | 7.0 | -13.6 to 2.0 | **Yes** |
| All | Signal as input | 693 | 686 | +7.1 | +1.0% | 14.7 | 6.9 | -0.2 to 15.2 | No |

### US (GEFCom2014) (secondary; not part of the verdict)

| Days | Control | Real gate | Control's error | Difference | Change | Upper bound | Limit | 90% range | Passed |
|---|---|---|---|---|---|---|---|---|---|
| Stress | No gate | 8.76 | 8.62 | +0.14 | +1.6% | 0.39 | 0.00 | -0.12 to 0.39 | No |
| Stress | Shuffled gate | 8.76 | 8.59 | +0.17 | +1.9% | 0.46 | 0.00 | -0.10 to 0.45 | No |
| Stress | Signal as input | 8.76 | 8.81 | -0.06 | -0.7% | 0.21 | 0.00 | -0.33 to 0.20 | No |
| All | No gate | 7.24 | 7.15 | +0.09 | +1.3% | 0.17 | 0.07 | 0.01 to 0.17 | No |
| All | Shuffled gate | 7.24 | 7.15 | +0.09 | +1.2% | 0.17 | 0.07 | 0.02 to 0.17 | No |
| All | Signal as input | 7.24 | 7.22 | +0.02 | +0.3% | 0.11 | 0.07 | -0.06 to 0.11 | No |

## 4. Every model

The lowest error among our own models is in bold (two entries if they are equal after rounding). The operator's forecast uses other information and may include later updates, so it is not a fair competitor. LightGBM was not tuned.

### MAE, France

| Model | All days (727) | Stress (85) | Cold (32) | Hot (53) |
|---|---|---|---|---|
| No gate | **1,050** | 1,089 | 1,609 | 775 |
| Signal as input | 1,055 | **1,077** | **1,590** | **767** |
| Constant gate | 1,064 | 1,123 | 1,685 | 783 |
| Shuffled gate | 1,066 | 1,131 | 1,685 | 796 |
| Real gate | 1,069 | 1,129 | 1,678 | 797 |
| LightGBM | 1,331 | 1,447 | 2,488 | 819 |
| Regression baseline | 1,930 | 2,370 | 3,174 | 1,884 |
| Same hour last week | 3,412 | 4,702 | 9,558 | 1,770 |
| Operator's forecast | 950 | 993 | 1,409 | 742 |

### MAE, Italy

| Model | All days (730) | Stress (56) | Cold (11) | Hot (45) |
|---|---|---|---|---|
| No gate | **685** | **730** | **432** | **803** |
| Signal as input | 686 | 769 | 474 | 842 |
| Constant gate | 693 | 742 | 469 | 809 |
| Real gate | 693 | 776 | 453 | 855 |
| Shuffled gate | 699 | 759 | 476 | 828 |
| LightGBM | 875 | 881 | 818 | 897 |
| Regression baseline | 1,740 | 2,175 | 1,134 | 2,430 |
| Same hour last week | 1,992 | 2,644 | 2,734 | 2,623 |
| Operator's forecast | 704 | 682 | 513 | 724 |

### MAE, US (GEFCom2014)

| Model | All days (730) | Stress (128) | Cold (64) | Hot (64) |
|---|---|---|---|---|
| No gate | **7.15** | 8.62 | 9.32 | **7.92** |
| Shuffled gate | **7.15** | **8.59** | **9.09** | 8.09 |
| Constant gate | 7.18 | 8.69 | 9.29 | 8.10 |
| Signal as input | 7.22 | 8.81 | 9.40 | 8.23 |
| Real gate | 7.24 | 8.76 | 9.46 | 8.05 |
| LightGBM | 7.83 | 10.12 | 10.75 | 9.48 |
| Regression baseline | 10.94 | 9.90 | 9.70 | 10.09 |
| Same hour last week | 27.12 | 35.45 | 41.99 | 28.91 |

### RMSE, France

| Model | All days (727) | Stress (85) | Cold (32) | Hot (53) |
|---|---|---|---|---|
| No gate | **1,447** | 1,508 | **2,012** | 1,097 |
| Signal as input | 1,459 | **1,505** | 2,023 | **1,077** |
| Shuffled gate | 1,463 | 1,566 | 2,100 | 1,128 |
| Constant gate | 1,464 | 1,557 | 2,093 | 1,115 |
| Real gate | 1,471 | 1,558 | 2,084 | 1,127 |
| LightGBM | 1,870 | 2,181 | 3,253 | 1,113 |
| Regression baseline | 2,676 | 3,087 | 4,086 | 2,281 |
| Same hour last week | 5,044 | 7,462 | 11,805 | 2,273 |
| Operator's forecast | 1,273 | 1,361 | 1,853 | 947 |

### RMSE, Italy

| Model | All days (730) | Stress (56) | Cold (11) | Hot (45) |
|---|---|---|---|---|
| Signal as input | **1,012** | 1,186 | 649 | 1,283 |
| No gate | 1,016 | **1,117** | **582** | **1,212** |
| Constant gate | 1,034 | 1,148 | 639 | 1,241 |
| Real gate | 1,035 | 1,190 | 606 | 1,293 |
| Shuffled gate | 1,046 | 1,164 | 653 | 1,258 |
| LightGBM | 1,289 | 1,256 | 1,257 | 1,256 |
| Regression baseline | 2,667 | 3,063 | 1,350 | 3,350 |
| Same hour last week | 3,202 | 3,555 | 4,240 | 3,367 |
| Operator's forecast | 982 | 901 | 659 | 950 |

### RMSE, US (GEFCom2014)

| Model | All days (730) | Stress (128) | Cold (64) | Hot (64) |
|---|---|---|---|---|
| No gate | **11.44** | 11.61 | 12.47 | **10.69** |
| Shuffled gate | 11.45 | **11.50** | **12.17** | 10.79 |
| Signal as input | 11.48 | 11.79 | 12.41 | 11.12 |
| Constant gate | 11.50 | 11.67 | 12.43 | 10.86 |
| Real gate | 11.57 | 11.77 | 12.53 | 10.96 |
| LightGBM | 12.34 | 13.88 | 15.08 | 12.55 |
| Regression baseline | 15.43 | 12.90 | 12.66 | 13.13 |
| Same hour last week | 37.48 | 46.48 | 54.12 | 37.32 |

## 5. Results by random seed

Stress-day MAE of each single seed. The confirmatory result uses the mean forecast of the ten seeds, whose error is lower than that of a typical single seed.

### France

| Seed | Real gate | No gate | Shuffled gate | Signal as input | Constant gate |
|---|---|---|---|---|---|
| 0 | 1,184 | 1,190 | 1,236 | 1,137 | 1,189 |
| 1 | 1,288 | 1,188 | 1,242 | 1,295 | 1,282 |
| 2 | 1,312 | 1,232 | 1,263 | 1,180 | 1,267 |
| 3 | 1,169 | 1,190 | 1,159 | 1,228 | 1,112 |
| 4 | 1,225 | 1,130 | 1,209 | 1,122 | 1,193 |
| 5 | 1,265 | 1,163 | 1,210 | 1,191 | 1,257 |
| 6 | 1,194 | 1,215 | 1,207 | 1,196 | 1,206 |
| 7 | 1,295 | 1,366 | 1,287 | 1,323 | 1,303 |
| 8 | 1,133 | 1,128 | 1,196 | 1,116 | 1,151 |
| 9 | 1,196 | 1,165 | 1,270 | 1,170 | 1,232 |
| **Mean of seeds** | 1,226 | 1,197 | 1,228 | 1,196 | 1,219 |
| **Ten-seed forecast** | 1,129 | 1,089 | 1,131 | 1,077 | 1,123 |

### Italy

| Seed | Real gate | No gate | Shuffled gate | Signal as input | Constant gate |
|---|---|---|---|---|---|
| 0 | 843 | 830 | 767 | 942 | 798 |
| 1 | 832 | 873 | 885 | 878 | 855 |
| 2 | 879 | 902 | 935 | 932 | 866 |
| 3 | 864 | 834 | 914 | 866 | 865 |
| 4 | 833 | 763 | 825 | 857 | 814 |
| 5 | 928 | 898 | 909 | 913 | 862 |
| 6 | 822 | 828 | 832 | 890 | 767 |
| 7 | 817 | 825 | 813 | 879 | 857 |
| 8 | 796 | 797 | 841 | 806 | 794 |
| 9 | 831 | 822 | 800 | 827 | 773 |
| **Mean of seeds** | 845 | 837 | 852 | 879 | 825 |
| **Ten-seed forecast** | 776 | 730 | 759 | 769 | 742 |

### US (GEFCom2014)

| Seed | Real gate | No gate | Shuffled gate | Signal as input | Constant gate |
|---|---|---|---|---|---|
| 0 | 9.64 | 10.22 | 9.50 | 9.70 | 10.38 |
| 1 | 10.03 | 9.13 | 9.37 | 10.27 | 9.43 |
| 2 | 9.70 | 10.02 | 9.30 | 9.50 | 9.55 |
| 3 | 9.01 | 8.51 | 9.00 | 9.56 | 9.01 |
| 4 | 9.29 | 9.51 | 9.86 | 9.89 | 9.84 |
| 5 | 10.25 | 10.29 | 9.78 | 10.09 | 9.83 |
| 6 | 9.47 | 9.63 | 9.52 | 10.07 | 9.31 |
| 7 | 10.05 | 9.37 | 10.32 | 10.52 | 9.76 |
| 8 | 9.64 | 9.73 | 9.57 | 9.69 | 9.34 |
| 9 | 9.81 | 9.55 | 9.37 | 9.26 | 9.23 |
| **Mean of seeds** | 9.69 | 9.60 | 9.56 | 9.86 | 9.57 |
| **Ten-seed forecast** | 8.76 | 8.62 | 8.59 | 8.81 | 8.69 |

Share of seeds in which the real gate beat each control on stress days:

| Control | France | Italy | US (GEFCom2014) |
|---|---|---|---|
| No gate | 4 of 10 | 5 of 10 | 6 of 10 |
| Shuffled gate | 4 of 10 | 5 of 10 | 3 of 10 |
| Signal as input | 4 of 10 | 8 of 10 | 7 of 10 |

## 6. Choosing the number of epochs

Validation MAE of the ten-seed forecast (2023; 2009 for the US). The number was chosen by the average over these four networks and used for all five.

### France

| Epochs | Real gate | No gate | Shuffled gate | Signal as input | Average |
|---|---|---|---|---|---|
| 1 | 2,805 | 2,527 | 2,806 | 2,515 | 2,663 |
| 10 | 1,704 | 1,671 | 1,700 | 1,686 | 1,691 |
| 25 | 1,539 | 1,497 | 1,533 | 1,485 | 1,514 |
| 50 | 1,396 | 1,364 | 1,386 | 1,346 | 1,373 |
| 100 | 1,322 | 1,330 | 1,326 | 1,330 | 1,327 |
| 150 | 1,318 | 1,330 | 1,321 | 1,331 | 1,325 |
| **160 (chosen)** | 1,285 | 1,297 | 1,298 | 1,309 | 1,298 |
| 200 | 1,307 | 1,323 | 1,327 | 1,332 | 1,322 |

### Italy

| Epochs | Real gate | No gate | Shuffled gate | Signal as input | Average |
|---|---|---|---|---|---|
| 1 | 2,086 | 1,872 | 2,098 | 1,853 | 1,977 |
| 10 | 889 | 823 | 881 | 832 | 856 |
| 25 | 738 | 718 | 738 | 716 | 728 |
| 50 | 679 | 663 | 684 | 666 | 673 |
| 100 | 643 | 640 | 642 | 656 | 645 |
| 150 | 642 | 635 | 638 | 648 | 640 |
| **193 (chosen)** | 619 | 627 | 625 | 636 | 627 |
| 200 | 632 | 631 | 641 | 645 | 637 |

### US (GEFCom2014)

| Epochs | Real gate | No gate | Shuffled gate | Signal as input | Average |
|---|---|---|---|---|---|
| 1 | 26.06 | 22.66 | 26.08 | 22.67 | 24.37 |
| 10 | 9.40 | 8.76 | 9.40 | 8.86 | 9.10 |
| 25 | 8.18 | 8.14 | 8.21 | 8.06 | 8.15 |
| 50 | 7.72 | 7.79 | 7.82 | 7.65 | 7.75 |
| 100 | 7.62 | 7.69 | 7.77 | 7.39 | 7.62 |
| 150 | 7.32 | 7.63 | 7.44 | 7.35 | 7.44 |
| **185 (chosen)** | 7.20 | 7.29 | 7.35 | 7.18 | 7.26 |
| 200 | 7.31 | 7.58 | 7.40 | 7.27 | 7.39 |

The chosen numbers lie close to the limit of 200, above all in Italy (193), so longer training might have changed the errors somewhat.

## 7. The gate signal

The signal is the standard deviation of the baseline's errors over a week, standardised on the training period.

| Standardised signal in the test period | France | Italy | US (GEFCom2014) |
|---|---|---|---|
| Mean | 0.05 | -0.03 | 0.56 |
| Standard deviation | 0.92 | 0.94 | 2.26 |
| Lowest | -1.38 | -1.02 | -2.51 |
| Median | -0.09 | -0.40 | 0.22 |
| Highest | 3.33 | 3.73 | 21.55 |

The highest US value, 21.6, is on 2011-08-30, two days after load fell to about a tenth of its usual level on 28 August 2011. The training data contain nothing similar (highest training value 3.8).

## 8. Error by hour of the day

MAE by local clock hour.

### France, all test days

| Hour | Real gate | No gate | Shuffled gate | Signal as input | Constant gate | LightGBM |
|---|---|---|---|---|---|---|
| 00:00 | 772 | 760 | 753 | 764 | 759 | 905 |
| 01:00 | 804 | 795 | 791 | 784 | 792 | 886 |
| 02:00 | 833 | 817 | 824 | 812 | 826 | 936 |
| 03:00 | 811 | 808 | 806 | 798 | 807 | 941 |
| 04:00 | 767 | 760 | 762 | 747 | 766 | 873 |
| 05:00 | 784 | 766 | 797 | 761 | 788 | 1,029 |
| 06:00 | 949 | 910 | 961 | 922 | 950 | 1,243 |
| 07:00 | 1,063 | 1,038 | 1,069 | 1,041 | 1,062 | 1,479 |
| 08:00 | 1,069 | 1,051 | 1,073 | 1,057 | 1,075 | 1,408 |
| 09:00 | 1,107 | 1,088 | 1,110 | 1,091 | 1,109 | 1,460 |
| 10:00 | 1,173 | 1,159 | 1,178 | 1,161 | 1,172 | 1,424 |
| 11:00 | 1,227 | 1,205 | 1,224 | 1,212 | 1,221 | 1,447 |
| 12:00 | 1,240 | 1,222 | 1,246 | 1,228 | 1,240 | 1,527 |
| 13:00 | 1,278 | 1,261 | 1,272 | 1,264 | 1,271 | 1,536 |
| 14:00 | 1,299 | 1,283 | 1,294 | 1,296 | 1,298 | 1,600 |
| 15:00 | 1,323 | 1,301 | 1,318 | 1,315 | 1,317 | 1,583 |
| 16:00 | 1,304 | 1,284 | 1,292 | 1,291 | 1,290 | 1,562 |
| 17:00 | 1,208 | 1,200 | 1,212 | 1,200 | 1,211 | 1,554 |
| 18:00 | 1,218 | 1,182 | 1,209 | 1,210 | 1,203 | 1,712 |
| 19:00 | 1,182 | 1,148 | 1,178 | 1,172 | 1,174 | 1,624 |
| 20:00 | 1,207 | 1,192 | 1,197 | 1,199 | 1,195 | 1,449 |
| 21:00 | 1,062 | 1,052 | 1,047 | 1,044 | 1,053 | 1,279 |
| 22:00 | 915 | 896 | 908 | 899 | 909 | 1,112 |
| 23:00 | 1,059 | 1,019 | 1,055 | 1,046 | 1,047 | 1,372 |

### Italy, all test days

| Hour | Real gate | No gate | Shuffled gate | Signal as input | Constant gate | LightGBM |
|---|---|---|---|---|---|---|
| 00:00 | 332 | 334 | 339 | 331 | 337 | 395 |
| 01:00 | 328 | 332 | 334 | 328 | 334 | 403 |
| 02:00 | 325 | 329 | 330 | 326 | 330 | 396 |
| 03:00 | 322 | 325 | 327 | 323 | 327 | 387 |
| 04:00 | 326 | 325 | 328 | 325 | 327 | 382 |
| 05:00 | 330 | 330 | 335 | 332 | 333 | 419 |
| 06:00 | 429 | 424 | 434 | 431 | 431 | 573 |
| 07:00 | 533 | 525 | 538 | 530 | 533 | 698 |
| 08:00 | 676 | 669 | 677 | 669 | 677 | 884 |
| 09:00 | 827 | 817 | 834 | 823 | 825 | 1,049 |
| 10:00 | 929 | 925 | 940 | 934 | 932 | 1,193 |
| 11:00 | 1,063 | 1,050 | 1,071 | 1,056 | 1,064 | 1,383 |
| 12:00 | 1,076 | 1,065 | 1,082 | 1,065 | 1,068 | 1,404 |
| 13:00 | 1,104 | 1,089 | 1,111 | 1,090 | 1,098 | 1,415 |
| 14:00 | 1,136 | 1,116 | 1,144 | 1,114 | 1,134 | 1,454 |
| 15:00 | 1,138 | 1,110 | 1,143 | 1,114 | 1,134 | 1,382 |
| 16:00 | 1,103 | 1,073 | 1,106 | 1,083 | 1,092 | 1,301 |
| 17:00 | 943 | 908 | 946 | 919 | 935 | 1,158 |
| 18:00 | 767 | 751 | 774 | 754 | 764 | 979 |
| 19:00 | 690 | 675 | 688 | 668 | 680 | 859 |
| 20:00 | 629 | 627 | 644 | 626 | 633 | 814 |
| 21:00 | 599 | 600 | 606 | 596 | 600 | 763 |
| 22:00 | 533 | 531 | 541 | 533 | 534 | 682 |
| 23:00 | 494 | 498 | 505 | 494 | 500 | 620 |

### US (GEFCom2014), all test days

| Hour | Real gate | No gate | Shuffled gate | Signal as input | Constant gate | LightGBM |
|---|---|---|---|---|---|---|
| 00:00 | 6.69 | 6.56 | 6.62 | 6.58 | 6.68 | 7.02 |
| 01:00 | 6.26 | 6.18 | 6.25 | 6.18 | 6.27 | 6.63 |
| 02:00 | 6.03 | 5.95 | 6.00 | 5.96 | 6.02 | 6.31 |
| 03:00 | 5.79 | 5.76 | 5.79 | 5.76 | 5.80 | 6.04 |
| 04:00 | 5.63 | 5.56 | 5.59 | 5.57 | 5.60 | 6.08 |
| 05:00 | 5.64 | 5.62 | 5.62 | 5.62 | 5.65 | 6.38 |
| 06:00 | 6.07 | 6.15 | 6.11 | 6.13 | 6.13 | 7.02 |
| 07:00 | 5.92 | 5.95 | 5.94 | 5.96 | 5.97 | 6.68 |
| 08:00 | 6.02 | 6.12 | 6.05 | 6.11 | 6.06 | 6.79 |
| 09:00 | 6.39 | 6.49 | 6.41 | 6.51 | 6.41 | 7.46 |
| 10:00 | 7.11 | 7.08 | 7.03 | 7.14 | 7.05 | 7.86 |
| 11:00 | 7.64 | 7.53 | 7.51 | 7.65 | 7.51 | 8.29 |
| 12:00 | 7.93 | 7.72 | 7.72 | 7.98 | 7.74 | 8.60 |
| 13:00 | 8.31 | 8.09 | 8.06 | 8.39 | 8.09 | 8.89 |
| 14:00 | 8.61 | 8.39 | 8.34 | 8.69 | 8.40 | 9.24 |
| 15:00 | 8.97 | 8.74 | 8.72 | 9.01 | 8.78 | 9.71 |
| 16:00 | 9.22 | 9.01 | 9.01 | 9.21 | 9.07 | 9.74 |
| 17:00 | 9.39 | 9.07 | 9.21 | 9.20 | 9.23 | 9.95 |
| 18:00 | 8.83 | 8.65 | 8.67 | 8.68 | 8.71 | 9.50 |
| 19:00 | 8.27 | 8.12 | 8.18 | 8.20 | 8.18 | 8.77 |
| 20:00 | 7.68 | 7.62 | 7.65 | 7.61 | 7.70 | 8.35 |
| 21:00 | 7.48 | 7.43 | 7.44 | 7.42 | 7.49 | 8.11 |
| 22:00 | 7.09 | 7.06 | 7.06 | 6.99 | 7.07 | 7.57 |
| 23:00 | 6.82 | 6.72 | 6.71 | 6.67 | 6.74 | 7.01 |

### France, stress days

| Hour | Real gate | No gate | Shuffled gate | Signal as input | Constant gate | LightGBM |
|---|---|---|---|---|---|---|
| 00:00 | 671 | 616 | 658 | 641 | 643 | 765 |
| 01:00 | 668 | 620 | 651 | 640 | 643 | 793 |
| 02:00 | 666 | 638 | 655 | 639 | 651 | 794 |
| 03:00 | 667 | 651 | 653 | 637 | 652 | 746 |
| 04:00 | 671 | 671 | 663 | 662 | 673 | 809 |
| 05:00 | 732 | 745 | 733 | 710 | 732 | 888 |
| 06:00 | 884 | 884 | 886 | 836 | 877 | 987 |
| 07:00 | 1,044 | 1,041 | 1,053 | 964 | 1,025 | 1,268 |
| 08:00 | 1,144 | 1,108 | 1,143 | 1,040 | 1,129 | 1,243 |
| 09:00 | 1,175 | 1,122 | 1,186 | 1,064 | 1,170 | 1,576 |
| 10:00 | 1,235 | 1,173 | 1,260 | 1,150 | 1,248 | 1,615 |
| 11:00 | 1,326 | 1,265 | 1,350 | 1,256 | 1,339 | 1,672 |
| 12:00 | 1,396 | 1,354 | 1,409 | 1,346 | 1,398 | 1,868 |
| 13:00 | 1,518 | 1,463 | 1,518 | 1,433 | 1,515 | 1,908 |
| 14:00 | 1,556 | 1,528 | 1,580 | 1,526 | 1,571 | 2,222 |
| 15:00 | 1,581 | 1,562 | 1,620 | 1,559 | 1,616 | 2,147 |
| 16:00 | 1,522 | 1,486 | 1,526 | 1,492 | 1,540 | 2,137 |
| 17:00 | 1,391 | 1,342 | 1,385 | 1,341 | 1,402 | 2,039 |
| 18:00 | 1,320 | 1,260 | 1,328 | 1,227 | 1,317 | 1,881 |
| 19:00 | 1,299 | 1,248 | 1,308 | 1,247 | 1,286 | 1,830 |
| 20:00 | 1,287 | 1,231 | 1,283 | 1,239 | 1,278 | 1,584 |
| 21:00 | 1,141 | 1,084 | 1,138 | 1,114 | 1,132 | 1,397 |
| 22:00 | 1,078 | 1,013 | 1,075 | 1,032 | 1,050 | 1,249 |
| 23:00 | 1,109 | 1,034 | 1,085 | 1,043 | 1,059 | 1,317 |

### Italy, stress days

| Hour | Real gate | No gate | Shuffled gate | Signal as input | Constant gate | LightGBM |
|---|---|---|---|---|---|---|
| 00:00 | 360 | 404 | 402 | 382 | 396 | 480 |
| 01:00 | 369 | 408 | 418 | 381 | 402 | 508 |
| 02:00 | 368 | 398 | 409 | 382 | 401 | 455 |
| 03:00 | 369 | 398 | 408 | 381 | 402 | 450 |
| 04:00 | 359 | 358 | 367 | 354 | 370 | 438 |
| 05:00 | 363 | 361 | 386 | 377 | 366 | 466 |
| 06:00 | 467 | 446 | 486 | 486 | 458 | 686 |
| 07:00 | 587 | 568 | 595 | 590 | 563 | 742 |
| 08:00 | 807 | 759 | 801 | 817 | 768 | 853 |
| 09:00 | 963 | 882 | 954 | 963 | 894 | 990 |
| 10:00 | 1,133 | 1,040 | 1,082 | 1,131 | 1,052 | 1,055 |
| 11:00 | 1,306 | 1,188 | 1,225 | 1,273 | 1,216 | 1,350 |
| 12:00 | 1,214 | 1,088 | 1,132 | 1,177 | 1,105 | 1,177 |
| 13:00 | 1,162 | 1,037 | 1,074 | 1,121 | 1,060 | 1,286 |
| 14:00 | 1,236 | 1,093 | 1,142 | 1,195 | 1,127 | 1,141 |
| 15:00 | 1,258 | 1,099 | 1,145 | 1,187 | 1,121 | 1,269 |
| 16:00 | 1,213 | 1,080 | 1,108 | 1,188 | 1,079 | 1,147 |
| 17:00 | 970 | 858 | 889 | 961 | 875 | 1,262 |
| 18:00 | 729 | 716 | 742 | 718 | 721 | 1,030 |
| 19:00 | 710 | 697 | 728 | 685 | 713 | 828 |
| 20:00 | 700 | 688 | 731 | 715 | 715 | 1,088 |
| 21:00 | 664 | 660 | 670 | 672 | 673 | 865 |
| 22:00 | 663 | 640 | 649 | 672 | 654 | 805 |
| 23:00 | 661 | 659 | 668 | 660 | 671 | 777 |

### US (GEFCom2014), stress days

| Hour | Real gate | No gate | Shuffled gate | Signal as input | Constant gate | LightGBM |
|---|---|---|---|---|---|---|
| 00:00 | 8.69 | 8.54 | 8.54 | 8.78 | 8.76 | 9.52 |
| 01:00 | 8.16 | 7.95 | 8.10 | 8.22 | 8.25 | 8.75 |
| 02:00 | 7.64 | 7.48 | 7.58 | 7.66 | 7.66 | 7.78 |
| 03:00 | 6.99 | 6.89 | 7.02 | 7.06 | 7.07 | 7.29 |
| 04:00 | 6.50 | 6.42 | 6.45 | 6.50 | 6.49 | 7.08 |
| 05:00 | 6.07 | 6.06 | 6.10 | 6.14 | 6.13 | 6.70 |
| 06:00 | 6.23 | 6.30 | 6.47 | 6.43 | 6.42 | 7.56 |
| 07:00 | 5.89 | 5.98 | 6.20 | 5.94 | 6.07 | 7.19 |
| 08:00 | 6.83 | 6.95 | 7.00 | 6.89 | 7.02 | 8.67 |
| 09:00 | 7.91 | 7.89 | 7.95 | 8.06 | 7.86 | 9.98 |
| 10:00 | 9.48 | 9.25 | 9.26 | 9.41 | 9.19 | 11.51 |
| 11:00 | 10.00 | 9.88 | 9.89 | 10.16 | 9.83 | 11.89 |
| 12:00 | 10.02 | 9.86 | 9.82 | 10.25 | 9.79 | 12.25 |
| 13:00 | 10.06 | 9.76 | 9.70 | 10.36 | 9.70 | 12.11 |
| 14:00 | 10.25 | 9.94 | 9.68 | 10.50 | 9.80 | 12.41 |
| 15:00 | 10.59 | 10.30 | 10.07 | 10.83 | 10.28 | 12.63 |
| 16:00 | 11.02 | 10.75 | 10.44 | 11.24 | 10.71 | 13.25 |
| 17:00 | 11.24 | 10.89 | 10.65 | 11.15 | 10.95 | 12.98 |
| 18:00 | 9.72 | 9.58 | 9.36 | 9.64 | 9.63 | 11.64 |
| 19:00 | 9.58 | 9.28 | 9.31 | 9.48 | 9.54 | 10.77 |
| 20:00 | 9.16 | 9.13 | 9.09 | 9.12 | 9.31 | 10.49 |
| 21:00 | 9.26 | 9.18 | 9.04 | 9.24 | 9.36 | 10.43 |
| 22:00 | 9.42 | 9.28 | 9.15 | 9.23 | 9.31 | 9.94 |
| 23:00 | 9.47 | 9.32 | 9.28 | 9.22 | 9.44 | 10.04 |

## 9. What the results do and do not show

**Supported by the results**

- This gate, driven by this signal, does not help this network on stress days.
- Its small deficit against no gate on stress days is consistent in France and Italy: the 90% range lies above zero in both.
- Over all test days, the networks have clearly lower MAE than the regression baseline and untuned LightGBM. On hot days in France and Italy the gap to LightGBM is small, and by RMSE LightGBM is sometimes better.

**Possible explanations, not tested**

- The network already sees recent load and tomorrow's temperature, so the signal may add little.
- The signal looks back over a week and cannot announce an unusual day.
- The gate is one more thing to learn, without useful information in return.

**Limits**

- Italy has only 18 stress weeks, and 6 cold ones, so its estimates are imprecise.
- Thirteen stress weeks are common to France and Italy, so the two tests are not fully independent.
- The load values are the latest revised ones, not those known at the time.
- The result covers one signal and one small network, not gating in general.
- The comparison between networks and LightGBM is descriptive: LightGBM was not tuned.

## 10. Checks

- All 5,508 frozen files were unchanged before and after the run.
- The result files on lidcns and the Mac have matching checksums.
- A second calculation from the saved forecasts and the raw load gives the same verdict for every comparison.

- Hours missing from a forecast: one, in the Italian operator's forecast. None in any of our models.

## 11. If the code or models change

The 2024-2025 test results have now been seen. Any later model judged on the same days is **exploratory** and has to be labelled that way. This result stays as it is. A new confirmatory claim needs unseen data, such as 2026, with a new freeze beforehand.

## 12. Files

| File in `results/FR`, `IT` and `GEFCOM` | Contents |
|---|---|
| `comparison.csv` | Section 3 |
| `accuracy.csv` | Section 4 |
| `stress_mae_by_seed.csv` | Section 5 |
| `validation_mae_by_epoch.csv` | Section 6, every epoch from 1 to 200 |
| `gate_signal.csv` | Section 7, every day |
| `mae_by_hour_all.csv`, `mae_by_hour_stress.csv` | Section 8, all models |
| `daily_mae.csv` | Error of every model on every test day |
| `run.json`, `lightgbm_parameters.json` | Settings and versions |

The verdict is in `results/verdict.txt` and the second calculation in `results/verification.txt`. The forecasts themselves (`months/`) are on the Mac and lidcns, not in Git.
