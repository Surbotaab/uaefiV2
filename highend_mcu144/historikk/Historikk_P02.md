# AdaptiveEFI Premium MCU144 · P02 · 23.12.2026

Åpne highend_mcu144.kicad_pro. Plassering_P02.svg viser oversiden med forenklede omriss. Plasseringene i plassering.csv er i mm fra øvre venstre hjørne, Y nedover. J1-J5.csv er hentet fra nettlisten og er foreløpig. Ingen produksjonsfiler.

Grunnlaget for skjema og biblioteker kommer fra Surbotaab/uaefiV2, grenen AdaptiveEFI-HighEnd-MCU144, commit 834ead9bbf1575960659c858237ad0ca39003859. README.md beskriver situasjonen før P02. GitHub er uendret. Bruk standardbibliotekene i KiCad i tillegg til de lokale bibliotekene. Eksterne STEP-modeller er ikke inkludert.

## Nytt i P02

Første plasseringsstudie på 190 × 148 mm, 1,6 mm, fire kobberlag. J2 til venstre for tenning og WBO, J1 og J4 til høyre for dyser, lavside, strøm og gasspjeld. J3 og J5 nederst for sensorer. USB-C øverst ved N2/N3. Dette krever kabelplass på flere sider. Kortmål, panelplassering, kontaktkoding, slange til MAP, monteringshull og kjøling må avklares før ruting. M1, M6, M7, M11–12 og M21–24 er modulavtrykk. Intern komponentplassering og kobber i Hellen-modulene må integreres og kontrolleres separat.

Alle 249 referanser er plassert, inkludert 28 DNP. Alle 1 063 kombinasjoner av referanse og pinne med nett samsvarer med skjemaet. Ingen avvik ved skjemasammenligning i KiCad CLI 10.0.8. Skjemaversjon 20231120 og PCB-versjon 20240108 er beregnet på KiCad 8. Standardavtrykk er hentet fra installert bibliotek og tilpasset eldre syntaks. Åpning i KiCad 8 er ikke testet. Referansetekstene ligger på F.Fab. Silketrykket er uferdig.

## Åpne kontroller

- ERC.rpt viser fem strømfeil på +5V, GND, +5VA, +3.3VA og +3.3V. Kontroller modulenes forsyningsretning, strømkapasitet og USB-drift før endring av pinnetyper.
- full.rpt viser 499 urutede forbindelser. Ingen spor, viaer eller kobberplan er lagt. De 16 øvrige feilene ligger innenfor avtrykkene. J7 har fire avstander fra hull til kobber på 0,1651–0,2005 mm mot 0,25 mm. M23/M24 har åtte avstander på 0,197 mm mot 0,20 mm. M7 har fire boringer på 0,299999 mm mot 0,30 mm. Sjekk USB-tegning, Hellen-originaler og produsentkrav før endring.
- 289 advarsler gjelder 199 padstakker, 88 silketrykkavvik og to bibliotekavvik (M7 og J4). Sammenlign avtrykk med kilde før bibliotekoppdatering. Ingen regler er lempet for å skjule avvik.
- Prioriter forsyning og retur ved J4, vern ved feilpoling og transienter, 12 V feil på IGN, separat ETB-utkobling og trygg tilstand ved kun USB. LSU H+ kommer fra sikret eksternt relé. J2.17 og J2.22 er H−.
- Se firmware-compatibility.md og pin-allocation-full.csv. Ingen dedikert EpicEFI-binær er bygget. Standard er CAN2 og langsomme Hall4/5, UART2 og intern EGT1. SPI2 erstatter CAN2 og Hall4/5. Hall6/7 erstatter UART2. PD8 kan velges til PG eller CS2. Seks ADC3-reserver er ikke kvalifisert som generelle analoge innganger. Verifiser timerdeling for begge ETB og LS1/LS6, EXTI for valgt triggerkombinasjon, ADC-multipleksing og begge WBO-adressene før fast pinning.

P02 endrer bare MAP-kretsens utforming. U701 er NXP MPXHZ6400AC6T1 (C511770), kun SMD. C701 er flyttet inntil pinne 2 og 3. Tegningsgrunnlag https://www.nxp.com/docs/en/data-sheet/MPXHZ6400A.pdf side 1 og 5. J1–J5 er uendret.
