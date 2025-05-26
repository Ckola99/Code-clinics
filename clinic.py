# clinic.py
import argparse

def main():
    parser = argparse.ArgumentParser(description='Code Clinic Booking System CLI')
    parser.add_argument('--book', action='store_true', help='Book a new slot')
    parser.add_argument('--cancel', action='store_true', help='Cancel a booking')
    parser.add_argument('--view', action='store_true', help='View bookings')

    args = parser.parse_args()

    if args.book:
        print("Booking a slot...")
        # call booking logic
    elif args.cancel:
        print("Cancelling a booking...")
        # call cancellation logic
    elif args.view:
        print("Viewing bookings...")
        # call viewing logic
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
