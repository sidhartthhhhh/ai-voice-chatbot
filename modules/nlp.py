def get_response(user_input):
    user_input = user_input.lower()
    if "hello" in user_input:
        return "Hi there! How can I help you today?"
    elif "your name" in user_input:
        return "I'm your voice assistant!"
    else:
        return "Sorry, I didn't quite catch that."
