# -*- coding: utf-8 -*-
"""
Created on Fri Jul 11 11:35:08 2025

@author: ponoman1
"""

print("Monte Carlo Simulation of NPV for of AlkOx and FLF models")
# Nikolai P. Ponomarev
# RUN CELLS ONE BY ONE

#%%

# Monte Carlo Simulation for NPV

# confidence interval
CI = 0.95


# Set the number of samples
num_samples = 10000
var = 0.5 # assumed price variation 50%

# Define the distributions

# Prices

#wood_p = 150 # (EUR/t) [https://statdb.luke.fi/PxWeb/pxweb/en] 67 EUR/m3 at specific weight of 0.45 t/m3.
#heat_p = 11 # (EUR/GJ) [https://pxdata.stat.fi/PxWeb/pxweb/en/StatFin/StatFin__ehi/statfin_ehi_pxt_12gb.px/table/tableViewLayout1/] assuming wood and recalculatred by dividing 3.6 (MWh to GJ). 1 MW*h = 3.6 GJ
#water_p = 2.52 # (EUR/m3) [https://www.waternewseurope.com/water-prices-compared-in-36-eu-cities/]
#soda_p = 327.71 # (EUR/t) [https://www.chemanalyst.com/Pricing-data/soda-ash-76], USD to EUR = 0.92
#elec_p = 67.35 # (EUR/MWh) [https://www.statista.com/statistics/1271437/finland-monthly-wholesale-electricity-price/]
#o2_p = 145.5 # (EUR/t) [https://businessanalytiq.com/procurementanalytics/index/oxygen-price-index/] or $160 per metric ton.
#lignin_p = 500 # (EUR/t) 300-700 EUR/t [https://www.mordorintelligence.com/industry-reports/kraft-lignin-products-market]

# Prices are taken from historical_prices.xlsx and corresponding references
# Normal distibution since there is a historical data

wood_p_mc = np.random.normal(loc=95.42, scale=0.19, size=num_samples)
heat_p_mc = np.random.normal(loc=11, scale=0.21, size=num_samples)
water_p_mc = np.random.normal(loc=2.49, scale=0.07, size=num_samples)
soda_p_mc = np.random.normal(loc=238, scale=0.37, size=num_samples)
elec_p_mc = np.random.normal(loc=63.62, scale=0.8, size=num_samples)
o2_p_mc = np.random.normal(loc=137, scale=0.16, size=num_samples)

# Triangular distrivution for lignin price since there is no historical data

lignin_p_mc = np.random.triangular(left=300, mode=500, right=700, size=num_samples)

# Fixed cost values

mr = 0.1 # Maintenance and repairs as % of purchased equipment (%) [5-15%]
op = 0.15 # Operating suppliers as % of maintenance and repairs (%)[12-17%]
depr = 0.1 # Depriciation as (%) of purchased equipment [5-15%]

mr_mc = np.full(num_samples, mr)
op_mc = np.full(num_samples, op)
depr_mc = np.full(num_samples, depr)

# Calculated MSPs 

# at 750 kt/yr
sp1 = 0.8
sp2 = 1
sp3 = 1.5

cap_new = cap3 * 1e+3
print("Assumed Capacities (t/yr)\n", cap_new)

#msp_alkox = msp_alkox_values[2]
#print(msp_alkox)

msp_alkox = np.random.triangular(left=sp1, mode=msp_alkox_values[2], right=sp3, size=num_samples) #mode=msp_alkox_values[2]
msp_flf = np.random.triangular(left=sp1, mode=msp_flf_values[2], right=sp3, size=num_samples) #mode=msp_flf_values[2]

#msp_alkox = np.random.normal(loc=msp_alkox_values[2], scale=msp_alkox_values[2] * var, size=num_samples)
#msp_flf = np.random.normal(loc=msp_flf_values[2], scale=msp_flf_values[2] * var, size=num_samples)


#%%

# CAPEX
# Direct costs are already included in the equipment costs taken from Kangas2014
# The rest are multiplied by CAPEX coefficient

#print("CAPEX")

# Estimation of equipment costs

# import numpy as np

# Assuming the following production capacities (kt/yr)

#cap_new = np.array([2.50 * 1e+5, 5.00 * 1e+5, 7.50 * 1e+5])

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

cost_ev_up_alkox = cost_mvr * (cap_mvr_new_alkox / Cap_mvr) ** Cap_exp * (cepci_2024 / cepci_2017) * capex_coef * ER_US * 1e-6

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

CAPEX_AlkOx = (cost_wh_up + cost_delig_AlkOx + cost_defibr_up + cost_dry_up + cost_ev_up_alkox + cost_boil_up_alkox + cost_cond_up_alkox + cost_memb_up_alkox + cost_wo_up_alkox)

CAPEX_FLF = (cost_wh_up + cost_delig_FLF + cost_defibr_up + cost_dry_up + cost_mvr_up_flf + cost_boil_up_flf + cost_cond_up_alkox + cost_memb_up_flf + cost_wo_up_flf)

CAPEX_kraft = cost_kraft * (cap_new / Cap_fl) ** Cap_exp * (cepci_2024 / cepci_2014) * 1e-6 # Updated CAPEX kraft for the information purpose.

#%% OPEX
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

OPEX_AlkOx = (vc_alkox + fc_alkox + depr_alkox + lig_alkox_rev) # Total OPEX (MEUR/yr)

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

OPEX_FLF = (vc_flf + fc_flf + depr_flf + lig_flf_rev) # Total OPEX (MEUR/yr)

OPEX_FLF2 = (vc_flf2 + fc_flf + depr_flf) # OPEX incl. lignin burning

# Kraft 

#print("OPEX of Kraft")

OPEX_kraft = kraft_tpc * cap_new * 1e-6

#%%

# NPV
# Reference for methodology Ponomarev2022

# import numpy as np
# import numpy_financial as npf
# from scipy.stats import linregress

# AlkOx process
print("NPV of AlkOx")

# Create combinations of capacities, selling prices, OPEX, CAPEX


cap_expanded = np.full(num_samples, cap_new) # just repeat the capacity "num_samples" times.So, when you do not need to vary values, use this.

sp_expanded_alkox = msp_alkox * 1000 #!!!

opex_alkox_expanded = OPEX_AlkOx

capex_alkox_expanded = np.full(num_samples, CAPEX_AlkOx)

# Calculate revenue for all combinations
rev_alkox = cap_expanded * sp_expanded_alkox * 1e-6


# Gross cash flow 
gcf_alkox = (rev_alkox - opex_alkox_expanded)


# Net cash flow
ncf_alkox = gcf_alkox * (1 - tax)


# Net present value

# Calculate NPV for each combination
npv_alkox = []

for initial_capex, cash_flow in zip(capex_alkox_expanded, ncf_alkox):
    cashflows = [-initial_capex] + [cash_flow] * PL  # First cash flow is initial investment (negative), followed by yearly net cash flows
    npv_alkox.append(npf.npv(DR, cashflows))

npv_alkox = np.array(npv_alkox)


# Calculate statistics
mean_npv_alkox = np.mean(npv_alkox)
min_npv_alkox = np.min(npv_alkox)
max_npv_alkox = np.max(npv_alkox)
std_npv_alkox = np.std(npv_alkox)


# Calculate percentages
percent_below_0 = np.sum(npv_alkox < 0) / num_samples * 100
percent_above_0 = np.sum(npv_alkox > 0) / num_samples * 100

# Print the results
print(f"Mean of NPV (AlkOx): {mean_npv_alkox:.2f}")
print(f"Minimum of NPV (AlkOx): {min_npv_alkox:.2f}")
print(f"Maximum of NPV (AlkOx): {max_npv_alkox:.2f}")
print(f"Percentage of NPV (AlkOx) < 0: {percent_below_0:.2f}%")
print(f"Percentage of NPV (AlkOx) > 0: {percent_above_0:.2f}%")

# Plot histogram using bins
count, bins, ignored = plt.hist(npv_alkox, bins=15, density=True, edgecolor='black', alpha=0.6, label='Histogram')

# Plot Gaussian curve
x = np.linspace(min_npv_alkox, max_npv_alkox, 1000)
plt.plot(x, norm.pdf(x, mean_npv_alkox, std_npv_alkox), 'r--', label='Gaussian Fit')

# Plot vertical line at NPV = 0
plt.axvline(x=0, color='black', linestyle='--', linewidth=1.5, label='NPV = 0')

# Annotate counts below and above zero
plt.annotate(f"NPV (mean): {mean_npv_alkox:.0f}",xy=(0.75, 0.65), xycoords='axes fraction', fontsize=8, verticalalignment='top')
plt.annotate(f'NPV < 0: {percent_below_0:.0f}%', xy=(0.75, 0.6), xycoords='axes fraction', fontsize=8, verticalalignment='top')
plt.annotate(f'NPV > 0: {percent_above_0:.0f}%', xy=(0.75, 0.55), xycoords='axes fraction', fontsize=8, verticalalignment='top')

plt.title('(a) AlkOx')
plt.xlabel('NPV (MEUR)')
plt.xlim(-500, 1750) # Adjust x-axis limits
plt.ylabel('Density')
plt.legend(fontsize=8)
plt.grid(False)
plt.tight_layout()

# Save the figure
plt.gcf().set_size_inches(12/2.54, 6/2.54)  # Convert cm to inches
plt.savefig(r'\\home.org.aalto.fi\ponoman1\data\Aalto\For Projects\EFP\Na2CO3\Figures\monte_carlo_simulation_alkox_historical.png', dpi=300, bbox_inches='tight')

plt.show()

#%%
# FLF process
print("NPV of FLF")

sp_expanded_flf = msp_flf * 1000 #!!!

# Create combinations of OPEX, CAPEX

opex_flf_expanded = OPEX_FLF
capex_flf_expanded = np.full(num_samples, CAPEX_FLF)

# Calculate revenue for all combinations
rev_flf = (cap_expanded * sp_expanded_flf) * 1e-6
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

# Calculate statistics
mean_npv_flf = np.mean(npv_flf)
min_npv_flf = np.min(npv_flf)
max_npv_flf = np.max(npv_flf)
std_npv_flf = np.std(npv_flf)

# Calculate percentages
percent_below_0 = np.sum(npv_flf < 0) / num_samples * 100
percent_above_0 = np.sum(npv_flf > 0) / num_samples * 100

# Print the results
print(f"Mean of NPV (FLF): {mean_npv_flf:.2f}")
print(f"Minimum of NPV (FLF): {min_npv_flf:.2f}")
print(f"Maximum of NPV (FLF): {max_npv_flf:.2f}")
print(f"Percentage of NPV (FLF) < 0: {percent_below_0:.2f}%")
print(f"Percentage of NPV (FLF) > 0: {percent_above_0:.2f}%")


# Plot histogram using bins
count, bins, ignored = plt.hist(npv_flf, bins=15, density=True, edgecolor='black', alpha=0.6, label='Histogram')

# Plot Gaussian curve
x = np.linspace(min_npv_flf, max_npv_flf, 1000)
plt.plot(x, norm.pdf(x, mean_npv_flf, std_npv_flf), 'r--', label='Gaussian Fit')

# Plot vertical line at NPV = 0
plt.axvline(x=0, color='black', linestyle='--', linewidth=1.5, label='NPV = 0')

# Annotate counts below and above zero
plt.annotate(f"NPV (mean): {mean_npv_flf:.0f}",xy=(0.75, 0.65), xycoords='axes fraction', fontsize=8, verticalalignment='top')
plt.annotate(f'NPV < 0: {percent_below_0:.0f}%', xy=(0.75, 0.6), xycoords='axes fraction', fontsize=8, verticalalignment='top')
plt.annotate(f'NPV > 0: {percent_above_0:.0f}%', xy=(0.75, 0.55), xycoords='axes fraction', fontsize=8, verticalalignment='top')

plt.title('(b) FLF')
plt.xlabel('NPV (MEUR)')
plt.xlim(-500, 1750) # Adjust x-axis limits
plt.ylabel('Density')
plt.legend(fontsize=8)
plt.grid(False)
plt.tight_layout()

# Save the figure
plt.gcf().set_size_inches(12/2.54, 6/2.54)  # Convert cm to inches
plt.savefig(r'\\home.org.aalto.fi\ponoman1\data\Aalto\For Projects\EFP\Na2CO3\Figures\monte_carlo_simulation_flf_historical.png', dpi=300, bbox_inches='tight')

plt.show()


#%% with confidence interval AlkOx

sem_npv_alkox = stats.sem(npv_alkox)

# Compute 95% confidence interval for the mean of NPV

confidence_interval = stats.norm.interval(CI, loc=mean_npv_flf, scale=sem_npv_alkox)

# Filter NPV values within the confidence interval
npv_alkox_CI = npv_alkox[(npv_alkox >= confidence_interval[0]) & (npv_alkox <= confidence_interval[1])]

# Compute statistics for filtered NPV values
mean_CI_alkox = np.mean(npv_alkox_CI)
min_CI_alkox = np.min(npv_alkox_CI)
max_CI_alkox = np.max(npv_alkox_CI)

# Display results
print(f"95% Confidence Interval for the mean of NPV AlkOx: ({confidence_interval[0]:.2f}, {confidence_interval[1]:.2f})")
print(f"Mean of NPV AlkOx within CI: {mean_CI_alkox:.2f}")
print(f"Minimum of NPV AlkOx within CI: {min_CI_alkox:.2f}")
print(f"Maximum of NPV AlkOx within CI: {max_CI_alkox:.2f}")


# Plot histogram
plt.hist(npv_alkox_CI, bins=30, edgecolor='black')
plt.title('Monte Carlo Simulation (AlkOx)')
plt.xlabel('NPV AlkOx (MEUR)')
plt.ylabel('Frequency')
plt.grid(True)
plt.tight_layout()
plt.show()
