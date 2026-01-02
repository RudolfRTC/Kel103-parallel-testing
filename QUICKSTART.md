# Hiter začetek (Quick Start)

## 1. Namestitev

```bash
# Namesti Python odvisnosti
pip install -r requirements.txt
```

## 2. Preveri povezavo

```bash
# Zaženi test povezave
python test_connection.py
```

Izberi opcijo "2" za avtomatsko zaznavanje naprav ali "1" za ročni vnos portov.

## 3. Konfiguriraj porte

Odpri `dcdc_test.py` in v funkciji `main()` nastavi prave COM porte:

```python
PORT1 = "COM3"  # Spremeni na tvoj port!
PORT2 = "COM4"  # Spremeni na tvoj port!
```

### Windows
- Preveri Device Manager → Ports (COM & LPT)
- Primer: `COM3`, `COM4`

### Linux
```bash
ls /dev/ttyUSB*
```
- Primer: `/dev/ttyUSB0`, `/dev/ttyUSB1`

### macOS
```bash
ls /dev/tty.usb*
```
- Primer: `/dev/tty.usbserial-0001`

## 4. Fizična vezava

```
DC/DC Pretvornik RGB4W500W033A (Izhod 18V, 33A)
         |
         +--- [+] ---+--- Korad KEL103 #1 (+)
         |           |
         |           +--- Korad KEL103 #2 (+)
         |
         +--- [-] ---+--- Korad KEL103 #1 (-)
                     |
                     +--- Korad KEL103 #2 (-)

Uporabi ustrezno debele vodnike (min 4mm² za 33A)!
```

## 5. Zaženi test

```bash
python dcdc_test.py
```

Test bo:
- Začel pri 0A
- Postopoma povečeval tok do 33A (korak 2A)
- Na vsakem koraku čakal 5s
- Meril napetost in tok
- Shranil rezultate v CSV

## 6. Analiza rezultatov

```bash
# Avtomatsko najde in analizira najnovejšo CSV datoteko
python analyze_results.py

# Ali specificira datoteko
python analyze_results.py dcdc_test_20260102_143025.csv
```

## Varnostna opozorila ⚠️

1. **Preveri vse povezave** pred vklopom napajanja
2. **Uporabi ustrezno debele vodnike** (min 4mm² za 33A)
3. **Preveri polariteto** (+/-)
4. **Poskrbi za hlajenje** DC/DC pretvornika pri visokih tokovih
5. **Bodi prisoten** med celotnim testom

## Hitro odpravljanje težav

### Naprave se ne odzivajo
```bash
# Preveri razpoložljive porte
python test_connection.py
# Izberi opcijo 3
```

### Test se takoj konča
- Preveri če je DC/DC pretvornik vklopljen
- Preveri ali je napajanje priključeno
- Poglej `dcdc_test.log` za podrobnosti

### Napetost je 0V
- DC/DC ni vklopljen ali ni napajan
- Preveri fizične povezave
- Preveri izhodne varovalke

### Neenakomerna porazdelitev toka
- Preveri upore vodnikov do obeh bremen
- Preveri kalibracijo bremen
- Preveri fizične priključke

## Parametri testiranja

V `dcdc_test.py` lahko prilagodiš:

```python
MAX_CURRENT = 33.0    # Maksimalni tok (A)
STEP = 2.0            # Korak (A)
STEP_DELAY = 5.0      # Čakanje (s)
MIN_VOLTAGE = 16.0    # Varnostna meja (V)
```

## Kontakt in podpora

Za težave odpri issue na GitHub repozitoriju.
