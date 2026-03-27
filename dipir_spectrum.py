"""
DipIR — dipir_spectrum.py

Generate a continuous IR spectrum from discrete vibrational mode intensities
by applying Lorentzian or Gaussian broadening.

Input file:
    dipir_intensities.dat

Output files:
    dipir_spectrum.txt
    dipir_spectrum.png

Units:
    Frequencies in cm^-1
    Intensities in arbitrary units

Author: Agustin Salcedo
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator

# =========================
# Paths
# =========================

data_dir = "./" # Adapt if you store data in a subdirectory

input_file = f'{data_dir}/dipir_intensities.out'
txt_out = f'{data_dir}/dipir_spectrum.txt'
png_out = f'{data_dir}/dipir_spectrum.png'

# =========================
# Spectrum folding
# =========================

def fold_spectrum(freq_modes, intens_modes, start, end, npoints, width, method="lorentzian"):
    """
    Generate folded IR spectrum using Gaussian or Lorentzian envelopes.
    """

    energies = np.linspace(start, end, npoints)

    if method.lower() == "lorentzian":

        gamma = width / 2.0

        spectrum = np.sum(
            intens_modes[:, None] * gamma / np.pi /
            ((energies[None, :] - freq_modes[:, None])**2 + gamma**2),
            axis=0
        )

    elif method.lower() == "gaussian":

        sigma = width / (2.0 * np.sqrt(2.0 * np.log(2.0)))

        spectrum = np.sum(
            intens_modes[:, None] *
            np.exp(-(energies[None, :] - freq_modes[:, None])**2 / (2.0 * sigma**2)),
            axis=0
        )

    else:
        raise ValueError("method must be 'lorentzian' or 'gaussian'")

    return energies, spectrum

# =========================
# Plotting
# =========================

def plot_spectrum(energies, spectrum, png_out):

    xmin = energies.min()
    xmax = energies.max()
    ymax = 1.05 * spectrum.max()

    fig, ax = plt.subplots()

    ax.plot(energies, spectrum, linewidth=1.3)

    ax.set_xlim(xmax, xmin)   # IR convention (high → low)
    ax.set_ylim(0, ymax)

    ax.set_xlabel("Frequency (cm$^{-1}$)", fontsize=14)
    ax.set_ylabel("Intensity (a.u.)", fontsize=14)

    ax.tick_params(axis="x", which="major", length=7, width=1.2)
    ax.tick_params(axis="x", which="minor", length=4, width=1.2)

    ax.set_yticks([])

    ax.xaxis.set_minor_locator(AutoMinorLocator(2))

    plt.savefig(png_out, dpi=300)
    plt.close()

# =========================
# Main
# =========================

# Load data
pydip = np.loadtxt(input_file)

frequencies = pydip[:,1]
intensities = pydip[:,2]

# Folding parameters
start = 1600
end = 2200
npoints = 1200
width = 20
method = 'lorentzian'

energies, spectrum = fold_spectrum(frequencies, intensities, start, end, npoints, width, method)

# Write folded spectrum
np.savetxt(txt_out, np.column_stack([energies, spectrum]), header="freq(cm-1)\tintensity", fmt="%.6f", delimiter="\t")

# Plot
plot_spectrum(energies, spectrum, png_out)