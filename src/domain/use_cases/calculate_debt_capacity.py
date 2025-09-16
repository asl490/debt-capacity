import decimal
from datetime import datetime, timedelta
from utils import calculations
from domain.model.loan import Loan, LoanRequest # Import domain objects

def execute(loan_request_data, active_loans_data, base_salary):
    """
    Orquesta la lógica de negocio para el caso de uso de cálculo de capacidad de deuda.
    """
    # Mapeo de datos de entrada a objetos de dominio
    loan_req = LoanRequest(
        id=loan_request_data['id'],
        amount=decimal.Decimal(str(loan_request_data['amount'])),
        annual_interest_rate=decimal.Decimal(str(loan_request_data['annualInterestRate'])),
        term_months=int(loan_request_data['termMonths']),
        email=loan_request_data.get('email'),
        start_date=loan_request_data.get('startDate')
    )
    active_loans = [
        Loan(
            amount=decimal.Decimal(str(loan['amount'])),
            annual_interest_rate=decimal.Decimal(str(loan['annualInterestRate'])),
            term_months=int(loan['termMonths'])
        )
        for loan in active_loans_data
    ]

    # 1. Calcular capacidad de pago máxima y deuda actual
    max_capacity = base_salary * decimal.Decimal('0.35')
    current_debt = _calculate_current_debt(active_loans)
    available_capacity = max_capacity - current_debt

    # 2. Calcular la cuota del nuevo préstamo
    new_loan_payment = calculations.calculate_monthly_payment(
        amount=loan_req.amount,
        annual_rate=loan_req.annual_interest_rate,
        term_months=loan_req.term_months
    )

    # 3. Determinar el estado del préstamo
    status = _determine_loan_status(new_loan_payment, available_capacity, loan_req.amount, base_salary)

    # 4. Generar plan de pagos
    payment_schedule = _generate_payment_schedule(
        loan_req.amount,
        new_loan_payment,
        loan_req.annual_interest_rate,
        loan_req.term_months,
        loan_req.start_date
    )

    # 5. Construir la respuesta
    return {
        "requestId": loan_req.id,
        "status": status,
        "monthlyPayment": float(round(new_loan_payment, 2)),
        "availableCapacity": float(round(available_capacity, 2)),
        "totalRequestedAmount": float(round(loan_req.amount, 2)),
        "termMonths": loan_req.term_months,
        "email": loan_req.email,
        "paymentSchedule": payment_schedule
    }

def _calculate_current_debt(active_loans: list[Loan]):
    """Calcula la suma de las cuotas mensuales de los préstamos activos."""
    current_debt = decimal.Decimal('0.00')
    for loan in active_loans:
        monthly_payment = calculations.calculate_monthly_payment(
            amount=loan.amount,
            annual_rate=loan.annual_interest_rate,
            term_months=loan.term_months
        )
        current_debt += monthly_payment
    return current_debt

def _determine_loan_status(new_loan_payment, available_capacity, requested_amount, base_salary):
    """Determina el estado del préstamo basado en la capacidad de pago."""
    if new_loan_payment <= available_capacity:
        if requested_amount > 5 * base_salary:
            return "MANUAL_REVIEW"
        return "APPROVED"
    return "REJECTED"

def _generate_payment_schedule(requested_amount, new_loan_payment, annual_rate, term_months, start_date_str):
    """Genera la tabla de amortización para el préstamo."""
    schedule = []
    balance = requested_amount
    monthly_rate = annual_rate / decimal.Decimal('12.0')
    
    start_date = None
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            pass

    for month in range(1, term_months + 1):
        interest = balance * monthly_rate
        principal = new_loan_payment - interest
        ending_balance = balance - principal

        entry = {
            "paymentNumber": month,
            "initialBalance": float(round(balance, 2)),
            "interestAmount": float(round(interest, 2)),
            "principalAmount": float(round(principal, 2)),
            "totalPayment": float(round(new_loan_payment, 2)),
            "endingBalance": float(round(ending_balance, 2))
        }

        if start_date:
            due_date = start_date + timedelta(days=30 * (month - 1))
            entry["dueDate"] = due_date.isoformat()

        schedule.append(entry)
        balance = ending_balance
    
    return schedule
