# main.py
import sys

def main():
    if len(sys.argv) < 2:
        print("❌ No command given. Try: login, view, book, etc.")
        return

    command = sys.argv[1]
    args = sys.argv[2:]

    try:
        mod = __import__(f"commands.{command}", fromlist=["run"])
        mod.run(args)
    except ModuleNotFoundError:
        print(f"❌ Command '{command}' not found.")

if __name__ == "__main__":
    main()
