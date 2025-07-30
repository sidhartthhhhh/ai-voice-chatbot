import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# --- Configuration ---
# Determine the appropriate device for computation (GPU if available, otherwise CPU)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
MODEL_NAME = "microsoft/DialoGPT-medium"

# --- HuggingFace Model ---
print("Loading Chatbot LLM model...")
# Load the tokenizer and model from HuggingFace
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME).to(DEVICE)
print("Chatbot LLM model loaded.")


def get_bot_response(history: list, user_input: str) -> (str, list):
    """
    Generates a bot response using the DialoGPT model.

    Args:
        history: A list representing the conversation history.
        user_input: The new user input string.

    Returns:
        A tuple containing:
        - The bot's response text.
        - The updated conversation history tensor.
    """
    try:
        # 1. Encode the new user input
        new_user_input_ids = tokenizer.encode(user_input + tokenizer.eos_token, return_tensors='pt').to(DEVICE)

        # 2. Append the new user input tokens to the chat history
        # If history is not None, concatenate, otherwise start new history
        bot_input_ids = torch.cat([history, new_user_input_ids], dim=-1) if history is not None else new_user_input_ids

        # 3. Generate a response
        # The model will generate tokens until it reaches the eos_token
        chat_history_ids = model.generate(
            bot_input_ids,
            max_length=1000,
            pad_token_id=tokenizer.eos_token_id
        )

        # 4. Decode the response
        # We only want the last part of the output, which is the bot's response
        response_text = tokenizer.decode(chat_history_ids[:, bot_input_ids.shape[-1]:][0], skip_special_tokens=True)
        
        print(f"Bot Response: '{response_text}'")
        
        return response_text, chat_history_ids

    except Exception as e:
        print(f"Error during bot response generation: {e}")
        return "I'm sorry, I encountered an error.", None
