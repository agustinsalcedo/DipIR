"""
DipIR — dipir_intensities.py

Compute infrared (IR) mode intensities from finite-difference dipole data.

This script reads vibrational frequencies, dipole moments, eigenvectors,
and selective dynamics information extracted from VASP outputs and computes
squared dipole derivatives with respect to normal coordinates:

    (dμ/dQ)^2

Units:
    Frequencies in cm^-1
    Dipole moments in e·Å
    Intensities in arbitrary units

Input files:
    run_parameters.dat
    dipoles.dat
    frequencies.dat
    selective_dynamics.dat
    eigenvectors.dat

Output file:
    dipir_intensities.dat

Author: Agustin Salcedo
"""

import numpy as np
from pathlib import Path

# =========================
# Input / Output files
# =========================

data_dir = "./" # Adapt if you store data in a subdirectory

param_file = f'{data_dir}/run_parameters.dat'
dipole_file = f'{data_dir}/dipoles.dat'
freq_file = f'{data_dir}/frequencies.dat'
sel_dyn_file = f'{data_dir}/selective_dynamics.dat'
eig_file = f'{data_dir}/eigenvectors.dat'

out_file = f'{data_dir}/dipir_intensities.out'

# =========================
# Functions
# =========================

def read_param_file(path):
    params = {}
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            key, *values = line.split()
            params[key] = values
    return params

def load_atomic_masses(path):
    masses = {}
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            symbol, mass = line.split()
            masses[symbol] = float(mass)
    return masses

# =========================
# Read parameters
# =========================

params = read_param_file(param_file)

nions = int(params["NIONS"][0])
potim = float(params["POTIM"][0])
ndipoles = int(params["NDIPOLES"][0])
species = params["SPECIES"]
counts = np.array(params["COUNTS"], dtype=int)

# =========================
# Read dipoles and frequencies
# =========================

dipoles = np.loadtxt(dipole_file)
frequencies = np.loadtxt(freq_file)

# =========================
# Selective dynamics mask
# =========================

flags = np.loadtxt(sel_dyn_file, skiprows=1, dtype=str)

sel_dyn_mask = np.all(flags == "T", axis=1)
sel_dyn_idx = np.where(sel_dyn_mask)[0]

# =========================
# Mass matrix
# =========================

SCRIPT_DIR = Path(__file__).resolve().parent
atomic_masses = load_atomic_masses(SCRIPT_DIR / "data" / "atomic_masses.dat")

expanded_species = np.repeat(species, counts)
mobile_species = expanded_species[sel_dyn_idx]

mass = np.array([atomic_masses[s] for s in mobile_species])

# =========================
# Read eigenvectors
# =========================

nsteps = ndipoles - 1

eigenvectors = np.loadtxt(eig_file)
eigenvectors = eigenvectors.reshape(nsteps, nions, 3)
eigenvectors = eigenvectors[:, sel_dyn_idx, :]
eigenvectors = eigenvectors / np.sqrt(mass)[None, :, None]

# =========================
# Dipole derivative wrt Cartesian coordinates
# =========================

ddip_cart = (dipoles - dipoles[0]) / potim
ddip_cart = ddip_cart[1:]
ddip_cart = ddip_cart.reshape((-1, 3))

# =========================
# Projection onto normal modes
# =========================

ddip_nm = np.sum(eigenvectors * ddip_cart[None,:,:], axis=(1,2))

intensity = ddip_nm ** 2
imax = intensity.max()
norm_intensity = intensity / imax if imax > 0 else intensity

# =========================
# Write output
# =========================

output_header = "mode\tfreq(cm-1)\t(dmu/dQ)^2\t(dmu/dQ)^2/max"
output = np.column_stack([
    np.arange(len(frequencies)),
    frequencies,
    intensity,
    norm_intensity
])

np.savetxt(out_file, output, fmt=["%d", "%.6f", "%.6f", "%.6f"], delimiter="\t", header=output_header)