import json
import os
import boto3

# Cliente SQS
sqs = boto3.client('sqs', region_name='sa-east-1')

# Leer la URL de la cola de respuesta desde una variable de entorno
RESPONSE_QUEUE_URL = os.environ.get('RESPONSE_QUEUE_URL')

def send_message(message_body):
    """
    Envía un mensaje a la cola de SQS configurada.

    Args:
        message_body (dict): El cuerpo del mensaje (se convertirá a JSON).
    """
    if not RESPONSE_QUEUE_URL:
        print("Error: La variable de entorno RESPONSE_QUEUE_URL no está configurada.")
        raise ValueError("La URL de la cola de respuesta no está configurada.")

    try:
        print(f"Enviando mensaje a SQS: {RESPONSE_QUEUE_URL}")
        sqs.send_message(
            QueueUrl=RESPONSE_QUEUE_URL,
            MessageBody=json.dumps(message_body, default=str)
        )
        print("Mensaje enviado exitosamente.")
    except Exception as e:
        print(f"Error al enviar mensaje a SQS: {str(e)}")
        raise
