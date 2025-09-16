import json
from infrastructure.entry_points import debt_capacity_handler

def lambda_handler(event, context):
    """
    Punto de entrada principal para la función Lambda.
    Invoca al manejador del caso de uso para procesar el evento.
    """
    return debt_capacity_handler.handle_debt_capacity_request(event)
