import json
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

BOOK_URL = os.getenv("TEST_BOOK_URL", "http://127.0.0.1:8001")
MEMBER_URL = os.getenv("TEST_MEMBER_URL", "http://127.0.0.1:8002")
BORROW_URL = os.getenv("TEST_BORROW_URL", "http://127.0.0.1:8003")


def request(base_url, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = Request(base_url + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=10) as response:
            return response.status, json.load(response)
    except HTTPError as exc:
        with exc:
            return exc.code, json.load(exc)


class LibraryIntegrationTests(unittest.TestCase):
    def test_book_and_member_endpoints(self):
        status, book = request(BOOK_URL, "/books", {
            "title": "List test", "author": "Test", "available_copies": 2,
        })
        self.assertEqual(status, 201)
        member_data = {"name": "Test", "email": f"{uuid4()}@example.com"}
        status, member = request(MEMBER_URL, "/members", member_data)
        self.assertEqual(status, 201)

        self.assertEqual(request(BOOK_URL, f"/books/{book['id']}"), (200, book))
        status, books = request(BOOK_URL, "/books")
        self.assertEqual(status, 200)
        self.assertIn(book, books)
        self.assertEqual(request(MEMBER_URL, f"/members/{member['id']}"), (200, member))
        status, members = request(MEMBER_URL, "/members")
        self.assertEqual(status, 200)
        self.assertIn(member, members)
        self.assertEqual(request(MEMBER_URL, "/members", member_data)[0], 409)
        self.assertEqual(request(BOOK_URL, "/books/2147483647")[0], 404)
        self.assertEqual(request(MEMBER_URL, "/members/2147483647")[0], 404)

    def test_borrow_and_return_are_atomic(self):
        status, book = request(BOOK_URL, "/books", {
            "title": "Concurrency test", "author": "Test", "available_copies": 1,
        })
        self.assertEqual(status, 201)
        status, member = request(MEMBER_URL, "/members", {
            "name": "Test", "email": f"{uuid4()}@example.com",
        })
        self.assertEqual(status, 201)
        body = {"book_id": book["id"], "member_id": member["id"]}

        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(lambda _: request(BORROW_URL, "/borrow", body), range(2)))
        self.assertEqual(sorted(status for status, _ in responses), [201, 409])
        borrowed = next(result for status, result in responses if status == 201)
        self.assertEqual(borrowed["status"], "borrowed")
        self.assertEqual(request(BOOK_URL, f"/books/{book['id']}")[1]["available_copies"], 0)
        self.assertEqual(request(BORROW_URL, f"/borrow/{borrowed['id']}")[1]["id"], borrowed["id"])

        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(
                lambda _: request(BORROW_URL, "/return", {"borrow_id": borrowed["id"]}),
                range(2),
            ))
        self.assertEqual(sorted(status for status, _ in responses), [200, 409])
        returned = next(result for status, result in responses if status == 200)
        self.assertEqual(returned["status"], "returned")
        self.assertIsNotNone(returned["return_date"])
        self.assertEqual(request(BOOK_URL, f"/books/{book['id']}")[1]["available_copies"], 1)

    def test_missing_resources_and_validation(self):
        self.assertEqual(request(BORROW_URL, "/borrow/2147483647")[0], 404)
        self.assertEqual(request(BORROW_URL, "/return", {"borrow_id": 2147483647})[0], 404)
        self.assertEqual(request(BORROW_URL, "/borrow", {
            "book_id": 2147483647, "member_id": 1,
        })[0], 404)
        status, book = request(BOOK_URL, "/books", {
            "title": "Validation test", "author": "Test", "available_copies": 1,
        })
        self.assertEqual(status, 201)
        self.assertEqual(request(BORROW_URL, "/borrow", {
            "book_id": book["id"], "member_id": 2147483647,
        })[0], 404)
        self.assertEqual(request(BOOK_URL, f"/books/{book['id']}")[1]["available_copies"], 1)
        self.assertEqual(request(BOOK_URL, "/books", {
            "title": "Invalid", "author": "Test", "available_copies": -1,
        })[0], 422)


if __name__ == "__main__":
    unittest.main()
