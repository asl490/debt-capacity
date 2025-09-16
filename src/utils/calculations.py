import decimal

def calculate_monthly_payment(amount, annual_rate, term_months):
    """
    Calcula la cuota mensual de un préstamo usando la fórmula de amortización.

    Args:
        amount (Decimal): El monto del préstamo.
        annual_rate (Decimal): La tasa de interés anual.
        term_months (int): El plazo en meses.

    Returns:
        Decimal: La cuota mensual calculada.
    """
    if term_months <= 0:
        return amount # O lanzar un error, dependiendo de la lógica de negocio

    monthly_rate = annual_rate / decimal.Decimal('12.0')

    if monthly_rate == 0:
        return amount / decimal.Decimal(term_months)

    # Fórmula de cuota mensual
    # P * [i * (1 + i)^n] / [(1 + i)^n – 1]
    numerator = monthly_rate * (1 + monthly_rate) ** term_months
    denominator = (1 + monthly_rate) ** term_months - 1
    
    if denominator == 0:
        # Esto podría pasar con valores extremos, aunque es raro.
        return amount / decimal.Decimal(term_months)

    monthly_payment = amount * (numerator / denominator)
    return monthly_payment
