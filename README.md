# QNAP QTS by SNMP for Zabbix 8

A modern, agentless QNAP NAS monitoring template with automatic discovery, detailed SMART telemetry, 64-bit network counters and interactive Zabbix dashboards.

Developed and maintained by [zolnode](https://github.com/Zolpho).

**Status: RC2 — community beta, independently validated on ARM.** The original template was accepted into the [Zabbix community templates collection](https://github.com/zabbix/community-templates/pull/913). RC2 fixes the reported ARM volume timeout and invalid optional temperature readings. The exact RC2 YAML has passed fresh import and in-place upgrade tests. The upstream RC1 contribution is merged; RC2 requires a follow-up PR.

## Compatibility matrix

| Model | Architecture | Firmware | SNMP | Discovery rules | Evidence |
|---|---|---|---|---|---|
| TS-h886 | x86-64 | 5.2.11.3661 | v2c | 13/13 (RC1) | 1,210 discovered items; RC2 live OID checks and lab tests |
| TS-253D | x86-64 | 5.2.10.3577 | v2c | 13/13 (RC1) | 373 discovered items; RC2 live OID checks and lab tests |
| TS-231P2 | ARM | 5.2.10.3577 | v3 authPriv | 13/13 (RC2) | Independent RC2 upgrade: five volumes, 30 new supported items; only expected absent temperature sensors unsupported |

Thanks to [@lesiulodz](https://github.com/lesiulodz) for independent ARM and SNMPv3 testing, diagnosis and retesting, and [@Abrosimovs](https://github.com/Abrosimovs) for welcoming and merging the original contribution.

[Installation guide](#installation) · [Easy one-file dashboard installer](#option-a--easy-installation-download-one-file) · [Screenshots](#screenshots)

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

You need a working Zabbix 8 server and a QNAP NAS with SNMP enabled. No additional software is required on the NAS.

### Step 1 — Install the monitoring template

1. Enable SNMP on QTS and configure the SNMP interface on the Zabbix host. SNMPv3 with authentication and privacy is recommended where supported; SNMPv2c has been validated on both x86 models and SNMPv3 authPriv on the TS-231P2.
2. [Download the template (YAML)](https://raw.githubusercontent.com/Zolpho/zabbix-qnap-snmp/main/qnap_qts_by_snmp.yaml). Save it as `qnap_qts_by_snmp.yaml`, not as a web page.
3. In Zabbix, open **Data collection → Templates → Import**, select the downloaded YAML file and import it.
4. Go to **Data collection → Hosts**, open your NAS host and link **QNAP QTS by SNMP**. Keep existing templates linked to preserve historical monitoring.
5. Allow discovery and master-item collection to complete. Check Latest data and the host dashboard. Review the macros before enabling the relevant trigger definitions. The 17 trigger definitions are initially disabled to avoid duplicate alerts during evaluation.

For an existing installation, import the updated YAML with Create missing and Update existing enabled and Delete missing disabled. Back up the current template, review the import preview and preserve existing host links. The embedded dashboard is available under the host without running any script. Existing standalone private dashboards are separate.

### Step 2 — Create a dashboard under All dashboards (optional)

#### Option A — Easy installation: download one file

**Recommended for most users. No Git, repository download or additional Python packages are required.**

The self-contained installer includes the dashboard blueprint and works with Python 3 on Windows, macOS and Linux.

1. Install Python 3 if necessary, from [python.org/downloads](https://www.python.org/downloads/) or your Linux distribution's package manager.
2. [Download create_dashboard.py](https://raw.githubusercontent.com/Zolpho/zabbix-qnap-snmp/main/create_dashboard.py). Right-click the link, choose **Save link as**, and save the file in your Downloads folder. Make sure the filename ends in `.py`, not `.py.txt`.
3. In Zabbix, open **Users → API tokens** (or the API tokens page in your user settings, depending on your permissions). Create a short-lived token for an account allowed to read the NAS host, linked template, items and graph prototypes, and create private dashboards. Copy the token somewhere safe for the installation; do not share it.
4. Open a terminal and run the script using the instructions for your operating system.

**Windows (PowerShell)**

```powershell
cd "$HOME\Downloads"
py create_dashboard.py
```

If the `py` command is unavailable but Python is installed, use `python create_dashboard.py` instead. Use the actual download folder if you saved the file elsewhere.

**macOS / Linux (Terminal)**

```bash
cd ~/Downloads
python3 create_dashboard.py
```

Use the actual download folder if you saved the file elsewhere.

The installer guides you through the rest:

```text
QNAP Dashboard Installer | Zabbix 8

Zabbix web address (e.g. https://zabbix.example.org): https://zabbix.example.org
Connected to Zabbix 8.0.0.
Zabbix API token (hidden):

QNAP hosts with the template linked:
  1. My QNAP (NAS01)

Select host number (or q to quit): 1
Host: NAS01
Dashboard: NAS01 · QNAP Operations (private)
Resolved 7 pages, 43 widgets.
Create this dashboard? [y/N]: y
Created private dashboard: 123
https://zabbix.example.org/zabbix.php?action=dashboard.view&dashboardid=123
```

Enter the address of your own Zabbix server, paste your API token at the hidden prompt, choose the NAS, and confirm with `y`. Nothing is created until you confirm. Press Enter at the confirmation prompt to cancel.

Open the link printed by the installer or find the dashboard under **Monitoring → Dashboards → All dashboards**. The dashboard belongs to the API token's user; use that user's Zabbix login to find it.

#### Option B — Standard installation: download the repository

For advanced users, developers and administrators, the original Git and command-line procedure remains supported.

```bash
git clone https://github.com/Zolpho/zabbix-qnap-snmp.git
cd zabbix-qnap-snmp
```

Alternatively, use GitHub's **Code → Download ZIP**, extract it and open a terminal in the extracted folder.

First perform a read-only dry run (replace the example address and technical host name with your own):

```bash
python3 create_dashboard.py --url https://zabbix.example.org/api_jsonrpc.php --host YOUR_NAS_HOST
```

After successful validation, create the dashboard:

```bash
python3 create_dashboard.py --url https://zabbix.example.org/api_jsonrpc.php --host YOUR_NAS_HOST --apply
```

On Windows, use `py` instead of `python3`. The token is requested separately for each run. You can also use interactive mode from the repository, or `--dry-run` for interactive discovery without creation.

The separate `dashboard_blueprint.json` remains in the repository as a readable reference for maintainers. The installer uses its embedded copy and does not fetch additional code or data from GitHub at runtime.

#### Safety and troubleshooting

- The installer uses the supplied Zabbix URL, requires HTTPS (HTTP is accepted only on the local loopback interface), validates TLS certificates, and refuses redirects. It does not store the API token.
- It creates only a private dashboard, not monitoring items or hosts. It refuses to overwrite an existing same-named dashboard.
- If no NAS appears, ensure the new template is linked and the API user has access to that host.
- Missing item or graph references indicate a linkage, discovery or permissions problem. Check the template before retrying.
- If a creation request times out or is interrupted, check All dashboards before retrying.
- Revoke the temporary API token when installation is complete.

## ARM compatibility revision (RC2)

RC2 addresses the [original independent TS-231P2 report](https://github.com/zabbix/community-templates/pull/913#issuecomment-7522456981) and passed the [independent RC2 retest](https://github.com/zabbix/community-templates/pull/913#issuecomment-7625348788) on 11 December 2026.

| Macro | Default | Purpose |
|---|---|---|
| `{$QNAP.VOL.TIMEOUT}` | `15s` | Complete logical-volume SNMP walk session timeout. Adjust per host if needed. |
| `{$QNAP.VOL.INTERVAL}` | `15m` | Logical-volume master polling interval. Increase on slower devices if necessary. |

The new defaults apply to all hosts unless overridden; existing history, UUIDs, keys and dashboard definitions are preserved. Calculated volume free percentages still use the most recent capacity and free-space samples; they do not imply a fresh SNMP poll. Review sample freshness and trigger behavior before arming alerts.

Optional CPU and enclosure temperature items now reject values outside 1–150 °C, including zero, negative sentinels and nonnumeric readings. Rejected measurements become unsupported with an explanatory error instead of recording an invalid temperature. Previously recorded values are retained, so last-value widgets can still display an old invalid sample until their display is adjusted; discovered enclosure changes may take up to the next LLD heartbeat. This is expected for absent sensors and does not indicate that the entire NAS or enclosure discovery has failed.

On slower QTS devices, do not execute all 13 SNMP walk masters simultaneously. Allow scheduled polling to complete, or request one master at a time. If volume polling still times out, report timings and firmware/model so a split master or HOST-RESOURCES-MIB alternative can be assessed. Do not assume a generic filesystem-to-volume mapping.

Some QTS firmware may return 32-bit-wrapping values from IF-MIB high-capacity counter OIDs. Zabbix's Change per second step discards decreases, but undetected wraps can undercount traffic. Prefer interfaces confirmed to expose true 64-bit counters and adjust `{$QNAP.IF.MATCHES}` where needed; do not add physical and overlapping virtual interface traffic together. No speculative wrap compensation or OID substitution has been added.

### Independent test report

TS-231P2 (ARM), QTS 5.2.10.3577, Zabbix 8.0.0, SNMPv3 authPriv: original RC1 supported 12 of 13 LLD rules and discovered 201 items; the volume walk master timed out. The contributor independently cross-checked multiple sensor values. The independent RC2 retest (commit `5dca385`) used an in-place upgrade with createMissing/updateExisting enabled and deleteMissing disabled. All existing item and LLD IDs were retained. One manual volume poll and eight consecutive scheduled cycles succeeded without timeout using the default 15s/15m macros. All five volumes were discovered (30 new supported items), all 13 LLD rules supported, and the KiB multiplier matched QTS capacities within 0.01 GiB. Invalid CPU and BOOT/USB temperatures became unsupported as intended; enclosure propagation followed the 1h LLD heartbeat. The main enclosure remained valid, no other new unsupported items appeared, and no degradation of parallel SNMP monitoring was observed during the approximately two-hour test.

### RC2 test evidence

- Zabbix 8 native strict schema validation: passed.
- In-place upgrade through native configuration.import in the isolated Zabbix 8.0.0 Docker lab: passed; all existing item, discovery, prototype, graph and trigger IDs unchanged.
- Native range validation using 10 lab trapper fixtures with the imported preprocessing steps: passed (4 valid readings stored, 6 invalid readings rejected without recording a value).
- Fresh-database import of the exact RC2 YAML: passed on a second isolated Zabbix 8.0.0 / PostgreSQL 17 installation (zero public tables before initialization). All monitoring objects, 17 disabled trigger definitions and the seven-page, 43-widget dashboard verified.
- Read-only live SNMP checks (2026-12-10), using six sequential Net-SNMP bulk walks per NAS with a 15-second cumulative deadline and no retries:

  | Model | Consistent volume indexes | Cumulative walk duration | CPU temperature |
  |---|---:|---:|---:|
  | TS-253D | 1 | 3.276 s | 50 °C |
  | TS-h886 | 2 | 1.830 s | 65 °C |

  These are point-in-time diagnostic timings of the six RC2 OID columns, not measurements of the native Zabbix combined-walk timeout. Both original production volume masters remain supported. Production configuration was not modified; RC2 has not been deployed on either production host.
- Independent live ARM retest: passed, as detailed above. This is model-specific evidence, not a guarantee for all ARM or QTS devices.
- Exact tested RC2 YAML SHA-256: `c6afb58f59f4ff4958b55103026d5476c33ddc15e2b68cccfdb416787652aad2`.

## Important compatibility notes

- Full monitoring validation of the original release covers the TS-h886 on QTS 5.2.11.3661. Dashboard creation has also succeeded on TS-253D (QTS 5.2.10.3577); sensor-by-sensor compatibility remains to be checked. The TS-231P2 RC2 result is documented above. QuTS hero, other models and Zabbix versions are not yet certified.
- Physical pool free space differs from logical volume free space.
- The tested firmware reports volume capacities in KiB despite the MIB's byte description. The `{$QNAP.VOL.UNIT}` multiplier defaults to 1024; validate against your NAS before changing it.
- SMART raw counters and normalized attributes are device-dependent. No generic raw SMART failure score is provided. Negative sentinel readings are unavailable/error, not proof of disk failure or good health.
- Unused interfaces, missing optional tables and external USB drives can behave differently. Check the data before arming alerts.
- Current detailed SMART rows are indexed by SNMP discovery index; stable attribute identity across hardware changes needs further validation.
- The original command-line dashboard installer has successfully created a 43-widget dashboard on the TS-253D. The new single-file interactive installer has passed offline tests; live interactive installation and testing on macOS/Windows remain pending.
- New item history begins when the template is linked; older graphs will not be backfilled automatically.

## Contributing

Reports from other QTS models are welcome. Include the model, firmware version, Zabbix version, affected item key and sanitized evidence. Never post SNMP credentials, API tokens, raw full walks, private addresses, serial numbers or process listings.

References: [QNAP SNMP MIB documentation](https://docs.qnap.com/operating-system/qts/5.2.x/en-us/downloading-the-snmp-mib-AAB5A006.html), [Zabbix template guidelines](https://www.zabbix.com/documentation/guidelines/en/template_guidelines), [RFC 2790](https://www.rfc-editor.org/rfc/rfc2790), [RFC 2863](https://www.rfc-editor.org/rfc/rfc2863).

Independent community project; not affiliated with QNAP or Zabbix.
