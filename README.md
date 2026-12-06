# QNAP QTS by SNMP for Zabbix 8

A modern, agentless QNAP NAS monitoring template with automatic discovery, detailed SMART telemetry, 64-bit network counters and interactive Zabbix dashboards.

Developed and maintained by [zolnode](https://github.com/Zolpho).

**Status: community beta.** The monitoring definitions have been deployed on a real NAS. The portable dashboard is adapted from the live dashboard and requires final browser/import validation.

## Why this template?

Rather than copying an older QNAP template, this project was built from the SNMP data exposed by the installed QTS firmware and cross-checked against the NAS's own MIB and system measurements.

| Validation environment | Version / result |
|---|---|
| NAS | QNAP TS-h886 |
| Firmware | QTS 5.2.11.3661 |
| Zabbix | 8.0.0 |
| SNMP | v2c on the test device |
| Full accessible internet-tree bulk walk | 16,248 unique OIDs |
| Supplemental direct GET scan | 79 scalar OIDs: 77 available, 1 absent, 1 query error |
| Discovered items on test NAS | 1,210 |
| Unsupported items after initial collection | 0 |
| Discovered graphs | 53 |

The walk covered the accessible standard and vendor SNMP trees, including QNAP enterprise branches 24681 and 55062. Direct GETs were needed for scalar objects omitted during bulk traversal. No assumption is made that every model exposes the same OIDs.

## Features

- 23 base items, including 13 walk master items; 13 low-level discovery rules and 45 item prototypes.
- CPU load via HOST-RESOURCES-MIB, memory and swap with allocation-unit normalization.
- Physical storage pools, RAID groups and logical volumes monitored separately.
- Disk inventory, temperatures and signed SMART status; detailed vendor SMART attributes and SSD/NVMe health telemetry.
- Fan and enclosure monitoring; firmware and application inventory.
- IF-MIB 64-bit network traffic, speed, link status, errors and discards.
- 17 trigger definitions, 3 standard graphs and 9 graph prototypes.
- Seven-page portable dashboard with 43 widgets, including gauges, honeycomb, graphs, interactive item navigation and linked SMART history.

SNMP walk master items feed dependent items and discovery rules, reducing redundant polling. The public package requires no NAS agent or additional NAS software.

## Dashboard

The portable dashboard is embedded in the template. It uses dynamic discovery and item keys rather than site-specific identifiers. It is based on a more extensive standalone dashboard used in the validation environment; the public version omits private infrastructure monitoring and legacy cache items.

The optional `create_dashboard.py` utility creates a private host-scoped dashboard under **Monitoring → Dashboards → All dashboards**, resolving actual item and graph IDs at installation time.

### Screenshots

Captured from the extended live validation dashboard running on a QNAP TS-h886 with QTS 5.2.11.3661 and Zabbix 8.0.0. These are real monitoring values, not mockups. The portable dashboard included in the template is adapted from this installation; some site-specific widgets are not included.

#### Overview

Live CPU, memory and storage gauges, disk health and operational monitoring.

[![QNAP operations overview with gauges and honeycomb widgets](01-overview.png)](01-overview.png)

#### Interactive disk health

Color-coded SMART status and temperature hives provide an at-a-glance view of individual drives. Colors change dynamically according to the latest values and configured display thresholds.

[![Disk health and temperature honeycombs](03-disk-health.png)](03-disk-health.png)

Hover over a honeycomb cell to enlarge it and inspect its value.

[![Honeycomb cell enlarged on hover](08-honeycomb-hover.png)](08-honeycomb-hover.png)

#### Storage and capacity

Physical storage pool allocation and logical volume utilization are displayed separately, with capacity charts and RAID status.

[![Storage and capacity dashboard](02-storage.png)](02-storage.png)

#### CPU and memory

Per-core utilization, memory measurements, temperature and historical trends.

[![CPU and memory dashboard](04-cpu-memory.png)](04-cpu-memory.png)

#### Network

64-bit interface counters, link speeds, throughput and interface errors.

[![Network monitoring dashboard](05-network.png)](05-network.png)

#### SMART explorer

Select a discovered SMART attribute to inspect its latest value and, for numeric metrics, its historical graph.

[![Interactive SMART attribute explorer](06-smart-explorer.png)](06-smart-explorer.png)

#### NVMe health

Dedicated wear, spare capacity and media integrity indicators.

[![NVMe health gauges](07-nvme-health.png)](07-nvme-health.png)

## Installation

1. Enable SNMP on QTS and configure an SNMP interface on the Zabbix host. Use SNMPv3 authentication/privacy where supported and appropriate. The current validation used v2c; SNMPv3 has not been tested here.
2. Download `qnap_qts_by_snmp.yaml` and import it using **Data collection → Templates → Import**.
3. Link **QNAP QTS by SNMP** to your existing NAS host. Do not clear existing templates or delete historical items during evaluation.
4. Allow discovery and master-item collection to complete. Check values, unsupported items and the host dashboard.
5. Review the macros and enable the relevant trigger definitions. All 17 are deliberately disabled in this beta to avoid duplicate alerts during parallel evaluation.

The optional standalone dashboard utility uses only the Python 3 standard library. Keep it beside `dashboard_blueprint.json`. First run a dry-run:

```sh
python3 create_dashboard.py --url https://zabbix.example.org/api_jsonrpc.php --host YOUR_NAS_HOST
```

It prompts for a Zabbix API token locally without echoing it. The account needs read access to the host and template items/graphs, and dashboard creation permission for `--apply`. If the dry-run resolves all references, add `--apply` to create a new private dashboard. The utility refuses to overwrite a same-named dashboard. Do not retry blindly after an uncertain API response.

## Important compatibility notes

- This beta is validated on one QTS model and firmware. QuTS hero, other models and Zabbix versions are not yet certified.
- Physical pool free space differs from logical volume free space.
- The tested firmware reports volume capacities in KiB despite the MIB's byte description. The `{$QNAP.VOL.UNIT}` multiplier defaults to 1024; validate against your NAS before changing it.
- SMART raw counters and normalized attributes are device-dependent. No generic raw SMART failure score is provided. Negative sentinel readings are unavailable/error, not proof of disk failure or good health.
- Unused interfaces, missing optional tables and external USB drives can behave differently. Check the data before arming alerts.
- Current detailed SMART rows are indexed by SNMP discovery index; stable attribute identity across hardware changes needs further validation.
- The portable dashboard and standalone dashboard utility have passed schema/reference checks, but have not been imported and rendered end-to-end in a clean installation.
- New item history begins when the template is linked; older graphs will not be backfilled automatically.

## Contributing

Reports from other QTS models are welcome. Include the model, firmware version, Zabbix version, affected item key and sanitized evidence. Never post SNMP credentials, API tokens, raw full walks, private addresses, serial numbers or process listings.

References: [QNAP SNMP MIB documentation](https://docs.qnap.com/operating-system/qts/5.2.x/en-us/downloading-the-snmp-mib-AAB5A006.html), [Zabbix template guidelines](https://www.zabbix.com/documentation/guidelines/en/template_guidelines), [RFC 2790](https://www.rfc-editor.org/rfc/rfc2790), [RFC 2863](https://www.rfc-editor.org/rfc/rfc2863).

Independent community project; not affiliated with QNAP or Zabbix.
