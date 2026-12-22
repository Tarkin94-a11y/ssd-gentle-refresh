# SSD Gentle Refresh 11.1.2 · local build

Choose Pro, select a drive root or local folder and click **Scan all files · read only** directly below the Scan and Refresh selector. Confirm the target. The regular Start Scan button continues to use refresh filters.

The separate scan reads accessible primary file streams including small and system files. It ignores regular size, age and game filters. Hard links count once. Unavailable, offline, redirected, locked or changed items may be skipped. Inaccessible folder sizes remain unknown. Only fully measured files count toward the read total. Files smaller than the selected block size contribute to the total but are not classified as cold. Used space at startup is a separate reference. There is no coverage percentage.

Check the operation log and export CSV before another run or exit. CSV contains local paths and reasons for exclusions. The existing queue remains unchanged. Use regular Scan to plan a refresh. This is separate from LBA tests. Tested on temporary files, not a full live system drive.
