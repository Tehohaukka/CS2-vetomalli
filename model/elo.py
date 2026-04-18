"""
Yksinkertainen Elo-luokitusmalli CS2-otteluihin.

Voittotodennäköisyys:
    P(A voittaa) = 1 / (1 + 10^((elo_B - elo_A) / 400))

Elo-päivitys ottelun jälkeen:
    new_elo_A = elo_A + K * (tulos - P(A voittaa))
    tulos: 1 = voitto, 0 = tappio

Bo-formaatti (Bo1/Bo3/Bo5) vaikuttaa K-kertoimeen:
    Bo1: K * 1.0
    Bo3: K * 1.5
    Bo5: K * 2.0
"""

from config import ELO_K, ELO_DEFAULT

_BO_MULTIPLIER = {1: 1.0, 3: 1.5, 5: 2.0}


def win_probability(elo_a: float, elo_b: float) -> float:
    """Palauttaa joukkueen A voittotodennäköisyyden."""
    return 1.0 / (1.0 + 10 ** ((elo_b - elo_a) / 400))


def update_elo(elo_a: float, elo_b: float, score_a: int, score_b: int,
               best_of: int = 3, k: float = ELO_K) -> tuple[float, float]:
    """
    Päivittää Elo-pisteet ottelutuloksen perusteella.
    score_a / score_b: karttavoitot (esim. 2-1 Bo3-pelissä).
    Palauttaa (uusi_elo_a, uusi_elo_b).
    """
    total = score_a + score_b
    if total == 0:
        return elo_a, elo_b

    result_a = score_a / total
    p_a = win_probability(elo_a, elo_b)

    km = k * _BO_MULTIPLIER.get(best_of, 1.0)
    new_a = elo_a + km * (result_a - p_a)
    new_b = elo_b + km * ((1 - result_a) - (1 - p_a))
    return round(new_a, 1), round(new_b, 1)


def odds_from_elo(elo_a: float, elo_b: float) -> tuple[float, float]:
    """Palauttaa fair-kertoimet (ei vigiä) molemmille joukkueille."""
    p = win_probability(elo_a, elo_b)
    return round(1 / p, 3), round(1 / (1 - p), 3)
