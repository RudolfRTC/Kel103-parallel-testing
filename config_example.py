#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Primer konfiguracijske datoteke za DC/DC testiranje
Kopiraj v config_local.py in prilagodi svoje nastavitve
"""

# COM PORTI
# Windows primer: "COM3", "COM4"
# Linux primer: "/dev/ttyUSB0", "/dev/ttyUSB1"
# macOS primer: "/dev/tty.usbserial-0001", "/dev/tty.usbserial-0002"
PORT1 = "COM3"
PORT2 = "COM4"

# SERIJSKA KOMUNIKACIJA
BAUDRATE = 9600
TIMEOUT = 1  # Sekunde

# TESTNI PARAMETRI
MAX_CURRENT = 33.0      # Maksimalni skupni tok (A)
CURRENT_STEP = 2.0      # Korak povečanja toka (A)
STEP_DELAY = 5.0        # Čakalni čas na vsakem koraku (s)

# VARNOSTNI PARAMETRI
MIN_VOLTAGE = 16.0      # Minimalna dovoljena napetost (V) - varnostni izklop
WARNING_VOLTAGE = 17.0  # Napetost za opozorilo (V)

# NASTAVITVE TESTIRANJA
# Če je True, bo test samodejno začel po inicializaciji
AUTO_START = False

# Če je True, bo po koncu testa izveden varnostni izklop
SAFE_SHUTDOWN_AFTER_TEST = True

# LOGGING
LOG_LEVEL = "INFO"  # "DEBUG", "INFO", "WARNING", "ERROR"
LOG_TO_FILE = True
LOG_TO_CONSOLE = True

# CSV SHRANJEVANJE
CSV_DIRECTORY = "test_results"  # Mapa za shranjevanje CSV datotek
CSV_PREFIX = "dcdc_test"        # Predpona za CSV datoteke

# DODATNE NASTAVITVE
# Število ponovitev meritve pred shranjevanjem (za večjo natančnost)
MEASUREMENT_SAMPLES = 1

# Čakalni čas med posameznimi meritvami (s)
MEASUREMENT_DELAY = 0.1
