from __future__ import annotations

import jsonwe
import os
import sys
from datetime import datetime

from oms_classes.processes.simulator import OMSSimulator, SimulationResult

LOG_FILE = os.path.join("logs", "simulation_logs.json")
SEPARATOR = "─" * 41

MENU = """
╔══════════════════════════════════════╗
║      OMS Simülatör                   ║
╚══════════════════════════════════════╝

Hangi aksiyonu simüle etmek istiyorsunuz?

  1. Ödeme yapıldı          (OMS-P1: Pending Payment → Created)

  0. Çıkış

Seçiminiz: """

MENU_OPTIONS = {
    "1": "OMS-P1",
}

MENU_LABELS = {
    "OMS-P1": "Ödeme yapıldı  (OMS-P1: Pending Payment → Created)",
}


def save_log(result: SimulationResult, process_id: str) -> None:
    from oms_classes.processes import OMSP1 as _OMSP1, P1_KPI_REGISTRY as _P1_KPI_REGISTRY
    _process_map = {"OMS-P1": _OMSP1}
    _kpi_registry_map = {"OMS-P1": _P1_KPI_REGISTRY}
    process_cls = _process_map.get(process_id)
    kpi_registry = _kpi_registry_map.get(process_id, {})

    entry = {
        "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "process_id": process_id,
        "process_name": process_cls.name if process_cls else "",
        "order_id": result.order.id,
        "source_status": process_cls.source_status.name if process_cls else "",
        "target_status": result.final_status.name,
        "success": result.success,
        "kpis": [
            kpi_registry.get(kid, {"id": kid})
            for kid in (process_cls.kpi_ids if process_cls else [])
        ],
        "logs": [
            {
                "timestamp": log.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "level": log.level.upper(),
                "message": log.message,
            }
            for log in result.logs
        ],
    }
    if not result.success and result.error:
        entry["error"] = result.error

    os.makedirs("logs", exist_ok=True)
    existing: list = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                existing = json.load(f)
        except (json.JSONDecodeError, ValueError):
            existing = []

    existing.append(entry)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)


def print_result(result: SimulationResult, process_id: str, inputs: dict) -> None:
    from oms_classes.processes import OMSP1 as _OMSP1
    _process_kpis: dict = {"OMS-P1": _OMSP1.kpi_ids}

    print(SEPARATOR)
    if result.success:
        print(f"✅ Başarılı  —  {process_id}")
        print(SEPARATOR)
        print(f"Final statü  : {result.final_status.name}")
        print(f"Order ID     : {result.order.id}")
        print(f"Kanal        : {result.order.channel}")
        print()
        print("Ürünler:")
        total = 0.0
        for item in inputs.get("items", []):
            line_total = item["qty"] * item["unit_price"]
            total += line_total
            print(f"  {item['sku']:<10} x{item['qty']}  →  {line_total:.1f} TL")
        print(f"  {'─' * 25}")
        print(f"  Toplam       :  {total:.1f} TL")
        print()
        print(f"Ödeme        : {inputs.get('method')}")
        kpi_list = ", ".join(_process_kpis.get(process_id, []))
        print(f"KPI'lar      : {kpi_list}")
    else:
        print(f"❌ Başarısız  —  {process_id}")
        print(SEPARATOR)
        print(f"Final statü  : {result.final_status.name}")
        print(f"Hata         : {result.error}")

    print("\nLoglar:")
    for log in result.logs:
        ts = log.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        print(f"  [{ts}] {log.level.upper():<5} — {log.message}")
    print(SEPARATOR)


def main() -> None:
    simulator = OMSSimulator()

    while True:
        try:
            choice = input(MENU).strip()
        except KeyboardInterrupt:
            print("\nİptal edildi.")
            sys.exit(0)

        if choice == "0":
            print("Çıkılıyor.")
            sys.exit(0)

        process_id = MENU_OPTIONS.get(choice)
        if process_id is None:
            print("Geçersiz seçim, tekrar deneyin.\n")
            continue

        from oms_classes.processes import OMSP1
        _process_map = {"OMS-P1": OMSP1()}
        process = _process_map[process_id]

        try:
            inputs = process.prompt_inputs()
        except KeyboardInterrupt:
            print("\nİptal edildi.")
            sys.exit(0)

        result = simulator.run_process(process_id, inputs)
        print()
        print_result(result, process_id, inputs)
        save_log(result, process_id)
        print(f"\U0001f4c4 Log kaydedildi: {LOG_FILE}")

        try:
            again = input("\nBaşka bir aksiyon simüle etmek ister misiniz? (e/h): ").strip().lower()
        except KeyboardInterrupt:
            print("\nİptal edildi.")
            sys.exit(0)

        if again != "e":
            print("Çıkılıyor.")
            sys.exit(0)

        print()


if __name__ == "__main__":
    main()
