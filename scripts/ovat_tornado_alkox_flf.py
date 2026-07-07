# -*- coding: utf-8 -*-
"""
Created on Thu Apr 16 13:26:39 2026

@author: ponoman1
"""
print("One Variable At Time (OVAT) or")
print("Univariate Sensitivity Analysis of AlkOx and FLF models")
# Nikolai P. Ponomarev
# ITERATIONS TAKE ABOUT 2 MINUTES

#%%
# library

import numpy as np
import pandas as pd
import subprocess
import tempfile
import os
import re
import sys
import logging
import matplotlib.pyplot as plt

#%%
# Setup logging
logging.basicConfig(filename='ovat_sensitivity.log', level=logging.INFO)

original_script_path = r'\\home.org.aalto.fi\ponoman1\data\Aalto\For Projects\EFP\Na2CO3\Scripts\AlkOx_FLF_models.py'

min_ovat = 0.5
zero = 1
max_ovat = 1.5

#%%
# AlkOx

# Parameter dictionaries
min_val = {
    'yield_alkox': 0.43,
    'ltw': 3,
    'soda_alkox': 1,
    'PL': 10,
    'capex_ovat': min_ovat,
    'opex_ovat': min_ovat,
    'DR':0.10,
}

zero_val = {
    'yield_alkox': 0.69,
    'ltw': 10,
    'soda_alkox': 2,
    'PL': 20,
    'capex_ovat': zero,
    'opex_ovat': zero,
    'DR':0.20,
}

max_val = {
    'yield_alkox': 0.8,
    'ltw': 12,
    'soda_alkox': 4.4,
    'PL': 25,
    'capex_ovat': max_ovat,
    'opex_ovat': max_ovat,
    'DR':0.30,
}

# Fixed iteration order of variables
vars_order = ['yield_alkox', 'ltw', 'soda_alkox', 'PL', 'capex_ovat', 'opex_ovat', 'DR']

def replace_assignments(script_text: str, params: dict) -> str:
    """
    Replace top-level assignments like:
      var = <anything>
    with:
      var = <param_value>
    for all keys in params. Works line-based with regex to be robust to spacing.
    """
    for var, value in params.items():
        # Match full-line assignment for var (simple heuristic)
        pattern = rf'(?m)^\s*{re.escape(var)}\s*=\s*.*$'
        replacement = f'{var} = {value}'
        if re.search(pattern, script_text):
            script_text = re.sub(pattern, replacement, script_text)
        else:
            logging.warning(f"Variable '{var}' not found in script; skipping replacement.")
    return script_text

def run_script_with_params(params: dict) -> float:
    """
    Run a temp copy of AlkOx_FLF_ovat.py with given params and return msp_alkox_values[2].
    Does not rely on print; instead, saves msp_alkox_values to an npy file.
    """
    with open(original_script_path, 'r', encoding='utf-8') as f:
        script_content = f.read()

    # Replace variable assignments with params
    modified_script = replace_assignments(script_content, params)

    # Prepare a temporary .npy output path
    fd_npy, npy_path = tempfile.mkstemp(suffix=".npy")
    os.close(fd_npy)  # close file descriptor so the child process can write it

    # Append code to save msp_alkox_values into npy_path
    saver_snippet = f"""

# ---- OVAT auto-appended saver ----
import numpy as _np
try:
    _np.save(r"{npy_path}", msp_alkox_values)
except Exception as _e:
    import sys as _sys
    print("OVAT saver error:", _e, file=_sys.stderr)
# ---- end saver ----
"""
    modified_script += saver_snippet

    # Create and run temp script
    temp_script_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.py', mode='w', encoding='utf-8') as ts:
            ts.write(modified_script)
            temp_script_path = ts.name

        # Run with the same Python interpreter
        subprocess.check_call([sys.executable, temp_script_path])

        # Load the saved array and return index 2
        arr = np.load(npy_path, allow_pickle=True)
        # Ensure we can index 2
        if len(arr) <= 2:
            raise ValueError("msp_alkox_values has length < 3; cannot access index 2.")
        return float(arr[2])

    finally:
        # Cleanup temp files
        if temp_script_path and os.path.exists(temp_script_path):
            os.remove(temp_script_path)
        if os.path.exists(npy_path):
            os.remove(npy_path)

# Run OVAT: 3 runs per variable (min, zero, max), others fixed at zero/base
res_min_list = []
res_zero_list = []
res_max_list = []

for var in vars_order:
    # Start from base for all variables
    base_params = dict(zero_val)

    # MIN case for current var
    params_min = dict(base_params)
    params_min[var] = min_val[var]
    val_min = run_script_with_params(params_min)
    res_min_list.append(val_min)
    logging.info(f"OVAT {var} @ min -> {val_min}")

    # ZERO/BASE case for current var (should equal the true base result for the model)
    params_zero = dict(base_params)
    params_zero[var] = zero_val[var]
    val_zero = run_script_with_params(params_zero)
    res_zero_list.append(val_zero)
    logging.info(f"OVAT {var} @ base -> {val_zero}")

    # MAX case for current var
    params_max = dict(base_params)
    params_max[var] = max_val[var]
    val_max = run_script_with_params(params_max)
    res_max_list.append(val_max)
    logging.info(f"OVAT {var} @ max -> {val_max}")

# Convert to numpy arrays (length 6 each)
res_min = np.array(res_min_list, dtype=float)
res_zero = np.array(res_zero_list, dtype=float)
res_max = np.array(res_max_list, dtype=float)

print("res_min:", res_min)
print("res_zero:", res_zero)
print("res_max:", res_max)

# Optional: tabular view for inspection
df = pd.DataFrame({
    'Variable': vars_order,
    'min': res_min,
    'base': res_zero,
    'max': res_max
})
print("OVAT results of AlkOx\n",df)

#%%
# Save to CSV (AlkOx)
output_path1 = r'\\home.org.aalto.fi\ponoman1\data\Aalto\For Projects\EFP\Na2CO3\Tables\ovat_alkox.csv'
df.to_csv(output_path1, index=False)
print("Saved summary to ovat_alkox.csv")

#%% AlkOx tornado

# Name of the parameters
parameters = ["Yield (80, 69, 43,%)", 
              "LtoW (3, 10, 12, L/kg)", 
              "Soda (1, 2, 4.4, mol/kg)", 
              "Plant Life(10,20,25 yr)",
              "CAPEX (±50%, MEUR)", 
              "OPEX (±50%, MEUR/yr)", 
              "Discount Rate (±50%, %)"]

#Values for tornado
msp_50_values = res_min
msp_no_effect_values = res_zero
msp_150_values = res_max

# Calculate the differences from the central point (No effect on MSP)
low = msp_no_effect_values - msp_50_values
high = msp_150_values - msp_no_effect_values

# Calculate the percentage of "dmin" and "dmax" effect
dmin = ((msp_50_values - msp_no_effect_values) / msp_no_effect_values) * 100
dmax = ((msp_150_values - msp_no_effect_values) / msp_no_effect_values) * 100

# Create a DataFrame
df = pd.DataFrame({
    "Parameter": parameters,
    "50% on MSP": msp_50_values,
    "No effect on MSP": msp_no_effect_values,
    "150% on MSP": msp_150_values,
    "Low": low,
    "High": high,
    "dmin": dmin,
    "dmax": dmax
})

# Sort the DataFrame by "dmin" in ascending order
df = df.sort_values(by="dmin", key=abs)

# Plotting the tornado plot
fig, ax = plt.subplots(figsize=(12/2.54, 6/2.54), dpi=300)  # Convert cm to inches for figsize

# --- Gradient setup (currently unused, kept for future use) ---
from matplotlib.colors import LinearSegmentedColormap
grad = np.linspace(0, 1, 256).reshape(1, -1)  # horizontal gradient
cmap_pos = LinearSegmentedColormap.from_list('skyblue_grad', ['white', 'skyblue'])
cmap_neg = LinearSegmentedColormap.from_list('salmon_grad',  ['white', 'salmon'])

# Parameters for which labels are centered differently
special_params = {
    'Yield (80, 69, 43,%)',
    'Plant Life(10,20,25 yr)',
}

# Plot bars and annotations
for i, row in df.reset_index(drop=True).iterrows():
    param = row['Parameter']
    left  = row['No effect on MSP']
    high  = row['High']
    low   = row['Low']
    dmax_ = row['dmax']
    dmin_ = row['dmin']

    # Bars
    ax.barh(param,  high,  left=left, color='salmon', edgecolor='black',
            label='Min Effect' if i == 0 else "")
    ax.barh(param, -low,   left=left, color='skyblue',  edgecolor='black',
            label='Max Effect' if i == 0 else "")

    # Annotations
    if param in special_params:
        ax.text(left + high - 0.1, param, f'{dmax_:.1f}%', va='center', ha='left',  color='black', fontsize=8)
        ax.text(left -  low + 0.1, param, f'{dmin_:.1f}%', va='center', ha='right', color='black', fontsize=8)
    else:
        ax.text(left +  high + 0.01, param, f'{dmax_:.1f}%', va='center', ha='left',  color='black', fontsize=8)
        ax.text(left -   low - 0.01, param, f'{dmin_:.1f}%', va='center', ha='right', color='black', fontsize=8)

# Add vertical line(s) at the central point; draw once per unique value
for x in df["No effect on MSP"].unique():
    ax.axvline(x=x, color='black', linewidth=1, linestyle='--')

# Set labels and title with increased font size
ax.set_xlabel('Effect on MSP (kEUR/t)', fontsize=9)

# Plot title
plt.title("(a) AlkOx")

# Adjust x-axis limits
plt.xlim(0.5, 1.4)

# Add legend inside the box of the figure with black frame color
legend = ax.legend(loc='center left', bbox_to_anchor=(0.01, 0.15), fontsize=9)
legend.get_frame().set_edgecolor('black')

#%%
# Save plot as png image with specified characteristics (AlkOx)
plt.savefig(r'\\home.org.aalto.fi\ponoman1\data\Aalto\For Projects\EFP\Na2CO3\Figures\ovat_alkox.png', dpi=300, bbox_inches='tight')
# Show plot
plt.show()
#%%
#FLF

# Parameter dictionaries (FLF + SODA)
min_val = {
    'yield_flf': 0.6,
    'ltw': 3,
    'soda_flf': 1,
    'PL': 10,
    'capex_ovat': min_ovat,
    'opex_ovat': min_ovat,
    'DR':0.1,
}

zero_val = {
    'yield_flf': 0.7,
    'ltw': 10,
    'soda_flf': 2.2,
    'PL': 20,
    'capex_ovat': zero,
    'opex_ovat': zero,
    'DR':0.2,
}

max_val = {
    'yield_flf': 0.85,
    'ltw': 12,
    'soda_flf': 4.4,
    'PL': 25,
    'capex_ovat': max_ovat,
    'opex_ovat': max_ovat,
    'DR':0.3,
}

# Fixed iteration order of variables
vars_order = ['yield_flf', 'ltw', 'soda_flf', 'PL', 'capex_ovat', 'opex_ovat','DR']

def replace_assignments(script_text: str, params: dict) -> str:
    """
    Replace top-level assignments like:
      var = <anything>
    with:
      var = <param_value>
    for all keys in params. Works line-based with regex to be robust to spacing.
    """
    for var, value in params.items():
        pattern = rf'(?m)^\s*{re.escape(var)}\s*=\s*.*$'
        replacement = f'{var} = {value}'
        if re.search(pattern, script_text):
            script_text = re.sub(pattern, replacement, script_text)
        else:
            logging.warning(f"Variable '{var}' not found in script; skipping replacement.")
    return script_text

def run_script_with_params(params: dict) -> float:
    """
    Run a temp copy of FLF_FLF_ovat.py with given params and return msp_flf_values[2].
    Does not rely on print; instead, saves msp_flf_values to an npy file.
    """
    with open(original_script_path, 'r', encoding='utf-8') as f:
        script_content = f.read()

    # Replace variable assignments with params
    modified_script = replace_assignments(script_content, params)

    # Prepare a temporary .npy output path
    fd_npy, npy_path = tempfile.mkstemp(suffix=".npy")
    os.close(fd_npy)  # close file descriptor so the child process can write it

    # Append code to save msp_flf_values into npy_path
    saver_snippet = f"""

# ---- OVAT auto-appended saver ----
import numpy as _np
try:
    _np.save(r"{npy_path}", msp_flf_values)
except Exception as _e:
    import sys as _sys
    print("OVAT saver error:", _e, file=_sys.stderr)
# ---- end saver ----
"""
    modified_script += saver_snippet

    # Create and run temp script
    temp_script_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.py', mode='w', encoding='utf-8') as ts:
            ts.write(modified_script)
            temp_script_path = ts.name

        # Run with the same Python interpreter
        subprocess.check_call([sys.executable, temp_script_path])

        # Load the saved array and return index 2
        arr = np.load(npy_path, allow_pickle=True)
        if len(arr) <= 2:
            raise ValueError("msp_flf_values has length < 3; cannot access index 2.")
        return float(arr[2])

    finally:
        # Cleanup temp files
        if temp_script_path and os.path.exists(temp_script_path):
            os.remove(temp_script_path)
        if os.path.exists(npy_path):
            os.remove(npy_path)

# Run OVAT: 3 runs per variable (min, zero, max), others fixed at zero/base
res_min_list = []
res_zero_list = []
res_max_list = []

for var in vars_order:
    base_params = dict(zero_val)

    # MIN case for current var
    params_min = dict(base_params)
    params_min[var] = min_val[var]
    val_min = run_script_with_params(params_min)
    res_min_list.append(val_min)
    logging.info(f"OVAT {var} @ min -> {val_min}")

    # ZERO/BASE case for current var
    params_zero = dict(base_params)
    params_zero[var] = zero_val[var]
    val_zero = run_script_with_params(params_zero)
    res_zero_list.append(val_zero)
    logging.info(f"OVAT {var} @ base -> {val_zero}")

    # MAX case for current var
    params_max = dict(base_params)
    params_max[var] = max_val[var]
    val_max = run_script_with_params(params_max)
    res_max_list.append(val_max)
    logging.info(f"OVAT {var} @ max -> {val_max}")

# Convert to numpy arrays (length 6 each)
res_min = np.array(res_min_list, dtype=float)
res_zero = np.array(res_zero_list, dtype=float)
res_max = np.array(res_max_list, dtype=float)

print("res_min:", res_min)
print("res_zero:", res_zero)
print("res_max:", res_max)

# Optional report
df = pd.DataFrame({
    'Variable': vars_order,
    'min': res_min,
    'base': res_zero,
    'max': res_max
})
print("OVAT results of FLF\n",df)

#%%
# Save to CSV (FLF)
output_path1 = r'\\home.org.aalto.fi\ponoman1\data\Aalto\For Projects\EFP\Na2CO3\Tables\ovat_flf.csv'
df.to_csv(output_path1, index=False)
print("Saved summary to ovat_flf.csv")

#%% FLF tornado

# Name of the parameters
parameters = ["Yield (80, 70, 60,%)", "LtoW (3, 10, 12, L/kg)", "Soda (1, 2.2, 4.4, mol/kg)", "Plant Life(10,20,25 yr)","CAPEX (±50%, MEUR)", "OPEX (±50%, MEUR/yr)", "Discount Rate (±50%, %)"]

# Values for tornado
msp_50_values = res_min
msp_no_effect_values = res_zero
msp_150_values = res_max

# Calculate the differences from the central point (No effect on MSP)
low = msp_no_effect_values - msp_50_values
high = msp_150_values - msp_no_effect_values

# Calculate the percentage of "dmin" and "dmax" effect
dmin = ((msp_50_values - msp_no_effect_values) / msp_no_effect_values) * 100
dmax = ((msp_150_values - msp_no_effect_values) / msp_no_effect_values) * 100

# Create a DataFrame
df = pd.DataFrame({
    "Parameter": parameters,
    "50% on MSP": msp_50_values,
    "No effect on MSP": msp_no_effect_values,
    "150% on MSP": msp_150_values,
    "Low": low,
    "High": high,
    "dmin": dmin,
    "dmax": dmax
})

# Sort the DataFrame by "dmin" in ascending order
df = df.sort_values(by="dmin", key=abs)

# Plotting the tornado plot
fig, ax = plt.subplots(figsize=(12/2.54, 6/2.54), dpi=300)  # Convert cm to inches for figsize

# --- Gradient setup (currently unused, kept for future use) ---
from matplotlib.colors import LinearSegmentedColormap
grad = np.linspace(0, 1, 256).reshape(1, -1)  # horizontal gradient
cmap_pos = LinearSegmentedColormap.from_list('skyblue_grad', ['white', 'skyblue'])
cmap_neg = LinearSegmentedColormap.from_list('salmon_grad',  ['white', 'salmon'])

# Parameters for which labels are centered differently
special_params = {
    'Yield (80, 70, 60,%)',
    'Plant Life(10,20,25 yr)',
}

# Plot bars and annotations
for i, row in df.reset_index(drop=True).iterrows():
    param = row['Parameter']
    left  = row['No effect on MSP']
    high  = row['High']
    low   = row['Low']
    dmax_ = row['dmax']
    dmin_ = row['dmin']

    # Bars
    ax.barh(param,  high,  left=left, color='salmon', edgecolor='black',
            label='Min Effect' if i == 0 else "")
    ax.barh(param, -low,   left=left, color='skyblue',  edgecolor='black',
            label='Max Effect' if i == 0 else "")

    # Annotations
    if param in special_params:
        ax.text(left + high - 0.1, param, f'{dmax_:.1f}%', va='center', ha='left',  color='black', fontsize=8)
        ax.text(left -  low + 0.1, param, f'{dmin_:.1f}%', va='center', ha='right', color='black', fontsize=8)
    else:
        ax.text(left +  high + 0.01, param, f'{dmax_:.1f}%', va='center', ha='left',  color='black', fontsize=8)
        ax.text(left -   low - 0.01, param, f'{dmin_:.1f}%', va='center', ha='right', color='black', fontsize=8)

# Add vertical line(s) at the central point; draw once per unique value
for x in df["No effect on MSP"].unique():
    ax.axvline(x=x, color='black', linewidth=1, linestyle='--')

# Set labels and title with increased font size
ax.set_xlabel('Effect on MSP (kEUR/t)', fontsize=9)

# Plot title
plt.title("(b) FLF")

# Adjust x-axis limits
plt.xlim(0.5, 1.4)

# Add legend inside the box of the figure with black frame color
legend = ax.legend(loc='center left', bbox_to_anchor=(0.001, 0.15), fontsize=9)
legend.get_frame().set_edgecolor('black')


#%%
#Save plot as png image with specified characteristics (FLF)
plt.savefig(r'\\home.org.aalto.fi\ponoman1\data\Aalto\For Projects\EFP\Na2CO3\Figures\ovat_flf.png', dpi=300, bbox_inches='tight')
# Show plot
plt.show()
