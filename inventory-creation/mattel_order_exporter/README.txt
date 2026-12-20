Mattel Order Catalog v2.1

1. Unzip and load the mattel_order_exporter folder via chrome://extensions > Developer mode > Load unpacked.
2. Disable the old extension. Do NOT delete the old v2 extension until you have backed up its catalog, because extension IDs and storage can differ.
3. If old v2 works enough to export a JSON backup or HTML, export that first. Import it in v2.1.
4. Keep order-detail tabs open, click Scan all open order tabs. Check the number of tabs, orders, and failures displayed.
5. Export Excel or HTML. Both read the ENTIRE saved catalog, not only the active tab.
6. For new purchases, scan new tabs, then export again. Matching Order IDs are updated, not duplicated.
7. Back up the catalog as JSON regularly. HTML also embeds a restorable catalog.

The extension never uploads order data. HTML thumbnails link to the website and need internet access.
If Chrome profile or extension storage is deleted, import the last backup.

v2.2 DIAGNOSTICS
- Scan now runs in the extension background service worker, saving each order immediately.
- The scan result distinguishes checked tabs, added orders, updated orders, and failed tabs.
- Download scan diagnostics to inspect every tab's order ID, item count, and error.
- If 24 tabs map to only 6 unique order IDs, the diagnostic file reveals that too.
- Existing v2 local catalog remains accessible only if the extension ID is preserved. Otherwise import JSON/HTML backup.

V2.3 ORDER ID FIX
- Only headings like Order CHP10767371 are accepted; Order Details is ignored.
- Invalid IDs are rejected before saving.
- The erroneous Details catalog key is removed on a successful scan.
- Re-scan all tabs after installing this version.

V2.4 DUPLICATE VALIDATION
- Duplicate tabs with the same normalized order URL are skipped and reported.
- Duplicate order IDs across different URLs are skipped within a scan and reported.
- A previously saved order is updated when scanned again on a later run.
- Product/item names are NEVER used for deduplication. The same item in separate orders is retained.
- Download scan diagnostics to review duplicate-tab and duplicate-order entries.

V2.5 EXCEL FIX
- Corrected worksheet XML ordering: autoFilter must precede hyperlinks.
- XLSX output validated with artifact-validator using a 50-row sample with product/order hyperlinks.
- No changes to catalog storage, order scanning, HTML or JSON behavior.
