import json
import decimal
from domain.use_cases import calculate_debt_capacity
from infrastructure.driven_adapters import sqs_messaging_adapter

def handle_debt_capacity_request(event):
    try:
        print(f"Evento recibido (raw): {json.dumps(event, indent=2)}")

        # 1. Adaptador de entrada: Extraer datos del evento (SQS o directo)
        if 'Records' in event and 'body' in event['Records'][0]:
            body_str = event['Records'][0]['body']
            event_data = json.loads(body_str)
        else:
            event_data = event

        loan_request_data = event_data['loanRequest']
        active_loans_data = event_data['activeLoans']
        base_salary = decimal.Decimal(str(event_data['baseSalary']))

        # 2. Ejecutar el caso de uso
        result = calculate_debt_capacity.execute(
            loan_request_data=loan_request_data,
            active_loans_data=active_loans_data,
            base_salary=base_salary
        )

        # 3. Adaptador de salida: Enviar respuesta a SQS
        sqs_messaging_adapter.send_message(message_body=result)

        # 4. Formatear respuesta para el punto de entrada (API Gateway / Lambda)
        return {
            'statusCode': 200,
            'body': json.dumps(result, indent=2, default=str)
        }

    except Exception as e:
        print(f"Error en el manejador: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
