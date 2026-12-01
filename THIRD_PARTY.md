# Third-party components

DFThub is distributed under the repository MIT license. The bundled xclib
descriptor code is from Yuhao Chen's CF25D project. CF22D fitting/reference
data retain their original dataset identifiers and scientific provenance.

PySCF DFT is a separate wheel, under Apache-2.0; its LICENSE and NOTICE remain
inside that wheel. It is built from chen-yu-hao/pyscf, DFT commit
e7cb735789293acf461f8ebbb4ac6a08b68ba5d6 (latest at the v0.1.1 build; v0.1.2
and v0.1.3 use the same engine commit).
The repaired wheel includes native dependencies; LibXC 7.1.2 (MPL-2.0),
libcint 6.2.0 (Apache-2.0), XCFun (MPL-2.0), and BLAS/OpenMP runtime licenses
apply to their respective components. Their sources/build references are
recorded in the engine manifest and release source assets.

The `DARC`, `SIE4x4` and `YBDE18` example databases in `examples/` are adapted
from GMTKN55 (L. Goerigk et al., Phys. Chem. Chem. Phys. 19, 32184 (2017),
https://doi.org/10.1039/C7CP04913G) under the Creative Commons Attribution 4.0
International License (CC BY 4.0). Geometries and reference values are
unchanged; only the file format was converted. `examples/README.md` lists the
changes.

Swagger UI 5.18.3 is Apache-2.0 and is bundled under static/vendor/swagger,
including its LICENSE. Frontend dependencies retain their package licenses.
