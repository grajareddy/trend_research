from kite_common.auth import login_and_save
from kite_common.config import get_api_credentials


def main() -> None:
  api_key, api_secret = get_api_credentials()
  login_and_save(api_key, api_secret)
  print("Saved Personal KITE_ACCESS_TOKEN to .env")


if __name__ == "__main__":
  main()
