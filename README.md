# DipIR

**DipIR** is a post-processing tool to compute infrared (IR) intensities of vibrational modes from finite-difference VASP phonon calculations.

- `IBRION=5`
- `IDIPOL=3`
- `LDIPOL=.TRUE.`

It extracts vibrational and dipole moment data from VASP outputs, computes the squared derivative of the dipole moment with respect to each normal mode (which is proportional to its IR intensity), and generates a broadened IR spectrum for visualization.

---

## Requirements

- Python ≥ 3.8
- NumPy
- Matplotlib
- Bash shell (for extraction script)
---

## Workflow

DipIR consists of three scripts:

### 1. Extract phonon and dipole data

```bash
dipir_extract.sh
```

Required files in working directory:

- `OUTCAR`
- `POSCAR`

This generates:

- `run_parameters.dat`
- `dipoles.dat`
- `frequencies.dat`
- `selective_dynamics.dat`
- `eigenvectors.dat`

---

### 2. Compute IR intensities

```bash
python dipir_intensities.py
```

Output:

- `dipir_intensities.dat`

Columns:

| mode | frequency (cm^-1) | intensity | normalized intensity |

---

### 3. Generate simulated IR spectrum

```bash
python dipir_spectrum.py
```

Outputs:

- `dipir_spectrum.txt`
- `dipir_spectrum.png`

This step simply performs Lorentzian or Gaussian broadening for visualization of the IR spectrum.
You can tweak the frequency range, resolution, etc. to suit your system.

---

## Example

A minimal example is provided in `examples/`.

---

## Reference

DipIR was used in:

A. Salcedo, D. Zengel, F. Maurer, M. Casapu, J.-D. Grundwaldt, C. Michel, and D. Loffreda, “Identifying the structure of supported metal catalysts using vibrational fingerprints from Ab initio nanoscale models”, *Small*, 19, 34, 2300945, **2023**. https://doi.org/10.1002/smll.202300945

---

## License

MIT License

---

## Author

Agustin Salcedo

