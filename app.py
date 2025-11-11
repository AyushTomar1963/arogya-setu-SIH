# from fastapi import FastAPI, Form, Response
# from twilio.twiml.messaging_response import MessagingResponse
# import signal
# import sys

# app = FastAPI(title="WhatsApp Echo Bot", description="A simple echo bot using Twilio and FastAPI")

# def signal_handler(signum, frame):
#     print("\nShutting down gracefully...")
#     sys.exit(0)

# signal.signal(signal.SIGINT, signal_handler)

# @app.get("/")
# def root():
#     return {"message": "WhatsApp Echo Bot is running!"}

# @app.post("/webhook")
# def webhook(Body: str = Form(...), From: str = Form(...)):
#     try:
#         incoming_msg = Body.lower().strip()
#         sender_number = From
        
#         print(f"Received message from {sender_number}: {incoming_msg}")

#         # Create a TwiML response
#         twiml_response = MessagingResponse()
        
#         # Simple echo with some processing
#         if incoming_msg == "hello":
#             reply = "Hi there! I'm your FastAPI WhatsApp bot. Send me any message and I'll echo it back!"
#         elif incoming_msg == "help":
#             reply = "Available commands:\n- hello: Get a greeting\n- help: Show this help\n- Any other text will be echoed back"
#         else:
#             reply = f"You said: '{Body}' (Length: {len(Body)} chars)"  # Fixed incomplete line
        
#         twiml_response.message(reply)
        
#         return Response(content=str(twiml_response), media_type="application/xml")
    
#     except Exception as e:
#         print(f"Error processing webhook: {e}")
#         return Response(content="Error processing request", status_code=500)
# from fastapi import FastAPI, Form, Response
# from twilio.twiml.messaging_response import MessagingResponse

# app = FastAPI()

# # --- THIS IS THE NEW PART ---
# # A simple in-memory "database" to track users we've already welcomed.
# # This set will reset if your server restarts, which is perfectly fine for a hackathon demo.
# welcomed_users = set()
# # ---------------------------

# @app.post("/webhook")
# def webhook(Body: str = Form(...), From: str = Form(...)):
#     global welcomed_users  # Allow this function to modify the global set
    
#     incoming_msg = Body.lower().strip()
#     sender_number = From  # e.g., 'whatsapp:+911234567890'
    
#     print(f"Received message from {sender_number}: {incoming_msg}")

#     # --- THE BRANDING LOGIC ---
#     if sender_number not in welcomed_users:
#         # This is a new user. Send the branded welcome message.
#         reply = (
#             "नमस्ते! Welcome to **Arogya Sahayak**, your AI public health assistant. 🙏\n\n"
#             "I deliver verified health information from official Indian government sources (MoHFW, ICMR) directly to you.\n\n"
#             "You can ask me about:\n"
#             "✅ Disease symptoms\n"
#             "✅ Vaccination schedules\n"
#             "✅ Preventive care tips\n\n"
#             "How can I help you today?"
#         )
#         # Add the user to our set so they don't get this message again.
#         welcomed_users.add(sender_number)
#     else:
#         # This is a returning user. Run your normal logic.
#         # This is where your Triage Router and RAG pipeline will go.
        
#         # For now, we'll just put the old echo logic here as a placeholder.
#         if incoming_msg == "hello":
#             reply = "Welcome back to Arogya Sahayak!"
#         else:
#             reply = f"You said: '{Body}'"

#     # Create and send the TwiML response
#     twiml_response = MessagingResponse()
#     twiml_response.message(reply) # You can use markdown like *bold* in WhatsApp
    
#     return Response(content=str(twiml_response), media_type="application/xml")
from fastapi import FastAPI, Form, Response
from twilio.twiml.messaging_response import MessagingResponse

# Import your pipeline!
from ragpipline import get_rag_response  # <- make sure your RAG file is named ragpipeline.py

app = FastAPI()

# Simple in-memory database (for demo/hackathon)
welcomed_users = set()

@app.post("/webhook")
def webhook(Body: str = Form(...), From: str = Form(...)):
    global welcomed_users
    incoming_msg = Body.lower().strip()
    sender_number = From  # E.g.: 'whatsapp:+911234567890'

    print(f"Received message from {sender_number}: {incoming_msg}")

    # If user is new, send them a welcome/branding message
    if sender_number not in welcomed_users:
        reply = (
            "नमस्ते! Welcome to **Arogya Sahayak**, your AI public health assistant. 🙏\n\n"
            "I deliver verified health information from official Indian government sources (MoHFW, ICMR) directly to you.\n\n"
            "You can ask me about:\n"
            "✅ Disease symptoms\n"
            "✅ Vaccination schedules\n"
            "✅ Preventive care tips\n\n"
            "How can I help you today?"
        )
        welcomed_users.add(sender_number)
    else:
        # Run your core RAG function for returning users!
        try:
            rag_reply = get_rag_response(Body)
            reply = rag_reply
        except Exception as e:
            print(f"Error in RAG pipeline: {e}")
            reply = "Sorry, there was an error retrieving your answer. Please try again later."

    # Build and return Twilio WhatsApp XML response
    twiml_response = MessagingResponse()
    twiml_response.message(reply)
    return Response(content=str(twiml_response), media_type="application/xml")
