#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analiza rezultatov testiranja DC/DC pretvornika
Prebere CSV datoteko in prikaže statistiko ter grafe
"""

import csv
import sys
import os
from datetime import datetime


def read_csv_data(filename):
    """
    Preberi podatke iz CSV datoteke

    Args:
        filename (str): Ime CSV datoteke

    Returns:
        list: Seznam slovarjev z meritvami
    """
    data = []

    try:
        with open(filename, 'r', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # Pretvori numerične vrednosti
                data.append({
                    'timestamp': row['Timestamp'],
                    'target_current': float(row['Target_Total_Current']),
                    'load1_v': float(row['Load1_V']),
                    'load1_i': float(row['Load1_I']),
                    'load2_v': float(row['Load2_V']),
                    'load2_i': float(row['Load2_I']),
                    'total_current': float(row['Total_Current']),
                    'avg_voltage': float(row['Avg_Voltage']),
                    'total_power': float(row['Total_Power'])
                })

        return data

    except FileNotFoundError:
        print(f"✗ Datoteka '{filename}' ne obstaja!")
        return None
    except Exception as e:
        print(f"✗ Napaka pri branju datoteke: {e}")
        return None


def calculate_statistics(data):
    """
    Izračunaj statistiko iz podatkov

    Args:
        data (list): Seznam meritev

    Returns:
        dict: Slovar s statistiko
    """
    if not data:
        return None

    stats = {
        'num_measurements': len(data),
        'max_current': max(d['total_current'] for d in data),
        'min_voltage': min(d['avg_voltage'] for d in data),
        'max_voltage': max(d['avg_voltage'] for d in data),
        'avg_voltage': sum(d['avg_voltage'] for d in data) / len(data),
        'max_power': max(d['total_power'] for d in data),
        'voltage_drop': max(d['avg_voltage'] for d in data) - min(d['avg_voltage'] for d in data)
    }

    # Izračunaj učinkovitost porazdelitve toka
    current_imbalances = []
    for d in data:
        if d['total_current'] > 0:
            ideal_per_load = d['total_current'] / 2.0
            imbalance = abs(d['load1_i'] - d['load2_i'])
            imbalance_percent = (imbalance / ideal_per_load) * 100 if ideal_per_load > 0 else 0
            current_imbalances.append(imbalance_percent)

    if current_imbalances:
        stats['avg_current_imbalance'] = sum(current_imbalances) / len(current_imbalances)
        stats['max_current_imbalance'] = max(current_imbalances)
    else:
        stats['avg_current_imbalance'] = 0
        stats['max_current_imbalance'] = 0

    return stats


def print_summary(data, stats):
    """
    Izpiši povzetek testiranja

    Args:
        data (list): Seznam meritev
        stats (dict): Statistika
    """
    print("\n" + "=" * 70)
    print("POVZETEK TESTIRANJA DC/DC PRETVORNIKA")
    print("=" * 70)

    print(f"\nŠtevilo meritev: {stats['num_measurements']}")
    print(f"Časovni razpon: {data[0]['timestamp']} → {data[-1]['timestamp']}")

    print("\n" + "-" * 70)
    print("NAPETOST")
    print("-" * 70)
    print(f"Maksimalna napetost:    {stats['max_voltage']:.3f} V")
    print(f"Minimalna napetost:     {stats['min_voltage']:.3f} V")
    print(f"Povprečna napetost:     {stats['avg_voltage']:.3f} V")
    print(f"Padec napetosti:        {stats['voltage_drop']:.3f} V")

    # Ocena regulacije napetosti
    voltage_regulation = (stats['voltage_drop'] / stats['max_voltage']) * 100
    print(f"Regulacija napetosti:   {voltage_regulation:.2f}%", end="")

    if voltage_regulation < 5:
        print(" ✓ ODLIČNO")
    elif voltage_regulation < 10:
        print(" ✓ DOBRO")
    elif voltage_regulation < 15:
        print(" ⚠️  ZADOVOLJIVO")
    else:
        print(" ✗ SLABO")

    print("\n" + "-" * 70)
    print("TOK")
    print("-" * 70)
    print(f"Maksimalni tok:         {stats['max_current']:.3f} A")
    print(f"Maksimalna moč:         {stats['max_power']:.2f} W")

    print("\n" + "-" * 70)
    print("PORAZDELITEV TOKA MED BREMENI")
    print("-" * 70)
    print(f"Povprečna neravnovesje:  {stats['avg_current_imbalance']:.2f}%", end="")

    if stats['avg_current_imbalance'] < 5:
        print(" ✓ ODLIČNO")
    elif stats['avg_current_imbalance'] < 10:
        print(" ✓ DOBRO")
    elif stats['avg_current_imbalance'] < 20:
        print(" ⚠️  ZADOVOLJIVO")
    else:
        print(" ✗ SLABO - Preveri povezave!")

    print(f"Maksimalno neravnovesje: {stats['max_current_imbalance']:.2f}%")


def print_detailed_table(data):
    """
    Izpiši podrobno tabelo meritev

    Args:
        data (list): Seznam meritev
    """
    print("\n" + "=" * 100)
    print("PODROBNA TABELA MERITEV")
    print("=" * 100)

    # Glava tabele
    print(f"{'Korak':<6} {'Ciljni I':<10} {'L1 Napetost':<13} {'L1 Tok':<10} {'L2 Napetost':<13} {'L2 Tok':<10} {'Skupna moč':<12}")
    print(f"{'':6} {'(A)':<10} {'(V)':<13} {'(A)':<10} {'(V)':<13} {'(A)':<10} {'(W)':<12}")
    print("-" * 100)

    for i, d in enumerate(data, 1):
        print(f"{i:<6} {d['target_current']:<10.2f} {d['load1_v']:<13.3f} {d['load1_i']:<10.3f} "
              f"{d['load2_v']:<13.3f} {d['load2_i']:<10.3f} {d['total_power']:<12.2f}")


def check_voltage_drop(data, threshold_percent=10.0):
    """
    Preveri ali je prišlo do prevelikega padca napetosti

    Args:
        data (list): Seznam meritev
        threshold_percent (float): Prag v procentih

    Returns:
        list: Seznam korakov kjer je padec prevelik
    """
    if not data:
        return []

    max_voltage = max(d['avg_voltage'] for d in data)
    threshold_voltage = max_voltage * (1 - threshold_percent / 100)

    problem_steps = []

    for i, d in enumerate(data, 1):
        if d['avg_voltage'] < threshold_voltage:
            voltage_drop_percent = ((max_voltage - d['avg_voltage']) / max_voltage) * 100
            problem_steps.append({
                'step': i,
                'current': d['target_current'],
                'voltage': d['avg_voltage'],
                'drop_percent': voltage_drop_percent
            })

    return problem_steps


def check_current_balance(data, threshold_percent=15.0):
    """
    Preveri neravnovesje toka med bremeni

    Args:
        data (list): Seznam meritev
        threshold_percent (float): Prag v procentih

    Returns:
        list: Seznam korakov z neravnovesjem
    """
    if not data:
        return []

    imbalanced_steps = []

    for i, d in enumerate(data, 1):
        if d['total_current'] > 0:
            ideal_per_load = d['total_current'] / 2.0
            imbalance = abs(d['load1_i'] - d['load2_i'])
            imbalance_percent = (imbalance / ideal_per_load) * 100 if ideal_per_load > 0 else 0

            if imbalance_percent > threshold_percent:
                imbalanced_steps.append({
                    'step': i,
                    'current': d['target_current'],
                    'load1_current': d['load1_i'],
                    'load2_current': d['load2_i'],
                    'imbalance_percent': imbalance_percent
                })

    return imbalanced_steps


def print_warnings(data):
    """
    Izpiši opozorila o morebitnih problemih

    Args:
        data (list): Seznam meritev
    """
    print("\n" + "=" * 70)
    print("ANALIZA POTENCIALNIH PROBLEMOV")
    print("=" * 70)

    # Preveri padec napetosti
    voltage_problems = check_voltage_drop(data, threshold_percent=10.0)

    if voltage_problems:
        print("\n⚠️  OPOZORILO: Zaznani preveliki padci napetosti!")
        print("-" * 70)
        print(f"{'Korak':<8} {'Tok (A)':<12} {'Napetost (V)':<15} {'Padec (%)':<12}")
        print("-" * 70)

        for p in voltage_problems:
            print(f"{p['step']:<8} {p['current']:<12.2f} {p['voltage']:<15.3f} {p['drop_percent']:<12.2f}")

        print("\nMožni vzroki:")
        print("  - Preobremenitev DC/DC pretvornika")
        print("  - Slaba regulacija")
        print("  - Previsokok padec napetosti na vodnikih")
    else:
        print("\n✓ Padec napetosti je v sprejemljivih mejah")

    # Preveri neravnovesje toka
    current_problems = check_current_balance(data, threshold_percent=15.0)

    if current_problems:
        print("\n⚠️  OPOZORILO: Zaznano neravnovesje toka med bremeni!")
        print("-" * 70)
        print(f"{'Korak':<8} {'Tok (A)':<12} {'L1 Tok (A)':<15} {'L2 Tok (A)':<15} {'Neravnovesje (%)':<18}")
        print("-" * 70)

        for p in current_problems:
            print(f"{p['step']:<8} {p['current']:<12.2f} {p['load1_current']:<15.3f} "
                  f"{p['load2_current']:<15.3f} {p['imbalance_percent']:<18.2f}")

        print("\nMožni vzroki:")
        print("  - Različna kalibracij bremen")
        print("  - Različni upori vodnikov do posameznih bremen")
        print("  - Težave s komunikacijo z eno od naprav")
    else:
        print("\n✓ Porazdelitev toka med bremeni je enakomerna")


def try_plot_graphs(data):
    """
    Poskusi narisati grafe (če je matplotlib na voljo)

    Args:
        data (list): Seznam meritev
    """
    try:
        import matplotlib.pyplot as plt

        print("\n" + "=" * 70)
        print("GRAFIČNI PRIKAZ")
        print("=" * 70)

        # Graf 1: Napetost vs Tok
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10))

        currents = [d['target_current'] for d in data]

        # Napetost
        ax1.plot(currents, [d['avg_voltage'] for d in data], 'b-o', linewidth=2, markersize=6)
        ax1.set_xlabel('Tok (A)', fontsize=12)
        ax1.set_ylabel('Napetost (V)', fontsize=12)
        ax1.set_title('DC/DC Pretvornik - Napetost vs Tok', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)

        # Moč
        ax2.plot(currents, [d['total_power'] for d in data], 'r-o', linewidth=2, markersize=6)
        ax2.set_xlabel('Tok (A)', fontsize=12)
        ax2.set_ylabel('Moč (W)', fontsize=12)
        ax2.set_title('DC/DC Pretvornik - Moč vs Tok', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)

        # Porazdelitev toka
        ax3.plot(currents, [d['load1_i'] for d in data], 'g-o', label='Breme 1', linewidth=2, markersize=6)
        ax3.plot(currents, [d['load2_i'] for d in data], 'm-o', label='Breme 2', linewidth=2, markersize=6)
        ax3.set_xlabel('Skupni tok (A)', fontsize=12)
        ax3.set_ylabel('Tok na bremenu (A)', fontsize=12)
        ax3.set_title('Porazdelitev toka med bremeni', fontsize=14, fontweight='bold')
        ax3.legend(fontsize=11)
        ax3.grid(True, alpha=0.3)

        plt.tight_layout()

        # Shrani graf
        plot_filename = f"dcdc_test_plot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
        print(f"\n✓ Graf shranjen: {plot_filename}")

        # Prikaži graf
        print("✓ Prikazujem graf... (zapri okno za nadaljevanje)")
        plt.show()

    except ImportError:
        print("\n⚠️  Matplotlib ni na voljo - grafi ne bodo prikazani")
        print("Za prikaz grafov namesti: pip install matplotlib")


def main():
    """Glavna funkcija"""
    print("\n" + "=" * 70)
    print("DC/DC PRETVORNIK - ANALIZA REZULTATOV")
    print("=" * 70)

    # Preveri argumente
    if len(sys.argv) > 1:
        filename = sys.argv[1]
    else:
        # Poišči najnovejšo CSV datoteko
        csv_files = [f for f in os.listdir('.') if f.startswith('dcdc_test_') and f.endswith('.csv')]

        if not csv_files:
            print("\n✗ Ni najdenih CSV datotek!")
            print("\nUporaba: python analyze_results.py [ime_datoteke.csv]")
            sys.exit(1)

        # Uporabi najnovejšo datoteko
        csv_files.sort(reverse=True)
        filename = csv_files[0]
        print(f"\nAvtomatsko izbrana najnovejša datoteka: {filename}")

    # Preberi podatke
    print(f"\nBranje podatkov iz: {filename}")
    data = read_csv_data(filename)

    if not data:
        print("✗ Ni podatkov za analizo!")
        sys.exit(1)

    print(f"✓ Prebrano {len(data)} meritev")

    # Izračunaj statistiko
    stats = calculate_statistics(data)

    # Izpiši povzetek
    print_summary(data, stats)

    # Izpiši opozorila
    print_warnings(data)

    # Izpiši podrobno tabelo
    print_detailed_table(data)

    # Poskusi narisati grafe
    try_plot_graphs(data)

    print("\n" + "=" * 70)
    print("✓ Analiza zaključena!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Prekinitev s strani uporabnika (Ctrl+C)")
        sys.exit(0)
