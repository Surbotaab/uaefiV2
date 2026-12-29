# AdaptiveEFI Premium MCU144 • P19 • 28.12.2026

[Jordkontroll og gjenstående PCB-kontroller, 29.12.2026](kontroll/P19_jord.md)

[Pinout](Pinout_P19.csv) · [Hovedkort-BOM](Hovedkort_P19.csv) · [MCU-tilordning](pin-allocation-full.csv) · [EGT2](EGT2.kicad_sch) · [Firmwarekontroll](kontroll/EGT_P19.txt)

**Utviklingskort. Ikke bestill eller koble til et eldre ledningsnett direkte.** Kontroller særlig J2.31–32, J4 og J5. P18 og eldre CSV, PDF, CAM og bilder er historiske. Hovedkort-BOM må kombineres med validerte moduldata før produksjon.

## To uavhengige termoelementer

| Kanal | Minus | Pluss | Type | CS på SPI3 |
|---|---|---|---|---|
| EGT1 | J2.33 | J2.34 | MAX31855KASA U721, type K | PA15, M6.N10 |
| EGT2 | J2.31 | J2.32 | MAX31855KASA U731, type K | PD8, M6.E35 via R876 |

Bruk separate, isolerte type K-prober. Ikke koble minus til GNDA eller chassis. Hold overganger i hver leder på samme temperatur og test kaldpunktfeilen i ferdig hus. Begge kretsene har egne filtre, vern og avkobling. SCK PC10 og MISO PC11 er felles. PC12 er SPI3 MOSI og brukes ikke av sensorene. R876 0 Ω og R878 10 kΩ monteres. R873 og R884 må stå åpne. PD8 kan dermed ikke brukes til PG-måling. J6.18 og J11.6 har CS2. Ikke legg andre laster på disse. Ingen endring av WBO eller CAN-identiteter.

[epicEFI MEGA144F7 24.12](https://www.epicefi.com/firmware/2026-12-24/epicefi_bundle_MEGA144F7.zip) og [28.12](https://www.epicefi.com/firmware/2026-12-28/epicefi_bundle_MEGA144F7.zip) har separate felter for CS1 og CS2 og egne temperaturkanaler. Kjør `python kontroll/egt_p19.py sti/til/pakke.zip` for å gjenta statisk kontroll av BIN/INI-signatur og valg. Ingen flashing eller benkprøve er utført.

Sett `disablemax31855=false`, `is_enabled_spi_3=true`, `max31855spiDevice=SPI3`, `max31855_cs1=PA15` og `max31855_cs2=PD8`. Se kontrollrapport for SPI-pinner. Start på nytt. Deaktiver andre EGT-kilder som skriver til de samme kanalene. Bruk riktig INI for aktuell BIN. Ingen MSQ er endret.

## Endringer i hovedkontaktene

| Kontakt | GND | GNDA | +5VP |
|---|---|---|---|
| J1 | 11–16, 20–23 | – | – |
| J2 | 25, 28–30 | – | – |
| J3 | – | 31–34 | 27–30 |
| J4 | 3, 6, 30–32 | 13, 15–20, 24, 27, 29 | 14, 25–26 |
| J5 | – | 16–25 | 4–6, 14–15 |
| Antall | 19 | 24 | 12 |

J4 beholder [776231-1 vertikal](https://www.te.com/en/product-776231-1.html). [776163-1](https://www.te.com/en/product-776163-1.html) er vinklet. J5.4–6 leverer nå +5VP. PF8–10 er frakoblet her. J4.26–27 og J5.23–25 var ledige. J2.31–32 var GND. J4.15–20, J4.29 og J5.20–22 var GND og er nå GNDA.

Eksempel på en retur per sensor med egen signaljord, til bruk ved planlegging av ledningsnettet. Alle GNDA-pinner deler elektrisk nett. Tilpass sensortype og inngangsvalg. Ikke bruk GNDA som effektjord.

| GNDA-pinner i rekkefølge | Planlagt bruk i samme rekkefølge |
|---|---|
| J3.31–34 | TPS1, PPS1, IAT, CLT |
| J4.13, 15–19 | MAP1, MAP3, AUX1, AUX2, AUX3, AUX4 |
| J4.20, 24 | Knock 1, Knock 2 |
| J4.27, 29 | Hall veiv, Hall kam |
| J5.16–22 | Hall 1–7 |
| J5.23–25 | Flex, VSS, reserve |

Dette er 23 mulige sensorreturer og én reserve. Hall/VR, EXTI, UART, SPI og ADC har fortsatt delte ressurser. Returene innebærer ingen ny firmwarestøtte for samtidige innganger. +5VP er én felles beskyttet forsyning. Antall pinner øker ikke tilgjengelig strøm.

## Kobber og kontroll før frigivelse

- 433 GND-viaer mot 253 på P18. In1 er fortsatt GND uten rutede signaler. Bruker 1 mm GNDA langs kontaktene og på 31,6 mm av den vertikale tilførselen. Lokale innsnevringer til 0,35–0,5 mm ved modul og pinnemellomrom. Egne GNDA-baner bevarer GND-fyll mellom signaler. J18, J7 og J19 er uendret fra P18.
- KiCad 8-filformat, kontrollert med CLI 10. Alle 1 197 skjema-tilordninger samsvarer med padnett. Alle 171 hovedkontaktpinner er kontrollert mot CSV. 26 åpne GND-forbindelser ved M1, M6, M11, M12 og M23. ERC-konflikt U881.5 mot J4.3 gjenstår. 229 DRC-advarsler om biblioteker, M7 og padstakker. Ingen øvrige DRC-feil etter fylling.
- Geometrisk kontroll med lagret modulkobber viser ingen splittede nett i den sammensatte modellen. GND, GNDA og WBO1_SEL1 er sammenhengende i modellen, og WBO2_3V3 møter WBO2_SEL2. GNDA ved M6.W1 og E39 har forbindelse til moduljord i modellen. Verifiser faktiske forbindelser, selektorer og strømveier mot samlet CAM. Dette er ikke en bekreftelse av tiltenkt ettpunktsjording.
- Benktest med strømbegrenset strømforsyning. Verifiser CS på PA15 og PD8, SPI-flanker og MISO-frigivelse ved begge kretser. CS2-nettet har om lag 251 mm samlet rutelengde med avgrening. Kontroller P19 mot faktisk firmware og pinnekonflikter. Varm én probe om gangen, bytt prober, kontroller frakobling og test med begge WBO-varmere aktive. Mål drift fra varme og støy. Kontroller termoelementoverganger ved J2.
- Verifiser strøm per kontakt og returledning med reell samtidig last, kontaktmotstand og temperatur. Mål GNDA mot MCU-referanse under last. Ingen godkjenning av ETB, effektgrenser eller produksjon.

## Historikk fra P18

# AdaptiveEFI Premium MCU144 • P18 • CAN-skjerm

[Pinout P18](Pinout_P18.csv) · [Hovedkort P18](Hovedkort_P18.csv) · [Skjema for skjerm og service](SERVICE.kicad_sch)

Under utvikling. Eldre pinout, bilder og produksjonsfiler gjelder tidligere revisjoner. Kortet er fortsatt 178 × 139 mm med 1,6 mm tykkelse. J7 og J19 deler USB uten velger. Bruk én USB-vert om gangen.

## J18 • KEFA KF128-2.54-8P • C474926

Sett fra komponentsiden med J7 øverst, fra venstre mot høyre. Første pad har avrundede hjørner. Kontakten er flyttet fra P17. Skruer er tilgjengelige fra toppen. Verifiser kabelinnføring og verktøyplass mot hus og montert skjerm.

| Pinne | Nett | Bruk |
|---|---|---|
| 1 | DISP_12V_FUSED | Uregulert fra J5.30 til skjerm med egen 12 V-inngang |
| 2 | GND | Retur for pinne 1 |
| 3 | 5V_DISPLAY | Egen 5 V-utgang fra U950 |
| 4 | GND | Retur for pinne 3 |
| 5 | CAN1H | CAN 1 høy |
| 6 | CAN1L | CAN 1 lav |
| 7 | CAN2H | CAN 2 høy |
| 8 | CAN2L | CAN 2 lav |

Bruk 1–2 til den beskrevne 5″-varianten med 12 V-regulator eller 3–4 til 7″ med 5 V-inngang. Bekreft spenningsområdet på faktisk skjerm før tilkobling. Begge utgangene er aktive samtidig. Koble aldri 1 og 3 sammen. Velg ett CAN-par til skjermens innebygde transceiver. Bussene deles med J2. Kontroller endeterminering inkludert eventuell terminering på Waveshare-kortet. Hold avgreningen kort og tvinn H/L.

**J5.30 krever tenningsstyrt, separat sikret forsyning med eksternt vern mot polvending og transienter.** Pinne 1 følger inngangen direkte. Det er ikke lagt inn nytt lokalt inngangsvern. Retur går til GND. Ingen kobling til sensorforsyningen eller USB VBUS.

## U950 og verifikasjon

U950 bruker samme LMR14020 som M1, med egen SS34 og 10 µH spole. 68 kΩ og 12 kΩ gir nominelt 5 V ved 0,75 V referanse. 33 kΩ setter frekvensen nær 750 kHz. 100 nF fra BOOT til SW, 10 nF på SS. Egen krets holder skjermlasten utenfor ECU-ens 5 V-regulator. Se [TI datablad](https://www.ti.com/lit/ds/symlink/lmr14020.pdf). Målet er 1,5 A. Dette er ingen verifisert kontinuerlig strømgrense.

- Kontroller komponenttegninger, loddepasta og polaritet på lokale footprint før bestilling. Velg eksakte deler for C952–C955 etter kontroll av effektiv kapasitans ved driftsspenning og temperatur.
- Belast først med elektronisk last. Mål oppstart, rippel, spenningsfall, lastsprang og temperatur i lukket hus. Kontroller deretter med full bakbelysning, aktiv Wi-Fi på ESP32 og reell oppstartsstrøm. Verifiser oppførsel ved startmotorbruk, feil og bortfall av J5.30.
- Kontroller begge CAN-busser og WBO-støy med skjerm av og på. Lokale WBO-baner er lagt om ved J18. Hellen-modulene må kontrolleres også etter utlegging av interne komponenter og kobber.
- KiCad 8-filformat kontrollert med KiCad CLI 10. 1 173 pinnetilkoblinger sammenlignet med eksportert skjema, ingen avvik. Etter fylling gjenstår 26 åpne GND-forbindelser på M1, M6, M11, M12 og M23 som i P17. ERC viser fortsatt U881.5 mot J4.3. Bibliotek- og padstack-advarsler må gjennomgås. Ingen produksjonsfrigivelse.

## Historikk fra P17

# AdaptiveEFI Premium MCU144 • P17 • USB-C og skruterminal

[Pinout P17](Pinout_P17.csv) og [hovedkort P17](Hovedkort_P17.csv) gjaldt P17. Tidligere PDF-er, XML, rapporter og CSV-filer er historiske. Konstruksjonsgjennomgang, ikke produksjonsfrigitt.

- J7 er tilbake som opprinnelig vinklet USB-C (C319148), med R874/R875 og ESD-beskyttelse som i P14. J19 er ekstra KEFA KF128-2.54-5P (C474923) for kablet USB i huset. 2,54 mm deling, Ø1,30 mm hull, 8,8 mm høyde. Skruer fra komponentsiden. Bekreft kabelplass, innføringsside og høyde i huset på prototype.
- Sett fra komponentsiden med J7 øverst er J19 til høyre for J7. Fra venstre er 1 VBUS (USB 5 V), 2 D−, 3 D+, 4 GND, 5 GND. Samme elektriske rekkefølge som 862 J7. Kontroller ledningene med kontinuitetsmåling før tilkobling. Ikke legg 12 V på J19.
- Én USB-enhet. D+/D− og VBUS er parallellkoblet uten portvelger. Bruk bare én ekstern USB-kabel om gangen. Ikke koble to verter eller strømforsyninger sammen. Gjør J7 utilgjengelig fra utsiden ved panelmontasje. En eventuell USB-C-panelkontakt må håndtere CC lokalt. Bruk kort tvunnet datapar og strekkavlastning. Test begge veier separat, inkludert J7 med åpen panelkabel tilkoblet J19. USB-signalintegritet, ESD og mating er ikke fysisk verifisert.
- De 1133 opprinnelige nettildelingene fra P14 er uendret. Fem nye på J19 gir 1138. KiCad 8-format kontrollert med CLI 10.0.8. 26 åpne forbindelser, ERC-feil U881.5/J4.3 og tidligere advarsler gjenstår. J18 er fortsatt en separat åpen oppgave.

## Historikk, erstattet av P17

# AdaptiveEFI Premium MCU144 • P16 • 28.12.2026

J7 er nå kabeltilkobling for ekstern USB som på 862. Bruk [Pinout_P16.csv](Pinout_P16.csv) og [Hovedkort_P16.csv](Hovedkort_P16.csv) til gjennomgang. P14-rapporter, PDF-er og XML er historiske. Ikke produksjonsfrigitt.

- Referanse er Adaptive862-F7-IGN-test, df853429be3f045bee33c71ed1ab3f23807e13c7, uaefi.kicad_pcb J7. Samme hullrekke, 5 × Ø0,85 mm, 2,50 mm deling. Sett fra komponentsiden med USB-kanten opp er pinne 1 til høyre, merket med punkt. 1 VBUS, 2 D−, 3 D+, 4 og 5 GND.
- J7 er for manuell montering. 862-footprintet har SPOX-navn, men tilhørende C474923 er en KF128-2.54-5P skruterminal. Ikke bestill etter denne oppføringen. Kontroller fysisk kontakt, låseretning, kabelkontinuitet, husklaring og strekkavlastning. Ingen Molex-del spesifisert for J7. P15-kravet for separat J18 er fortsatt åpent.
- Kun én USB-port. R874/R875 utgår. For USB-C skal panelet håndtere CC1 og CC2 med hver sin Rd. U880 beskytter D+/D−, to ledige kanaler er lokalt avsluttet uten kabel. D880 og målebro R877 beholdt. Kontroller VBUS og polaritet med R877 åpen før funksjonstest. Ingen benktest eller verifisering av USB-signalintegritet er utført.
- Ved J7 er VBAT, SPI3_CS_EXP og PG_5VP_MCU_CANDIDATE lagt om for hullene. Fire jordsoner fylt på nytt. KiCad 10.0.8, filformat KiCad 8. 1117 skjema/pinne-tilordninger kontrollert mot PCB. De 26 eksisterende åpne forbindelsene og ERC-konflikten U881.5/J4.3 må fortsatt avklares.

## Historisk grunnlag

# AdaptiveEFI Premium MCU144 • P14 • 24.12.2026
 
Kontrollkopi. LCSC for seks VNLD5090TR-E er rettet til C222209. Kun bestillingsdata er endret i CAD. Benkalternativet for sekundært pedalspor er oppdatert i dokumentasjon og kontroll. Se P14_Kontroll.pdf. M6_benkforslag.csv er ikke en bestillingsliste.


Revisjon for konstruksjonsgjennomgang. Ingen frigivelse for produksjon, kjøring eller ETB. Åpne highend_mcu144.kicad_pro. KiCad 8-format, kontrollert med CLI 10.0.8. Elektriske nett og kobber som P13. Alle 1133 referanse/pinne-tilordninger fra skjema er identiske. 277 kontaktposisjoner inkludert USB-skjerm som ett padnummer er kontrollert mellom PCB, skjema og kontaktliste.

## Bestykning og endringer

- Hellen_P14.csv er monteringslisten for modulene. DNP_M6_P14.csv beskriver to utelatelser fra P13, også ved eventuell sammenslåing av BOM og CPL. Bruk M6_R143 for O2S på PA0. Utelat M6_R145 for å isolere CAN-vekking. Utelat M6_R131 for å isolere AUX4 PC5 fra BOOT1 PB2. Behold R128 som nedtrekk på BOOT1. Verifiser modulvariant og oppstart med og uten signal på J5.1 og J5.2. En ferdigkjøpt modul må kontrolleres separat.
- Hovedkort_P14.csv dekker hovedkortkomponenter uten festehull og Hellen-moduler. Ingen ny high-side. Fremtidig high-side må ha egen sikret 12 V-tilførsel med dimensjonerte terminaler, vern, retur, termikk og dokumentert firmwarestøtte. Ingen tilkobling til skjermgrenen.
- WBO1 H− er J2.27 og WBO2 H− er J2.26. Tekstfeil i CONNECTORS er rettet. Aldri bruk J2.17 eller J2.22 som varmerretur. Begge H+ krever eksternt sikret tilførsel. J8/J9 beholdes som 6-pinners SWD.
- J18.1 mates via separat beskyttet og sikret J5.30. 7-tommers skjerm må ha separat omformer. 5 V er ikke tilgjengelig på J18.
- Én MAX31855 på SPI3 med PA15 som CS. R876 og R878 fortsatt DNP. Flere EGT-kanaler utsettes til ekstern CAN-modul med avtalt protokoll og separat validering.

## Statisk firmwarekontroll

EpicEFI master.2026.12.24.MEGA144F7.2338122324. Signatur er funnet i både BIN og INI. Filer hentet fra https://www.epicefi.com/firmware/latest/2026-12-24-epicefi_bundle_MEGA144F7.zip
For ny kontroll, bruk python kontroll/sjekk_ini.py epicefi_MEGA144F7.ini epicefi.bin med stier til filene. Kjør på kopi, siden CSV skrives på nytt. Resultatene viser valgbare parametre. Ingen ECU er flashet og ingen MSQ er laget. Ingen funksjon er benktestet. INI-valg kan fortsatt være begrenset av firmware, hardkodede funksjoner eller andre innstillinger.

- 12 INJ, 12 IGN, 13 LS og 6 ETB-styresignaler har 43 forskjellige pinner som finnes i de undersøkte listene. Feltet gppwm1_pin brukes som eksempel på utgangslisten for alle LS. Det er fire GPPWM-felt, ikke 13 separate GPPWM. Tildel dedikerte funksjoner etter behov og valider samtidighet. Kontroller pulstiming, av-tilstand, felles timere og feilmodus med kunstlast.
- PF3/4/5 har brytervalg. M6 R263–265 = 10 kΩ. Test alle åtte kombinasjoner med +5VP ved lave og høye driftsspenninger og samtidig knock. PF7/PF6 har individuelle knock-valg. Verifiser målesignal og kanalrekkefølge separat. J5.4–6 er reservert. PF9/PF10/PF8 finnes ikke som vanlige ADC-valg.
- Begge CAN-par har pinnevalg. To rusEFI WBO-valg finnes. Test riktig adresse per modul, samtidig logging og bortfall av én sonde. Kontroller terminering med skjerm tilkoblet.
- Standard Hall4/5 brukes kun som langsomme nivåer. VR-kortene og rutene for VR1–4 er DNP. Ikke aktiver fire lokale hjul samtidig før måling. PB14/PE14 deler EXTI14 med Hall3, PB15/PE15 deler EXTI15 med flex, PD6/PA6 deler EXTI6 med Hall-kam. PD5/PD6 krever frigitt UART2. Unngå Hall-veiv PB1 med VR-kam PE1 hvis begge bruker EXTI1. Test pulstellerne med samtidige signaler opp til maksimal frekvens. Se pinout side 16–17 for alternative lenker.
- SD, akselerometer, barometer, RTC, feilovervåkning og CAN-protokoller er ikke kvalifisert av den statiske testen.

## Kritisk kontroll av gasspjeld og pedal

Ikke aktiver ETB på grunnlag av denne revisjonen. Hellen One mega-mcu144 0.7 ark 2, 4, 6, 8, 11 og 16 viser fire analoge svitsjer med felles PF2 og nedtrekk R142. Lavt nivå velger B0. Kontroller med oscilloskop hvordan PF2 faktisk drives ved oppstart og drift. Ingen separat B1-kanal er funnet i den ordinære ADC-listen. PA4, PA3, PC3 og PC2 brukes parvis. Ikke tilordne samme ADC som begge sikkerhetsspor.

| Primær ved B0 | Delt B1, ikke frigitt | MCU |
|---|---|---|
| J3.1 TPS1 | J3.2 TPS2 | PA4 |
| J3.3 PPS1 | J3.4 PPS2 | PA3 |
| J3.5 IAT | J3.23 AT1 | PC3 |
| J3.6 CLT | J3.24 AT2 | PC2 |

Benkforslag for ett spjeld og én pedal med to spor hver, kun med spenningssimulator og frakoblet spjeldmotor. Dersom PF2 ligger stabilt lavt og signaltilpasningen er kontrollert, undersøk J3.8 AUX1/PB0 som tps1_2AdcChannel og J3.25 AUX2/PC4 som throttlePedalPositionSecondAdcChannel. Begge er valgbare. Disse inngangene blir da opptatt. Dette endrer ikke standard pinout. Verifiser buffer, deling, spenningsgrenser, brudd, kortslutning, uavhengighet, plausibilitet og separat sikkerhetsutkobling før lasttest. To komplette spjeld med redundans er ikke avklart.

## BT1

Q&J CR1220-2, C70381. STEP fra https://github.com/rusefi/kicad6-libraries/blob/master/3d/CR1220-2.stp. Modellen er lagt i lokalt footprint og på PCB. P14_BT1.png viser prøveplassering med BT1 synlig. Normal variant har BT1, R911 og D911 DNP. Mål i mm, nominelle 3D-avstander uten toleranser. H1 er modellert med Ø10,6 mm sylinder og J2 med prosjektets forenklede modell.

| Mål | mm |
|---|---:|
| Senter X / Y fra øvre venstre hjørne | 22,70 / 7,85 |
| Høyde over kortet uten egen cellemodell | 4,00 |
| Styretapper ned i kortet | 0,70 |
| Øvre kortkant | 0,418 |
| R106 | 0,380 |
| R108 | 0,750 |
| F101 | 1,131 |
| H1 anleggsflate | 1,170 |
| J2 modell | 2,780 |

Ingen nominell kollisjon i disse målene. Kontroller kantstøtte i hus, montasjeverktøy, plugg, batteribytte og toleranser fysisk. Den forenklede J2-modellen er ikke en leverandørgaranti. Kontroller polaritet, feilstrøm inn i primærcellen, sperrestrøm og RTC-spenningsmargin før eventuell bestykning.

## Åpne kontrollpunkter

DRC 26 åpne GND-punkter, 106 padstakkadvarsler og avvik på M7. Ingen skjemaavvik. ERC U881.5 mot J4.3. Geometrimodellen med modulkobber viser ingen delte nett blant 276, men GND/GNDA/WBO1_SEL1 og WBO2_3V3/WBO2_SEL2 må kontrolleres i samlet CAM. Ikke bestill fra hovedkortet alene. Historikk er eldre vurderinger. P14 har forrang.

### P19B – kontroll mot TE-tegningene

**P19A er trukket tilbake.** Den brukte utgått A7-tegning. B1 erstatter A7.
P19B bruker originalt P19-kobber, borebilde og BOM. Kontrollen leser de eksporterte
borefilene og sjekker 171 pinnehull og 20 mekaniske hull ved J1–J5.

- J4 [TE 776231-1](https://www.te.com/en/product-776231-1.html), ENG_CD_776231_B1 ark 2. Ferdig Ø1,75 ±0,10 mm etter metallisering.
- J1/J2/J3/J5 [TE 2-6447232-3](https://www.te.com/en/product-2-6447232-3.html), JPN_CD_1376880_A. Ferdig Ø1,30 +0,20/−0 mm. Avklar ensidig toleranse med fabrikken. Begge kodehullene er beholdt.
- Fire kobberlag. Ingen pastafiler i Gerberpakken. Bruk JLC-filene under til monteringskontroll.

### P19B – bestillingskontroll

Kjør `bash produksjon/run.sh out ../_hellen` fra denne mappen med kildene i workflowen og ny utmappe.
Last opp kun `AdaptiveEFI_P19B_Gerber.zip` for blankkort, 178 × 139 mm, 4 lag, 1,6 mm.
Ved dobbeltsidig montering brukes `AdaptiveEFI_P19B_R4_JLC_BOM.csv` og `AdaptiveEFI_P19B_R4_JLC_CPL.csv`.
Den eldre P19_BOM er en samlet referanseliste, inkludert manuelle deler.
CPL har origo nede til venstre, X mot høyre, Y opp og begge sider sett fra toppen.
Hellen-deler har modulens JLC-vinkel pluss modulrotasjon. Hovedkortet bruker KiCad-posisjoner og egne korreksjoner.

- 718 deler. 360 topp, 358 bunn. R4 bruker SN74LVC2G17DBVR C10429 på U801/U802 for prototypen uten Q1-kvalifisering. Behold Q1 i konstruksjonsunderlaget.
- 9 kontakter til håndmontering, se Review.csv. M6_J100 Molex microSD utelatt. Spor og footprint beholdt.
- Mask_check.csv angir test pr. plassering. Symmetriske åpninger avslører ikke 180° feil.
  Se på pinne 1, katoder og LED i JLCs visning, særlig J7, U701, U880, D880, U881, U950, D950 og modulene.
- M11/M12 bruker Q600 C155605. Q601 er en alternativ hullmontert transistor og skal ikke monteres samtidig.
- Referanse for delenumrene fra 862 i produksjon/prototype.py er 862 F7 R6 ved df853429. M6_U108/U109 bruker C50714 (DCK), som ikke passer U801/U802 (DBV).
- Prototypens M6_U107 er LPS22HHTR C2827824 etter Hellen One global-replace.csv. Firmwarestøtte er oppgitt av eier. Kontroller WHO_AM_I 0xB3 og trykk mot kjent referanse på benk. Bruk R4-listen ved bestykning. Referanse-BOM gjengir fortsatt originalmodulen med HB.
- Kontroller WBO-transistorer, MAP-port og mekanisk klaring før montering.
  Ingen bestilling, komponentreservasjon eller verifisering av lagerstatus inngår.

### P19B R4 – bestykningsendring etter JLC-kontroll

CPL og Gerber er uendret. Fire plasseringer får nye bestillingsnumre fra 862 F7 R6.

| Ref | Del | Kode | Antall for fem kort |
|---|---|---|---:|
| L950, M1_L421 | MWSA0503S-100MT | C408412 | 10 |
| M1_U411 | TLS115D0EJ | C3747428 | 5 |
| M1_D415 | BAS116WS | C53403634 | 5 |

Kontroller lager ved opplasting. Bruk D0 med PG på pinne 4. 862-teksten B0 er i konflikt med bestillingsnummeret.
Kontroller katodestripen på D415 mot pad 1. Den opprinnelige modullisten er uendret.
