# SSD Gentle Refresh 11.1.1 · local maintenance build

File Scan shows measured bytes and their ratio to initially occupied space for a volume root. This is not sector coverage or job completion. The operation log lists detected exclusions. Skipped directory sizes are unknown. V1 replaces the legacy v6 engine label. Refresh eligibility rules are unchanged.

To read one partition, run as administrator, select a drive root in Pro and use SSD Lab → Latency and LBA → Whole partition → Read partition. Verify the drive, disk number and size. This reads the full logical extent, including free space, without building a queue. Partition LBAs are relative. Results are session-only. Only a single extent on one physical disk is supported.

Whole disk → Full 100% also reads other partitions. Full Refresh is unrelated. Do not disable system security if access is denied. These diagnostics do not verify file integrity or access all physical NAND cells.

385 Python tests and 405 WebView2 checks passed. Partition boundaries were tested with simulated reads. No live system partition scan was performed. Use portable mode for isolated testing.
