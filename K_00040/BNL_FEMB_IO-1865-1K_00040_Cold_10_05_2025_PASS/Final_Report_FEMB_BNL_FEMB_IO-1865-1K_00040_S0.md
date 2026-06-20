

# <span style="color: dark;"> FEMB # BNL_FEMB_IO-1865-1K_00040	       Quality Control in Test </span>



## INPUT INFORMATION &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; FEMB ID 0
|tester|env|toytpc|note|femb id|UTC_Date|
|---|---|---|---|---|---|
|lke|Cold|PCB_Based|QC test|{'femb0': 'BNL_FEMB_IO-1865-1K_00040', 'femb1': 'BNL_FEMB_IO-1865-1K_00035'}|10_05_2025_23_37_15|

## Test Content
&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_01 POWER CONSUMPTION&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_02 Power Cycle&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_03 FE Pulse Response at Different Leakage Current Setting&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_04 Pulse Response&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: green;">Item_05 Noise Evaluation&nbsp;&nbsp;&nbsp;&nbsp; [Pass](./report_FEMB_0_t5_P_S0.md)</span>

&nbsp;&nbsp;&nbsp;&nbsp; &nbsp;&nbsp;&nbsp;&nbsp; Noise is in the accepted range. 

&nbsp;&nbsp;&nbsp;&nbsp; &nbsp;&nbsp;&nbsp;&nbsp; Each FE channel presents noise level under Cd ~100 pF. Indicate the route from FE input connnector to FE ASIC input is good

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_06 Cali_1 configuration SE_OFF 200 mV&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_07 Cali_2 configuration SE_OFF 900 mV&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_08 Cali_3 SGP1 SE_OFF 200 mV&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_09 Cali_4 SGP1 SE_OFF 900 mV&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_10 FE Monitor&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_11 FE DAC Linearity Monitor via WIB ADC&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_12 ColdADC ref_voltage Linearity&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

| Voltage   | LSB   | Range   | INL   | Status   |
|-----------|-------|---------|-------|----------|
| Vrefp     | LSB   | Range   | INL   | PASS     |
| Vrefn     | LSB   | Range   | INL   | PASS     |
| Vcmi      | LSB   | Range   | INL   | PASS     |
| Vcmo      | LSB   | Range   | INL   | PASS     |

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_13 External Pulse Calibration 900mV baseline&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_14 External Pulse Calibration 200mV baseline&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_15 ColdADC_sync_pat_report&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_16 PLL_scan_report&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

&nbsp;&nbsp;&nbsp;&nbsp; <span style="color: gray;">Item_17 Regulator Output Monitor&nbsp;&nbsp;&nbsp;&nbsp; < No Test ></span>

------
Noise Measurement 14mV/fC, 2 us, SE OFF, 200 & 900 mV BL:

<img src="./RMS/SE_200_900_mV_RMS_ErrorBar.png" alt="picture" height="500">

------
Made by Lingyun Ke
