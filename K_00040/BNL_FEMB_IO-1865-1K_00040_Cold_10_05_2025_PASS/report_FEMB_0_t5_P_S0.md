

# <span style="color: green;"> FEMB # BNL_FEMB_IO-1865-1K_00040	      PASS	    ALL Quality Control</span>



## INPUT INFORMATION &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; BNL_FEMB_IO-1865-1K_00040
|tester|env|toytpc|note|femb id|UTC_Date|
|---|---|---|---|---|---|
|lke|Cold|PCB_Based|QC test|{'femb0': 'BNL_FEMB_IO-1865-1K_00040', 'femb1': 'BNL_FEMB_IO-1865-1K_00035'}|10_05_2025_23_37_15|

## Test Content
[Chapter_5](#item5)&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: green;">Item_05 RMS Evaluation&nbsp;&nbsp;&nbsp;&nbsp; < Pass ></span>

------
------
### </span><span id="item5"> Chapter_5 </span>&nbsp;&nbsp;&nbsp;&nbsp; <span style = "color : green;">Noise Evaluation    < Pass ></span>
#### 1. Noise at SE OFF &nbsp;&nbsp;&nbsp;&nbsp; 200 mV & 900 mV
<img src="./RMS/SE_200_900_mV_RMS_ErrorBar.png" alt="picture" height="350">

#### 2. Noise at SE ON and DIFF &nbsp;&nbsp;&nbsp;&nbsp; 200 mV & 900 mV
<img src="./RMS/SEON_DIFF_200_900_mV_RMS_ErrorBar.png" alt="picture" height="350">

#### 3. Noise at Leakage Current with SE OFF &nbsp;&nbsp;&nbsp;&nbsp; 200 mV
<img src="./RMS/SELC_200_2us_ErrorBar.png" alt="picture" height="350">

<details>


#### All_200mVBL_Configuration
| |  | | | | | | |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | 200 mV | | | | | | |
| interface | SE OFF | | | | SE ON | DIFF | SE Leakage Current |
| peak time | 0.5 us | 1 us | 2 us | 3 us | 2 us | 2 us | 2 us 14 mVfC  |
| 4.7 mV |  _4_7 | _4_7 | _4_7 | _4_7 | _4_7 | _4_7 | 14_0  |
| 7.8 mV |  _7_8 | _7_8 | _7_8 | _7_8 | _7_8 | _7_8 | 14_0  |
| 14 mV |  14_0 | 14_0 | 14_0 | 14_0 | 14_0 | 14_0 | 14_0  |
| 25 mV |  25_0 | 25_0 | 25_0 | 25_0 | 25_0 | 25_0 | 14_0  |


#### All_900mVBL_Configuration
| |  | | | | | | |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | 900 mV | | | | | | | |
| interface | SE OFF | | | | SE ON | DIFF | |
| peak time | 0.5 us | 1 us | 2 us | 3 us | 2 us | 2 us | |
| 4.7 mV |  _4_7 | _4_7 | _4_7 | _4_7 | _4_7 | _4_7 | |
| 7.8 mV |  _7_8 | _7_8 | _7_8 | _7_8 | _7_8 | _7_8 | |
| 14 mV |  14_0 | 14_0 | 14_0 | 14_0 | 14_0 | 14_0 | |
| 25 mV |  25_0 | 25_0 | 25_0 | 25_0 | 25_0 | 25_0 | |

![ped](./RMS/200mV_All_Configuration.png)
#### All_900mVBL_Configuration
![ped](./RMS/900mV_All_Configuration.png)
#### Noise Report
[PDF](./RMS/report.pdf)
</details>

