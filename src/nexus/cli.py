import argparse

from nexus.edgar.client import EdgarClient


def list_form4(cik):
    client = EdgarClient()
    for filing in client.list_form4_filings(cik):
        print(filing.filed_at, filing.form, filing.accession)


def main():
    parser = argparse.ArgumentParser(prog="nexus")
    commands = parser.add_subparsers(dest="command", required=True)
    list_parser = commands.add_parser("list-form4", help="List Form 4 filings for a CIK")
    list_parser.add_argument("cik")
    args = parser.parse_args()
    if args.command == "list-form4":
        list_form4(args.cik)


if __name__ == "__main__":
    main()
