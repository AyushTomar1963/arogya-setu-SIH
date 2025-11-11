"""
Arogya Sahayak - WhatsApp Health Information Bot
FastAPI webhook handler for Twilio WhatsApp integration
"""

from fastapi import FastAPI, Form, Response
from twilio.twiml.messaging_response import MessagingResponse
from ragpipline import get_rag_response

app = FastAPI(
    title="Arogya Sahayak",
    description="AI-powered public health assistant via WhatsApp",
    version="0.1.0"
)

welcomed_users = set()

WELCOME_MESSAGE = (
    "नमस्ते! Welcome to **Arogya Sahayak**, your AI public health assistant. 🙏\n\n"
    "I deliver verified health information from official Indian government sources "
    "(MoHFW, ICMR) directly to you.\n\n"
    "You can ask me about:\n"
    "✅ Disease symptoms\n"
    "✅ Vaccination schedules\n"
    "✅ Preventive care tips\n\n"
    "How can I help you today?"
)

ERROR_MESSAGE = (
    "Sorry, there was an error retrieving your answer. "
    "Please try again later or rephrase your question."
)


@app.get("/")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Arogya Sahayak WhatsApp Bot",
        "version": "0.1.0"
    }


@app.post("/webhook")
def whatsapp_webhook(Body: str = Form(...), From: str = Form(...)):
    """
    Handle incoming WhatsApp messages via Twilio webhook

    Args:
        Body: Message content from user
        From: Sender's WhatsApp number

    Returns:
        TwiML response for Twilio
    """
    global welcomed_users

    sender_number = From
    user_message = Body.strip()

    print(f"[{sender_number}] Received: {user_message}")

    if sender_number not in welcomed_users:
        reply = WELCOME_MESSAGE
        welcomed_users.add(sender_number)
        print(f"[{sender_number}] Sent welcome message")
    else:
        try:
            reply = get_rag_response(user_message)
            print(f"[{sender_number}] RAG response sent")
        except Exception as e:
            print(f"[{sender_number}] Error: {e}")
            reply = ERROR_MESSAGE

    twiml_response = MessagingResponse()
    twiml_response.message(reply)

    return Response(
        content=str(twiml_response),
        media_type="application/xml"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
