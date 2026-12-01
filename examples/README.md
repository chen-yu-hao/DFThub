# Example user databases

This directory holds the input files for the four user databases used to
demonstrate DFThub. Each database is one upload pair in the format of the
DFThub upload template (`src/dfthub/resources/template/dft_DFThub_template`):

- `<Name>.tgz`: a gzip-compressed tar archive with one directory `<Name>/`
  that contains one `.xyz` file per molecule, ion or transition state.
- `<Name>.ref`: one reaction per line, written as
  `<coeff_1> <mol_1> [<coeff_2> <mol_2> ...] <reference energy> 1`.
  Reference energies are in kcal/mol (last column `1`), and every molecule
  name matches an `.xyz` file name without the extension.

Line 2 of every `.xyz` file gives the total charge and the spin
multiplicity (2S + 1). Coordinates are in Ångström.

| Database | Content | Geometries | Reactions | Reference level |
| --- | --- | ---: | ---: | --- |
| `DARC` | Diels–Alder reaction energies | 22 | 14 | W1-F12 (GMTKN55) |
| `SIE4x4` | Self-interaction-error dissociation curves of H2+, He2+, (NH3)2+ and (H2O)2+ | 23 | 16 | W2-F12; HF/CBS for H2+ (GMTKN55) |
| `TMB11` | Transition-metal reaction barrier heights | 22 | 11 | as in the bundled DDB22 `TMB11` subset |
| `YBDE18` | Bond dissociation energies of ylides | 29 | 18 | W2-F12 (GMTKN55) |

## Running an example

1. Start the service (`dfthub serve`) and open http://127.0.0.1:8188.
2. In **Workspace → New job**, upload `<Name>.tgz` and `<Name>.ref`.
3. Choose the inverse weight and the basis set, then submit.

The same files can be used as the optional test set of another job; rename
them to `test_<Name>.tgz` and `test_<Name>.ref` in that case.

## Notes

- `SIE4x4`: the H2+ reactions are written as `1 h -1 h2+_R`, i.e.
  H2+ → H + H+. The bare proton has no electrons and zero energy, so it is
  omitted, exactly as in the original GMTKN55 definition.
- `SIE4x4` and `YBDE18` both contain a molecule named `nh3`. The two
  geometries are not identical (RMSD 0.004 Å after alignment), so the two
  databases must stay in separate archives.
- `YBDE18`: `ch2` is the triplet ground state of CH2 (multiplicity 3), as
  in GMTKN55.
- `TMB11`: the species pairing (including `TMB09_T1 − TMB10_C1`) and the
  reference values are identical to the copy bundled with DFThub,
  `src/dfthub/resources/optimizer/Database_updated/ref/TMB11_ref`.

`SHA256SUMS` lists the checksums of all files in this directory
(`sha256sum -c SHA256SUMS`).

## Provenance and license

`DARC`, `SIE4x4` and `YBDE18` were converted from GMTKN55, which is
distributed under the Creative Commons Attribution 4.0 International
License (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/):

> L. Goerigk, A. Hansen, C. Bauer, S. Ehrlich, A. Najibi, S. Grimme,
> "A look at the density functional theory zoo with the advanced GMTKN55
> database for general main group thermochemistry, kinetics and
> noncovalent interactions", *Phys. Chem. Chem. Phys.* **19**, 32184–32215
> (2017). https://doi.org/10.1039/C7CP04913G

The `YBDE18` structures originate from the work of Truhlar and co-workers,
*J. Chem. Theory Comput.* **8**, 2824 (2012), as stated in GMTKN55.

Changes made to the GMTKN55 data: the `struc.xyz` geometries were written
as `.xyz` files with the charge and multiplicity taken from the GMTKN55
`.CHRG` and `.UHF` files (multiplicity = number of unpaired electrons + 1),
and the reactions and reference values of the GMTKN55 `.res` files were
rewritten in the DFThub `.ref` format. No coordinate or reference value was
changed.
