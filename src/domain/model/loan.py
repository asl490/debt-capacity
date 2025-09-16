from dataclasses import dataclass
import decimal
from typing import Optional, List

@dataclass
class Loan:
    amount: decimal.Decimal
    annual_interest_rate: decimal.Decimal
    term_months: int

@dataclass
class LoanRequest(Loan):
    id: str
    email: Optional[str]
    start_date: Optional[str]

@dataclass
class DebtCapacityRequest:
    loan_request: LoanRequest
    active_loans: List[Loan]
    base_salary: decimal.Decimal
