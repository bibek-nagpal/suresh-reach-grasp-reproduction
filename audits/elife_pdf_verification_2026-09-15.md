# eLife version-of-record PDF verification

- Article: Suresh et al., *eLife* 9:e58848 (2020)
- DOI: `10.7554/eLife.58848`
- Official PDF URL: `https://cdn.elifesciences.org/articles/58848/elife-58848-v2.pdf`
- Retrieved for inspection: 2026-09-15 (temporary local copy; not intended for version control)
- Bytes: `1,155,354`
- SHA-256: `3637d70e2cec28ef5f633e1d19572a3d2832f421712c72da63a0595ac94e49a4`
- PDF creation metadata: 2020-11-24 16:52:19 UTC
- eLife page status: Version of Record, 2020-11-25

Findings from the exact PDF:

1. The general reach/grasp preprocessing and jPCA analysis (PDF page 8) use
   trial averaging, 100 Hz resampling, and a Gaussian with 25 ms standard
   deviation.
2. The decoding subsection (PDF page 10) separately specifies a 20 ms Gaussian
   comparator for Gaussian-versus-LFADS decoding.
3. The two values address different analyses. There is no 20-versus-25 ms
   version conflict for the central jPCA/FVE replication.
4. The same Methods section reports a 5–40 ms smoothing control for the central
   analysis.

Inspection used `pypdf` text extraction. The paper is third-party content and
the temporary PDF is excluded from the intended public repository.
