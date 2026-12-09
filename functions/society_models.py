"""Society, administration, and demographic formulas."""

from __future__ import annotations

from functions.inbuilt import interpolate, sigmoid, tanh
from functions.time_models import TURN_SCALE


def cultural_coefficient(
    cultural_level: int,
    egocentrism_development: float,
) -> float:
    return max(
        0.0,
        0.025 * cultural_level - 0.105 + egocentrism_development / 100,
    )


def contentment_coefficients(contentment: int) -> tuple[float, float]:
    return 0.004 * contentment + 0.754, 0.005 * contentment + 0.528


def success_chance(
    knowledge_level: float,
    education_level: float,
    erudition_will: float,
) -> float:
    erudition_factor = min(max(float(erudition_will), 0.0), 100.0) / 100
    base = (knowledge_level + education_level) / 2
    return min(100.0, max(0.0, base * (0.9 + 0.1 * erudition_factor)))


def society_decline(
    contentment: int,
    government_trust: float,
    many_children_traditions: int,
    sexual_asceticism: float,
    egocentrism_development: float,
    education_level: float,
    erudition_will: int,
    cultural_level: int,
    violence_tendency: float,
    unemployment_rate: float,
    grace_of_the_highest: int,
    commitment_to_cause: int,
    departure_from_truths: int,
) -> float:
    positive = (
        contentment * 0.05
        + government_trust * 0.15
        + many_children_traditions * 0.05
        + sexual_asceticism * 0.25
        + education_level * 0.05
        + erudition_will * 0.075
        + cultural_level * 0.05
        + grace_of_the_highest * 0.7
        + commitment_to_cause * 0.15
    )
    negative = (
        violence_tendency * 0.5
        + egocentrism_development * 0.3
        + unemployment_rate * 0.3
        + departure_from_truths * 1.1
    )
    return round(min(max(0.0, negative - positive), 100), 2)


def stability_coefficient(
    poor_level: float,
    jobless_level: float,
    med_waste: float,
    population: int,
) -> float:
    if population <= 0:
        raise ValueError("Численность населения должна быть положительной")

    med_waste_per_million = max(0.0, med_waste) / population * 1_000_000
    base = interpolate(
        med_waste_per_million,
        (
            (0, 0.25),
            (2, 0.36),
            (5, 0.52),
            (8, 0.65),
            (10, 0.72),
            (15, 0.80),
            (20, 0.85),
            (30, 0.91),
            (45, 0.96),
            (70, 1.03),
            (80, 1.10),
        ),
    )

    social_stress = (
        0.55 * max(0.0, jobless_level) + 0.45 * max(0.0, poor_level) / 1.3
    )
    penalty = interpolate(
        social_stress,
        (
            (0, 0.00),
            (3, 0.00),
            (6, 0.025),
            (10, 0.06),
            (13, 0.09),
            (20, 0.17),
            (35, 0.30),
            (55, 0.45),
            (100, 0.65),
        ),
    )

    return round(base * (1.0 - penalty), 3)


def agriculture_income_factor(food_security: float) -> float:
    if food_security <= 100:
        return 0.45 + 0.55 * (food_security / 100) ** 2
    if food_security <= 150:
        return 1 + 0.15 * ((food_security - 100) / 50) ** 2
    return 1.15


def social_decline_income_factor(social_decline: float) -> float:
    return 1 - social_decline / 100


def panic_income_factor(panic_level: float) -> float:
    return 1 - panic_level / 100


def food_diversity_income_factor(food_diversity: float) -> float:
    """Bounded demographic effect of the 0..100 diversity index.

    The previous Gaussian expression returned exactly zero at diversity 0,
    rewarded negative values, and was hard to reason about. The replacement
    keeps the effect modest and monotonic: 0 gives a 10% penalty, 50 is close
    to equilibrium, and 100 gives a 12% bonus.
    """
    normalized = min(max(float(food_diversity), 0.0), 100.0) / 100
    return 0.9 + 0.22 * normalized


def natural_fertility_factor(natural_fertility: float) -> float:
    """Scale population growth by the explicit 0..250 fertility value."""
    return min(max(float(natural_fertility), 0.0), 250.0) / 100.0


def racial_diversity_fertility_factor(influence: float) -> float:
    """Apply ±0.1% growth for every VRRF point in the -1000..1000 range."""
    bounded = min(max(float(influence), -1000.0), 1000.0)
    return 1.0 + bounded / 1000.0


def population_decrement_factor(
    decrement_coefficient: int,
    reference_scale: float = TURN_SCALE,
) -> float:
    """Compound the historical six-month survival factor for one turn."""
    reference_survival = max(0.0, 1 - 0.01 * decrement_coefficient)
    return reference_survival ** max(float(reference_scale), 0.0)


def expected_state_apparatus_size(
    population_count: int,
    apparatus_wastes: float,
) -> int:
    population_millions = population_count // 1_000_000
    expected_value = apparatus_wastes * population_millions / 100
    return round(sigmoid(expected_value * 1000 // 13) * 100)


def knowledge_level(population_count: int, knowledge_wastes: float) -> float:
    if population_count <= 0:
        return 0.0
    expected_wastes = population_count / 28000
    constant = knowledge_wastes / population_count * 1e4
    scale = 1e6 if population_count > 1e6 else 1e5
    minimum = round(knowledge_wastes / population_count * scale)
    if expected_wastes >= knowledge_wastes:
        return tanh(constant) * 120 + minimum
    return sigmoid(constant) * 100 + minimum


def integrity_of_faith_factor(integrity_of_faith: int) -> float:
    return 1 + integrity_of_faith / 5000


def corruption_factor(corruption_level: int) -> float:
    return -0.131 * corruption_level + 1.077
