# P19 • Kontroll av jord og kobber før kortprototype

29.12.2026 · [Kontrollert revisjon](https://github.com/Surbotaab/uaefiV2/commit/32d50d9be73fd73bc9878536c5e6c4095e5479eb) · KiCad CLI 10.0.8

**Resultat**  GND og GNDA er koblet sammen i M6. Ingen ekstra jordvei ble funnet i den sammensatte kobbermodellen. Behold skillet i hovedkortet. Ikke legg til ny bro eller GNDA-via til GND. Produksjonsfilene er ennå ikke frigitt.

## Hvordan forbindelsen ble verifisert

- Hellen One [Mega144 0.7](https://github.com/andreika-git/hellen-one/blob/5076e80f26c6b55b28050d13bea6c6bae1ff14c4/modules/mega-mcu144/0.7/mega-mcu144-schematic.pdf) viser GNDA på W1 og E39 på ark 16 og sammenkobling til GND nederst på ark 18. Kontrollerte kilder er identifisert i [kilder.sha256](kilder.sha256).
- Først ble modulens kobber sporet separat. W1 og E39 når samme GND-plan gjennom modulens interne kobber. Deretter ble fire nylig eksporterte kobberlag fra P19 lagt sammen med modulenes kobber i en analysemodell med boredata. Områder som er i kontakt på samme lag, samt kontakt med metalliserte hull, ble brukt til å beregne elektrisk sammenheng. Resultatet ble kontrollert både med originalt modulkobber og prosjektets geometridata.
- Som kontroll ble den elektriske forbindelsen gjennom én modulvia ved **X 75,529 mm, Y 27,457 mm** fjernet i modellen. Dette skiller sensorjord fra GND. Alle 24 GNDA-pinner og M6.W1/E39 er fortsatt forbundet. Alle 19 GND-pinner er fortsatt forbundet. Dette viser at det ikke er en parallell retur via hovedkortet. Punktet er et snitt i den elektriske banen, ikke et forslag om å fjerne viaen. PCB-filen er uendret.
- De fire M5-hullene har Ø5,5 mm boring og Ø10,6 mm kobberanlegg. Alle er elektrisk isolert fra begge jordnett. Kontakt mellom anlegg og hus gir derfor ingen elektrisk jording av ECU-en via skruene.

## Resultater

| Kontroll | Funn |
|---|---|
| KiCad DRC med ny fylling | 26 åpne GND-meldinger i hovedkortet, ingen andre DRC-feil |
| Fordeling etter første element i hver melding | M6 14, M1 4, M11 2, M12 2, M23 1, soner 3 |
| Modell med alle moduler | 286 navngitte nett, ingen splittede nett. Ikke-tilordnede pinner er utelatt |
| Jordsoner i hovedkortet med kontakt til GND i modellen | 75 topp, 1 In1, 41 In2 og 78 bunn. Alle 195 har kontakt |
| Sammenkoblede nettnavn | GND / GNDA / WBO1_SEL1 og WBO2_3V3 / WBO2_SEL2 |
| Boredata | 2 151 oppføringer, 176 sammenfallende. 1 975 unike posisjoner eller spor i modellen, derav 1 942 metalliserte og 33 umetalliserte |
| Advarsler i KiCad | 122 om biblioteker, 106 om padstakker, ett footprintavvik på M7 |
| ERC | U881.5 ST til GND. [TI LM66100-Q1 tabell 5-1](https://www.ti.com/lit/ds/symlink/lm66100-q1.pdf) tillater dette når ST ikke brukes |

KiCad ser modulene som kontaktflater i hovedkortet uten alle forbindelsene i produksjonskobberet. De 26 meldingene er ikke 26 påviste brudd i den samlede modellen. WBO-valgene følger M11.J1 til J_GND1 og M12.J2 til J_VCC2. Kontroller stroppene mot [WBO 0.5](https://github.com/andreika-git/hellen-one/blob/5076e80f26c6b55b28050d13bea6c6bae1ff14c4/modules/wbo/0.5/wbo-schematic.pdf) i endelig CAM.

## Før bestilling av bart kort

1. Generer en egen samlet P19-pakke for Hellen One. Eksisterende 862-arbeidsflyt er satt opp for uaEFI. Kontroller samtlige lag, inkludert loddemaske på begge sider, silketrykk, kortkontur, spor og separate boredata. Fjern overlappende dobbeltboringer etter kontroll av diameter og metallisering.
2. Gjenta nett- og klaringskontroll på filene som faktisk skal leveres. Omtrentlig minste avstand mellom ulike kobbergrupper i geometrimodellen er 0,125 / 0,150 / 0,125 / 0,119 mm fra topp til bunn. Polygonrester under 0,0001 mm² ved borekanter er utelatt i denne avstandssjekken. Sjekk særlig M6 ved X 69,88 / Y 59,64 mm på bunnlaget og umetalliserte hull ved WBO med omtrent 0,20 mm til kobber. Dette er en forhåndssjekk, ikke en komplett DFM-godkjenning.
3. Bekreft J1–J5, USB, festepunkter og modulregistrering i produksjonsvisning. Avklar M7-avviket og gjennomgå padstakker. Bruk produsentens DFM og elektrisk test med forventet jordforbindelse og WBO-stropper. Mål kontinuitet mot GND, GNDA og isolerte monteringshull ved mottak.

Kontrollen gjelder passivt kobber. Den sier ikke noe om strømkapasitet, spenningsfall under last, termikk, EMC eller ferdig montert ECU.
