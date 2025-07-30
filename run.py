import subprocess
import os
import sys

# Get the directory where this run.py script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Construct the full, absolute path to the Python executable in the venv.
# This is more robust than using a relative path or os.getcwd().
venv_python = os.path.join(script_dir, 'venv', 'Scripts', 'python.exe')

# The command to run the Streamlit app
command = [
    venv_python,
    "-m",
    "streamlit",
    "run",
    "app.py"
]

# Run the command
try:
    # First, verify the python executable actually exists at the path.
    if not os.path.exists(venv_python):
        print(f"FATAL ERROR: The Python executable was not found at the expected path.")
        print(f"Expected path: {venv_python}")
        print("Please ensure your project structure is correct and the 'venv' folder exists in the same directory as this script.")
        sys.exit(1) # Exit the script if the path is wrong

    print(f"--- Attempting to launch Streamlit ---")
    print(f"Using Python interpreter: {venv_python}")
    print(f"Running command: {' '.join(command)}")

    # Execute the command.
    subprocess.run(command, check=True)

except subprocess.CalledProcessError as e:
    # This will catch errors from within the Streamlit app itself, like the ModuleNotFoundError
    print("\n--- The Streamlit process exited with an error ---")
    print(f"Error details: {e}")
    print("\nThis likely means that even though the correct Python interpreter was used,")
    print("it still could not find the required modules. This points to a highly unusual")
    print("Python environment configuration on your system that is overriding the virtual environment.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
