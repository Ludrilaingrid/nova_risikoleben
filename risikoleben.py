from math import isfinite
from numbers import Integral


from src.data_loader import load_mortality_table

def pruefe_vertragsparameter(
        x: int,
        n: int,
        sterbetafel: dict[int, float]
) -> None:
    """Prüft Alter, Dauer und verfügbaren Altersbereich."""
    if isinstance(x, bool) or not isinstance(x, Integral):
        raise TypeError("Das Alter muss ganzzahlig sein.")

    if isinstance(n, bool) or not isinstance(n, Integral):
        raise TypeError("Die Dauer muss ganzzahlig sein.")

    if x < 0:
        raise ValueError("Das Alter darf nicht negativ sein.")

    if n < 0:
        raise ValueError("Die Dauer darf nicht negativ sein.")

    if x not in sterbetafel:
        raise ValueError(
            f"Eintrittsalter {x} fehlt in der Sterbetafel."
        )

    for alter in range(x, x + n):
        if alter not in sterbetafel:
            raise ValueError(
                f"Alter {alter} fehlt in der Sterbetafel."
            )

def diskontfaktor(i):
    if not isfinite(i) or i<=-1:
        raise ValueError('i ist außerhalb des gültigen Bereichs')

    v = 1.0/(1.0+i)
    return v

def ueberlebenswahrscheinlichkeit(x: int, n: int, sterbetafel: dict[int, float]) -> float:
    pruefe_vertragsparameter(x, n, sterbetafel)

    p = 1.0

    for alter in range(x, x+n):
        qx = sterbetafel[alter]

        p *= 1.0 - qx

    return p

def formel_barwertfaktorenanteil(
        k: int,
        v: float,
        p: float,
        qx: float)-> tuple[float, float]:
    """Berechnet die Barwertfaktoranteile eines Jahres."""

    #leistungsbarwertfaktor_anteil
    A_k = v ** (k + 1) * p * qx

    #rentenbarwertfaktor_anteil
    a_k= v ** k * p

    return A_k, a_k


def berechne_barwertfaktoren(
        n: int,
        x: int,
        i: float,
        sterbetafel: dict[int, float])-> tuple[float, float]:
    """
        Berechnet den Leistungsbarwertfaktor und
        den vorschüssigen Rentenbarwertfaktor.
    """
    pruefe_vertragsparameter(x, n, sterbetafel)
    v = diskontfaktor(i)

    #Berechnet den Leistungsbarwertfaktor und rentenbarwertfaktor.
    leistungsbarwertfaktor = 0.0
    rentenbarwertfaktor = 0.0
    p = 1.0
    for k in range(n):
        alter = x + k
        qx = sterbetafel[alter]
        A_k, a_k= formel_barwertfaktorenanteil(k, v, p, qx)
        leistungsbarwertfaktor += A_k
        rentenbarwertfaktor += a_k
        # Überlebenswahrscheinlichkeit für das nächste Jahr
        p *= 1.0 - qx

    return leistungsbarwertfaktor, rentenbarwertfaktor


def nettoeinmalbeitrag(
        leistungsbarwertfaktor: float,
        versicherungssumme: float )-> float:
    """Berechnet den Nettoeinmalbeitrag."""

    if not isfinite(versicherungssumme) or versicherungssumme <= 0:
        raise ValueError(
            "Die Versicherungssumme muss positiv sein."
        )
    if not isfinite(leistungsbarwertfaktor) or leistungsbarwertfaktor < 0:
        raise ValueError("Ungültiger Leistungsbarwert.")

    return versicherungssumme*leistungsbarwertfaktor

def nettobeitrag(
        neb: float,
        rentenbarwertfaktor: float)-> float:
    """Berechnet den jährlichen Nettobeitrag."""

    if not isfinite(neb) or neb < 0:
        raise ValueError("Ungültiger Nettoeinmalbeitrag.")
    if not isfinite(rentenbarwertfaktor) or rentenbarwertfaktor <= 0:
        raise ValueError("Ungültiger Rentenbarwertfaktor.")

    return neb/rentenbarwertfaktor

def bruttobeitrag(
        neb: float,
        rentenbarwertfaktor: float,
        n: int,
        alpha_faktor: float,
        beta_faktor: float,
        gamma_faktor: float,
        versicherungssumme: float,
)-> float:
    """Berechnet den jährlichen Bruttobeitrag."""

    if not isinstance(n, Integral) or n <= 0:
        raise ValueError("Ungültige Versicherungsdauer.")

    if not isfinite(neb) or neb < 0:
        raise ValueError("Ungültiger Nettoeinmalbeitrag.")

    if not isfinite(rentenbarwertfaktor) or rentenbarwertfaktor <= 0:
        raise ValueError("Ungültiger Rentenbarwertfaktor.")

    if not isfinite(versicherungssumme) or versicherungssumme <= 0:
        raise ValueError("Ungültige Versicherungssumme.")

    for faktor in (
            alpha_faktor,
            beta_faktor,
            gamma_faktor
    ):
        if not isfinite(faktor) or not faktor >= 0:
            raise ValueError("Ungültiger Kostenfaktor.")

    zaehler = (
            neb
            + gamma_faktor
            * versicherungssumme
            * rentenbarwertfaktor
    )

    nenner = (
            rentenbarwertfaktor
            - alpha_faktor * n
            - beta_faktor * rentenbarwertfaktor
    )

    if nenner <= 0:
        raise ValueError(
            "Keine zulässige Bruttobeitragsberechnung möglich."
        )

    return zaehler / nenner

def berechne_barwert_anteil(
        k: int,
        v: float,
        p: float,
        qx: float,
        versicherungssumme: float,
        nettobeitrag: float,)-> tuple[float, float]:
    leistungsbarwertfaktor_anteil, rentenbarwertfaktor_anteil = formel_barwertfaktorenanteil(k, v, p, qx)
    barwert_leistung_anteil = versicherungssumme*leistungsbarwertfaktor_anteil
    barwert_beitrag_anteil = nettobeitrag*rentenbarwertfaktor_anteil

    return barwert_leistung_anteil, barwert_beitrag_anteil


def berechne_zukunftige_barwert(
        x: int,
        k: int,
        v: float,
        n: int,
        versicherungssumme: float,
        nettobeitrag: float,
        sterbetafel: dict[int, float],
        )-> float:
    "Zukünftiger Barwert zum Zeitpunkt k."
    barwert_zukunft = 0.0
    p = ueberlebenswahrscheinlichkeit(x, k, sterbetafel)

    for j in range(k,n):
        qx = sterbetafel[x+j]
        barwert_leistung_anteil, barwert_beitrag_anteil = berechne_barwert_anteil(j, v, p, qx, versicherungssumme, nettobeitrag)
        barwert_zukunft += (barwert_leistung_anteil - barwert_beitrag_anteil)
        # Überlebenswahrscheinlichkeit für das nächste Jahr
        p *= 1.0 - qx

    return barwert_zukunft

def berechne_reserve(
        x: int,
        k: int,
        v: float,
        n: int,
        versicherungssumme: float,
        nettobeitrag: float,
        sterbetafel: dict[int, float],
    )-> float:
    "Reserve zum Zeitpunkt k"

    barwert_zukunft = berechne_zukunftige_barwert(x, k, v, n, versicherungssumme, nettobeitrag, sterbetafel)
    p = ueberlebenswahrscheinlichkeit(x, k, sterbetafel)
    nenner = (v**k * p)
    k_V = barwert_zukunft/nenner

    return k_V




if __name__ == "__main__":

    sterbetafel = load_mortality_table(
        geschlecht="männlich",
        rechnungsordnung=1
    )

    x = 40
    n = 10
    i = 0.01
    vs = 100_000

    alpha = 0.025
    beta = 0.03
    gamma = 0.0003

    A, a = berechne_barwertfaktoren(
        n, x, i, sterbetafel
    )

    neb = nettoeinmalbeitrag(A, vs)

    netto = nettobeitrag(neb, a)

    brutto = bruttobeitrag(
        neb, a, n, alpha, beta, gamma, vs
    )
    v = diskontfaktor(i)

    reserven = []
    for k in range(n+1):
        reserve_k = berechne_reserve(x,k,v,n,vs,netto,sterbetafel)
        print(f"Reserve im Jahr {k:2d}: {reserve_k:.2f} EUR")
        reserven.append(reserve_k)

    print(f"Leistungsbarwertfaktor: {A:.8f}")
    print(f"Rentenbarwertfaktor: {a:.8f}")
    print(f"Nettoeinmalbeitrag: {neb:.2f} EUR")
    print(f"Jährlicher Nettobeitrag: {netto:.2f} EUR")
    print(f"Jährlicher Bruttobeitrag: {brutto:.2f} EUR")

    assert round(neb, 2) == 2158.07
    assert round(netto, 2) == 227.43
    assert round(brutto, 2) == 272.80
    erwartete_reserven = [
        0.00, 99.73, 186.00, 255.68, 305.20,
        330.45, 327.83, 294.70, 229.74, 131.98,
        0.00
    ]

    assert len(reserven) == len(erwartete_reserven)

    for k in range(n + 1):
        assert round(reserven[k], 2) == erwartete_reserven[k], (
            f"Fehler im Jahr {k}: "
            f"Erwartet: {erwartete_reserven[k]:.2f}, "
            f"Berechnet: {reserven[k]:.2f}"
        )