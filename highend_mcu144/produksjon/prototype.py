"""P19B assembly variant R3. The KiCad engineering BOM retains the original Q1 selection."""

# Shared parts checked against Adaptive862_F7_IGN_JLCPCB_BOM_R6.csv at df853429.
# Preserve the 144-pin MCU, power tracking IC and independent PCB footprint choices.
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
