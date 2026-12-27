# SSD Gentle Refresh 13.1 for Windows x64

## Set thresholds from measured file speeds

1. Enable **SSD Lab → Settings → SSD calibration**. Select a disk or folder in the wizard and start a regular Scan. The initial numbers are provisional. Quick Scan and Benchmark follow separate procedures.
2. The wizard samples 7–12 existing files of at least 48 MiB, respecting library choices and exclusions. It reads a 16 MiB block near the middle of each file without the Windows file cache. It creates no test files.
3. Check the sample count, median, P90 and applied thresholds below the chart. AVG starts at half the median. P5 is 60% of AVG. A median of 8,750 MB/s gives 4,375 and 2,625 MB/s before link limits. P90 describes the faster end of the sample. This is an estimate for your selection.

With fewer than seven samples, high variation, detected load or a temperature of 60 °C or above, the wizard keeps the previous calibration or profile. It also rejects a median drop above 30% against valid history or an AVG below 55% of the default threshold. Missing sensors reduce confidence. A device change or I/O error can stop the scan.

In **Pro**, choose **Auto** in the measurement settings to review the thresholds before applying them. Turn off adaptive block size for this short calibration. Use 1–64 MiB blocks without a speed cap or repeated block reads.

## Compare physical disk reads

1. Run as administrator, select a drive root and open **Benchmark** in the wizard or SSD Lab. Check the physical disk number and capacity. The test reads across partitions and free space on the selected device. It creates no refresh queue.
2. Start with **8 MiB** blocks in sampled mode. Up to 512 evenly distributed reads cover at most 4 GiB at this size. The graph connects measured points across gaps. Full mode reads the disk continuously and may take hours.
3. Save the first run as **Before**. Keep the application open. After refreshing, repeat on the same device with the same block size and mode. Orange shows the earlier run and turquoise the current one. Use **PNG** to export the graph.
4. AVG divides bytes by read time. Minimum, maximum and P5 refer to individual requests. Latency is in milliseconds. The horizontal axis shows logical position in GiB. Free space, controller behavior and other activity affect results. Use a follow-up file Scan to check individual files.

## Seasonal controls

Use the fireworks switch next to the tree. Each effect works independently. Fireworks default to December 27 through January 2. Manual settings take priority. Reduced motion disables animation. No sound is played.
