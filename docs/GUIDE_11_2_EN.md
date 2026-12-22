# SSD Gentle Refresh 11.2 · Choosing a scan

| Goal | Control in Pro | Result |
| --- | --- | --- |
| Find slow files | Scan with V4 Selective | Protected queue based on average and P5 speeds |
| Include fast files | Scan with V4 Full | Protected queue of eligible files |
| Check readable files without normal filters | Scan all files | Read totals and CSV, no new queue |
| Read logical blocks including free space | SSD Lab → Latency and LBA → Whole partition | Read-only diagnostic, no refresh |

## Prepare V4 Full

Back up your data on a separate device. Start with a small test folder. Run as administrator, choose a local NTFS volume on one identified physical disk, and turn off selective block refresh in SSD Lab. Choose **Scan → V4 → Full**. Check the minimum size, age and game filters. A minimum of 0 includes smaller nonempty files. Leave speed measurement enabled for comparisons. SHA-256 still requires reads when speed reporting is off.

![V4 Full in Pro with simulated data](../assets/screenshots/v11.2/en/full.png)

## Review the selection

Choose **Analyze full refresh**. Analysis does not move files. Use **View files** to change the selection. Skipped directories have unknown sizes. The volume's used space includes data outside the queue. An incomplete protected scan requires a new analysis. Check the operation log and try a narrower folder.

![Analysis](../assets/screenshots/v11.2/en/queue.png)

## Check the budget

Switch to **Refresh** and select **Review V4 Full**. If the estimate exceeds the budget, reduce the selection or review the limit. The estimate rounds file sizes to NTFS clusters. Actual NAND writes may differ. Wait for maintenance to finish. Investigate SMART warnings before continuing.

![Over budget](../assets/screenshots/v11.2/en/over.png)

## Confirm and verify

Check the target and backup before starting. The confirmation expires after five minutes. V4 checks identity, SHA-256, cluster allocation, SMART and temperature with a 70 °C guard. Windows may deny access to active files. Read the operation log and compare verified bytes with the selection. After an interruption or a change of scope, volume, minimum size or block size, analyze again. Queues expire after 72 hours.

![Confirmation](../assets/screenshots/v11.2/en/confirm.png)

Screenshots show simulated data. [Testing and limitations](TESTS_11_2_EN.md) · [File survey](SCAN_11_1_2_EN.md) · [Partition diagnostic](SCAN_11_1_1_EN.md)
