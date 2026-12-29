# v13.2.6 · Local Windows checks

589 Python tests and 470 WebView2 assertions passed. The local scan probe, calibration and simulated thermal pause and resume checks passed.

The tests cover direct and aliased targets, queue filtering, restricted paths, hard-link routing, mismatched volume IDs, mandatory exclusions, switching back to Scan before V4 and rejecting a tiny initial allocation before issuing a move. A real Windows handle and a temporary replacement file exercised the GUID check. Sensitive paths and low-space allocation were simulated.

No live OS refresh, boot file modification, real near-full NTFS volume relocation or TRIM was performed. These results do not guarantee recovery after power loss or a change in physical NAND placement.
