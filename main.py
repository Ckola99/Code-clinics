import sys
import importlib

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 main.py <command> [options]")
        return

    command = sys.argv[1]
    args = sys.argv[2:]

    try:
        # Import from current directory
        module = importlib.import_module(command)
        module.run(args)
    except ModuleNotFoundError:
        print(f"❌ Command '{command}' not found.")
    except AttributeError:
        print(f"❌ Command '{command}' does not have a run() function.")

if __name__ == "__main__":
    main()
