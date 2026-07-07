#!/usr/bin/env python
# coding: utf-8

#%%

# Modeling of the Alkaline Oxidation (AlkOx) and Fibre Liberation First (FLF) process.
# Reference for the AlkOx process: 
# "Nagano1976, US4045279"
# Servaes2017 https://doi.org/10.1016/j.indcrop.2016.10.005
# FLF is based on unpublished data
# Author of script: Nikolai P. Ponomarev

print("Modeling of the Alkaline Oxidation (AlkOx)")
print("and Fibre Liberation First (FLF) process.")
print("Reference for the AlkOx process:")
print("Nagano1976, US4045279") 
print("Servaes2017, https://doi.org/10.1016/j.indcrop.2016.10.005")
print("FLF is based on unpublished data.")
print("Author of program: Nikolai P. Ponomarev")

#%%

#Use " ^\s*(?!#)\s*print\s*\( " after 'Ctrl+F' and "Use regular expressions"
#to highlight print functions.

#%%

# Needed libraries 

# pip install pandas 
# instal pandas if needed
#  provides financial functions, including NPV
# pip install numpy_financial 

# pip install python-docx
# pip install fpdf

import pandas as pd
import numpy as np
import math
import matplotlib.pyplot as plt
import numpy_financial as npf # provides financial functions, including NPV

from scipy.stats import linregress
from scipy.stats import norm
# from docx import Document
# from docx.shared import Pt
# from docx.oxml.ns import nsdecls
# from docx.oxml import parse_xml
# from fpdf import FPDF
# from PIL import Image

#%%

# (1) Given data for techno assessment

# In brackets there are variation limits

Yield1 = 0.85 # 85% AlkOx after cooking stage [80-90%]

yield_alkox = 0.69 # 43 - 69%

yield_flf = 0.70 # "Yield of FLF process 60-80 %",

H2O1 = 4 # L-to-W AlkOx delignification, L/kg-wood [2-10 L/kg-wood]

ltw = 10 # L-to-W AlkOx and FLF O2 delignification L/kg-pulp [3-12 L/kg-wood] LtoW > 2.5 because of water of product!

#PulpH2O = 0.9 # FLF Pulp consistency at O2 delignification 10% [8-67%], 67% is LtoW = 2.

SODA1 = 0 # No cooking. Pre hydrolysis

#2 mol/kg- wood if there is AlkOx Na2CO3 cooking, mol/kg-wood [1-3 mol/kg]

soda_alkox = 2 # AlkOx Na2CO3 O2 delignification, mol/kg-pulp [1-4.4 mol/kg]

soda_flf = 2 # FLF Na2CO3 O2 delignification, mol/kg-wood [1-3 mol/kg]

MSODA = 105.99 # M(Na2CO3)g/mol

MNaHCO3 = 84 # g/mol

MNaOH = 40 # M(NaOH) g/mol

MCO2 = 44 # M(CO2) g/mol

MC = 12 # M(C) g/mol

MO2 = 32 # (g/mol) molar mass

Lig = 0.271 # lignin content in Norway spruce 27.1% [27-30%]

# Lignin content is >27% for softwood (Azarov1999, p.188).

WoodH2O = 0.45 # water content of wood is 45% (Fardim2011, p.279)[40-50%]

PulpH2O1 = 0.70 # assumed high consistency pulp 30%, i.e. water 70%. (Fardim2011, p.248)[30-35%]

PulpH2O2 = 0.7 # assumed high consistency pulp 30%, i.e. water 70%. Should be checked [20-30%]

PulpH2O2flf = 0.69 # for comparision purposes, to make the Qdryer for AlkOx and FLF visible different. 

Pulp_dried = 0.12 # assumed water content in the resultant pulp

LigH2O = 0.7 # assumed water content in the resultant lignin 70% [70-80%]

Loss_SODA = 0.05 # assumed 5% losses of Na2CO3 [0-100%]

Loss_H2O = 0.1 # assumed 10% losses of H2O [0-100%]

# Cooking

Lig1 = 0.3 # 85% above contains 30% of lignin [25-30%]. The rest 70% are carbs. I.e. some part goes to liquor.

# Oxygen delignification

pO2d = 0.5 # MPa, oxygen pressure for deignification for both processes

O2 = 0.060 # oxygen, kg/kg-pulp [0.01-1 kg/kg]

O2_2 = 0.10 # assumed oxygen for wet oxidation (check literature), [0.01-1 kg/kg]

O2_cons = 0.2 # O2 that is consumed for delignification (see slides Horhammer2022)

# For the rest of the process

pO2 = 1 # MPa, for wet air oxidation (Matzavinos1997), [1-3 MPa]

Two = 300 # temperatu re of wet oxidation stage 300-350, degress Celcius

R = 8.3145 # (J / mol * K), gas constant

Lig2 = 0.16 # 63% above cotains 16% of lignin. The rest 84% are carbs. [15-25%]

T1 = 160 # pre hydrolysis temperature 160-170, degrees Celsius

t1 = 0.5 # time in hours, 0.5-3 hours

T2 = 140 # O2 delignification temperature 130-150, degrees Celsius

t2 = 0.5 # time in hours, 0.5 - 3 hours

Head = 50 # meters, head of pump for ultrafiltration, i.e. 5 bar (Servaes2017)

g = 9.81 # m/s2

eff = 0.7 # efficiency of the pump and motor [0.5-0.7]

Tdef = 170 # FLF defibration stage temperature 160-170, degrees Celsius

SP = 0.9 # Separation performance of the membrane, % (Servaes2017) [0.75-0.94]

ED = 0.75 # Evaporation degree of evaporator/MVR before WAO, % [0.5-0.9]

BE = 0.3 # Electrical Boiler Efficiency (Caputo2005), % the heat eff. [75-95%]

T01_c = 10 # temperature of cold influent of stage 1, cold chips, cold liqour, degress Celcius

T01_h = 80 # temperature of cold influent of stage 1, hot liqour, degress Celcius

T02 = 80 # temperature of influent of stage 2, hot liqour, hot pulp, degress Celcius

# Might be calculated as T02 = T1 - 10 if temperature losses of st1 is 10 C.

T0wo = 80 # temperature of influent for wet oxidation stage, degress Celcius

Two = 300 # temperature of wet oxidation stage 300-350, degress Celcius

Edef = 0.045 # energy for defibration at consistency 30-35%, MWh/tp, i.e. product pulp. (Gustafson2011, p.252)

Ewh = 0.045 # energy for wood yard MWh/adt (FRAM09, page 66)

Emvr = 0.012 # energy for MVR [MWh/tH2Oevap] (Parviainen2008, P = 2.2 * dT, dT = 5-10 C)

# Data according to Gustafson2011, p.273.

Loss_heat = 0.04 # 4% heat losses

C_H2O = 4.19 # heat capacity of water (kJ/C*kg)

hev = 2256 # Enthalpy of vaporization, i.e latent heat (kJ/kg)

C_w = 1.53 # heat capacity of wood (kJ/C*kg)

C_s = 1.47 # heat capacity of dissolved dry solids,

# i.e. Na2CO3, NaOH, NaCl, etc. (kJ/C*kg)

wood_cal = 20 # (MJ/kg) Calorific value of wood [http://www.woodenergy.ie/woodasafuel/listandvaluesofwoodfuelparameters-part2/]

lig_cal = 26.4 # (MJ/kg => GJ/t) Calorific value of lignin (Sadakata1987)

dH1 = 342.820 # Enthalpy of water at 1 bar and 82 C (kJ/kg)

dH2 = 1317.31 # Enthalpy of water at 80 bar and 295 C (kJ/kg)

dH3 = 2674.95 # Enthalpy of water in gas phase at 1 bar and 100 C (kJ/kg)

U = 2000 # thermal conductivity water-steam (W/m2*K)

lig_carbon = 0.61 # carbon content of lignin (Sadakata1987)

wood_carbon = 0.48 # carbon content of wood (Sadakata1987)

# Different for FLF

Edef2 = 0.2 # "Energy for defibration at consistency for FLF [MWh/tp]."

# Heat consumption accodrding to FRAM11 and Kangas2014 (GJ/tp)

Qdelig_kraft = 1.26

Qevap_kraft = 3.27

Qdr_kraft = 4.33

Qrc_kraft = 7.5 * 483 / 2000 # Recalcualted according to Ellis2010 7.5 GJ/tCaO 
#taking into account 483 tCaO per day for 2000 tp/day based on Kangas 2014

Qrecboil_kraft = -22.2 #Knagas2014, Table1

Qloss_kraft = 0.41

# (2) Given data for economic assessment

# Chemical Engineering Plant Cost Index (CEPCI) (https://www.chemengonline.com/site/plant-cost-index/)

cepci_2002 = 396

cepci_2005 = 468

cepci_2013 = 567.5 # CEPCI 2013

cepci_2014 = 576.1 # CEPCI 2014

cepci_2017 = 567.5 # CEPCI 2017

cepci_2021 = 596

cepci_2024 = 800 # CEPCI 2024

# cepci_2025 = will be published in March 2026

ER = 0.59 # 1 Australian Dollar (AUD) is approximately 0.59 Euros (EUR)

ER_US = 0.85 # 1 US dollar is 0.85 EUR

Cap_exp = 0.6 # Capacity exponent [0.6 - 0.7]

PL = 20 # Project life (yr) [10-25 yr]

tax = 0.2 # Tax 20% (%) [10-30%]

OP = 330 # Operating days (days) [300-350]

capex_coef = 3 # [3-5] CAPEX coefficient for solid-liquid processing plant (Peters2003)

capex_ovat = 1 # must be 1. Coefficient for OVAT sensitivity (+/50%, i.e. 0.5,1 and 1.5)

opex_ovat = 1 # must be 1. Coefficient for OVAT sensitivity (+/50%, i.e. 0.5,1 and 1.5)

DR = 0.2 # Discount rate or interest (%) [10 - 200%]

# Coefficients for fixed costs of OPEX (%) (Peters2003)

mr = 0.1 # Maintenance and repairs as % of purchased equipment (%) [5-15%]

op = 0.15 # Operating suppliers as % of maintenance and repairs (%)[12-17%]

labor = 0.15 # Labor as % of product costs (%)[10-30%]

sup = 0.15 # Supervision as % of labor (%)

ac = 0.2 # Administrative costs as (%) of labor

sm = 0.15 # Sales and marketing as (%) of product costs

depr = 0.1 # Depriciation as (%) of purchased equipment [5-15%]

# Equipment costs

# For the capacity according literature

Cap_fl = 6.4 * 1e+5 # Fibre line capacity according to Kangas2014 (adt/yr),
# including wood handling, delignification, drying, evaporation and recovery boiler.
# Defibration is excluded and accounted from Korpunen2013.

# Cap_wh = 6.4 * 1e+5 # Wood handling, Kangas2014 (adt/yr)

# Cap_delig = 6.4 * 1e+5 # Cooking and O2 delig together, Kangas2014, (adt/yr), i.e. 2000 adt / day, i.e Cap1 / 2000 = 320 days

Cap_defibr = 1.8 * 1e+5 # Defibration, Korpunen2013 , (adt/yr)

# Cap_dry = 6.4 * 1e+5 # Drying, Kangas20124. (adt/yr)

Cap_mvr = 172 # evaporation, Kim2021 (ton-distillate / hr)

# Cap_ev = 100 # evaparotaor with certain area, Peters2003 (m2)

# Cap_boil = 6.4 * 1e+5 # recovery boiler , Kangas2014 (adt/yr)

Cap_wo = 3.1536 * 1e+4 # Wet air oxidation, Das2024 ,(m3/yr) or 84.6 m3/day

Cap_memb = 1.000 * 1e+5 # Lignin separation, Servaes2017, Table 5. (m3/year)

# Equipment costs (EUR) from corresponding capacity references

cost_wh = 4.7 * 1e+7 # (EUR) wood handling costs for SW (Kangas2014, Table 3)

cost_delig = 1.07*1e+8 # (EUR) for Cap1, SW, for HW 107 millions, including cooking, O2 delignification, dewatering and indirect costs (Kangas2014)

cost_defibr = 8.6 * 1e+7 # (EUR) including buildings and machinery (Kangas2014)

cost_dry = 1.18 * 1e+8 # (EUR) pulp drying (Kangas2014)

# cost_ev = 4.9 * 1e+7 # (EUR) evaporator costs for HW (Kangas2014, Table3)

cost_mvr = 1.14 * 1e+7 # (USD) MVR costs (Kim2021) figure 10c

cost_boil = 1.5 * 1e+8 # (EUR) recovery boiler costs (Kangas2014, Table3)

# cost_boil

cost_wo = 5 * 1e+6 # million AUS dollars (Australian dollars) only equipment (Das2024)

cost_memb = 1.003 * 1e+5 # (EUR) EUR Servaes2017, Table 5 [76 - 100 kEUR] only equipment

# CAPEX for Kraft proces at Cap_delig (EUR) (Kangas2014) [721 - 768 MEUR]

cost_kraft = (7.68 - (0.52)) * 1e+8 # (EUR) including everything except bleaching. 

# Prices

wood_p = 150 # (EUR/t) [https://statdb.luke.fi/PxWeb/pxweb/en] 67 EUR/m3 at specific weight of 0.35-0.45 t/m3.

heat_p = 11 # (EUR/GJ) [https://pxdata.stat.fi/PxWeb/pxweb/en/StatFin/StatFin__ehi/statfin_ehi_pxt_12gb.px/table/tableViewLayout1/]
#assuming wood and recalculatred by dividing 3.6 (MWh to GJ). 1 MW*h = 3.6 GJ

water_p = 2.52 # (EUR/m3) [https://www.waternewseurope.com/water-prices-compared-in-36-eu-cities/]

soda_p = 327.71 # (EUR/t) [https://www.chemanalyst.com/Pricing-data/soda-ash-76], USD to EUR = 0.92

elec_p = 67.35 # (EUR/MWh) [https://www.statista.com/statistics/1271437/finland-monthly-wholesale-electricity-price/]

o2_p = 145.5 # (EUR/t) [https://businessanalytiq.com/procurementanalytics/index/oxygen-price-index/] or $160 per metric ton.

lignin_p = 500 # (EUR/t) 300-700 EUR/t [https://www.mordorintelligence.com/industry-reports/kraft-lignin-products-market]

kraft_p = 1300 # (EUR/t)600-1400 EUR/t [https://www.statista.com/statistics/1616976/monthly-pulp-prices-worldwide-by-type/]
#[https://www.fastmarkets.com/insights/european-bek-pulp-prices-drop-in-april/]

# Varied capacity (kt/yr)

cap1 = 250.0

cap2 = 500.0

cap3 = 750.0

# Varied selling price (kEUR/t)

sp1 = 0.5

sp2 = 1.0

sp3 = 1.5

# Total product cost of Kraft pulp (EUR/t) (Kangas2014)

kraft_tpc = 535

#%%

# Summirizing given data for techno assessment

#print("Given data for thechno assessment")

data = [
    ["Description", "Value", "Variation limit", "Unit", "Variable"],
    ["Assumed water content in the resultant pulp.", Pulp_dried*1e+2, "70-80", "%", "Pulp_dried"],
    ["Assumed water losses.", Loss_H2O*1e+2, "0-100", "%", "Loss_H2O"],
    ["Consumption of sodium carbonate for oxygen delignification (AlkOx).", soda_alkox, "1-4.4", "mol/kg", "soda_alkox2"],
    ["Consumption of sodium carbonate for oxygen delignification (FLF).", soda_flf, "1-4.4", "mol/kg", "soda_flf"],
    ["Defibration stage temperature (FLF).", Tdef, "160-170", "°C", "Tdef"],
    ["Efficiency of the pump and motor for membrane separation.", eff*1e+2, "50-70", "%", "eff"],
    ["Energy for defibration at consistency for FLF.", Edef2, "-", "MWh/tp", "Edef2"],
    ["Energy for defibration at consistency 30-35% for AlkOx (Gustafson2011)", Edef, "-", "MWh/tp", "Edef"],
    ["Energy for wood handling (FRAM09)", Ewh, "-", "MWh/tp", "Ewh"],
    ["Enthalpy of water at 1 bar and 80 °C (Wagner2002).", dH1, "kJ/kg", "H1"],
    ["Enthalpy of water at 80 bar and 300 °C (Wagner2002).", dH2, "kJ/kg", "H2"],
    ["Enthalpy of water in gas phase at 1 bar and 100 °C (Wagner2002)", dH3, "(kJ/kg)", "dH3"],
    ["Gas constant.", R, "-", "J/mol*K", "R"],
    ["Gravitational acceleration.", g, "-", "m/s²", "g"],
    ["Head of pump for ultrafiltration (Servaes2017).", Head, "-", "m", "Head"],
    ["Heat capacity of dissolved dry solids (Fardim2011).", C_s, "-", "kJ/(°C*kg)", "C_s"],
    ["Heat capacity of water.", C_H2O, "-", "kJ/(°C*kg)", "C_H2O"],
    ["Heat capacity of wood (Fardim2011)", C_w, "-", "kJ/(°C*kg)", "C_w"],
    ["Heat losses (Fardim2011).", Loss_heat*1e+2, "0-100", "%", "Loss_heat"],
    ["Lignin content after cooking stage for AlkOx and after O2 delignification for FLF.", Lig1*1e+2, "25-30", "%", "Lig1"],
    ["Lignin content after oxygen delignification stage (AlkOx).", Lig2*1e+2, "15-25", "%", "Lig2"],
    ["Lignin content in Norway spruce (Servaes2017, Azarov1999)", Lig*1e+2, "27-30", "%", "Lig"],
    ["Liquid-to-wood ratio at cooking stage.", H2O1, "3-12", "L/kg-pulp", "H2O1"],
    ["Liquid-to-wood ratio at oxygen delignification stage.", ltw, "2.5-10", "L/kg-pulp", "ltw"],
    ["Molar mass of oxygen.", MO2, "-", "g/mol", "MO2"],
    ["Molar mass of sodium carbonate.", MSODA, "-", "g/mol", "MSODA"],
    ["Molar mass of sodium hydroxide.", MNaOH, "-", "g/mol", "MNaOH"],
    ["Oxygen delignification temperature (AlkOx).", T2, "130-150", "°C", "T2"],
    ["Oxygen delignification time (AlkOx).", t2, "0.5-3", "hr", "t2"],
    ["Oxygen consumption for delignification stage.", O2, "0.01-1", "t/tp", "O2"],
    ["Oxygen consumption for delignification stage.", O2_cons, "15-20", "%", "O2_cons"],
    ["Oxygen partial for wet air oxidation (Matzavinos1997)", pO2, "2-3", "MPa", "pO2"],
    ["Pre-hydrolysis temperature for AlkOx and oxygen delignification for FLF.", T1, "160, 170", "°C", "T1"],
    ["Pre-hydrolysis time AlkOx and oxygen delignification for FLF.", t1, "0.5-3", "hr", "t1"],
    ["Separation performance of membrane (Servaes2017)", SP*1e+2, "75-94", "%", "SP"],
    ["Sodium carbonate losses (US4045279).", Loss_SODA*1e+2, "0-100", "%", "Loss_SODA"],
    ["Temperature of cold influent of E-1, i.e. chips and/or liquor.", T01_c, "5-30", "°C", "T01_c"],
    ["Temperature of hot influent of E-1, i.e. chips and/or liquor.", T01_h, "60-100", "°C", "T01_h"],
    ["Temperature of influent for wet oxidation stage.", T0wo, "60-100", "°C", "T0wo"],
    ["Temperature of influent of delignification stage.", T02, "60-100", "°C", "T02"],
    ["Temperature of wet oxidation stage.", Two, "300-350", "°C", "Two"],
    ["Water content in pulp coming to the defibration stage (Fardim2011).", PulpH2O1*1e+2, "65-70", "%", "PulpH2O1"],
    ["Water content of wood is 45%.", WoodH2O*1e+2, "45-50", "%", "WoodH2O"],
    ["Yield after the pre-hydrolysis stage (AlkOx).", Yield1*1e+2, "85-90", "%", "Yield1"],
    ["Yield after the oxygen delignification stage (AlkOx).", yield_alkox*1e+2, "43-69", "%", "yield_alkox"],
    ["Yield of FLF process.", yield_flf*1e+2, "60-80", "%", "yield_flf"]
]

# Load the data into a DataFrame
df_given_techno = pd.DataFrame(data[1:], columns=data[0])
#print("DataFrame content:\n", df_given_techno)


#%%

# Summirizing given data for economic assessment
# Define the data dictionary

data = {
    "Description": [
        "CEPCI 2013", "CEPCI 2014", "CEPCI 2017", "CEPCI 2024",
        "Exchange rate (AUD to EUR)", "Capacity exponent", "Project life", "Tax rate",
        "Operating days", "CAPEX coefficient", "Discount rate",
        "Maintenance and repairs cost percentage (of equipment)", "Operating suppliers cost percentage (of maintenance and repairs)",
        "Labor cost percentage (of product costs)", "Supervision cost percentage (of labor)", "Administrative cost percentage (of labor)",
        "Sales and marketing cost percentage (of product costs)", "Depreciation cost percentage (of CAPEX)",
        "Fiber line capacity (incl. boiler and evaporator) (Kangas2014)", "Defibration capacity (Korpunen2013)", "Wet air oxidation capacity (Das2024)", "Lignin separation capacity (Servaes2017)", 
        "Wood handling cost (Kangas2014)", "Pre-hydrolysis and O2 delig capital cost (Kangas2014)", "Pulp drying cost (Kangas2014)", "Defibration capital cost (Korpunen2013)", "Wet air oxidation capital cost (Das2024)", "MVR cost (Kim2021)", "Boiler cost (Kngas2014)", "Lignin separation capital cost (Servaes2017)", "Kraft process capital cost (Kangas2014)", 
        "Wood price (StatFi2025)", "Heat price (StatFi2025)", "Water price (Waternews2025)",
        "Soda price (Chemanalyst2025)", "Electricity price (Statista2025)", "Oxygen price (Businessanalyst2025)", 
        "Lignin price (MordorInt2025)", "Kraft pulp price (Statista2025, Fastmarket2025)", "Kraft product costs (Kangas2014)"
    ],
    "Values": [
        cepci_2013, cepci_2014, cepci_2017, cepci_2024,
        ER, Cap_exp, PL, tax,
        OP, capex_coef, DR,
        mr, op, labor, sup, ac, sm, depr,
        Cap_fl*1e-3, Cap_defibr*1e-3, Cap_wo*1e-3, Cap_memb*1e-3, 
        cost_wh*1e-6, cost_delig*1e-6, cost_dry*1e-6, cost_defibr*1e-6, cost_wo*1e-6, cost_mvr*1e-6, cost_boil*1e-6, cost_memb*1e-6, cost_kraft*1e-6,
        wood_p, heat_p, water_p, soda_p, elec_p, o2_p, lignin_p, kraft_p, kraft_tpc
    ],
    "Units": [
        "index", "index", "index", "index",
        "EUR/AUD", "fraction", "years", "fraction",
        "days", "fraction", "fraction",
        "fraction", "fraction", "fraction", "fraction", "fraction", "fraction", "fraction",
        "kt/year", "kt/year", "kt/year", "kt/year",
        "MEUR", "MEUR", "MEUR", "MEUR", "MAUD", "MEUR", "MEUR", "MEUR", "MEUR", 
        "EUR/t", "EUR/GJ", "EUR/m3", "EUR/t", "EUR/MWh", "EUR/t", "EUR/t", "EUR/t", "EUR/t"
    ],
    "Variable": [
        "cepci_2013", "cepci_2014", "cepci_2017", "cepci_2024",
        "ER", "Cap_exp", "PL", "tax",
        "OP", "capex_coef", "DR",
        "mr", "op", "labor", "sup", "ac", "sm", "depr",
        "Cap_fl", "Cap_defibr", "Cap_wo", "Cap_memb",
        "cost_wh","cost_delig", "cost_dry", "cost_defibr", "cost_wo", "cost_ev", "cost_boil", "cost_memb", "cost_kraft",
        "wood_p", "heat_p", "water_p", "soda_p", "elec_p", "o2_p", "lignin_p", "kraft_p", "kraft_tpc"
    ]
}


# Create the DataFrame
df_given_econ = pd.DataFrame(data)
#print("DataFrame content:\n", df_given_econ)

#%%

print("*")
print("AlkOx Process. Techno Assessement----------------------")
print("*")
print("*")

#%%

# AlkOx MODEL

# MASS BALANCE 

# for 1 ton of compound per one 1 ton product pulp

Carb = 1 - Lig # (0-1) residual carbohydrate part, i.e. cell. and hemi that equals 72.9%

Carb1 = 1 - Lig1 # (0-2) carbohydrates of stage 1

Carb2 = 1 - Lig2 # (0-3) carbs of stage 2

# Streams 1.1 - 1.4 of pulp

# Stream 1.1

Carb11 = Carb / yield_alkox # (1.1-1) carbohydrates in wood 

Lig11 = Lig / yield_alkox # (1.1-2) lignin in wood 

H2O11 = ((Carb11 + Lig11) * WoodH2O) / (1 - WoodH2O) # (1.1-3) water in wood

Wood11_AlkOx = Carb11 + Lig11 # = 1 / Yield2 # (1.1-4) amount of wood for process

Total11 = Carb11 + Lig11 + H2O11 # (1.1-5) total flow of streams 1.1 - 1.4 

# Stream 1.2

Carb12 = (Carb11 + Lig11) * Yield1 * Carb1 # (1.2-1) carbohydrates of 1.2

Lig12 = (Carb11 + Lig11) * Yield1 * Lig1 # (1.2-2) lignin of 1.2

H2O12 = (((Carb12 + Lig12) * PulpH2O1) / (1 - PulpH2O1)) # (1.2-3) 

Total12 = Carb12 + Lig12 + H2O12 # (15) total flow 1.2

# Stream 1.3 equals stream 1.2 if it is assumed no losses at difibration stage

Carb13 = Carb12  # (1.3-1)

Lig13 = Lig12 # (1.3-2)

H2O13 = H2O12  # (1.3-4)

Total13 = Carb13 + Lig13 + H2O13 # (1.3-5) 

# Stream 1.4

Carb14 = (Carb11 + Lig11) * yield_alkox * Carb2 # (1.4-1) 

Lig14 = (Carb11 + Lig11) * yield_alkox * Lig2 # (1.4-2)

H2O14 = ((Carb14 + Lig14) * PulpH2O2) / (1 - PulpH2O2) # (1.4-3) also assuming pulp consistency 30%. Should be equal water of 1.2

Total14 = H2O14 + Carb14 + Lig14 # (1.4-4)

# Stream 1.5

Carb15 = Carb14

Lig15 = Lig14

H2O15 = H2O14 * Pulp_dried

Pulp = Carb15 + Lig15 # (c-0) should be 1 since calcualtion is t/t-product

Total15 = H2O15 + Carb15 + Lig15

# Stream 2

# Stream 2.1

SODA21 = (Carb11 + Lig11) * SODA1 * MSODA * 1e-3  # (2.1-1) Na-carbonate of 2.1

H2O21 = (Carb11 + Lig11) * H2O1 - H2O11  # (2.1-2) water of 2.1: L-to-W - water of wood  

Total21 = SODA21 + H2O21 # (2.1-3)

# Stream 2.2

SODA22 = (Carb13 + Lig13) * soda_alkox * MSODA * 1e-3 # (2.2-1) soda of 2.2

H2O22 = (Carb13 + Lig13) * ltw - H2O13 # (2.2-2) water of 2.2

Total22 = SODA22 + H2O22 # (2.2-3)

# Water consumption for E-1 and E-3

 
# Without taking into account the recovery
# Water_AlkOx = H2O21 + H2O22
# Water_AlkOx

# Stream 2.3

SODA23 = (SODA21 + SODA22) * Loss_SODA # (2.3-1) soda of 2.3 to compensate losses

# H2O23 = H2O15 - H2O11 + H2O33 + H2O34
# H2O33 - water of lignin = wl
# Lig33 - lignin after membrane = lp

lp = (((Carb11 + Lig11) * Yield1 * Lig1 - (Carb11 + Lig11) * yield_alkox * Lig2) + 
	+ ((Lig / yield_alkox) - (Carb11 + Lig11) * Yield1 * Lig1)) * SP # (2.3-2)

wl = (lp * LigH2O) / (1 - LigH2O) # (2.3-3)

# H2O34 - water losses - wls

wls = (H2O21 + H2O22) * Loss_H2O # (2.3-4)

H2O23 = H2O15 - H2O11 + wl + wls # (2.3-5) 

# to compensate water losses and water in lignin
# and water in pulp

Total23 = SODA23 + H2O23 # (2.3-3)

# Total water consumtion (t/tp)

Water_AlkOx = H2O23

# Checking the amound of consumed Na2CO3
# Conditions must be met:
# " 1 / Yield2 * SODA1 * MSODA * 1e-3 = SODA21
# " (Carb13 + Lig13) * SODA2 * MSODA * 1e-3 = SODA22

(1 / yield_alkox) * SODA1 * MSODA * 1e-3 # (c-14)

(Carb13 + Lig13) * soda_alkox * MSODA * 1e-3 # (c-15)

# Na2CO3 As NaOH
# SODA1 * MSODA * (MNaOH * 2/MSODA) * 1e-3
# asNa2O = SODA1 * MNaOH * 2 * 1e-3

asNaOH_AlkOx = (SODA1 + soda_alkox) * MNaOH * 2 * 1e-3

# Total SODA consumption (t/tp)

# Taking into account the recovery
SODA_AlkOx = SODA23

# without recovery: kgSODA_AlkOx = (SODA21 + SODA22) * 1e+3

# For water in the same way
# Conditions must be met:
# " 1 / Yield2 * H2O1 = H2O21 + H2O11
# " (Carb13 + Lig13) * H2O_2 = H2O22 + H2O12

1 / yield_alkox * H2O1 # (c-16)
H2O21 + H2O11
(Carb13 + Lig13) * ltw  # (c-17)
H2O22 + H2O12

# Stream 3

# Stream 3.1

Carb31 = (Carb / yield_alkox) - (Carb11 + Lig11) * Yield1 * Carb1 # (3.1-1) carbs. of 3.1: Carb11 - Carb12

Lig31 = (Lig / yield_alkox) - (Carb11 + Lig11) * Yield1 * Lig1 # (3.1-2) lignin of 3.1: Lig11 - Lig12

H2O31 = (H2O11 + H2O21) - H2O12 # (3.1-3) water of 3.1 

SODA31 = SODA21 # (3.1-4) Na2CO3 of 3.1

Total31_AlkOx = H2O31 + Lig31 + Carb31 + SODA31 # (3.1-5)

# The condition must be met: "(Carb12 + Lig12) / (Carb11 + Lig11) = Yield1".
(Carb12 + Lig12) / (Carb11 + Lig11) # (c-1) "c" mens "check"

Yield1

# The conditions must be met: "(H2O11 + H2O21) / (Carb11 + Lig11) = H2O1",
# I.e. total amount of water should be equal LtoW ratio.
(H2O11 + H2O21) / (Carb11 + Lig11) # (c-2)

H2O1

# It should be also noted that water of L-to-W ratio should fullfill
# the amount of water of pulp (i.e. pulp consistency) that comes
# to refiner stage. I.e. H2O1 > PulpH2O1.
# Otherwise, additional stage should be added where the required
# water is added.

# Overall for E-1 the below equations should result zero:

(Carb11 + Lig11) - ((Carb12 + Lig12) + (Carb31 + Lig31)) # (c-3)

SODA21 - SODA31 # (c-4)

(H2O11 + H2O21) - (H2O12 + H2O31) # (c-5)

# Stream 3.2

Carb32 = (Carb11 + Lig11) * Yield1 * Carb1 - (Carb11 + Lig11) * yield_alkox * Carb2 # (3.2-1) Carbs. of 3.2: Carb13 - Carb14

Lig32 = (Carb11 + Lig11) * Yield1 * Lig1 - (Carb11 + Lig11) * yield_alkox * Lig2 # (3.2-2) lignin of 3.2: Lig13 - Lig14

H2O32 = (H2O13 + H2O22) - H2O14 # (3.2-3) water of 3.2.

SODA32 = SODA22 # (3.3-4) Na2CO3 of 3.2 

Total32_AlkOx = H2O32 + Lig32 + Carb32 + SODA32 # (3.4-5)


# The condition must be met: "(Carb14 + Lig14) / (Carb11 + Lig11) = Yield2".
(Carb14 + Lig14) / (Carb11 + Lig11) # (c-6)
yield_alkox

# The conditions must be met: "(H2O112 + H2O22) / (Carb13 + Lig13) = H2O_2",
# I.e. total amount of water should be equal LtoW ratio.
(H2O12 + H2O22) / (Carb13 + Lig13) #(c-7)
ltw

# Overall for E-3 - E-4 the below equations should result zero:
(Carb13 + Lig13) - ((Carb14 + Lig14) + (Carb32 + Lig32)) # (c-8)
SODA22 - SODA32 # (c-9)
(H2O13 + H2O22) - (H2O14 + H2O32) # (c-10)

# Stream 3.3

Lig33 = (Lig32 + Lig31) * SP # (3.3-1) lignin of 3.3

H2O33 = (Lig33 * LigH2O) / (1 - LigH2O) # (3.3-2) water of lignin of 3.3. Water comes from 3.2. 
# Should be accounted for 3.4

Total33 = H2O33 + Lig33 # (3.3-3)

# Stream 3.4

Lig34 = (Lig32 + Lig31) * (1 - SP) # (3.4-1)

H2O34 = (H2O21 + H2O22) * Loss_H2O # (3.4-2) water of 3.4. Should be compensated using 2.3

SODA34 = (SODA31 + SODA32) * Loss_SODA # (3.4-3) losses of Na2CO3. Should be compensated using 2.3

Total34 = SODA34 + H2O34 + Lig34 # (3.4-4)

# Checking the water, soda losses
# H2O34/(H2O21 + H2O22) = Loss_H2O

H2O34/(H2O21 + H2O22)

Loss_H2O

SODA34/(SODA21 + SODA22)

Loss_SODA

# Stream 3.5

Carb35 = Carb32 + Carb31 # (3.5-1)

SODA35 = SODA32 + SODA31 - SODA34 # (3.5-2) Na carbonate of 3.5

H2O35alkox = H2O32 + H2O31  - (H2O34 + H2O33) # (3.5-3) water of 3.5

Total35_alkox = SODA35 + H2O35alkox + Carb35 # (3.5-4)

# The mass balance for E-5
# (Total32 + Total31) = (Total33 + Total34 + Total35)

(Total32_AlkOx + Total31_AlkOx)

(Total33 + Total34 + Total35_alkox)

(Total32_AlkOx + Total31_AlkOx) - (Total33 + Total34 + Total35_alkox)

# Stream 3.5.1

Carb351 = Carb35

SODA351 = SODA35

H2O351 = H2O35alkox * (1 - ED)

Total351 = Carb351 + SODA351 + H2O351

# Stream 3.5.2

H2O352 = H2O35alkox * ED

Total352 = H2O352

# Mass balance for E-10 (evaporator)

print("mass ball E10", round((Total35_alkox - (Total351 + Total352)),3))

# Stream 3.6

SODA36 = SODA351 # (3.6-1) Na carbonate of 3.6

H2O36 = H2O351 # (3.6-2) water of 3.6

Total36 = SODA36 + H2O36 # (3.6-3)

# Stream 3.7

H2O37alkox = H2O14 * (1-Pulp_dried)

Total37 = H2O37alkox

# Stream 3.8

H2O38 = H2O37alkox #+ H2O352 because MVR.

Total38 = H2O38

# Mass balance for E-9 (condenser)

print("mass ball E9", round(((Total37) - Total38),3)) # + Total352

# Stream 4

# Stream 4.1 


# Calculation of oxygen amount (t/t) for wet oxidation.
# According to literature (Matzavinos1997, doi: 10.2166/wst.1997.0495)
# O2 partial pressure is 2-3 MPa at 383-513 K.
# Based on COD values there are the folowing recommendations:
# 10-100 g/L wet air oxidation,
# > 100 g/L inciniration,
# < 10 g/L biologigal waste water treatment.
# Amount of oxygen as t/t-product can be calculated as follows:
# pV = (m/M)RT
# p - partial pressure 2-3 MPa,
# V - volume (m3), based on mass flow coming to E-6 (wet oxidation stage),
# assuming density is unity, V equals Total35.
# m - mass of oxygen (kg), this is needed to be estimated,
# M - molar mass of oxygen (g/mol),
# R - gas constant 8.3145 J/mol*K,
# T - wet oxidation temperature (K).
# Then O241 in SI units, i.e. kg
# O241 = (pO2 * 1e+6 * Total35 * MO2 * 1e-3) / (R * (Two + 273)) 
# If O241 in t/t, then
# O241 = (pO2 * 1e+6 * Total35 * MO2 * 1e-3 * 1e-3) / (R * (Two + 273)),
# symplifying
# O241 = (pO2 * Total35 * MO2) / (R * (Two + 273)) , in t/t-product

#O241 = Wood11_AlkOx * O2_2 # (4.1-1) oxygen for wet oxidation

O241 = (pO2 * Total351 * MO2) / (R * (Two + 273))# (4.1-1) oxygen for wet oxidation

Total41 = O241 # (4.1-2)

# Stream 4.2

# O242 = Wood11_AlkOx * O2 # (4.2-1) oxygen for 2nd stage

O242 = (pO2d * Total13 * MO2) / (R * (T2 + 273))

Total42 = O242 # (4.2-2)

# According to slides Horhammer2022, 15-20% of O2 are consumed in the proces.
# Thus 20% of oxygen goes to 4.4 while the rest 80% goes to 4.3 as CO2.
# But this is not that important since oxygen is not recovered in the process.
# Therefore, no matter the flow of oxygen.For the WAO it works in a same way. 
# But the consumption of oxygen is 100%.

# Stream 4.4

O244 = O242 * (1 - O2_cons) # (4.4-1)

Total44 = O244 # (4.4-2)

# Stream 4.3

O243 = (1 - 1)   # since the consumption is 100% i.e. 1. (4.3-1)

CO243 = Carb351 + O241 + O242 * O2_cons # (4.3-2) CO2 of 3.4

Total43 = O243 + CO243 # (4.3-3)

# Total oxygen consumption (t/tp)
# No recovery for oxygen

O2_AlkOx = O241 + O242

# Check the balance

Influent_AlkOx = round((Total11 + Total23 + Total41 + Total42),3) # (c-11)

Effluent_AlkOx = round((Total15 + Total33 + Total34 + Total43 + Total44),3) # (c-12)

Influent_AlkOx - Effluent_AlkOx # (c-13) should be zero

#Yield of lignin

Lignin_AlkOx = Lig33

Yield_lignin_AlkOx = Lignin_AlkOx / (Carb11 + Lig11) # (c-ii)

# Creating the final table, 20 streams
data = {
    "Stream": ["1.1","1.2","1.3","1.4","1.5","2.1","2.2","2.3","3.1","3.2","3.3","3.4","3.5","3.5.1","3.5.2","3.6","3.7","3.8","4.1","4.2","4.3","4.4"],
    "Carbs": [Carb11,Carb12,Carb13,Carb14,Carb15,0,0,0,Carb31,Carb32,0,0,Carb35,Carb351,0,0,0,0,0,0,0,0],
    "Lignin": [Lig11,Lig12,Lig13,Lig14,Lig15,0,0,0,Lig31,Lig32,Lig33,Lig34,0,0,0,0,0,0,0,0,0,0],
    "Water": [H2O11,H2O12,H2O13,H2O14,H2O15,H2O21,H2O22,H2O23,H2O31,H2O32,H2O33,H2O34,H2O35alkox,H2O351,H2O352,H2O36,H2O37alkox,H2O38,0,0,0,0],
    "Na2CO3": [0,0,0,0,0,SODA21,SODA22,SODA23,SODA31,SODA32,0,SODA34,SODA35,0,0,SODA36,0,0,0,0,0,0],
    "O2": [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,O241,O242,O243,O244],
    "CO2": [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,CO243,0],
    "PULP": [0,0,0,0,Pulp,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    "TOTAL": [Total11,Total12,Total13,Total14,Total15,Total21,Total22,Total23,Total31_AlkOx,Total32_AlkOx,Total33,Total34,Total35_alkox,Total351,Total352,Total36,Total37,Total38,Total41,Total42,Total43,Total44],
    "Influent": [Influent_AlkOx,"-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-"],
    "Effluent": [Effluent_AlkOx,"-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-"]
}

mat_bal_AlkOx = pd.DataFrame(data)

# Round the numeric values to 3 digits after the decimal point
mat_bal_AlkOx = mat_bal_AlkOx.map(lambda x: round(x, 3) if isinstance(x, (int, float, np.number)) else x)

print("AlkOx mass balance (t/tp)\n", mat_bal_AlkOx)

print("Influent (t/tp)\n", round(Influent_AlkOx, 3))

print("Effluent (t/tp)\n", round(Effluent_AlkOx, 3))

print("Lignin yield Alkox (%)\n", round(Yield_lignin_AlkOx * 1e+2, 4))

print("Wood consumption AlkOx (t/tp)", round(Wood11_AlkOx, 4))

print("Soda consumption AlkOx (t/tp)", round(SODA_AlkOx, 4))

print("Oxygen consumption AlkOx (t/tp)", round(O2_AlkOx, 4))

print("Water consumption AlkOx (t/tp)", round(Water_AlkOx, 4))

#%%

# AlkOx MODEL

#ENERGY BALANCE

# per 1 ton of product

# H factor calculation for cooking stage
# Assuming no initial phase (i.e. preheating)


k1 = math.exp(43.2 - (16115 / (T1 + 273.15)))  # (e-1) k - constant. "e" means energy

H1 = k1 * (t1 - 0) # (68) H factor

# H factor for O2 delignification stage
# Assuming no initial phase (i.e. preheating)

k2 = math.exp(43.2 - (16115 / (T2 + 273.15))) # (e-2) k - constant

H2 = k2 * (t2 - 0) # (e-3) H factor

# The heat of reaction of pulping
# according to Courchene2005: 
# "Determining the heat of reaction of kraft pulping, 
# TAPPI JOURNAL, December 2005, Vol. 4(12)".

# The heat of pulping for cooking stage stage (kJ/kg)

if H1 < 100:
    Y1 = 144 * 10 ** (-0.00523 * H1) * 4.19  # (e-4) at H < 100 and/or for the initial phase
else:
    Y1 = 60.84 * 10 ** (-0.00149 * H1) * 4.19  # (e-5) at H > 100 and/or for the bulk phase

# The heat of pulping for O2 delignification stage (kJ/kg)

Y2 = 60.84 * 10 ** (-0.00149 * H2) * 4.19  # (e-5) at H > 100

# Enthalpy of the pulping is -93 kcal/kg-softwood and -148 kcal/kg-hardwood 
# at H factor 1200 (Courchene2005). Is mainly caused by neutralization of
# carboxylic acids by alkali rather than delignification. More specifically
# 70-80% of alkali is consumed for neutralization of carboxylic acids. 
# Only the rest of 20-30% is consumed for delignification. According to Sjöström1981.
# Thus, for 2nd stage it should be always calcualted as (72).
# Because of low content of hemi, and therefore, lower content of carboxylic acids
# and therefore lower content of alkali used for neutraliztion, and therefore,
# lower exothermic effect of the reaction. According to Courchene2005.

# Calcualtion of the supplied heat for the process (MJ/t-product)

# The general heat balance equation (Beskov1965):

# Q_inflent = Q_effluent that results in:
# Q1 + Q2 + Q3 = Q4 + Q5 

# Q1 - heat of influent streams
# Q2 - heat of reaction of pulping
# Q3 - the supplied heat
# Q4 - het of effluent streams
# Q5 - heat losses.

# Q3 can be derived

# Q3 = Q4 + Q5 - Q1 - Q2
# where
# Q4 - Q1 = Q_sens_i - is a sensble heat
# Q2 = Q_lat_i - is a latent heat which is exothermic
# Q5 = Q_losses_i
# Losses are taking into account as total heat losses.
# Not heat losses of exactly specific heat losses.

# Heat balance

# Delignification stage

# Pre hydrolysis

Qsens1 = C_H2O * H2O11 * (T1 - T01_c) + C_H2O * H2O21* (T1 - T01_h) + C_w * (Carb11 + Lig11) * (T1 - T01_c) + C_s * SODA21 * (T1 - T01_h)  # (e-6)

Qlat1 = Y1 * (Carb11 + Lig11) # (e-7) exothermic reaction latent heat

Qloss1 = (Qsens1 + Qlat1) * Loss_heat # (e-8) heat losses

Qsup1 = Qsens1 - Qlat1 #+ Qloss1 # (e-9) supplied heat

# O2 delignification stage

Qsens2 = (C_H2O * (H2O13 + H2O22) + C_w * (Carb13 + Lig13) + C_s * (SODA22)) * (T2 - T02) # (e-13)

Qlat2 = Y2 * (Carb13 + Lig13) # (e-14)

Qloss2 = (Qsens2 + Qlat2) * Loss_heat # (e-15)

Qsup2 = Qsens2 - Qlat2 #+ Qloss2 # (e-16)
 
# per component

Qwater_delig_alkox = C_H2O * H2O11 * (T1 - T01_c) + C_H2O * H2O21* (T1 - T01_h) + C_H2O * (H2O13 + H2O22) * (T2 - T02) # water sens heat delig alkox

Qwood_delig_alkox = C_w * (Carb11 + Lig11) * (T1 - T01_c) + C_w * (Carb13 + Lig13) * (T2 - T02) # wood sens delig alkox

Qsoda_delig_alkox = C_s * SODA21 * (T1 - T01_h) + C_s * SODA22 * (T2 - T02)# soda sens delig alkox

# Defibration stage

Qsens_d = (C_H2O * H2O12 + C_w * (Carb12 + Lig12)) * (23 - 20) # assuming defibration is occured at 30 C and small extra heating is required.

#Qsens_d = (C_H2O * H2O12 + C_w * (Carb12 + Lig12)) * (Tdef - T02) # (e-10) assuming it comes 
# with the temperature of 80 C and heating is required to Tdef.

Qlat_d = 0 # (ii) assuming no heat of the reaction there

Qloss_d = (Qsens_d + Qlat_d) * Loss_heat # (e-11)

Qsup_d = Qsens_d + Qlat_d #+ Qloss_d # (e-12)

# per component

Qwater_def_alkox = C_H2O * H2O12 * (23 - 20) # water sens def alkox

Qwood_def_alkox = C_w * (Carb12 + Lig12) * (23 - 20) # wood sens def alkox

# Wet air oxidation stage

# Since at the temperature and pressure 300 C and 80 bar heat capacity for 
# water changes singificantly. Thus corresponding enthalpies dH1 and dH2 are 
# used from Wagner2002 for more accurate calcualtion: Q = M(H2-H1).
# For soda and organic matter these changes are negilible since their 
# amount is small and therefore can be calculated as Q = CpM(T2-T1).

# Qsens_wo = (C_H2O * (H2O35) + C_s * (SODA35)) * (Two - T0wo) # (e-17)
#Qsens_wo = H2O35 * (dH2 - dH1) + C_s * (SODA35) * (Two - T0wo) # when it was withouth evaporator
Qsens_wo = H2O351 * (dH2 - dH1) + C_s * (SODA351) * (Two - T0wo) # with evaporator

Qlat_wo = 0 # (82) assuming no evaporation, othewise use dH2 - dH1,
# enthalpy of water at gas state, 100 C and 1 bar is 2674.95 kJ/kg.

Qloss_wo = (Qsens_wo + Qlat_wo) * Loss_heat # (e-18) 

Qsup_wo_alkox = Qsens_wo + Qlat_wo #+ Qloss_wo # (e-19)

# per component

Qwater_wao_alkox = H2O351 * (dH2 - dH1)

Qsoda_wao_alkox = C_s * (SODA351) * (Two - T0wo)

# Dryer and condenser

# Assuming heating of pulp from 80 to 100 C is negilible.
# Thus only water is taking part in the balance.
# The amount of energy consumed for evaporation and released for condensation
# are the same. In other words, water is evaporated in evaoprater and dryer. 
# The energy is consumed.
# Then this energy is recovered in condenser. Heat losses are taking into account.

# Dryer

#Qdryer = (dH3 - dH1) * H2O37 # including sensible and latent heat, or the same as

Qsens_dryer_alkox = C_H2O * (H2O14 - H2O15) * (100 - T01_h)

Qlat_dryer_alkox = hev * (H2O14 - H2O15)

Qdryer_alkox = Qsens_dryer_alkox + Qlat_dryer_alkox

# per component

Qwater_dryer_alkox = Qdryer_alkox

#results are same but this equation is used to clearly separate sensible and latent heat

# Evaporator => not in use. MVR is used

# Sensible heat for water and soda.
Qsens_ev_alkox = (C_H2O * (H2O35alkox) + C_s * (SODA35)) * (100 - T01_h)

# Latent heat for water. 50-90% of water is evaporated. See mass balance.
Qlat_ev_alkox = hev * H2O352

Qtot_ev_alkox = Qsens_ev_alkox + Qlat_ev_alkox

# Condenser => not in use. MVR is used

Qcond_alkox = Qlat_ev_alkox + Qlat_dryer_alkox # = hev * (H2O37alkox + H2O352) # including water of evaporator

# Heat losses of the condenser

Qcond_loss = Qcond_alkox * Loss_heat

# Total supplied heat (GJ/t)

HEAT_GJ_AlkOx = (Qsup1 + Qsup_d + Qsup2 + Qsup_wo_alkox + Qdryer_alkox) * 1e-3 # + Qsens_ev_alkox (e-20) including sensible heat of evaporator

# Heat in MWh
HEAT_MWh = HEAT_GJ_AlkOx * 2.777778e-1 # (e-21)

# Electrical energy for pump of E-5 (MWh/t)

# The power of the centrifugal pump is (Pavlov1987):
# N = Q * density * g * Head / 1000 * efficiency, (kW),
# Q - flow (m3/s),
# density = m / V, (kg/m3) i.e. m = V * density, this results in
# N = m * g * H / 1000 * efficiency,
# when m is specific mass flows (t/t) and converting it to kg:
# N = (Total31 + Total32) * 1e+3 * g * H / 1e+3 * eff
# N = (Total31 + Total32) * g * H / eff.
# Specific mass flows are in kg, not kg/s.
# kW = kJ / s, but there are no seconds. Thus, these are kJ.
# kJ are units of energy. Then N => E, i.e. energy, not power.
# E = (Total31 + Total32) * g * Head * eff^-1 (kJ/t)
# Converting it to MWh / t by multiplying 2.777778e-7
# Epump = (Total31 + Total32) * g * Head * 2.777778e-7 * eff^-1.


Epump = (Total31_AlkOx + Total32_AlkOx) * g * Head * 2.777778e-7 * eff**-1 # (e-23)

Edef

Emvr_alkox = Emvr * H2O352

Elect_MWh_AlkOx = Edef + Epump + Ewh + Emvr_alkox #(e-24)


# Total energy consumption (MWh/t)
HEAT_MWh
Elect_MWh_AlkOx

ENERGY = HEAT_MWh + Elect_MWh_AlkOx # (e-22)

# Creating the final table
data = {
    "Unit": ["E1", "E2", "E3", "E6", "Total"],
    "Heat": [Qsup1 * 1e-3, Qsup_d * 1e-3, Qsup2 * 1e-3, Qsup_wo_alkox * 1e-3, HEAT_GJ_AlkOx]
}

Heat_bal = pd.DataFrame(data)

# Round the numeric values to 2 digits after the decimal point
Heat_bal["Heat"] = Heat_bal["Heat"].apply(lambda x: round(x, 2) if isinstance(x, (int, float, np.number)) else x)

# Total consumed heat for fibre line: cooking, defibration and delignification (GJ/t)
Heat_AlkOx_fibre = (Qsup1 + Qsup_d + Qsup2) * 1e-3 # (e-23)

# According to literature (Fardim2011, p.251) the steam consumption 
# for the NSSC pulping of hardwood at LtoW 2 - 2.2 equals 1.6 - 2.4 GJ/tp.
# For the softwood at LtoW 3 the consumed steam is 7 GJ/tp.
# Assuming heat consumption equals steam consumption,
# the obtained value by equation (e-23) is comparable 
# with literature taking into account 2 stages and higher LtoW (4 and 10).
# Accoring to Tikka2008, p.290 Table 1
# there is 3.8 GJ/t for NSSC of heat consumption.

# Specific heat for the AlkOx process

# Summarizing the amount of heat (GJ/tp)

# Total sensible heat

Heat_AlkOx_sens = (Qsens1 + Qsens_d + Qsens2 + Qsens_wo + Qsens_dryer_alkox) * 1e-3 

# Including
# Sensible heat for water

#Water_AlkOx_sens = (C_H2O * H2O11 * (T1 - T01_c) + 
#                    + C_H2O * H2O21* (T1 - T01_h) + 
#                    + C_H2O * H2O12 * (Tdef - T02) + 
#                    + C_H2O * (H2O13 + H2O22) * (T2 - T02)) * 1e-3

Water_AlkOx_sens = (Qwater_delig_alkox + Qwater_def_alkox + Qwater_wao_alkox + Qwater_dryer_alkox) * 1e-3

# Sensible heat for wood and pulp

Wood_AlkOx_sens =  (Qwood_delig_alkox + Qwood_def_alkox) * 1e-3

# Sensible heat for Na2CO3

Soda_AlkOx_sens = (Qsoda_delig_alkox + Qsoda_wao_alkox) * 1e-3

# Checking sensible heat: Water_sens + Wood_sens + Soda_sens = Qsens1 + Qsens_d + Qsens2
Water_AlkOx_sens + Wood_AlkOx_sens + Soda_AlkOx_sens
(Qsens1 + Qsens_d + Qsens2) * 1e-3
 

# Total latent heat

Heat_AlkOx_lat = (Qlat1 + Qlat2) * -1 * 1e-3

# Total heat losses

Heat_AlkOx_loss = HEAT_GJ_AlkOx * Loss_heat #(Qloss1 + Qloss_d + Qloss2 + Qloss_wo + Qcond_loss) * 1e-3

# Total heat AlkOx (GJ/tp)
# Including fibre line, WAO and losses

Heat_AlkOx = (HEAT_GJ_AlkOx + Heat_AlkOx_loss)

# Total electricity consumption (MWh/tp)

Elect_AlkOx = Elect_MWh_AlkOx

print("Results derived from AlkOx energy balance")

print("Total heat consumption AlkOx (GJ/tp)", round(Heat_AlkOx, 4))

print("Total electricity consumption AlkOx (MWh/tp)", round(Elect_AlkOx, 4))

# Scenario when lignin is incnerated to produce energy

# Heat generated from lignin burning

Lig_heat_alkox = Lig33 * lig_cal * 0.9 * (1 - Loss_heat)

print("Scenario when heat is generated from lignin (AlkOx) (GJ/tp)", round(Lig_heat_alkox, 2)) 

#%%

print("*")
print("FLF Process. Techno Assessement----------------------")
print("*")
print("*")
#%%

# FLF MODEL    
    
# MASS BALANCE 

Carb = 1 - Lig # (0-1) residual carbohydrate part, i.e. cell. and hemi that equals 72.9%

Carb2 = 1 - Lig2 # (0-2) carbohydrates of this stage.

# For 1 ton of compound per one 1 ton product pulp.
# Is calculated for each unit, not streams.
# Streams numbering is the same as for AlkOx.

# Defibration stage E-1

Carb11 = Carb / yield_flf # (1.1-1) carbohydrates in wood 

Lig11 = Lig / yield_flf # (1.1-2) lignin in wood 

H2O11 = ((Carb11 + Lig11) * WoodH2O) / (1 - WoodH2O) # (1.1-3) water in wood

Wood11_FLF = Carb11 + Lig11 # = 1 / Yield # (1.1-4) amount of wood for process

Total11 = Carb11 + Lig11 + H2O11 # (1.1-5) total flow of streams


## Stream 1.2 equals stream 1.1 if it is assumed no losses at difibration stage

Carb12 = Carb11  # (1.2-1)

Lig12 = Lig11 # (1.2-2)

H2O12 = H2O11  # (1.2-3)

Total12 = Carb12 + Lig12 + H2O12 # (1.2-4) 


# Partial delignification E-2 and dewatering E-3

# Stream 1.3

Carb13 = (Carb12 + Lig12) * yield_flf * Carb2 # (1.3-1) carbohydrates of 1.2

Lig13 = (Carb12 + Lig12) * yield_flf * Lig2 # (1.3-2) lignin of 1.2

H2O13 = (((Carb13 + Lig13) * PulpH2O2flf) / (1 - PulpH2O2flf)) # (1.3-3) 

Pulp = Carb13 + Lig13 # (c-0) should be 1 since calcualtion is t/t-product


Total13 = Carb13 + Lig13 + H2O13 # (1.3-4)


# Stream 2.1

SODA21 = (Carb12 + Lig12) * soda_flf * MSODA * 1e-3  # (2.1-1) Na-carbonate of 2.1

H2O21 = (Carb12 + Lig12) * ltw - H2O12 # (2.1-2) water of 2.1: L-to-W - water of wood  
# H2O22 = (Carb13 + Lig13) * H2O_2 - H2O13

Total21 = SODA21 + H2O21 # (2.1-3)


# Water for E-2

# Water_FLF = H2O21
# Water_FLF

# Stream 3.1

Carb31 = (Carb / yield_flf) - (Carb12 + Lig12) * yield_flf * Carb2 # (3.1-1) carbs. of 3.1: Carb11 - Carb12

Lig31 = (Lig / yield_flf) - (Carb12 + Lig12) * yield_flf * Lig2 # (3.1-2) lignin of 3.1: Lig11 - Lig13

H2O31 = (H2O12 + H2O21) - H2O13 # (3.1-3) water of 3.1 

SODA31 = SODA21 # (3.1-4) Na2CO3 of 3.1

Total31_FLF = H2O31 + Lig31 + Carb31 + SODA31 # (3.1-5)


# The condition must be met: "(Carb13 + Lig13) / (Carb12 + Lig12) = Yield".
(Carb13 + Lig13) / (Carb12 + Lig12) # (c-1) "c" mens "check"

yield_flf

# The conditions must be met: "(H2O12 + H2O21) / (Carb12 + Lig12) = PulpH2O * 10",
# I.e. total amount of water should be equal LtoW ratio.
(H2O12 + H2O21) / (Carb12 + Lig12) # (c-2)
# PulpH2O * 10

# It should be also noted that water of L-to-W ratio should fullfill
# the amount of water of pulp (i.e. pulp consistency) that comes
# as product.
# Otherwise, additional stage should be added where the required
# water is added.

# Overall for E-2 - E-3 the below equations should result zero:

(Carb12 + Lig12) - ((Carb13 + Lig13) + (Carb31 + Lig31)) # (c-3)

SODA21 - SODA31 # (c-4)

(H2O12 + H2O21) - (H2O13 + H2O31) # (c-5)

# Dryer E-4

# Stream 1.4

Carb14 = Carb13

Lig14 = Lig13

H2O14 = H2O13 * Pulp_dried

Pulp = Carb14 + Lig14 # (c-0) should be 1 since calcualtion is t/t-product

Total14 = H2O14 + Carb14 + Lig14

# Stream 3.6


H2O36flf = H2O13 * (1-Pulp_dried)
Total36 = H2O36flf


# Membrane separation stage E-5

# Stream 3.2

Lig32 = Lig31 * SP # (3.2-1) lignin of 3.2

H2O32 = (Lig32 * LigH2O) / (1 - LigH2O) # (3.2-2) water of lignin of 3.2. Water comes from 3.2. 
# Should be accounted for 3.3

Total32 = H2O32 + Lig32 # (3.2-3)


# Stream 3.3

Lig33 = Lig31 * (1 - SP) # (3.3-1)
H2O33 = H2O21 * Loss_H2O # (3.3-2) water of 3.3. Should be compensated using 2.2

SODA33 = SODA31 * Loss_SODA # (3.3-3) losses of Na2CO3. Should be compensated using 2.2

Total33 = SODA33 + H2O33 + Lig33 # (3.3-4)

# Stream 3.4

Carb34 = Carb31 # (3.4-1)

SODA34 = SODA31 - SODA33 # (3.4-2) Na carbonate of 3.4

H2O34flf = H2O31 - H2O33 # (3.4-3) water of 3.4

Total34 = SODA34 + H2O34flf + Carb34 # (3.4-4)


# The conditions must be met: "(Total32 + Total33 + Total34 - H2O32) = Total31"
# H2O32 is accounted for stream 2.2
(Total32 + Total33 + Total34 - H2O32)
Total31_FLF

# Evaporator E-9

# Stream 3.4.1

Carb341 = Carb34

SODA341 = SODA34

H2O341 = H2O34flf * (1 - ED)

Total341 = Carb341 + SODA341 + H2O341

# Stream 3.4.2

H2O342 = H2O34flf * ED

Total342 = H2O342

# Mass balance for E-9 (evaporator)

print("mass ball E9", round((Total34 - (Total341 + Total342)),3))

# Condenser E-8

# Stream 3.7

H2O37 = H2O36flf # + H2O342

Total37 = H2O37

# Mass balance for E-8 (condenser)

print("mass ball E8", round(((Total36) - Total37),3)) # + Total342

# Wet oxidation E-6

SODA35 = SODA341 # (3.5-1) Na carbonate of 3.5

H2O35 = H2O341 # (3.5-2) water of 3.5

Total35 = SODA35 + H2O35 # (3.5-3)

# Buffer tank E-7

# Stream 2.2

SODA22 = SODA21 * Loss_SODA # (2.2-1) soda of 2.2 to compensate losses

# H2O22 = H2O14 - H2O12 + H2O32 + H2O32
# H2O32 - water of lignin = wl
# Lig32 - lignin after membrane = lp
lp = (((Carb12 + Lig12) * yield_flf * Lig2 - (Carb12 + Lig12) * yield_flf * Lig2) + 
	+ ((Lig / yield_flf) - (Carb12 + Lig12) * yield_flf * Lig2)) * SP # (2.2-2)

wl = (lp * LigH2O) / (1 - LigH2O) # (2.2-3)

# H2O34flf - water losses - wls

wls = H2O21* Loss_H2O # (2.3-4)

H2O22 = H2O14 - H2O12 + wl + wls # (2.3-5) 

# to compensate water losses and water in lignin
# and water in pulp

Total22 = SODA22 + H2O22 # (2.3-3)


# Total water consumption (t/tp)

Water_FLF = H2O22

# Checking the amound of consumed Na2CO3
# Conditions must be met:
# " 1 / Yield * SODA * MSODA * 1e-3 = SODA21

(1 / yield_flf) * soda_flf * MSODA * 1e-3 # (c-14)

SODA21

# Na2CO3 As NaOH
# SODA * MSODA * (MNaOH * 2/MSODA) * 1e-3
# asNaOH = SODA * MNaOH * 2 * 1e-3

asNaOH_FLF = soda_flf * MNaOH * 2 * 1e-3

# Total soda consumption (t/tp)

SODA_FLF = SODA22

# For water in the same way
# Conditions must be met:

# Oxygen

# According to slides Horhammer2022, 15-20% of O2 are consumed in the proces.
# Thus 20% of oxygen goes to 4.4 while the rest 80% goes to 4.3 as CO2.
# But this is not that important since oxygen is not recovered in the process.
# Therefore, no matter the flow of oxygen.For the WAO it works in a same way. 
# But the consumption of oxygen is 100%.

# Stream 4

# Stream 4.1 

# O241 = (Carb12 + Lig12) * O2_2 # (4.1-1) oxygen for wet oxidation

O241 = (pO2 * Total341 * MO2) / (R * (Two + 273))# (4.1-1) oxygen for wet oxidation

Total41 = O241 # (4.1-2)

# Stream 4.2

#O242 = (Carb12 + Lig12) * O2 # (4.2-1) oxygen for 2nd stage

O242 = (pO2d * Total12 * MO2) / (R * (T2 + 273))

Total42 = O242 # (4.2-2)

# Stream 4.4

O244 = O242 * (1 - O2_cons) # (4.4-1)

Total44 = O244 # (4.4-2)


# Stream 4.3

O243 = (1 - 1) # (4.3-1) since 100% consumption i.e. 1.

CO243 = Carb341 + O241 + O242 * O2_cons # (4.3-2) carbs of 3.3

Total43 = O243 + CO243

# Total oxygen consumption (t/tp)
# No recovery for oxygen

O2_FLF = O241 + O242

# Check the balance

Influent_FLF = round((Total11 + Total22 + Total41 + Total42),3) # (c-11)

Effluent_FLF = round((Total14 + Total32 + Total33 + Total43 + Total44),3) # (c-12)


Influent_FLF - Effluent_FLF # (c-13) should be zero

# Creating the final table (17 streams)
Stream = ["1.1","1.2","1.3","1.4","2.1","2.2","3.1","3.2","3.3","3.4","3.4.1","3.4.2","3.5","3.6","3.7","4.1","4.2","4.3","4.4"]
Carbs = [Carb11,Carb12,Carb13,Carb14,0,0,Carb31,0,0,Carb34,Carb341,0,0,0,0,0,0,0,0]
Lignin = [Lig11,Lig12,Lig13,Lig14,0,0,Lig31,Lig32,Lig33,0,0,0,0,0,0,0,0,0,0]
Water = [H2O11,H2O12,H2O13,H2O14,H2O21,H2O22,H2O31,H2O32,H2O33,H2O34flf,H2O341,H2O342,H2O35,H2O36flf,H2O37,0,0,0,0]
Na2CO3 = [0,0,0,0,SODA21,SODA22,SODA31,0,SODA33,SODA34,0,0,SODA35,0,0,0,0,0,0]
Oxygen = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,O241, O242, O243, O244]
CO2 = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,CO243,0]
PULP = [0,0,0,Pulp,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
TOTAL = [Total11,Total12,Total13,Total14,Total21,Total22,Total31_FLF,Total32,Total33,Total34,Total341,Total342,Total35,Total36,Total37,Total41,Total42,Total43,Total44]
Influent = [Influent_FLF,"-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-"]
Effluent = [Effluent_FLF,"-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-","-"]

data = {
    "Stream": Stream,
    "Carbs": Carbs,
    "Lignin": Lignin,
    "Water": Water,
    "Na2CO3": Na2CO3,
    "O2": Oxygen,
    "CO2": CO2,
    "PULP": PULP,
    "TOTAL": TOTAL,
    "Influent": Influent,
    "Effluent": Effluent
}

mat_bal_FLF = pd.DataFrame(data)

# Round the numeric values to 3 digits after the decimal point
mat_bal_FLF = mat_bal_FLF.map(lambda x: round(x, 3) if isinstance(x, (int, float)) else x)

# Yield of lignin

Lignin_FLF = Lig32

Yield_lignin_FLF = Lignin_FLF / (Carb11 + Lig11) # (c-ii)

print("FLF mass balance (t/tp)\n", mat_bal_FLF)

print("Influent FLF (t/tp)\n", round(Influent_FLF, 3))

print("Effluent FLF (t/tp)\n", round(Effluent_FLF, 3))

print("Lignin yield FLF (%)\n", round(Yield_lignin_FLF * 1e+2, 4))

print("Wood consumption FLF (t/tp)", round(Wood11_FLF, 4))

print("Soda consumption FLF (t/tp)", round(SODA_FLF, 4))

print("Oxygen consumption FLF (t/tp)", round(O2_FLF, 4))

print("Water consumption FLF (t/tp)", round(Water_FLF, 4))



#%%

# FLF Model

# ENERGY BALANCE

# per 1 ton of product

# H factor calculation for O2 delignification stage

# Assuming no initial phase (i.e. preheating)

k = math.exp(43.2 - (16115 / (T1 + 273.15)))  # (e-1) k - constant. "e" means energy

H = k * (t1 - 0)  # (68) H factor

# The heat of reaction of pulping
# according to Courchene2005:
# "Determining the heat of reaction of kraft pulping,
# TAPPI JOURNAL, December 2005, Vol. 4(12)".

# The heat of pulping for O2 delignification stage (kJ/kg)

if H < 100:
    Y = 144 * 10 ** (-0.00523 * H) * 4.19  # (e-4) at H < 100 and/or for the initial phase
else:
    Y = 60.84 * 10 ** (-0.00149 * H) * 4.19  # (e-5) at H > 100 and/or for the bulk phase
    
# Calcualtion of the supplied heat for the process (MJ/t-product)

# The general heat balance equation (Beskov1965):

# Q_inflent = Q_effluent that results in:
# Q1 + Q2 + Q3 = Q4 + Q5 

# Q1 - heat of influent streams
# Q2 - heat of reaction of pulping
# Q3 - the supplied heat
# Q4 - het of effluent streams
# Q5 - heat losses.

# Q3 can be derived

# Q3 = Q4 + Q5 - Q1 - Q2
# where
# Q4 - Q1 = Q_sens_i - is a sensble heat
# Q2 = Q_lat_i - is a latent heat which is exothermic
# Q5 = Q_losses_i
# Losses are taking into account as total heat losses.
# Not heat losses of exactly specific heat losses.

# Delignification

Qsens_e2 = C_H2O * H2O12 * (T1 - T01_h) + C_H2O * H2O21* (T1 - T01_h) + C_w * (Carb12 + Lig12) * (T1 - T01_h) + C_s * SODA21 * (T1 - T01_h)  # (e-6)

Qlat_e2 = Y * (Carb12 + Lig12) # (e-7)

Qloss_e2 = (Qsens_e2 + Qlat_e2) * Loss_heat # (e-8)

Qsup_e2 = Qsens_e2 - Qlat_e2 # + Qloss_e2 # (e-9)

# per component

Qwater_delig_flf = C_H2O * H2O12 * (T1 - T01_h) + C_H2O * H2O21* (T1 - T01_h)

Qwood_delig_flf = C_w * (Carb12 + Lig12) * (T1 - T01_h)

Qsoda_delig_flf = C_s * SODA21 * (T1 - T01_h)

# Defibration

Qsens_e1 = (C_H2O * H2O11 + C_w * (Carb11 + Lig11)) * (Tdef - T01_c) # (e-10) assuming it comes 
# with the ambinet temperature.

Qlat_e1 = 0 # (ii) assuming no heat of the reaction there

Qloss_e1 = (Qsens_e1 + Qlat_e1) * Loss_heat # (e-11)

Qsup_e1 = Qsens_e1 + Qlat_e1 # + Qloss_e1 # (e-12)

# percomponent

Qwater_def_flf = C_H2O * H2O11 * (Tdef - T01_c)

Qwood_def_flf = (Carb11 + Lig11) * (Tdef - T01_c)

# Dryer

# Qdryer = (dH3 - dH1) * H2O36flf 
# see description in AlkOx section for explanation

Qsens_dryer_flf = C_H2O * (H2O13 - H2O14) * (100 - T01_h)

Qlat_dryer_flf = hev * (H2O13 - H2O14)

Qdryer_flf = Qsens_dryer_flf + Qlat_dryer_flf

# per component

Qwater_dryer_flf = Qdryer_flf

# Evaporator and condenser => No. MVR. Not applicable

# Assuming heating of pulp from 80 to 100 C is negilible.
# Thus only water is taking part in the balance.
# The amount of energy consumed for evaporation and released for condensation
# are the same. In other words, water is evaporated in evaoprater and dryer. 
# The energy is consumed.
# Then this energy is recovered in condenser. Heat losses are taking into account.

# For the evaporator

# Sensible heat for water and soda.
Qsens_ev_flf = (C_H2O * (H2O34flf) + C_s * (SODA34)) * (100 - T01_h)

# Latent heat for water. 50-90% of water is evaporated. See mass balance.
Qlat_ev_flf = (dH3 - dH1) * H2O342

Qtot_ev_flf = Qsens_ev_flf + Qlat_ev_flf

# For condenser

Qcond_flf = Qlat_ev_flf + Qlat_dryer_flf #hev * (H2O36flf + H2O342) # including water of evaporator

# Heat losses of the condesnser

Qcond_loss = Qcond_flf * Loss_heat

Qtot_ev_flf = Qsens_ev_flf + Qlat_ev_flf

# Wet air oxidation

# Qsens_wo = (C_H2O * (H2O34flf) + C_s * (SODA34)) * (Two - T0wo) # (e-17)
#Qsens_wo = H2O34flf * (dH2 - dH1) + C_s * (SODA34) * (Two - T0wo) # without evaporator

Qsens_wo = H2O341 * (dH2 - dH1) + C_s * (SODA341) * (Two - T0wo) # with evaporator

Qlat_wo = 0 # (82) assuming no evaporation

Qloss_wo = (Qsens_wo + Qlat_wo) * Loss_heat # (e-18) 

Qsup_wo_flf = Qsens_wo + Qlat_wo # + Qloss_wo # (e-19)

# Per component

Qwater_wao_flf = H2O341 * (dH2 - dH1) 

Qsoda_wao_flf = + C_s * (SODA341) * (Two - T0wo)

# Total supplied heat (GJ/t)

HEAT_GJ_FLF = (Qsup_e1 + Qsup_e2 + Qsup_wo_flf + Qdryer_flf) * 1e-3 # (e-20)  + Qsens_ev_flf

# Heat in MWh
HEAT_MWh = HEAT_GJ_FLF * 2.777778e-1 # (e-21)

# Electrical energy for pump of E-4 (MWh/t)

# The power of the centrifugal pump is (Pavlov1987):
# N = Q * density * g * Head / 1000 * efficiency, (kW),
# Q - flow (m3/s),
# density = m / V, (kg/m3) i.e. m = V * density, this results in
# N = m * g * H / 1000 * efficiency,
# when m is specific mass flows (t/t) and converting it to kg:
# N = (Total31) * 1e+3 * g * H / 1e+3 * eff
# N = (Total31) * g * H / eff.
# Specific mass flows are in kg, not kg/s.
# kW = kJ / s, but there are no seconds. Thus, these are kJ.
# kJ are units of energy. Then N => E, i.e. energy, not power.
# E = (Total31) * g * Head * eff^-1 (kJ/t)
# Converting it to MWh / t by multiplying 2.777778e-7
# Epump = (Total31) * g * Head * 2.777778e-7 * eff^-1.

Epump = Total31_FLF * g * Head * 2.777778e-7 * eff**-1 # (e-23)

Emvr_flf = Emvr * H2O342

Elect_MWh_FLF = Edef2 + Epump + Ewh + Emvr_flf #(e-24)


# Total energy consumption (MWh/t)
HEAT_MWh
Elect_MWh_FLF

ENERGY = HEAT_MWh + Elect_MWh_FLF # (e-22)

# Creating the final table
Unit = ["E-1", "E-2", "E-5", "Total"]
Heat = [Qsup_e1 * 1e-3, Qsup_e2 * 1e-3, Qsup_wo_flf * 1e-3, HEAT_GJ_FLF]

data = {
    "Unit": Unit,
    "Heat": Heat
}

Heat_bal = pd.DataFrame(data)

# Round the numeric values to 2 digits after the decimal point
Heat_bal["Heat"] = Heat_bal["Heat"].round(2)

# print(Heat_bal)

# Total consumed heat for fibre line: cooking, defibration and delignification (GJ/t)
Heat_FLF_fibre = (Qsup_e1 + Qsup_e2) * 1e-3 # (e-23)

# According to literature (Fardim2011, p.251) the steam consumption 
# for the NSSC pulping of hardwood at LtoW 2 - 2.2 equals 1.6 - 2.4 GJ/tp.
# For the softwood at LtoW 3 the consumed steam is 7 GJ/tp.
# Assuming heat consumption equals steam consumption,
# the obtained value by equation (e-23) is comparable 
# with literature taking into account 2 stages and higher LtoW (4 and 10).
# Accoring to Tikka2008, p.290 Table 1
# there is 3.8 GJ/t for NSSC of heat consumption.


# Specific heat for the FLF process exluding wet air oxidation

# Summarizing the amount of heat (GJ/tp)

# Total sensible heat

Heat_FLF_sens = (Qsens_e1 + Qsens_e2 + Qsens_dryer_flf + Qsens_wo) * 1e-3 

# Including
# Sensible heat for water

Water_FLF_sens = (Qwater_delig_flf + Qwater_def_flf + Qwater_dryer_flf + Qwater_wao_flf) * 1e-3

# Sensible heat for wood and pulp

Wood_FLF_sens =  (Qwood_def_flf + Qwood_delig_flf) * 1e-3

# Sensible heat for Na2CO3

Soda_FLF_sens =  (Qsoda_delig_flf + Qsoda_wao_flf) * 1e-3

# Total latent heat

Heat_FLF_lat = Qlat_e2 * -1 *  1e-3

# Total heat losses

Heat_FLF_loss = HEAT_GJ_FLF * Loss_heat #(Qloss_e1 + Qloss_e2 + Qloss_wo + Qcond_loss) * 1e-3

# Total heat FLF (GJ/tp)
# Including fibre line, WAO and losses

Heat_FLF = (HEAT_GJ_FLF + Heat_FLF_loss)

# Total electricity consumption (MWh/tp)

Elect_FLF = Elect_MWh_FLF

print("Results derived from FLF energy balance")

print("Total heat consumption FLF (GJ/tp)", round(Heat_FLF, 4))

print("Total electricity consumption FLF (MWh/tp)", round(Elect_FLF, 4))

# Scenario when lignin is incnerated to produce energy

# Heat generated from lignin burning

Lig_heat_FLF = Lig32 * lig_cal * 0.9 * (1 - Loss_heat)

print("Scenario when heat is generated from lignin (FLF) (GJ/tp)", round(Lig_heat_FLF, 2)) 


#%%

# Summarizing data of techno assessment

print("Results of techno assessment of AlkOx and FLF")

Qkraft = Qdelig_kraft + Qevap_kraft + Qdr_kraft + Qrc_kraft + Qloss_kraft + Qrecboil_kraft
Qkraft_nb = Qdelig_kraft + Qevap_kraft + Qdr_kraft + Qrc_kraft + Qloss_kraft

# Create the data dictionary
data = {
    "Process": [
        "Yield (%)",
        "Wood consumption (t/tp)",
        "Soda consumption (kg/tp)",
        "Oxygen consumption (kg/tp) (without recovery)",
        "Water consumption (t/tp)",
        "Total electricity consumption (kWh/tp)",
        "Total heat consumption (GJ/tp)",
        "with boiler",
    ],
    "AlkOx": [
        yield_alkox * 1e+2, Wood11_AlkOx, SODA_AlkOx * 1e+3, O2_AlkOx * 1e+3, Water_AlkOx, Elect_AlkOx * 1e+3, Heat_AlkOx, Heat_AlkOx - Lig_heat_alkox, 
    ],
    "FLF": [
        yield_flf * 1e+2, Wood11_FLF, SODA_FLF * 1e+3, O2_FLF * 1e+3, Water_FLF, Elect_FLF * 1e+3, Heat_FLF, Heat_FLF - Lig_heat_FLF, 
    ],
    "Kraft": [47, 2.050, 9.2, 12, 1.640, -910, Qkraft_nb, Qkraft, 
        
        ]
}

# Create the DataFrame
df_techno_ev = round(pd.DataFrame(data),3)
print(df_techno_ev)

#%%

# Heat distibution vs equipment

print("Heat distibution vs equipment (GJ/tp)")

# Define the data for the table using the predefined variables
# Define the data for the table using the predefined variables
data = {
    "Process": [
        "Delignification",
        "Defibration",
        "Evaporation",
        "Dryer",
        "WAO",
        "Recaustization",
        "Loss",
        "Total heat without boiler",
        "Boiler",     
    ],
    "AlkOx (GJ/tp)": [
        (Qsup1 + Qsup2) * 1e-3,
        Qsup_d * 1e-3,
        "-",
        Qdryer_alkox * 1e-3,  #*
        Qsup_wo_alkox * 1e-3,
        "-",
        Heat_AlkOx_loss,
        (Qsup1 + Qsup2 + Qsup_d + Qdryer_alkox + Qsup_wo_alkox + Heat_AlkOx_loss * 1e3) * 1e-3,
        Lig_heat_alkox * -1
    ],
    "FLF (GJ/tp)": [
        Qsup_e2 * 1e-3,
        Qsup_e1 * 1e-3,
        "-",
        Qdryer_flf * 1e-3,  #*
        Qsup_wo_flf * 1e-3,
        "-",
        Heat_FLF_loss,
        (Qsup_e2 + Qsup_e1 + Qdryer_flf + Qsup_wo_flf + Heat_FLF_loss * 1e3) * 1e-3,
        Lig_heat_FLF * -1
    ],
    "Kraft (GJ/tp)": [
        Qdelig_kraft,
        "-",
        Qevap_kraft,
        Qdr_kraft,
        "-",
        Qrc_kraft,
        Qloss_kraft,
        Qdelig_kraft + Qevap_kraft + Qdr_kraft + Qrc_kraft + Qloss_kraft,  #+ Qrecboil_kraft 
        Qrecboil_kraft
    ]
}

# * No problem if Qdryer_alkox = Qdryer_flf. Because 1 ton of pulp and 30% consistency.
# If Consistnecy is different for AlkOx and FLF, this should be different.
# For example 30 and 28%, respectively.   

# Create the DataFrame from the data
heat_units = pd.DataFrame(data)

heat_units = heat_units.map(lambda x: round(x, 3) if isinstance(x, (int, float)) else x)

print(heat_units)

#%%

# Sizing of the equipment

# Evaporator

# AlkOx

# Heat for the evaporator in Watts
# Qev_w_alkox = Qtot_ev_alkox * 1e+6 / 3600
# Heat transfer area
# A = Qev_w_alkox / (U * 100-T01_h)
# => not suitable since evaporation time is 3600 s (1h) and it is unknown

# Biomass boiler

# According to Caputo2005, boiler purchased equipment costs are calculated
# as empirical equation (EUR):
# Boiler = 1.34 * 1e+6 * Wne ** 0.694.
# Wne - is electricalt output power (MW) calcualted as
# Wne = M * eff * LHV / 3600 * OH,
# M - mass flow of biomass (t/y), eff - electrical eff of the boiler 30% maximum,
# LHV - lower heating value or calorific value of fuel, i.e. lignin or wood
# LHV = 20 KJ/kg
# OH operating hours per year
# Rearranging the equation taking into account that M = Qtot / LHV 
# Wne = Qtot * eff / 3600 * OH * 24
# The overall equation for the PE boiler costs (EUR):
# cost_boil_up = 1.34 * 1e+6 * ((Heat_process * Cap_new * BE) / (3600 * OP *24)) ** 0.694 * (cepci_2024 / cepci_2005)
# For the condenser calculation is in the same way:
# Condenser = 3.98 * 1e+5 * Wne ** 0.333 .
# Make sure the units are correct!!!


#%%

# Economic assessment
# Methodology according to Peters2003 and Ponomarev2022

print("*")
print("Economic Assessment-----------------------------")
print("*")
print("*")

#%%

# CAPEX
# Direct costs are already included in the equipment costs taken from Kangas2014
# The rest are multiplied by CAPEX coefficient
# MEUR

#print("CAPEX")

# Estimation of equipment costs

# import numpy as np

# Assuming the following production capacities (kt/yr)

cap_new = np.array([2.50 * 1e+5, 5.00 * 1e+5, 7.50 * 1e+5])

# Fibre line: Wood handling, Delignification (i.e. cooking and O2 delignification, defibration 
# and  drying of pulp), MVR and boiler.

# For AlkOx
cost_delig_AlkOx = cost_delig * (cap_new / Cap_fl) ** Cap_exp * (cepci_2024 / cepci_2014) * 1e-6 

# For FLF
cost_delig_FLF = cost_delig * 0.5 * (cap_new / Cap_fl) ** Cap_exp * (cepci_2024 / cepci_2014) * 1e-6 # two times smaller compared to AlkOx since no cooking

# The rest are similar for AlkOx and FLF

# Wood handling
cost_wh_up = cost_wh * (cap_new / Cap_fl) ** Cap_exp * (cepci_2024 / cepci_2014) * 1e-6

# Defibration 
cost_defibr_up = cost_defibr * (cap_new / Cap_defibr) ** Cap_exp * (cepci_2024 / cepci_2013) * 1e-6

# Drying
cost_dry_up = cost_dry * (cap_new / Cap_fl) ** Cap_exp * (cepci_2024 / cepci_2014) * 1e-6

# Equipment related to energy recuperation and producing

# AlkOx

# MVR

cap_mvr_new_alkox = Total352 * (cap_new / (24 * OP)) # 5.12 of TEA_notes2.0

cost_mvr_up_alkox = cost_mvr * (cap_mvr_new_alkox / Cap_mvr) ** Cap_exp * (cepci_2024 / cepci_2017) * capex_coef * ER_US * 1e-6

# Boiler

cost_boil_up_alkox = 1.34 * ((Heat_AlkOx * cap_new * BE) / (3.6 * OP * 24)) ** 0.694 * (cepci_2024 / cepci_2005) * capex_coef

# Condenser 

cost_cond_up_alkox = 0.398 * ((Heat_AlkOx * cap_new * BE) / (3.6 * OP * 24)) ** 0.333 * (cepci_2024 / cepci_2005) * capex_coef

# FLF

# MVR

cap_mvr_new_flf = Total342 * (cap_new / (24 * OP)) # 5.12 of TEA_notes2.0

cost_mvr_up_flf = cost_mvr * (cap_mvr_new_flf / Cap_mvr) ** Cap_exp * (cepci_2024 / cepci_2017) * capex_coef * ER_US * 1e-6

# Boiler

cost_boil_up_flf = 1.34 * ((Heat_FLF * cap_new * BE) / (3.6 * OP * 24)) ** 0.694 * (cepci_2024 / cepci_2005) * capex_coef

# Condenser 

cost_cond_up_flf = 0.398 * ((Heat_FLF * cap_new * BE) / (3.6 * OP * 24)) ** 0.333 * (cepci_2024 / cepci_2005) * capex_coef

# Equipment related to the recovery of chemicals, water and lignin

# Membrane 

#AlkOx

cap_memb_new_alkox = (cap_new) * (Total31_AlkOx + Total32_AlkOx)

cost_memb_up_alkox = cost_memb * (cap_memb_new_alkox / Cap_memb) ** Cap_exp * (cepci_2024 / cepci_2017) * capex_coef * 1e-6

#FLF

cap_memb_new_flf = (cap_new) * (Total31_FLF)

cost_memb_up_flf = cost_memb * (cap_memb_new_flf / Cap_memb) ** Cap_exp * (cepci_2024 / cepci_2017) * capex_coef * 1e-6

# Wet air oxidation

#AlkOx

cap_wao_new_alkox = (cap_new / OP) * (Total351) #total 351 exists only for alkox

cost_wo_up_alkox = cost_wo * (cap_wao_new_alkox / Cap_wo) ** Cap_exp * (cepci_2024 / cepci_2024) * capex_coef * ER * 1e-6

#FLF

cap_wao_new_flf = (cap_new / OP) * (Total341) #total 341 exists only for flf

cost_wo_up_flf = cost_wo * (cap_wao_new_flf / Cap_wo) ** Cap_exp * (cepci_2024 / cepci_2024) * capex_coef * ER * 1e-6

# CAPEX

CAPEX_AlkOx = capex_ovat * (cost_wh_up + cost_delig_AlkOx + cost_defibr_up + cost_dry_up + cost_mvr_up_alkox + cost_boil_up_alkox + cost_cond_up_alkox + cost_memb_up_alkox + cost_wo_up_alkox)

CAPEX_FLF = capex_ovat * (cost_wh_up + cost_delig_FLF + cost_defibr_up + cost_dry_up + cost_mvr_up_flf + cost_boil_up_flf + cost_cond_up_alkox + cost_memb_up_flf + cost_wo_up_flf)

CAPEX_kraft = cost_kraft * (cap_new / Cap_fl) ** Cap_exp * (cepci_2024 / cepci_2014) * 1e-6 # Updated CAPEX kraft for the information purpose.

#%%

# Summirizing the results of CAPEX in table

# Create DataFrames
# AlkOx
data_capex_alkox = {
    "Assumed Capacity (kt/yr)": [
        "Wood Handling (MEUR)", 
        "Delignification (MEUR)", 
        "Defibration (MEUR)",
        "Drying (MEUR)", 
        "MVR (MEUR)", 
        "Biomass Boiler (MEUR)",
        "Condenser (MEUR)",  
        "Membrane (MEUR)", 
        "Wet Air Oxidation (MEUR)", 
        "Total CAPEX (MEUR)"
    ],
    cap1: [
        cost_wh_up[0], 
        cost_delig_AlkOx[0], 
        cost_defibr_up[0], 
        cost_dry_up[0], 
        cost_mvr_up_alkox[0], 
        cost_boil_up_alkox[0], 
        cost_cond_up_alkox[0],  
        cost_memb_up_alkox[0], 
        cost_wo_up_alkox[0], 
        CAPEX_AlkOx[0]
    ],
    cap2: [
        cost_wh_up[1], 
        cost_delig_AlkOx[1], 
        cost_defibr_up[1], 
        cost_dry_up[1], 
        cost_mvr_up_alkox[1], 
        cost_boil_up_alkox[1], 
        cost_cond_up_alkox[1],  
        cost_memb_up_alkox[1], 
        cost_wo_up_alkox[1], 
        CAPEX_AlkOx[1]
    ],
    cap3: [
        cost_wh_up[2], 
        cost_delig_AlkOx[2], 
        cost_defibr_up[2], 
        cost_dry_up[2], 
        cost_mvr_up_alkox[2], 
        cost_boil_up_alkox[2], 
        cost_cond_up_alkox[2],  
        cost_memb_up_alkox[2], 
        cost_wo_up_alkox[2], 
        CAPEX_AlkOx[2]
    ]
}

# Create DataFrames
# FLF
data_capex_flf = {
    "Assumed Capacity (kt/yr)": [
        "Wood Handling (MEUR)", 
        "Delignification (MEUR)", 
        "Defibration (MEUR)",
        "Drying (MEUR)", 
        "MVR (MEUR)", 
        "Biomass Boiler (MEUR)",
        "Condenser Costs (MEUR)",  
        "Membrane (MEUR)", 
        "Wet Air Oxidation (MEUR)", 
        "Total CAPEX (MEUR)"
    ],
    cap1: [
        cost_wh_up[0], 
        cost_delig_FLF[0], 
        cost_defibr_up[0], 
        cost_dry_up[0], 
        cost_mvr_up_flf[0], 
        cost_boil_up_flf[0], 
        cost_cond_up_flf[0],  
        cost_memb_up_flf[0], 
        cost_wo_up_flf[0], 
        CAPEX_FLF[0]
    ],
    cap2: [
        cost_wh_up[1], 
        cost_delig_FLF[1], 
        cost_defibr_up[1], 
        cost_dry_up[1], 
        cost_mvr_up_flf[1], 
        cost_boil_up_flf[1], 
        cost_cond_up_flf[1],  
        cost_memb_up_flf[1], 
        cost_wo_up_flf[1], 
        CAPEX_FLF[1]
    ],
    cap3: [
        cost_wh_up[2], 
        cost_delig_FLF[2], 
        cost_defibr_up[2], 
        cost_dry_up[2], 
        cost_mvr_up_flf[2], 
        cost_boil_up_flf[2], 
        cost_cond_up_flf[2],  
        cost_memb_up_flf[2], 
        cost_wo_up_flf[2], 
        CAPEX_FLF[2]
    ]
}




df_capex_alkox = pd.DataFrame(data_capex_alkox)
df_capex_flf = pd.DataFrame(data_capex_flf)

print("CAPEX AlkOx (MEUR) \n",round (df_capex_alkox,2))
print("CAPEX FLF (MEUR) \n",round (df_capex_flf,2))

#%%

# OPEX
#print("OPEX")

# import numpy as np

# AlkOx
#print("OPEX of AlkOx")

# Variable costs (VC) (EUR/tp)

wood_vc_alkox = wood_p * Wood11_AlkOx * cap_new * 1e-6 # Wood (MEUR/yr) (AlkOx)

water_vc_alkox = water_p * Water_AlkOx * cap_new * 1e-6 # Water (MEUR/yr)

heat_vc_alkox = heat_p * Heat_AlkOx * cap_new * 1e-6 # Heat (MEUR/yr)

heat_vc_alkox2 = heat_p * (Heat_AlkOx - Lig_heat_alkox) * cap_new * 1e-6 # Heat including lignin burning (MEUR/yr)

elect_vc_alkox = elec_p * Elect_AlkOx * cap_new * 1e-6 # Electricity (MEUR/yr)

soda_vc_alkox = soda_p * SODA_AlkOx * cap_new * 1e-6 # Soda (MEUR/yr) (AlkOx)

o2_vc_alkox = o2_p * O2_AlkOx * cap_new * 1e-6 # O2 (MEUR/yr)

vc_alkox = wood_vc_alkox + water_vc_alkox + heat_vc_alkox + elect_vc_alkox + soda_vc_alkox + o2_vc_alkox  # Total Variable Costs (MEUR/yr)

# For Scenario 2 variable costs
vc_alkox2 = wood_vc_alkox + water_vc_alkox + heat_vc_alkox2 + elect_vc_alkox + soda_vc_alkox + o2_vc_alkox

# Fixed costs, general expences

mr_fc_alkox =(CAPEX_AlkOx / capex_coef) * mr # Maintenance And Repairs (MEUR/yr)

op_fc_alkox = op * mr_fc_alkox # Operating Suppliers (MEUR/yr)

lb_fc_alkox = labor * vc_alkox # Labor (MEUR/yr) (AlkOx)

sup_fc_alkox = sup * lb_fc_alkox # Supervision (MEUR/yr) (AlkOx)

ac_fc_alkox = ac * lb_fc_alkox # Administrative Costs (MEUR/yr)

sm_fc_alkox = sm * vc_alkox # Sales And Marketing (MEUR/yr) (AlkOx)

fc_alkox = mr_fc_alkox + op_fc_alkox + lb_fc_alkox + sup_fc_alkox + ac_fc_alkox + sm_fc_alkox # Total Fixed Costs (MEUR/yr) (AlkOx)

# Depriciation

depr_alkox = depr * CAPEX_AlkOx # Depriciation (MEUR/yr)

# Revenue from lignin

lig_alkox_rev = lignin_p * Lignin_AlkOx * cap_new * 1e-6 * (-1)

# Total OPEX

OPEX_AlkOx = opex_ovat * (vc_alkox + fc_alkox + depr_alkox + lig_alkox_rev) # Total OPEX (MEUR/yr)

OPEX_AlkOx2 = (vc_alkox2 + fc_alkox + depr_alkox) # OPEX incl. lignin burning

# FLF

#print("OPEX of FLF")

# Variable costs (VC) (MEUR/tp)

wood_vc_flf = wood_p * Wood11_FLF * cap_new * 1e-6 # Wood (MEUR/yr) (FLF)

water_vc_flf = water_p * Water_FLF * cap_new * 1e-6 # Water (MEUR/yr)

heat_vc_flf = heat_p * Heat_FLF * cap_new * 1e-6 # Heat (MEUR/yr)

heat_vc_flf2 = heat_p * (Heat_FLF - Lig_heat_FLF) * cap_new * 1e-6 # Heat including lignin burning (MEUR/yr)

elect_vc_flf = elec_p * Elect_FLF * cap_new * 1e-6 # Electricity (MEUR/yr)

soda_vc_flf = soda_p * SODA_FLF * cap_new * 1e-6 # Soda (MEUR/yr) (FLF)

o2_vc_flf = o2_p * O2_FLF * cap_new * 1e-6 # O2 (MEUR/yr)

vc_flf = wood_vc_flf + water_vc_flf + heat_vc_flf + elect_vc_flf + soda_vc_flf + o2_vc_flf # Total Variable Costs (MEUR/yr)

# For Scenario2 variable costs
vc_flf2 = wood_vc_flf + water_vc_flf + heat_vc_flf2 + elect_vc_flf + soda_vc_flf + o2_vc_flf

# Fixed costs, general expenses

mr_fc_flf = (CAPEX_FLF / capex_coef) * mr # Maintenance And Repairs (MEUR/yr)

op_fc_flf = op * mr_fc_flf # Operating Suppliers (MEUR/yr)

lb_fc_flf = labor * vc_flf # Labor (MEUR/yr) (FLF)

sup_fc_flf = sup * lb_fc_flf # Supervision (MEUR/yr) (FLF)

ac_fc_flf = ac * lb_fc_flf # Administrative Costs (MEUR/yr)

sm_fc_flf = sm * vc_flf # Sales And Marketing (MEUR/yr) (FLF)

fc_flf = mr_fc_flf + op_fc_flf + lb_fc_flf + sup_fc_flf + ac_fc_flf + sm_fc_flf # Total Fixed Costs (MEUR/yr) (FLF)

# Depreciation

depr_flf = depr * CAPEX_FLF # Depreciation (MEUR/yr)

# Revenue from lignin

lig_flf_rev = lignin_p * Lignin_FLF * cap_new * 1e-6 * (-1)

# Total OPEX

OPEX_FLF = opex_ovat * (vc_flf + fc_flf + depr_flf + lig_flf_rev) # Total OPEX (MEUR/yr)

OPEX_FLF2 = (vc_flf2 + fc_flf + depr_flf) # OPEX incl. lignin burning

# Kraft 

#print("OPEX of Kraft")

OPEX_kraft = kraft_tpc * cap_new * 1e-6

#%%
# Summirizing the results of OPEX in table

# Create the data dictionary for AlkOx OPEX
data_opex_alkox = {
    "Assumed Capacity (kt/yr)": [
        "Wood (MEUR/yr)", "Water (MEUR/yr)", "Heat (MEUR/yr)", "Heat Scenario 2 (MEUR/yr)", "Electricity (MEUR/yr)", 
        "Soda (MEUR/yr)", "O2 (MEUR/yr)", "Total Variable Costs (MEUR/yr)", "Maintenance And Repairs (MEUR/yr)", 
        "Operating Suppliers (MEUR/yr)", "Labor (MEUR/yr)", "Supervision (MEUR/yr)", "Administrative Costs (MEUR/yr)", 
        "Sales And Marketing (MEUR/yr)", "Total Fixed Costs (MEUR/yr)", "Depreciation (MEUR/yr)", 
        "Revenue from lignin (MEUR/yr)", "Total OPEX (MEUR/yr)", "Total OPEX Scenario 2 (MEUR/yr)"
    ],
    cap1: [
        wood_vc_alkox[0], water_vc_alkox[0], heat_vc_alkox[0], heat_vc_alkox2[0], elect_vc_alkox[0], soda_vc_alkox[0], o2_vc_alkox[0],
        vc_alkox[0], mr_fc_alkox[0], op_fc_alkox[0],
        lb_fc_alkox[0], sup_fc_alkox[0], ac_fc_alkox[0], sm_fc_alkox[0],
        fc_alkox[0], depr_alkox[0], lig_alkox_rev[0], OPEX_AlkOx[0], OPEX_AlkOx2[0]
    ],
    cap2: [
        wood_vc_alkox[1], water_vc_alkox[1], heat_vc_alkox[1], heat_vc_alkox2[1], elect_vc_alkox[1], soda_vc_alkox[1], o2_vc_alkox[1],
        vc_alkox[1], mr_fc_alkox[1], op_fc_alkox[1],
        lb_fc_alkox[1], sup_fc_alkox[1], ac_fc_alkox[1], sm_fc_alkox[1],
        fc_alkox[1], depr_alkox[1], lig_alkox_rev[1], OPEX_AlkOx[1], OPEX_AlkOx2[1]
    ],
    cap3: [
        wood_vc_alkox[2], water_vc_alkox[2], heat_vc_alkox[2], heat_vc_alkox2[2], elect_vc_alkox[2], soda_vc_alkox[2], o2_vc_alkox[2],
        vc_alkox[2], mr_fc_alkox[2], op_fc_alkox[2],
        lb_fc_alkox[2], sup_fc_alkox[2], ac_fc_alkox[2], sm_fc_alkox[2],
        fc_alkox[2], depr_alkox[2], lig_alkox_rev[2], OPEX_AlkOx[2], OPEX_AlkOx2[2]
    ]
}

# Create the DataFrame for AlkOx
df_opex_alkox = pd.DataFrame(data_opex_alkox)

# Create the data dictionary for FLF OPEX
data_opex_flf = {
    "Assumed Capacity (kt/yr)": [
        "Wood (MEUR/yr)", "Water (MEUR/yr)", "Heat (MEUR/yr)", "Heat Scenario 2 (MEUR/yr)", "Electricity (MEUR/yr)", 
        "Soda (MEUR/yr)", "O2 (MEUR/yr)", "Total Variable Costs (MEUR/yr)", "Maintenance And Repairs (MEUR/yr)", 
        "Operating Suppliers (MEUR/yr)", "Labor (MEUR/yr)", "Supervision (MEUR/yr)", "Administrative Costs (MEUR/yr)", 
        "Sales And Marketing (MEUR/yr)", "Total Fixed Costs (MEUR/yr)", "Depreciation (MEUR/yr)", 
        "Revenue from lignin (MEUR/yr)", "Total OPEX (MEUR/yr)", "Total OPEX Scenario 2 (MEUR/yr)"
    ],
    cap1: [
        wood_vc_flf[0], water_vc_flf[0], heat_vc_flf[0], heat_vc_flf2[0], elect_vc_flf[0], soda_vc_flf[0], o2_vc_flf[0],
        vc_flf[0], mr_fc_flf[0], op_fc_flf[0],
        lb_fc_flf[0], sup_fc_flf[0], ac_fc_flf[0], sm_fc_flf[0],
        fc_flf[0], depr_flf[0], lig_flf_rev[0], OPEX_FLF[0], OPEX_FLF2[0]
    ],
    cap2: [
        wood_vc_flf[1], water_vc_flf[1], heat_vc_flf[1], heat_vc_flf2[1], elect_vc_flf[1], soda_vc_flf[1], o2_vc_flf[1],
        vc_flf[1], mr_fc_flf[1], op_fc_flf[1],
        lb_fc_flf[1], sup_fc_flf[1], ac_fc_flf[1], sm_fc_flf[1],
        fc_flf[1], depr_flf[1], lig_flf_rev[1], OPEX_FLF[1], OPEX_FLF2[1]
    ],
    cap3: [
        wood_vc_flf[2], water_vc_flf[2], heat_vc_flf[2], heat_vc_flf2[2], elect_vc_flf[2], soda_vc_flf[2], o2_vc_flf[2],
        vc_flf[2], mr_fc_flf[2], op_fc_flf[2],
        lb_fc_flf[2], sup_fc_flf[2], ac_fc_flf[2], sm_fc_flf[2],
        fc_flf[2], depr_flf[2], lig_flf_rev[2], OPEX_FLF[2], OPEX_FLF2[2]
    ]
}

# Create the DataFrame for FLF
df_opex_flf = pd.DataFrame(data_opex_flf)

# Print the DataFrames
print("OPEX AlkOx (MEUR/yr) \n", round(df_opex_alkox, 2))
print("OPEX FLF (MEUR/yr) \n", round(df_opex_flf, 2))


#%%

# MSP estimation
# Reference for methodology Ponomarev2022

# import numpy as np
# import numpy_financial as npf
# from scipy.stats import linregress

#print("Minimum Selling Price (MSP) Estimation for AlkOx and FLF")

# Assuming the following production capacities (kt/yr)

cap_new = np.array([cap1 * 1e+3, cap2 * 1e+3, cap3 * 1e+3])
#print("Assumed Capacities (ktp/yr)\n", cap_new * 1e-3)

# Selling price range (EUR/tp)

SP = np.array([sp1 * 1e+3, sp2 * 1e+3, sp3 * 1e+3])
#print("Assumed Selling Prices (kEUR/tp)\n", SP * 1e-3)

# AlkOx process
#print("Economics of AlkOx")

# Create combinations of capacities, selling prices, OPEX, CAPEX

cap_expanded = np.repeat(cap_new, len(SP))
sp_expanded = np.tile(SP, len(cap_new))
opex_alkox_expanded = np.repeat(OPEX_AlkOx, len(SP))
capex_alkox_expanded = np.repeat(CAPEX_AlkOx, len(SP))

# Calculate revenue for all combinations
rev_alkox = cap_expanded * sp_expanded * 1e-6
#print("Revenue (MEUR/yr) (AlkOx)\n", np.round(rev_alkox, 2))
#print("Expanded Capacities\n", cap_expanded)
#print("Expanded Selling Prices\n", sp_expanded)

# Gross cash flow 
gcf_alkox = (rev_alkox - opex_alkox_expanded)
#print("Gross Cash Flow (MEUR/yr) (AlkOx)\n", np.round(gcf_alkox, 2))

# Net cash flow
ncf_alkox = gcf_alkox * (1 - tax)
#print("Net Cash Flow (MEUR/yr) (AlkOx)\n", np.round(ncf_alkox, 2))

# Net present value

# Calculate NPV for each combination
npv_alkox = []

for initial_capex, cash_flow in zip(capex_alkox_expanded, ncf_alkox):
    cashflows = [-initial_capex] + [cash_flow] * PL  # First cash flow is initial investment (negative), followed by yearly net cash flows
    npv_alkox.append(npf.npv(DR, cashflows))

npv_alkox = np.array(npv_alkox)
#print(f"NPV (MEUR) (AlkOx): {np.round(npv_alkox,2)}")

# Calculate MSP for each capacity
msp_alkox_values = []

for i in range(len(cap_new)):
    indices = np.arange(i * len(SP), (i + 1) * len(SP))
    sp_subset = sp_expanded[indices]
    npv_subset = npv_alkox[indices]
    
    slope, intercept, r_value, p_value, std_err = linregress(sp_subset, npv_subset)
    msp = (0 - intercept) / slope
    msp_alkox_values.append(msp)

msp_alkox_values = np.array(msp_alkox_values) * 1e-3
#print(f"MSP cap3 AlkOx: {np.round(msp_alkox_values[2], 3)}")
#print(f"Minimum Selling Prices (MSP) (kEUR/adt) for varied capacities of AlkOx process: {np.round(msp_alkox_values, 3)}")

# FLF process
#print("Economics of FLF")

# Create combinations of OPEX, CAPEX

opex_flf_expanded = np.repeat(OPEX_FLF, len(SP))
capex_flf_expanded = np.repeat(CAPEX_FLF, len(SP))

# Calculate revenue for all combinations
rev_flf = cap_expanded * sp_expanded * 1e-6
#print("Revenue (MEUR/yr) (FLF)\n", np.round(rev_flf, 2))

# Gross cash flow 
gcf_flf = (rev_flf - opex_flf_expanded)
#print("Gross Cash Flow (MEUR/yr) (FLF)\n", np.round(gcf_flf, 2))

# Net cash flow
tax = 0.2  # Example tax rate; replace this with your actual tax rate
ncf_flf = gcf_flf * (1 - tax)
#print("Net Cash Flow (MEUR/yr) (FLF)\n", np.round(ncf_flf, 2))

# Net present value

# Calculate NPV for each combination
npv_flf = []

for initial_capex, cash_flow in zip(capex_flf_expanded, ncf_flf):
    cashflows = [-initial_capex] + [cash_flow] * PL  # First cash flow is initial investment (negative), followed by yearly net cash flows
    npv_flf.append(npf.npv(DR, cashflows))

npv_flf = np.array(npv_flf)
#print(f"NPV (MEUR) (FLF): {np.round(npv_flf, 2)}")

# Calculate MSP for each capacity
msp_flf_values = []

for i in range(len(cap_new)):
    indices = np.arange(i * len(SP), (i + 1) * len(SP))
    sp_subset = sp_expanded[indices]
    npv_subset = npv_flf[indices]
    
    slope, intercept, r_value, p_value, std_err = linregress(sp_subset, npv_subset)
    msp = (0 - intercept) / slope
    msp_flf_values.append(msp)

msp_flf_values = np.array(msp_flf_values)*1e-3
#print(f"MSP cap3 FLF: {np.round(msp_flf_values[2], 3)}")
#print(f"Minimum Selling Prices (MSP)(kEUR/adt) for varied capacities of FLF process: {np.round(msp_flf_values, 3)}")

# Kraft process
#print("Economics of Kraft")

# Create combinations of OPEX, CAPEX

opex_kraft_expanded = np.repeat(OPEX_kraft, len(SP))
capex_kraft_expanded = np.repeat(CAPEX_kraft, len(SP))

# Calculate revenue for all combinations
rev_kraft = cap_expanded * sp_expanded * 1e-6
#print("Revenue (MEUR/yr) (kraft)\n", np.round(rev_kraft, 2))

# Gross cash flow 
gcf_kraft = (rev_kraft - opex_kraft_expanded)
#print("Gross Cash Flow (MEUR/yr) (kraft)\n", np.round(gcf_kraft, 2))

# Net cash flow
tax = 0.2  # Example tax rate; replace this with your actual tax rate
ncf_kraft = gcf_kraft * (1 - tax)
#print("Net Cash Flow (MEUR/yr) (kraft)\n", np.round(ncf_kraft, 2))

# Net present value

# Calculate NPV for each combination
npv_kraft = []

for initial_capex, cash_flow in zip(capex_kraft_expanded, ncf_kraft):
    cashflows = [-initial_capex] + [cash_flow] * PL  # First cash flow is initial investment (negative), followed by yearly net cash flows
    npv_kraft.append(npf.npv(DR, cashflows))

npv_kraft = np.array(npv_kraft)
#print(f"NPV (MEUR) (kraft): {np.round(npv_kraft, 2)}")

# Calculate MSP for each capacity
msp_kraft_values = []

for i in range(len(cap_new)):
    indices = np.arange(i * len(SP), (i + 1) * len(SP))
    sp_subset = sp_expanded[indices]
    npv_subset = npv_kraft[indices]
    
    slope, intercept, r_value, p_value, std_err = linregress(sp_subset, npv_subset)
    msp = (0 - intercept) / slope
    msp_kraft_values.append(msp)

msp_kraft_values = np.array(msp_kraft_values)*1e-3
#print(f"Minimum Selling Prices (MSP)(kEUR/adt) for varied capacities of KRAFT process: {np.round(msp_kraft_values, 3)}")

#%%

#print("----------Scenario2 when lignin is burnt----------")
#print("----------MSP estimation----------")

# Assuming the following production capacities (kt/yr)
cap_new = np.array([cap1 * 1e+3, cap2 * 1e+3, cap3 * 1e+3])
#print("Assumed Capacities (ktp/yr)\n", cap_new * 1e-3)

# Selling price range (EUR/tp)
SP = np.array([sp1 * 1e+3, sp2 * 1e+3, sp3 * 1e+3])
#print("Assumed Selling Prices (kEUR/tp)\n", SP * 1e-3)

# Economics of AlkOx
#print("Economics of AlkOx")

# Create combinations of capacities, selling prices, OPEX, CAPEX
cap_expanded = np.repeat(cap_new, len(SP))
sp_expanded = np.tile(SP, len(cap_new))
opex_alkox_expanded2 = np.repeat(OPEX_AlkOx2, len(SP))
capex_alkox_expanded = np.repeat(CAPEX_AlkOx, len(SP))

# Calculate revenue for all combinations
rev_alkox = cap_expanded * sp_expanded * 1e-6
#print("Revenue (MEUR/yr) (AlkOx)\n", np.round(rev_alkox, 2))

# Gross cash flow
gcf_alkox2 = (rev_alkox - opex_alkox_expanded2)
#print("Gross Cash Flow (MEUR/yr) (AlkOx)\n", np.round(gcf_alkox2, 2))

# Net cash flow
ncf_alkox2 = gcf_alkox2 * (1 - tax)
#print("Net Cash Flow (MEUR/yr) (AlkOx)\n", np.round(ncf_alkox2, 2))

# Net present value

# Calculate NPV for each combination
npv_alkox = []

for initial_capex, cash_flow in zip(capex_alkox_expanded, ncf_alkox2):
    cashflows = [-initial_capex] + [cash_flow] * PL  # First cash flow is initial investment (negative), followed by yearly net cash flows
    npv_alkox.append(npf.npv(DR, cashflows))

npv_alkox = np.array(npv_alkox)
#print(f"NPV (MEUR) (AlkOx): {np.round(npv_alkox,2)}")

# Calculate MSP for each capacity
msp_alkox_values2 = []

for i in range(len(cap_new)):
    indices = np.arange(i * len(SP), (i + 1) * len(SP))
    sp_subset = sp_expanded[indices]
    npv_subset = npv_alkox[indices]
    
    slope, intercept, r_value, p_value, std_err = linregress(sp_subset, npv_subset)
    msp = (0 - intercept) / slope
    msp_alkox_values2.append(msp)

msp_alkox_values2 = np.array(msp_alkox_values2) * 1e-3
#print(f"Minimum Selling Prices (MSP) (kEUR/adt) for varied capacities of AlkOx process: {np.round(msp_alkox_values2, 3)}")

# Economics of FLF
#print("Economics of FLF")

# Create combinations of OPEX, CAPEX
opex_flf_expanded2 = np.repeat(OPEX_FLF2, len(SP))
capex_flf_expanded = np.repeat(CAPEX_FLF, len(SP))

# Calculate revenue for all combinations
rev_flf = cap_expanded * sp_expanded * 1e-6
#print("Revenue (MEUR/yr) (FLF)\n", np.round(rev_flf, 2))

# Gross cash flow
gcf_flf2 = (rev_flf - opex_flf_expanded2)
#print("Gross Cash Flow (MEUR/yr) (FLF)\n", np.round(gcf_flf2, 2))

# Net cash flow
ncf_flf2 = gcf_flf2 * (1 - tax)
#print("Net Cash Flow (MEUR/yr) (FLF)\n", np.round(ncf_flf2, 2))

# Net present value

# Calculate NPV for each combination
npv_flf = []

for initial_capex, cash_flow in zip(capex_flf_expanded, ncf_flf2):
    cashflows = [-initial_capex] + [cash_flow] * PL  # First cash flow is initial investment (negative), followed by yearly net cash flows
    npv_flf.append(npf.npv(DR, cashflows))

npv_flf = np.array(npv_flf)
#print(f"NPV (MEUR) (FLF): {np.round(npv_flf, 2)}")

# Calculate MSP for each capacity
msp_flf_values2 = []

for i in range(len(cap_new)):
    indices = np.arange(i * len(SP), (i + 1) * len(SP))
    sp_subset = sp_expanded[indices]
    npv_subset = npv_flf[indices]
    
    slope, intercept, r_value, p_value, std_err = linregress(sp_subset, npv_subset)
    msp = (0 - intercept) / slope
    msp_flf_values2.append(msp)

msp_flf_values2 = np.array(msp_flf_values2)*1e-3
#print(f"Minimum Selling Prices (MSP)(kEUR/adt) for varied capacities of FLF process: {np.round(msp_flf_values2, 3)}")




#%% Summurizing the results of revenue, GCF, NCF and NPV estimation in tables

# Create combined indices for slicing arrays correctly
indices = range(len(cap_new) * len(SP))

# Data for AlkOx

data_revenue_alkox = {
    "Capacity (kt/yr)/Price (kEUR/t)": [cap1, cap2, cap3],  # Assume labels reflect different pricing scenarios
    sp1: [rev_alkox[i] for i in indices if indices[i] % len(cap_new) == 0], 
    sp2: [rev_alkox[i] for i in indices if indices[i] % len(cap_new) == 1],
    sp3: [rev_alkox[i] for i in indices if indices[i] % len(cap_new) == 2]
}

data_gcf_alkox = {
    "Capacity (kt/yr)/Price (kEUR/t)": [cap1, cap2, cap3],
    sp1: [gcf_alkox[i] for i in indices if indices[i] % len(cap_new) == 0], 
    sp2: [gcf_alkox[i] for i in indices if indices[i] % len(cap_new) == 1],
    sp3: [gcf_alkox[i] for i in indices if indices[i] % len(cap_new) == 2]
}

data_ncf_alkox = {
    "Capacity (kt/yr)/Price (kEUR/t)": [cap1, cap2, cap3],
    sp1: [ncf_alkox[i] for i in indices if indices[i] % len(cap_new) == 0], 
    sp2: [ncf_alkox[i] for i in indices if indices[i] % len(cap_new) == 1],
    sp3: [ncf_alkox[i] for i in indices if indices[i] % len(cap_new) == 2]
}

data_npv_alkox = {
    "Capacity (kt/yr)/Price (kEUR/t)": [cap1, cap2, cap3],
    sp1: [npv_alkox[i] for i in indices if indices[i] % len(cap_new) == 0], 
    sp2: [npv_alkox[i] for i in indices if indices[i] % len(cap_new) == 1],
    sp3: [npv_alkox[i] for i in indices if indices[i] % len(cap_new) == 2]
}

df_revenue_alkox = pd.DataFrame(data_revenue_alkox)
df_gcf_alkox = pd.DataFrame(data_gcf_alkox)
df_ncf_alkox = pd.DataFrame(data_ncf_alkox)
df_npv_alkox = pd.DataFrame(data_npv_alkox)

#print("Revenue AlkOx (MEUR/yr) \n",round (df_revenue_alkox,2))
#print("GCF AlkOx (MEUR/yr) \n",round (df_gcf_alkox,2))
#print("NCF AlkOx (MEUR/yr) \n",round (df_ncf_alkox,2))
#print("NPV AlkOx (MEUR/yr) \n",round (df_npv_alkox,2))

# Data for FLF

data_revenue_flf = {
    "Capacity (kt/yr)/Price (kEUR/t)": [cap1, cap2, cap3],
    sp1: [rev_flf[i] for i in indices if i % len(cap_new) == 0], 
    sp2: [rev_flf[i] for i in indices if i % len(cap_new) == 1],
    sp3: [rev_flf[i] for i in indices if i % len(cap_new) == 2]
}

data_gcf_flf = {
    "Capacity (kt/yr)/Price (kEUR/t)": [cap1, cap2, cap3],
    sp1: [gcf_flf[i] for i in indices if i % len(cap_new) == 0], 
    sp2: [gcf_flf[i] for i in indices if i % len(cap_new) == 1],
    sp3: [gcf_flf[i] for i in indices if i % len(cap_new) == 2]
}

data_ncf_flf = {
    "Capacity (kt/yr)/Price (kEUR/t)": [cap1, cap2, cap3],
    sp1: [ncf_flf[i] for i in indices if i % len(cap_new) == 0], 
    sp2: [ncf_flf[i] for i in indices if i % len(cap_new) == 1],
    sp3: [ncf_flf[i] for i in indices if i % len(cap_new) == 2]
}

data_npv_flf = {
    "Capacity (kt/yr)/Price (kEUR/t)": [cap1, cap2, cap3],
    sp1: [npv_flf[i] for i in indices if i % len(cap_new) == 0], 
    sp2: [npv_flf[i] for i in indices if i % len(cap_new) == 1],
    sp3: [npv_flf[i] for i in indices if i % len(cap_new) == 2]
}

# Create DataFrames for FLF
df_revenue_flf = pd.DataFrame(data_revenue_flf)
df_gcf_flf = pd.DataFrame(data_gcf_flf)
df_ncf_flf = pd.DataFrame(data_ncf_flf)
df_npv_flf = pd.DataFrame(data_npv_flf)

#print("Revenue FLF (MEUR/yr) \n", pd.DataFrame.round(df_revenue_flf, 2))
#print("GCF FLF (MEUR/yr) \n", pd.DataFrame.round(df_gcf_flf, 2))
#print("NCF FLF (MEUR/yr) \n", pd.DataFrame.round(df_ncf_flf, 2))
#print("NPV FLF (MEUR/yr) \n", pd.DataFrame.round(df_npv_flf, 2))

#%% Summurizing the results of economic evaluation in tables

# Create the data dictionary for AlkOx
data_econ_alkox = {
    "Assumed Capacity (kt/yr)": [
        "CAPEX (MEUR)", "OPEX S1 (MEUR/yr)", "OPEX S2 (MEUR/yr)", "MSP S1 (kEUR/t)", "MSP S2 (kEUR/t)"
    ],
    cap1: [
        CAPEX_AlkOx[0], OPEX_AlkOx[0], OPEX_AlkOx2[0], msp_alkox_values[0], msp_alkox_values2[0]
    ],
    cap2: [
        CAPEX_AlkOx[1], OPEX_AlkOx[1], OPEX_AlkOx2[1], msp_alkox_values[1], msp_alkox_values2[1]
    ],
    cap3: [
        CAPEX_AlkOx[2], OPEX_AlkOx[2], OPEX_AlkOx2[2], msp_alkox_values[2], msp_alkox_values2[2]
    ]
}

df_econ_alkox = round(pd.DataFrame(data_econ_alkox),3)

print("Economics AlkOx \n", df_econ_alkox)

# Create the data dictionary for FLF 
data_econ_flf = {
    "Assumed Capacity (kt/yr)": [
        "CAPEX (MEUR)", "OPEX S1 (MEUR/yr)", "OPEX S2 (MEUR/yr)", "MSP S1 (kEUR/t)", "MSP S2 (kEUR/t)"
    ],
    cap1: [
        CAPEX_FLF[0], OPEX_FLF[0], OPEX_FLF2[0], msp_flf_values[0], msp_flf_values2[0]
    ],
    cap2: [
        CAPEX_FLF[1], OPEX_FLF[1], OPEX_FLF2[1], msp_flf_values[1], msp_flf_values2[1]
    ],
    cap3: [
        CAPEX_FLF[2], OPEX_FLF[2], OPEX_FLF2[2], msp_flf_values[2], msp_flf_values2[2]
    ]
}

df_econ_flf = round(pd.DataFrame(data_econ_flf),3)

print("Economics FLF \n",df_econ_flf)

# Create the data dictionary for Kraft
data_econ_kraft = {
    "Assumed Capacity (kt/yr)": [
        "CAPEX (MEUR)", "OPEX (MEUR/yr)", "MSP (kEUR/t)"
    ],
    cap1: [
        CAPEX_kraft[0], OPEX_kraft[0], msp_kraft_values[0]
    ],
    cap2: [
        CAPEX_kraft[1], OPEX_kraft[1], msp_kraft_values[1]
    ],
    cap3: [
        CAPEX_kraft[2], OPEX_kraft[2], msp_kraft_values[2]
    ]
}

df_econ_kraft = round(pd.DataFrame(data_econ_kraft),3)

print("Economics Kraft \n",df_econ_kraft)


#%%
    
# Overall CO2

biomass_alkox = Heat_AlkOx * 1e+3 / (wood_cal * 0.9 * (1-Loss_heat))

biomass_flf = Heat_FLF * 1e+3 / (wood_cal * 0.9 * (1-Loss_heat))

CO2_tot_alkox = biomass_alkox * wood_carbon * MCO2 / MC 

CO2_tot_flf = biomass_flf * wood_carbon * MCO2 / MC 

#print("Wood amount to burn AlkOx (kg/t-pulp)\n", round(biomass_alkox, 0))

#print("Wood amount to burn FLF (kg/t-pulp)\n", round(biomass_flf, 0))

print("Non-fossil CO2 per ton of pulp AlkOx (kg)\n", round(CO2_tot_alkox, 0))

print("Non-fossil CO2 per ton of pulp FLF (kg)\n", round(CO2_tot_flf, 0))

print("Non-fossil CO2 per ton of pulp Kraft (kg)\n", "1900-2400 (Kuparinen2019)")

#print("heat AlkOx 2", biomass_alkox * 1e-9 * wood_p * cap_new)

#print("heat FLF 2", biomass_flf * 1e-9 * wood_p * cap_new)
