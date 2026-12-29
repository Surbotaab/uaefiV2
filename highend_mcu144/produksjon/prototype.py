"""P19B assembly variant R4. The KiCad engineering BOM retains the original Q1 selection."""

# Shared parts checked against Adaptive862_F7_IGN_JLCPCB_BOM_R6.csv at df853429.
# Preserve the 144-pin MCU, power-good output and independent PCB footprint choices.
reference_862 = {
    "C80500": ("SN74LVC2G17DCKR", "C50714"),
    "C36828": ("NLCV32T-2R2M-EF", "C250227"),
    "C72038": ("BL-HJC36G-AV-TRB", "C165983"),
    "C72041": ("HL-PST-1608H203BC", "C497940"),
    "C72043": ("XL-1608UGC-04", "C965804"),
    "C1585": ("33n", "C106862"),
    "C26404": ("3.3n", "C107028"),
    "C143633": ("MAX9924UAUB+T", "C5145181"),
    "C209741": ("nSMD050-24V", "C70076"),
}


def select_part(r, v, f, p):
    # 862 F7 R6 order codes. C3747428 is D0 (PG on pin 4), despite the
    # conflicting B0 comment in that BOM. Limit substitutions to these refs.
    if r in ("M1_L421", "L950"):
        assert p == "C139506" and f in ("MWSA0503", "DASH_MWSA0503")
        return "MWSA0503S-100MT", f, "C408412"
    if r == "M1_U411":
        assert p == "C540242" and f == "PG-DSO-8 EP"
        return "TLS115D0EJ", f, "C3747428"
    if r == "M1_D415":
        assert p == "C968040" and f == "SOD-323"
        return "BAS116WS", f, "C53403634"
    # Hellen One global-replace.csv. User confirms HH firmware support.
    if r == "M6_U107":
        assert (v, f, p) == ("LPS22HBTR", "HLGA-10L", "C94049")
        return "LPS22HHTR", f, "C2827824"
    if r in ("U801", "U802"):
        assert v == "SN74LVC2G17QDBVRQ1" and f == "SOT-23-6"
        return "SN74LVC2G17DBVR", f, "C10429"
    if p in reference_862:
        if p == "C80500":
            assert r in ("M6_U108", "M6_U109") and f == "SOT-363"
        v, p = reference_862[p]
    return v, f, p
