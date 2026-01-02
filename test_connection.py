#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Testna skripta za preverjanje povezave s Korad KEL103 bremeni
Uporabi to skripto za preverjanje, da so bremena pravilno priključena
"""

import serial
import serial.tools.list_ports
import sys


def list_available_ports():
    """Izpiši vse razpoložljive COM porte"""
    print("\n" + "=" * 60)
    print("RAZPOLOŽLJIVI SERIJSKI PORTI:")
    print("=" * 60)

    ports = serial.tools.list_ports.comports()

    if not ports:
        print("Ni najdenih COM portov!")
        return []

    for i, port in enumerate(ports, 1):
        print(f"{i}. {port.device}")
        print(f"   Opis: {port.description}")
        print(f"   VID:PID: {port.vid}:{port.pid}")
        print()

    return [port.device for port in ports]


def test_port(port_name):
    """
    Testira povezavo na določenem COM portu

    Args:
        port_name (str): Ime COM porta za testiranje

    Returns:
        bool: True če je povezava uspešna, False sicer
    """
    print(f"\n{'=' * 60}")
    print(f"TESTIRANJE PORTA: {port_name}")
    print("=" * 60)

    try:
        # Poskusi odpreti serijski port
        print(f"Povezovanje na {port_name}...")
        ser = serial.Serial(
            port=port_name,
            baudrate=9600,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=2
        )

        print("✓ Port uspešno odprt")

        # Poskusi poslati IDN ukaz
        print("Pošiljam ukaz *IDN? ...")
        ser.flushInput()
        ser.write(b"*IDN?\n")

        # Počakaj na odgovor
        import time
        time.sleep(0.5)

        response = ser.readline().decode().strip()

        if response:
            print(f"✓ Prejel odgovor: {response}")
            print(f"✓ NAPRAVA ZAZNANA!")

            # Poskusi prebrati napetost
            print("\nTestiram meritev napetosti...")
            ser.flushInput()
            ser.write(b":MEAS:VOLT?\n")
            time.sleep(0.3)
            voltage_response = ser.readline().decode().strip()

            if voltage_response:
                try:
                    voltage = float(voltage_response)
                    print(f"✓ Napetost: {voltage:.3f}V")
                except ValueError:
                    print(f"⚠️  Neveljavna vrednost napetosti: {voltage_response}")

            # Poskusi prebrati tok
            print("Testiram meritev toka...")
            ser.flushInput()
            ser.write(b":MEAS:CURR?\n")
            time.sleep(0.3)
            current_response = ser.readline().decode().strip()

            if current_response:
                try:
                    current = float(current_response)
                    print(f"✓ Tok: {current:.3f}A")
                except ValueError:
                    print(f"⚠️  Neveljavna vrednost toka: {current_response}")

            ser.close()
            print("\n✓ Test USPEŠEN - Naprava je pripravljena za uporabo!")
            return True

        else:
            print("✗ Ni odgovora od naprave")
            print("⚠️  Možni vzroki:")
            print("   - Napačen COM port")
            print("   - Naprava ni vklopljena")
            print("   - Napačen baudrate")
            print("   - Naprava ne podpira SCPI ukazov")

            ser.close()
            return False

    except serial.SerialException as e:
        print(f"✗ Napaka pri odpiranju porta: {e}")
        print("⚠️  Možni vzroki:")
        print("   - Port je že v uporabi")
        print("   - Ni dovoljenja za dostop do porta")
        print("   - Naprava ni priključena")
        return False

    except Exception as e:
        print(f"✗ Nepričakovana napaka: {e}")
        return False


def interactive_test():
    """Interaktivni način testiranja"""
    print("\n" + "=" * 60)
    print("KORAD KEL103 - TEST POVEZAVE")
    print("=" * 60)

    # Prikaži razpoložljive porte
    available_ports = list_available_ports()

    if not available_ports:
        print("\n⚠️  Ni najdenih COM portov!")
        print("Preveri, da so naprave priključene in gonilniki nameščeni.")
        return

    # Vprašaj uporabnika za prvi port
    print("\n" + "-" * 60)
    print("PRVO BREME (LOAD 1)")
    print("-" * 60)

    port1 = input("\nVnesi COM port za prvo breme (npr. COM3 ali /dev/ttyUSB0): ").strip()

    if not port1:
        print("✗ Port ni vnešen!")
        return

    success1 = test_port(port1)

    # Vprašaj uporabnika za drugi port
    print("\n" + "-" * 60)
    print("DRUGO BREME (LOAD 2)")
    print("-" * 60)

    port2 = input("\nVnesi COM port za drugo breme (npr. COM4 ali /dev/ttyUSB1): ").strip()

    if not port2:
        print("✗ Port ni vnešen!")
        return

    success2 = test_port(port2)

    # Povzetek
    print("\n" + "=" * 60)
    print("POVZETEK TESTIRANJA")
    print("=" * 60)

    print(f"\nPrvo breme ({port1}): {'✓ USPEŠNO' if success1 else '✗ NEUSPEŠNO'}")
    print(f"Drugo breme ({port2}): {'✓ USPEŠNO' if success2 else '✗ NEUSPEŠNO'}")

    if success1 and success2:
        print("\n✓ OBE NAPRAVI STA PRIPRAVLJENI!")
        print(f"\nKonfiguracija za dcdc_test.py:")
        print(f'PORT1 = "{port1}"')
        print(f'PORT2 = "{port2}"')
    else:
        print("\n⚠️  Nekatere naprave niso bile uspešno zaznane.")
        print("Preveri povezave in poskusi ponovno.")


def auto_detect():
    """Avtomatsko zaznavaj Korad KEL103 naprave"""
    print("\n" + "=" * 60)
    print("AVTOMATSKO ZAZNAVANJE KORAD KEL103")
    print("=" * 60)

    ports = serial.tools.list_ports.comports()

    if not ports:
        print("\n✗ Ni najdenih COM portov!")
        return

    detected_devices = []

    for port in ports:
        print(f"\nPreverjam {port.device}...", end=" ")

        try:
            ser = serial.Serial(
                port=port.device,
                baudrate=9600,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=1
            )

            import time
            time.sleep(0.3)

            ser.flushInput()
            ser.write(b"*IDN?\n")
            time.sleep(0.3)

            response = ser.readline().decode().strip()

            if response and ("KEL" in response.upper() or "KORAD" in response.upper()):
                print(f"✓ NAJDENO: {response}")
                detected_devices.append((port.device, response))
            else:
                print("✗ Ni Korad naprava")

            ser.close()

        except Exception:
            print("✗ Ni dostopno")

    # Povzetek
    print("\n" + "=" * 60)
    print("ZAZNANE NAPRAVE")
    print("=" * 60)

    if detected_devices:
        for i, (port, idn) in enumerate(detected_devices, 1):
            print(f"\n{i}. {port}")
            print(f"   {idn}")

        if len(detected_devices) >= 2:
            print("\n✓ Najdeni sta vsaj 2 napravi!")
            print(f"\nPriporočena konfiguracija za dcdc_test.py:")
            print(f'PORT1 = "{detected_devices[0][0]}"')
            print(f'PORT2 = "{detected_devices[1][0]}"')
        elif len(detected_devices) == 1:
            print("\n⚠️  Najdena je samo 1 naprava!")
            print("Za vzporedno testiranje potrebuješ 2 napravi.")
    else:
        print("\n✗ Ni zaznanih Korad KEL103 naprav!")
        print("\nMožni vzroki:")
        print("- Naprave niso priključene")
        print("- Naprave niso vklopljene")
        print("- Gonilniki niso nameščeni")
        print("- Naprave ne podpirajo SCPI protokola")


def main():
    """Glavna funkcija"""
    print("\n" + "=" * 60)
    print("KORAD KEL103 - TESTIRANJE POVEZAVE")
    print("=" * 60)

    print("\nIzberi način testiranja:")
    print("1. Interaktivni test (ročni vnos portov)")
    print("2. Avtomatsko zaznavanje naprav")
    print("3. Seznam vseh COM portov")
    print("4. Izhod")

    choice = input("\nTvoja izbira (1-4): ").strip()

    if choice == "1":
        interactive_test()
    elif choice == "2":
        auto_detect()
    elif choice == "3":
        list_available_ports()
    elif choice == "4":
        print("\nIzhod...")
        sys.exit(0)
    else:
        print("\n✗ Neveljavna izbira!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Prekinitev s strani uporabnika (Ctrl+C)")
        sys.exit(0)
