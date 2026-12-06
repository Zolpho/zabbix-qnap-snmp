#!/usr/bin/env python3
"""Create a host-scoped QNAP dashboard under All dashboards. Python 3 stdlib only."""
import argparse
import getpass
import json
import pathlib
import sys
import urllib.request
import urllib.parse
import warnings

TEMPLATE = "QNAP QTS by SNMP"
BLUEPRINT = pathlib.Path(__file__).resolve().parent / "dashboard_blueprint.json"
FIELD_TYPES = {"INTEGER": 0, "STRING": 1, "ITEM": 4, "GRAPH_PROTOTYPE": 7}
HOST_WIDGETS = {"honeycomb", "itemnavigator", "problems"}

def build_dashboard(blueprint, hostid, hostname, items, prototypes):
    """Resolve portable references against one already linked host."""
    def unique(rows, attr, idattr):
        result = {}
        for row in rows:
            key = row[attr]
            if key in result:
                raise ValueError(f"Ambiguous {attr}: {key}")
            result[key] = str(row[idattr])
        return result
    itemmap = unique(items, "key_", "itemid")
    graphmap = unique(prototypes, "name", "graphid")
    pages = []
    for page in blueprint["pages"]:
        widgets = []
        for widget in page["widgets"]:
            fields = []
            for field in widget["fields"]:
                typ, fieldname, value = field["type"], field["name"], field["value"]
                if typ in ("ITEM", "GRAPH_PROTOTYPE"):
                    if value["host"] != TEMPLATE:
                        raise ValueError("Unexpected template reference")
                    value = itemmap[value["key"]] if typ == "ITEM" else graphmap[value["name"]]
                fields.append({"type": FIELD_TYPES[typ], "name": fieldname, "value": str(value)})
            if widget["type"] in HOST_WIDGETS:
                fields.append({"type": 3, "name": "hostids.0", "value": str(hostid)})
            widgets.append({**{k: widget[k] for k in ("type", "name", "x", "y", "width", "height")}, "view_mode": 0, "fields": fields})
        pages.append({"name": page["name"], "display_period": int(page.get("display_period",0)), "widgets": widgets})
    return {"name": hostname + " · QNAP Operations", "private": 1, "display_period": 60, "auto_start": 0, "pages": pages}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", required=True, help="Zabbix API URL ending in api_jsonrpc.php")
    p.add_argument("--host", required=True, help="Exact technical host name")
    p.add_argument("--apply", action="store_true", help="Create a new private dashboard; default is dry-run")
    args = p.parse_args()
    url = urllib.parse.urlsplit(args.url)
    if url.username or url.password or url.query or url.fragment or not url.path.endswith("/api_jsonrpc.php"):
        sys.exit("Use an API URL without credentials, query, or fragment")
    if url.scheme != "https" and not (url.scheme == "http" and url.hostname in ("127.0.0.1", "localhost", "::1")):
        sys.exit("Use HTTPS, or HTTP on loopback only")
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        token = getpass.getpass("Zabbix API token (hidden): ")
    if not token:
        sys.exit("No token entered")
    seq = 0
    def rpc(method, params, mutate=False):
        nonlocal seq
        seq += 1
        payload = json.dumps({"jsonrpc":"2.0","method":method,"params":params,"id":seq}).encode()
        req = urllib.request.Request(args.url, data=payload, headers={"Content-Type":"application/json-rpc","Authorization":"Bearer "+token})
        try:
            with opener.open(req, timeout=45) as res:
                data = json.load(res)
        except Exception:
            sys.exit("Request failed. Inspect dashboards before retrying." if mutate else "API request failed.")
        if "error" in data or data.get("id") != seq or "result" not in data:
            sys.exit(f"{method} failed; inspect permissions and configuration.")
        return data["result"]
    hosts = rpc("host.get", {"filter":{"host":[args.host]},"output":["hostid","host"],"selectParentTemplates":["host"]})
    if len(hosts)!=1 or TEMPLATE not in {t["host"] for t in hosts[0]["parentTemplates"]}:
        sys.exit("Link the QNAP QTS by SNMP template to the selected host first.")
    h = hosts[0]
    items = rpc("item.get", {"hostids":[h["hostid"]],"output":["itemid","key_"]})
    graphs = rpc("graphprototype.get", {"hostids":[h["hostid"]],"output":["graphid","name"]})
    try:
        payload = build_dashboard(json.loads(BLUEPRINT.read_text()),h["hostid"],h["host"],items,graphs)
    except (KeyError,ValueError) as e:
        sys.exit(f"Missing or ambiguous item/graph reference: {e}. Verify template linkage and discovery.")
    matches = rpc("dashboard.get", {"filter":{"name":[payload["name"]]},"output":["dashboardid","name"]})
    if matches:
        sys.exit("Dashboard already exists; no update performed.")
    print(f"Resolved {len(payload['pages'])} pages, {sum(len(p['widgets']) for p in payload['pages'])} widgets.")
    if not args.apply:
        print("Dry run only. Use --apply to create.")
        return
    result = rpc("dashboard.create",payload,mutate=True)
    print("Created private dashboard:",result["dashboardids"][0])
if __name__ == "__main__":
    main()
