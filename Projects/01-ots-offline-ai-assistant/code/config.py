import os


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)


USER_DATABASE = os.path.join(
    BASE_DIR,
    "database",
    "users.json"
)


DOCUMENT_FOLDER = os.path.join(
    BASE_DIR,
    "documents"
)
