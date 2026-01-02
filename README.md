# DC/DC Pretvornik RGB4W500W033A - Avtomatizirano Testiranje

Avtomatizirano testiranje DC/DC pretvornika RGB4W500W033A (18V, 33A) z uporabo dveh Korad KEL103 elektronskih bremen v vzporedni vezavi.

## Specifikacije

- **DC/DC pretvornik**: RGB4W500W033A
  - Izhodna napetost: 18V (nominalno)
  - Izhodna moč: 33A (maksimalno)

- **Elektronska bremena**: 2x Korad KEL103
  - Maksimalna moč: 300W
  - Maksimalni tok: 30A
  - Vezava: Vzporedno

## Zahteve

### Strojne zahteve
- 2x Korad KEL103 elektronsko breme
- 2x USB-Serial adapter (ali direktna serijska povezava)
- DC/DC pretvornik RGB4W500W033A
- Napajalni vir za DC/DC pretvornik

### Programske zahteve
- Python 3.7 ali novejši
- pyserial knjižnica

## Namestitev

1. Kloniraj repozitorij ali prenesi datoteke

2. Namesti potrebne Python knjižnice:
```bash
pip install -r requirements.txt
```

3. Priključi elektronska bremena na računalnik preko USB-Serial vmesnika

4. Ugotovi COM porte za vsako breme:
   - **Windows**: Preveri v Device Manager (npr. COM3, COM4)
   - **Linux**: Preveri s `ls /dev/ttyUSB*` (npr. /dev/ttyUSB0, /dev/ttyUSB1)
   - **macOS**: Preveri s `ls /dev/tty.usb*`

## Konfiguracija

Odpri datoteko `dcdc_test.py` in prilagodi COM porte v funkciji `main()`:

```python
# KONFIGURACIJA - PRILAGODI SVOJE COM PORTE!
PORT1 = "COM3"  # Prvi COM port - PRILAGODI!
PORT2 = "COM4"  # Drugi COM port - PRILAGODI!
```

### Linux/macOS primer:
```python
PORT1 = "/dev/ttyUSB0"
PORT2 = "/dev/ttyUSB1"
```

## Uporaba

### Fizična vezava

1. **Napajanje DC/DC pretvornika**:
   - Priključi napajalni vir na vhod DC/DC pretvornika

2. **Vezava bremen**:
   - Pozitivni pol obeh Korad KEL103 naprav poveži vzporedno na pozitivni (+) izhod DC/DC pretvornika
   - Negativni pol obeh Korad KEL103 naprav poveži vzporedno na negativni (-) izhod DC/DC pretvornika
   - **POMEMBNO**: Uporabi ustrezno debelevodike za tokove do 33A!

3. **Serijske povezave**:
   - Vsako breme poveži z računalnikom preko USB-Serial vmesnika

### Zagon testiranja

Zaženi skripto:

```bash
python dcdc_test.py
```

## Testni scenarij (Ramp Test)

Skripta izvede naslednji testni scenarij:

1. **Inicializacija**:
   - Vzpostavi povezavo z obema bremeni
   - Preveri identifikacijo naprav
   - Nastavi način konstantnega toka (CC)

2. **Ramp test**:
   - Začetni tok: 0A
   - Povečevanje: v korakih po 2A
   - Maksimalni tok: 33A
   - Čakalna doba: 5 sekund na vsakem koraku
   - Merjenje: napetost in tok na obeh bremenih

3. **Varnostni mehanizmi**:
   - Če napetost pade pod 16V → takojšen izklop bremen
   - Če napetost je pod 1V → zaznava nepriključenega vira
   - Ctrl+C → varen izklop
   - Izjeme v kodi → varen izklop

4. **Shranjevanje podatkov**:
   - CSV datoteka z časovnim žigom (npr. `dcdc_test_20260102_143025.csv`)
   - LOG datoteka: `dcdc_test.log`

## Izhodne datoteke

### CSV datoteka
Struktura stolpcev:
- `Timestamp`: Čas meritve
- `Target_Total_Current`: Ciljna skupna vrednost toka (A)
- `Load1_V`: Napetost na prvem bremenu (V)
- `Load1_I`: Tok skozi prvo breme (A)
- `Load2_V`: Napetost na drugem bremenu (V)
- `Load2_I`: Tok skozi drugo breme (A)
- `Total_Current`: Skupni izmerjeni tok (A)
- `Avg_Voltage`: Povprečna napetost (V)
- `Total_Power`: Skupna moč (W)

### LOG datoteka
- Vsebuje podrobne informacije o teku testiranja
- Opozorila in napake
- Časovni žigi vseh dogodkov

## Prilagajanje parametrov

V funkciji `main()` lahko prilagodiš naslednje parametre:

```python
MAX_CURRENT = 33.0    # Maksimalni skupni tok (A)
STEP = 2.0            # Korak povečanja (A)
STEP_DELAY = 5.0      # Zakasnitev na koraku (s)
MIN_VOLTAGE = 16.0    # Minimalna varnostna napetost (V)
```

## Varnostna opozorila

⚠️ **POMEMBNO**:

1. **Električna varnost**:
   - Uporabljaj ustrezno dimenzionirane vodnike
   - Preveri vse priključke pred vklopom
   - Ne prekorači maksimalnih specifikacij naprav

2. **Hlajenje**:
   - Poskrbi za ustrezno hlajenje DC/DC pretvornika pri visokih tokovih
   - Spremljaj temperaturo bremen

3. **Testiranje**:
   - Pred prvim testom preveri vse povezave
   - Začni z manjšimi tokovi za preverjanje
   - Bodi prisoten med celotnim testom

4. **Skrajšani stik**:
   - Pozor na pravilno polariteto
   - Izogibaj se kratkim stikom

## Odpravljanje težav

### Naprava se ne odziva
- Preveri COM porte
- Preveri serijski kabel
- Preveri baudrate (privzeto 9600)

### Nepričakovane meritve
- Preveri fizične povezave
- Preveri če je DC/DC pretvornik vklopljen
- Preveri napajanje DC/DC pretvornika

### Test se prekine prezgodaj
- Preveri minimalno napetost (morda je previsoka)
- Preveri obremenitev DC/DC pretvornika
- Preveri log datoteko za podrobnosti

## Licenca

Prosto za uporabo in prilagajanje.

## Kontakt

Za vprašanja in težave odpri issue na GitHub repozitoriju.
