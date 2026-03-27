#!/usr/bin/env bash

#===============================================================================
# DipIR — dipir_extract.sh
#
# Extract dipole moments, vibrational frequencies, selective dynamics flags,
# and phonon eigenvectors from VASP OUTCAR / POSCAR files after a phonon
# finite-difference calculation (IBRION=5; IDIPOL=3; LDIPOL=.TRUE.)
#
# Required input:
#   - OUTCAR
#   - POSCAR
#
# Generated output:
#   - run_parameters.dat
#   - dipoles.dat
#   - frequencies.dat
#   - selective_dynamics.dat
#   - eigenvectors.dat
#
#   This script originates from an earlier group workflow (original author
#   unknown) and has been cleaned, documented and maintained by Agustin Salcedo.
#
#===============================================================================

set -euo pipefail

# ---- input files ----
readonly OUTCAR_FILE="OUTCAR"
readonly POSCAR_FILE="POSCAR"

# ---- output files ----
PARAM_FILE="run_parameters.dat"
DIPOLE_FILE="dipoles.dat"
FREQ_FILE="frequencies.dat"
SEL_DYN_FILE="selective_dynamics.dat"
EIGENVEC_FILE="eigenvectors.dat"

# ---- safety checks ----
[[ -f $OUTCAR_FILE ]] || { echo "ERROR: OUTCAR not found"; exit 1; }
[[ -f $POSCAR_FILE ]] || { echo "ERROR: POSCAR not found"; exit 1; }

#===============================================================================
# Extract run parameters
#===============================================================================

NFREE=$(grep "NFREE  =" "$OUTCAR_FILE" | awk '{print $3}')
POTIM=$(grep "POTIM  =" "$OUTCAR_FILE" | awk '{print $3}')
NIONS=$(grep "NIONS" "$OUTCAR_FILE" | awk '{print $12}')

NUM_DIPOLES=$(grep "   Degr" "$OUTCAR_FILE" | awk '{print $6}')
NUM_DIPOLES=$(( NUM_DIPOLES * NFREE + 1 ))

SPECIES_LINE=$(sed -n '6p' "$POSCAR_FILE")
COUNTS_LINE=$(sed -n '7p' "$POSCAR_FILE")

read -r -a SPECIES <<< "$SPECIES_LINE"
read -r -a COUNTS  <<< "$COUNTS_LINE"

NUM_SPECIES=${#SPECIES[@]}

if [[ $NUM_SPECIES -ne ${#COUNTS[@]} ]]; then
    echo "ERROR: mismatch between species and counts in POSCAR"
    exit 1
fi

{
    echo "NFREE  $NFREE"
    echo "POTIM  $POTIM"
    echo "NIONS  $NIONS"
    echo "NDIPOLES  $NUM_DIPOLES"
    echo -n "SPECIES            "
    printf "%s " "${SPECIES[@]}"
    echo
    echo -n "COUNTS             "
    printf "%s " "${COUNTS[@]}"
    echo
} > "$PARAM_FILE"

#===============================================================================
# Dipoles
#===============================================================================

{
    echo "# Dipoles (eV * Angstrom)"
    grep -E 'electrons x Angst' "$OUTCAR_FILE" \
        | awk '{print $4}'
} > "$DIPOLE_FILE"

#===============================================================================
# Frequencies
#===============================================================================

{
    echo "# Frequencies (cm^-1)"
    grep "THz" "$OUTCAR_FILE" \
        | awk '{ if ($8 == "cm-1") print $7; else print $8 }'
} > "$FREQ_FILE"

#===============================================================================
# Selective dynamics flags
#===============================================================================

echo "# Selective dynamics flags" > "$SEL_DYN_FILE"

POSCAR_LINE8=$(sed -n '8p' "$POSCAR_FILE")

if [[ $POSCAR_LINE8 =~ ^[Ss] ]]; then

    POS_END=$(( NIONS + 9 ))

    head -n "$POS_END" "$POSCAR_FILE" \
        | tail -n "$NIONS" \
        | awk '{print $4, $5, $6}' >> "$SEL_DYN_FILE"

else

    for (( i=0; i<NIONS; i++ )); do
        echo "T T T" >> "$SEL_DYN_FILE"
    done

fi

#===============================================================================
# Eigenvectors
#===============================================================================

echo "# Eigenvectors" > "$EIGENVEC_FILE"

awk '
/NIONS/ {nions=$12;ifreq=0}
/Degrees of freedom/ {nfreq=$6}
(start==1) && (nfreq >= ifreq) && (nions >= ion) {
    ion++;
    printf "%14.6f %14.6f %14.6f\n", $4,$5,$6
}
/X         Y         Z/ {
    start=1;
    ion=1;
    ifreq++
}
' "$OUTCAR_FILE" >> "$EIGENVEC_FILE"

echo "Data extraction completed."