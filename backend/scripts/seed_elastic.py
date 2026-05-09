import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.elastic_client import ElasticClient


def main():
    result = ElasticClient().seed()
    print(result)


if __name__ == "__main__":
    main()
