# Agregamos la ruta de 'src' para que pytest pueda encontrar los módulos
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../src')))

import decimal
import pytest
from src.domain.use_cases import calculate_debt_capacity


@pytest.fixture
def sample_loan_request():
    """Fixture de pytest para una solicitud de préstamo base."""
    return {
        'id': 'test-request-123',
        'amount': '5000',
        'termMonths': 24,
        'annualInterestRate': '0.10', # 10% anual
        'email': 'test@example.com',
        'startDate': '2025-10-01'
    }

def test_loan_should_be_approved(sample_loan_request):
    """
    Verifica el escenario donde un préstamo debe ser APROBADO.
    - Salario alto, sin deudas previas.
    """
    # Datos de entrada
    base_salary = decimal.Decimal('10000')
    active_loans = []

    # Ejecutar el caso de uso
    result = calculate_debt_capacity.execute(sample_loan_request, active_loans, base_salary)

    # Verificaciones (Asserts)
    assert result['status'] == "APPROVED"
    assert result['monthlyPayment'] == pytest.approx(230.72, abs=0.01)
    assert result['availableCapacity'] > 0

def test_loan_should_be_rejected(sample_loan_request):
    """
    Verifica el escenario donde un préstamo debe ser RECHAZADO.
    - Salario bajo, capacidad de pago insuficiente.
    """
    # Datos de entrada
    base_salary = decimal.Decimal('600') # Capacidad máxima: 600 * 0.35 = 210
    active_loans = []

    # Ejecutar el caso de uso
    result = calculate_debt_capacity.execute(sample_loan_request, active_loans, base_salary)

    # Verificaciones
    assert result['status'] == "REJECTED"
    # La cuota (230.72) es mayor que la capacidad disponible (210)

def test_loan_should_go_to_manual_review(sample_loan_request):
    """
    Verifica el escenario para REVISIÓN MANUAL.
    - El monto solicitado es > 5 veces el salario base, aunque haya capacidad.
    """
    # Datos de entrada
    base_salary = decimal.Decimal('900') # 5 * 900 = 4500. El préstamo es de 5000.
    active_loans = []

    # Ejecutar el caso de uso
    result = calculate_debt_capacity.execute(sample_loan_request, active_loans, base_salary)

    # Verificaciones
    assert result['status'] == "MANUAL_REVIEW"

def test_loan_with_existing_debt(sample_loan_request):
    """
    Verifica el cálculo de capacidad cuando ya existen deudas.
    """
    # Datos de entrada
    base_salary = decimal.Decimal('3000') # Capacidad máxima: 3000 * 0.35 = 1050
    active_loans = [
        {
            'amount': '10000',
            'termMonths': 36,
            'annualInterestRate': '0.12'
        } # Cuota aprox: 332.14
    ]

    # Ejecutar el caso de uso
    result = calculate_debt_capacity.execute(sample_loan_request, active_loans, base_salary)

    # Verificaciones
    # Capacidad disponible: 1050 - 332.14 = 717.86
    # Cuota nueva: 230.72
    # Como 230.72 < 717.86, debe ser aprobado.
    assert result['status'] == "APPROVED"
    assert result['availableCapacity'] == pytest.approx(717.86, abs=0.01)
