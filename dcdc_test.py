#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Avtomatizirano testiranje DC/DC pretvornika RGB4W500W033A
Uporaba: Dva Korad KEL103 elektronska bremena v vzporedni vezavi
Avtor: Avtomatsko generirano
Datum: 2026-01-02
"""

import serial
import time
import csv
from datetime import datetime
import sys
import logging

# Konfiguracija logging sistema
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('dcdc_test.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

class KoradKEL103:
    """Razred za upravljanje Korad KEL103 elektronskega bremena"""

    def __init__(self, port, baudrate=9600, timeout=1):
        """
        Inicializacija povezave z elektronskim bremenom

        Args:
            port (str): COM port (npr. 'COM3' ali '/dev/ttyUSB0')
            baudrate (int): Baudrate (privzeto 9600)
            timeout (float): Timeout za branje (sekunde)
        """
        self.port = port
        self.ser = None
        try:
            self.ser = serial.Serial(
                port=port,
                baudrate=baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=timeout
            )
            time.sleep(0.5)  # Počakaj na inicializacijo
            logging.info(f"Povezava vzpostavljena na {port}")
        except serial.SerialException as e:
            logging.error(f"Napaka pri povezavi na {port}: {e}")
            raise

    def send_command(self, command):
        """
        Pošlji ukaz na napravo

        Args:
            command (str): Ukaz za pošiljanje
        """
        try:
            self.ser.write(f"{command}\n".encode())
            time.sleep(0.1)  # Kratka pavza za procesiranje
        except Exception as e:
            logging.error(f"Napaka pri pošiljanju ukaza '{command}': {e}")
            raise

    def query(self, command):
        """
        Pošlji ukaz in preberi odgovor

        Args:
            command (str): Ukaz za pošiljanje

        Returns:
            str: Odgovor naprave
        """
        try:
            self.ser.flushInput()  # Počisti input buffer
            self.send_command(command)
            response = self.ser.readline().decode().strip()
            return response
        except Exception as e:
            logging.error(f"Napaka pri branju odgovora za ukaz '{command}': {e}")
            raise

    def get_id(self):
        """Preberi identifikacijo naprave"""
        return self.query("*IDN?")

    def set_mode_cc(self):
        """Nastavi način delovanja na konstantni tok (CC)"""
        self.send_command(":MODE CC")
        logging.info(f"{self.port}: Nastavljen način CC (Constant Current)")

    def set_current(self, current_a):
        """
        Nastavi tok bremena

        Args:
            current_a (float): Tok v amperih
        """
        self.send_command(f":CURR {current_a:.3f}")
        logging.debug(f"{self.port}: Nastavljen tok na {current_a:.3f}A")

    def get_current(self):
        """Preberi nastavljen tok"""
        response = self.query(":CURR?")
        try:
            return float(response)
        except ValueError:
            logging.warning(f"{self.port}: Neveljavna vrednost toka: {response}")
            return 0.0

    def measure_voltage(self):
        """Merjenje dejanske napetosti"""
        response = self.query(":MEAS:VOLT?")
        try:
            return float(response)
        except ValueError:
            logging.warning(f"{self.port}: Neveljavna vrednost napetosti: {response}")
            return 0.0

    def measure_current(self):
        """Merjenje dejanskega toka"""
        response = self.query(":MEAS:CURR?")
        try:
            return float(response)
        except ValueError:
            logging.warning(f"{self.port}: Neveljavna vrednost toka: {response}")
            return 0.0

    def input_on(self):
        """Vklopi breme"""
        self.send_command(":INP ON")
        logging.info(f"{self.port}: Breme VKLOPLJENO")

    def input_off(self):
        """Izklopi breme"""
        self.send_command(":INP OFF")
        logging.info(f"{self.port}: Breme IZKLOPLJENO")

    def close(self):
        """Zapri serijsko povezavo"""
        if self.ser and self.ser.is_open:
            self.ser.close()
            logging.info(f"{self.port}: Povezava zaprta")


class DualLoadTester:
    """Razred za testiranje z dvema vzporednima bremeni"""

    def __init__(self, port1, port2):
        """
        Inicializacija testnega sistema z dvema bremeni

        Args:
            port1 (str): COM port za prvo breme
            port2 (str): COM port za drugo breme
        """
        self.load1 = None
        self.load2 = None

        try:
            # Vzpostavi povezavo z obema bremeni
            self.load1 = KoradKEL103(port1)
            self.load2 = KoradKEL103(port2)

            # Preveri identifikacijo
            logging.info(f"Breme 1: {self.load1.get_id()}")
            logging.info(f"Breme 2: {self.load2.get_id()}")

            # Inicializacija bremen
            self.initialize_loads()

        except Exception as e:
            logging.error(f"Napaka pri inicializaciji: {e}")
            self.safe_shutdown()
            raise

    def initialize_loads(self):
        """Inicializiraj obe bremeni"""
        # Izklopi bremeni za začetek
        self.load1.input_off()
        self.load2.input_off()

        # Nastavi način CC (konstantni tok)
        self.load1.set_mode_cc()
        self.load2.set_mode_cc()

        # Nastavi začetni tok na 0A
        self.load1.set_current(0.0)
        self.load2.set_current(0.0)

        logging.info("Inicializacija bremen uspešna")

    def set_total_current(self, total_current_a):
        """
        Nastavi skupni tok tako, da ga enakomerno porazdeli med obe bremeni

        Args:
            total_current_a (float): Skupni želeni tok v amperih
        """
        current_per_load = total_current_a / 2.0

        self.load1.set_current(current_per_load)
        self.load2.set_current(current_per_load)

        logging.debug(f"Nastavljen skupni tok: {total_current_a}A ({current_per_load}A na breme)")

    def measure_all(self):
        """
        Izmeri vse parametre z obeh bremen

        Returns:
            dict: Slovar z vsemi izmerjenimi vrednostmi
        """
        measurements = {
            'load1_voltage': self.load1.measure_voltage(),
            'load1_current': self.load1.measure_current(),
            'load2_voltage': self.load2.measure_voltage(),
            'load2_current': self.load2.measure_current(),
        }

        # Izračunaj skupne vrednosti
        measurements['total_current'] = measurements['load1_current'] + measurements['load2_current']
        measurements['avg_voltage'] = (measurements['load1_voltage'] + measurements['load2_voltage']) / 2.0
        measurements['total_power'] = (
            measurements['load1_voltage'] * measurements['load1_current'] +
            measurements['load2_voltage'] * measurements['load2_current']
        )

        return measurements

    def safe_shutdown(self):
        """Varno izklopi obe bremeni"""
        logging.warning("VARNOSTNI IZKLOP - Izklapljam obe bremeni...")

        try:
            if self.load1:
                self.load1.set_current(0.0)
                self.load1.input_off()
                self.load1.close()
        except Exception as e:
            logging.error(f"Napaka pri izklopu bremena 1: {e}")

        try:
            if self.load2:
                self.load2.set_current(0.0)
                self.load2.input_off()
                self.load2.close()
        except Exception as e:
            logging.error(f"Napaka pri izklopu bremena 2: {e}")

        logging.info("Bremeni izklopljeni")

    def ramp_test(self, max_current=33.0, step=2.0, step_delay=5.0,
                   min_voltage=16.0, csv_filename=None):
        """
        Izvede ramp test - postopno povečevanje toka

        Args:
            max_current (float): Maksimalni skupni tok (A)
            step (float): Korak povečanja toka (A)
            step_delay (float): Čas čakanja na vsakem koraku (s)
            min_voltage (float): Minimalna dovoljena napetost (V)
            csv_filename (str): Ime CSV datoteke za shranjevanje podatkov
        """
        if csv_filename is None:
            csv_filename = f"dcdc_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

        logging.info("=" * 60)
        logging.info("ZAČETEK RAMP TESTA")
        logging.info(f"Maksimalni tok: {max_current}A")
        logging.info(f"Korak: {step}A")
        logging.info(f"Zakasnitev: {step_delay}s")
        logging.info(f"Minimalna napetost: {min_voltage}V")
        logging.info(f"CSV datoteka: {csv_filename}")
        logging.info("=" * 60)

        # Odpri CSV datoteko za pisanje
        with open(csv_filename, 'w', newline='') as csvfile:
            fieldnames = [
                'Timestamp', 'Target_Total_Current',
                'Load1_V', 'Load1_I',
                'Load2_V', 'Load2_I',
                'Total_Current', 'Avg_Voltage', 'Total_Power'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            try:
                # Vklopi obe bremeni
                self.load1.input_on()
                self.load2.input_on()
                time.sleep(1.0)

                # Začni ramp test
                current = 0.0

                while current <= max_current:
                    # Nastavi tok
                    self.set_total_current(current)

                    logging.info(f"\n--- Korak: {current}A ---")

                    # Počakaj na stabilizacijo
                    logging.info(f"Čakam {step_delay}s na stabilizacijo...")
                    time.sleep(step_delay)

                    # Izmeri vrednosti
                    measurements = self.measure_all()

                    # Pripravi podatke za CSV
                    row_data = {
                        'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'Target_Total_Current': current,
                        'Load1_V': f"{measurements['load1_voltage']:.3f}",
                        'Load1_I': f"{measurements['load1_current']:.3f}",
                        'Load2_V': f"{measurements['load2_voltage']:.3f}",
                        'Load2_I': f"{measurements['load2_current']:.3f}",
                        'Total_Current': f"{measurements['total_current']:.3f}",
                        'Avg_Voltage': f"{measurements['avg_voltage']:.3f}",
                        'Total_Power': f"{measurements['total_power']:.2f}"
                    }

                    # Zapiši v CSV
                    writer.writerow(row_data)
                    csvfile.flush()  # Takoj zapiši na disk

                    # Izpiši rezultate
                    logging.info(f"Breme 1: {measurements['load1_voltage']:.3f}V, {measurements['load1_current']:.3f}A")
                    logging.info(f"Breme 2: {measurements['load2_voltage']:.3f}V, {measurements['load2_current']:.3f}A")
                    logging.info(f"Skupaj: {measurements['total_current']:.3f}A, {measurements['avg_voltage']:.3f}V, {measurements['total_power']:.2f}W")

                    # VARNOSTNA PREVERJANJE - preveri napetost
                    if measurements['avg_voltage'] < min_voltage:
                        logging.error(f"⚠️  VARNOSTNI ALARM! Napetost ({measurements['avg_voltage']:.3f}V) je padla pod {min_voltage}V!")
                        logging.error("PREOBREMENITEV ZAZNANA - Izklapljam bremeni!")
                        self.safe_shutdown()
                        return False

                    # Preveri če je napetost smiselna (večja od 0)
                    if measurements['avg_voltage'] < 1.0:
                        logging.error("⚠️  NAPAKA! Napetost je prenizka ali ni zaznana!")
                        logging.error("Možni vzroki: DC/DC ni priključen ali ni vklopljen")
                        self.safe_shutdown()
                        return False

                    # Povečaj tok za naslednji korak
                    current += step

                logging.info("\n" + "=" * 60)
                logging.info("✓ RAMP TEST USPEŠNO ZAKLJUČEN!")
                logging.info("=" * 60)

                # Na koncu varno izklopi
                self.safe_shutdown()
                return True

            except KeyboardInterrupt:
                logging.warning("\n⚠️  Test prekinjen s strani uporabnika (Ctrl+C)")
                self.safe_shutdown()
                return False

            except Exception as e:
                logging.error(f"\n⚠️  Napaka med testom: {e}")
                self.safe_shutdown()
                raise


def main():
    """Glavna funkcija"""
    print("=" * 60)
    print("DC/DC PRETVORNIK RGB4W500W033A - AVTOMATSKO TESTIRANJE")
    print("Dva Korad KEL103 bremeni v vzporedni vezavi")
    print("=" * 60)
    print()

    # KONFIGURACIJA - PRILAGODI SVOJE COM PORTE!
    PORT1 = "COM3"  # Prvi COM port - PRILAGODI!
    PORT2 = "COM4"  # Drugi COM port - PRILAGODI!

    print(f"Port 1: {PORT1}")
    print(f"Port 2: {PORT2}")
    print()

    # Parametri testiranja
    MAX_CURRENT = 33.0    # Maksimalni skupni tok (A)
    STEP = 2.0            # Korak povečanja (A)
    STEP_DELAY = 5.0      # Zakasnitev na koraku (s)
    MIN_VOLTAGE = 16.0    # Minimalna varnostna napetost (V)

    print("Parametri testa:")
    print(f"  - Maksimalni tok: {MAX_CURRENT}A")
    print(f"  - Korak: {STEP}A")
    print(f"  - Zakasnitev: {STEP_DELAY}s")
    print(f"  - Minimalna napetost: {MIN_VOLTAGE}V")
    print()

    input("Pritisni ENTER za začetek testa ali CTRL+C za prekinitev...")

    tester = None

    try:
        # Ustvari testni sistem
        tester = DualLoadTester(PORT1, PORT2)

        # Izvedi ramp test
        success = tester.ramp_test(
            max_current=MAX_CURRENT,
            step=STEP,
            step_delay=STEP_DELAY,
            min_voltage=MIN_VOLTAGE
        )

        if success:
            print("\n✓ Test uspešno zaključen!")
            sys.exit(0)
        else:
            print("\n⚠️  Test prekinjen zaradi varnostnega alarma!")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n⚠️  Test prekinjen s strani uporabnika!")
        if tester:
            tester.safe_shutdown()
        sys.exit(1)

    except Exception as e:
        print(f"\n⚠️  KRITIČNA NAPAKA: {e}")
        if tester:
            tester.safe_shutdown()
        sys.exit(1)


if __name__ == "__main__":
    main()
