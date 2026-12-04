import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright


def _seed_store(data):
    path = Path(os.environ["TODO_FILE"])
    path.write_text(json.dumps(data), encoding="utf-8")


@pytest.mark.ui
def test_board_shows_columns_and_items(board_server):
    _seed_store(
        {
            "version": 3,
            "todos": [
                {
                    "id": 1,
                    "title": "A",
                    "status": "todo",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
                {
                    "id": 2,
                    "title": "B",
                    "status": "in-progress",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
                {
                    "id": 3,
                    "title": "C",
                    "status": "done",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
            ],
        }
    )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)
        headings = page.locator("section h2").all_text_contents()
        assert headings == ["To do", "In progress", "Done"]

        todo_section = page.locator('section[data-status="todo"]')
        in_progress_section = page.locator('section[data-status="in-progress"]')
        done_section = page.locator('section[data-status="done"]')

        assert 'data-id="1"' in (todo_section.inner_html())
        assert 'data-id="2"' in (in_progress_section.inner_html())
        assert 'data-id="3"' in (done_section.inner_html())
        browser.close()


@pytest.mark.ui
def test_html_title_shown_as_text(board_server):
    _seed_store(
        {
            "version": 3,
            "todos": [
                {
                    "id": 1,
                    "title": "<b>bold</b>",
                    "status": "todo",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                }
            ],
        }
    )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)
        article = page.locator('article[data-id="1"]')
        assert "<b>bold</b>" in (article.text_content() or "")
        assert article.locator("b").count() == 0
        browser.close()


# New tests for Bootstrap 5.3.8 layout


@pytest.mark.ui
def test_bootstrap_css_loads(board_server):
    _seed_store(
        {
            "version": 3,
            "todos": [
                {
                    "id": 1,
                    "title": "Test",
                    "status": "todo",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                }
            ],
        }
    )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)

        # Check that the static CSS file loads successfully
        response = page.request.get(board_server + "/static/bootstrap.min.css")
        assert response.status == 200

        # Check that body font-family contains system-ui (Bootstrap's default)
        body_font_family = page.evaluate("() => window.getComputedStyle(document.body).fontFamily")
        assert "system-ui" in body_font_family

        browser.close()


@pytest.mark.ui
def test_columns_side_by_side(board_server):
    _seed_store(
        {
            "version": 3,
            "todos": [
                {
                    "id": 1,
                    "title": "A",
                    "status": "todo",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
                {
                    "id": 2,
                    "title": "B",
                    "status": "in-progress",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
                {
                    "id": 3,
                    "title": "C",
                    "status": "done",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
            ],
        }
    )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_viewport_size({"width": 1600, "height": 900})
        page.goto(board_server)

        todo_section = page.locator('section[data-status="todo"]')
        in_progress_section = page.locator('section[data-status="in-progress"]')
        done_section = page.locator('section[data-status="done"]')

        # Get bounding boxes
        todo_box = todo_section.bounding_box()
        in_progress_box = in_progress_section.bounding_box()
        done_box = done_section.bounding_box()

        assert todo_box is not None
        assert in_progress_box is not None
        assert done_box is not None

        # Same top (±2 px)
        assert abs(todo_box["y"] - in_progress_box["y"]) <= 2
        assert abs(in_progress_box["y"] - done_box["y"]) <= 2

        # Increasing left edges (side by side)
        assert todo_box["x"] < in_progress_box["x"]
        assert in_progress_box["x"] < done_box["x"]

        # No overlap
        assert todo_box["x"] + todo_box["width"] <= in_progress_box["x"]
        assert in_progress_box["x"] + in_progress_box["width"] <= done_box["x"]

        # Each 300-340 px wide (20rem ≈ 320px)
        assert 300 <= todo_box["width"] <= 340
        assert 300 <= in_progress_box["width"] <= 340
        assert 300 <= done_box["width"] <= 340

        browser.close()


@pytest.mark.ui
def test_board_starts_left_and_does_not_fill_width(board_server):
    _seed_store(
        {
            "version": 3,
            "todos": [
                {
                    "id": 1,
                    "title": "A",
                    "status": "todo",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
                {
                    "id": 2,
                    "title": "B",
                    "status": "in-progress",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
                {
                    "id": 3,
                    "title": "C",
                    "status": "done",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
            ],
        }
    )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_viewport_size({"width": 1600, "height": 900})
        page.goto(board_server)

        todo_section = page.locator('section[data-status="todo"]')
        done_section = page.locator('section[data-status="done"]')

        todo_box = todo_section.bounding_box()
        done_box = done_section.bounding_box()

        assert todo_box is not None
        assert done_box is not None

        # First section's left edge < 50 px
        assert todo_box["x"] < 50

        # Last section's right edge < 1200 px
        done_right_edge = done_box["x"] + done_box["width"]
        assert done_right_edge < 1200

        browser.close()


@pytest.mark.ui
def test_nav_switches_pages(board_server):
    _seed_store(
        {
            "version": 3,
            "todos": [
                {
                    "id": 1,
                    "title": "A",
                    "status": "todo",
                    "priority": "normal",
                    "due": "2020-01-01",
                    "labels": [],
                },
                {
                    "id": 2,
                    "title": "B",
                    "status": "todo",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
                {
                    "id": 3,
                    "title": "C",
                    "status": "todo",
                    "priority": "normal",
                    "due": "2020-01-01",
                    "labels": [],
                },
                {
                    "id": 4,
                    "title": "D",
                    "status": "done",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
                {
                    "id": 5,
                    "title": "E",
                    "status": "done",
                    "priority": "normal",
                    "due": None,
                    "labels": [],
                },
            ],
        }
    )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)

        # Home is active on the board
        assert page.locator('a.nav-link.active[href="/"]').count() == 1
        assert page.locator('a.nav-link[href="/stats"]').count() == 1

        # Click Statistics -> /stats
        page.locator('a.nav-link[href="/stats"]').click()
        assert page.url.endswith("/stats")
        heading = page.locator("h1.h4")
        assert heading.is_visible()
        assert heading.text_content() == "Statistics"
        assert page.locator('td[data-stat="open"]').text_content() == "3"
        assert page.locator('td[data-stat="done"]').text_content() == "2"
        assert page.locator('td[data-stat="overdue"]').text_content() == "2"
        assert page.locator('td[data-stat="total"]').text_content() == "5"

        # Click Home -> back on the board
        page.locator('a.nav-link[href="/"]').click()
        assert page.url.endswith("/")
        for status in ("todo", "in-progress", "done"):
            assert page.locator(f'section[data-status="{status}"]').is_visible()

        browser.close()


@pytest.mark.ui
def test_new_todo_dialog_creates_item(board_server):
    _seed_store({"version": 3, "todos": []})

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)
        dialog = page.locator("#new-todo-dialog")
        assert not dialog.is_visible()
        page.locator('[data-action="new-todo"]').click()
        assert dialog.evaluate("d => d.open")
        dialog.locator('input[name="title"]').fill("Write tests")
        dialog.locator('select[name="priority"]').select_option("high")
        dialog.locator('input[name="labels"]').fill("dev")
        with page.expect_navigation():
            dialog.locator('button[type="submit"]').click()

        todo_section = page.locator('section[data-status="todo"]')
        assert "Write tests" in (todo_section.text_content() or "")
        assert not page.locator("#new-todo-dialog").evaluate("d => d.open")

        store = json.loads(Path(os.environ["TODO_FILE"]).read_text())
        assert store["todos"][0]["title"] == "Write tests"
        assert store["todos"][0]["priority"] == "high"
        assert store["todos"][0]["labels"] == ["dev"]
        browser.close()


@pytest.mark.ui
def test_new_todo_dialog_cancel(board_server):
    _seed_store({"version": 3, "todos": []})
    path = Path(os.environ["TODO_FILE"])
    before = path.read_bytes()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        requests = []
        page.on("request", lambda request: requests.append(request.method))
        page.goto(board_server)
        page.locator('[data-action="new-todo"]').click()
        dialog = page.locator("#new-todo-dialog")
        assert dialog.evaluate("d => d.open")
        dialog.locator('input[name="title"]').fill("Never mind")
        dialog.locator('[data-action="cancel"]').click()
        assert not dialog.evaluate("d => d.open")

        page.locator('[data-action="new-todo"]').click()
        page.keyboard.press("Escape")
        assert not dialog.evaluate("d => d.open")

        assert "POST" not in requests
        assert path.read_bytes() == before
        browser.close()


def _three_items():
    return {
        "version": 3,
        "todos": [
            {"id": i, "title": t, "status": "todo", "priority": "normal", "due": None, "labels": []}
            for i, t in ((1, "A"), (2, "B"), (3, "C"))
        ],
    }


@pytest.mark.ui
def test_drag_item_to_other_column(board_server):
    _seed_store(_three_items())

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_viewport_size({"width": 1600, "height": 900})
        page.goto(board_server)
        with page.expect_navigation():
            page.locator('article[data-id="1"]').drag_to(
                page.locator('section[data-status="done"]')
            )

        assert page.locator('section[data-status="done"] article[data-id="1"]').count() == 1
        assert page.locator('section[data-status="todo"] article[data-id="1"]').count() == 0
        store = json.loads(Path(os.environ["TODO_FILE"]).read_text())
        assert [t["status"] for t in store["todos"]] == ["done", "todo", "todo"]
        browser.close()


@pytest.mark.ui
def test_drag_to_same_column_sends_nothing(board_server):
    _seed_store(_three_items())
    path = Path(os.environ["TODO_FILE"])
    before = path.read_bytes()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_viewport_size({"width": 1600, "height": 900})
        requests = []
        page.on("request", lambda request: requests.append(request.url))
        page.goto(board_server)
        page.locator('article[data-id="1"]').drag_to(page.locator('article[data-id="3"]'))
        page.wait_for_timeout(300)

        assert not [url for url in requests if url.endswith("/move")]
        assert page.locator('section[data-status="todo"] article[data-id="1"]').count() == 1
        assert path.read_bytes() == before
        browser.close()


@pytest.mark.ui
def test_new_todo_invalid_label_keeps_dialog_open(board_server):
    _seed_store({"version": 3, "todos": []})
    path = Path(os.environ["TODO_FILE"])
    before = path.read_bytes()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        add_requests = []
        page.on("request", lambda req: add_requests.append(req.url) if "/add" in req.url else None)
        page.goto(board_server)
        page.locator('[data-action="new-todo"]').click()
        dialog = page.locator("#new-todo-dialog")
        dialog.locator('input[name="title"]').fill("Coffee")
        dialog.locator('input[name="labels"]').fill("kávé")
        dialog.locator('button[type="submit"]').click()

        page.wait_for_timeout(300)

        assert dialog.evaluate("d => d.open")
        labels_input = dialog.locator('input[name="labels"]')
        assert "is-invalid" in (labels_input.get_attribute("class") or "")
        feedback = page.locator("#new-todo-dialog .invalid-feedback")
        assert feedback.text_content() == "invalid label: kávé"
        assert not add_requests
        assert path.read_bytes() == before
        browser.close()


@pytest.mark.ui
def test_new_todo_shows_all_problems_at_once(board_server):
    _seed_store({"version": 3, "todos": []})

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)
        page.locator('[data-action="new-todo"]').click()
        dialog = page.locator("#new-todo-dialog")
        dialog.locator('input[name="title"]').fill("")
        dialog.locator('input[name="labels"]').fill("ok, bad label")
        dialog.locator('input[name="assignee"]').fill("x" * 41)
        dialog.locator('button[type="submit"]').click()

        page.wait_for_timeout(300)

        assert dialog.evaluate("d => d.open")

        title_input = dialog.locator('input[name="title"]')
        labels_input = dialog.locator('input[name="labels"]')
        assignee_input = dialog.locator('input[name="assignee"]')

        assert "is-invalid" in (title_input.get_attribute("class") or "")
        assert "is-invalid" in (labels_input.get_attribute("class") or "")
        assert "is-invalid" in (assignee_input.get_attribute("class") or "")

        feedbacks = page.locator("#new-todo-dialog .invalid-feedback").all_text_contents()
        assert "title must not be empty" in feedbacks
        assert "invalid label: bad label" in feedbacks
        assert "assignee too long" in feedbacks

        assert title_input.evaluate("el => el === document.activeElement")
        browser.close()


@pytest.mark.ui
def test_new_todo_fix_and_resubmit(board_server):
    _seed_store({"version": 3, "todos": []})

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)
        page.locator('[data-action="new-todo"]').click()
        dialog = page.locator("#new-todo-dialog")
        dialog.locator('input[name="title"]').fill("Coffee")
        dialog.locator('input[name="labels"]').fill("kávé")
        dialog.locator('button[type="submit"]').click()
        page.wait_for_timeout(300)

        assert dialog.evaluate("d => d.open")

        dialog.locator('input[name="labels"]').fill("coffee")
        with page.expect_navigation():
            dialog.locator('button[type="submit"]').click()

        todo_section = page.locator('section[data-status="todo"]')
        assert "Coffee" in (todo_section.text_content() or "")
        assert not page.locator("#new-todo-dialog").evaluate("d => d.open")

        store = json.loads(Path(os.environ["TODO_FILE"]).read_text())
        assert store["todos"][0]["labels"] == ["coffee"]
        browser.close()


@pytest.mark.ui
def test_new_todo_server_error_shown_in_dialog(board_server):
    _seed_store({"version": 3, "todos": []})
    path = Path(os.environ["TODO_FILE"])
    before = path.read_bytes()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)

        page.route(
            "**/add", lambda route: route.fulfill(status=400, body="invalid date: 2026-02-30")
        )

        page.locator('[data-action="new-todo"]').click()
        dialog = page.locator("#new-todo-dialog")
        dialog.locator('input[name="title"]').fill("Coffee")
        dialog.locator('button[type="submit"]').click()

        alert = dialog.locator('.alert.alert-danger[role="alert"]')
        alert.wait_for()

        assert dialog.evaluate("d => d.open")
        assert alert.text_content() == "invalid date: 2026-02-30"
        assert dialog.locator('input[name="title"]').input_value() == "Coffee"
        assert path.read_bytes() == before
        browser.close()


@pytest.mark.ui
def test_new_todo_reopen_is_clean(board_server):
    _seed_store({"version": 3, "todos": []})

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)
        page.locator('[data-action="new-todo"]').click()
        dialog = page.locator("#new-todo-dialog")
        dialog.locator('input[name="title"]').fill("Coffee")
        dialog.locator('input[name="labels"]').fill("kávé")
        dialog.locator('button[type="submit"]').click()
        page.wait_for_timeout(300)

        assert dialog.evaluate("d => d.open")
        dialog.locator('[data-action="cancel"]').click()
        assert not dialog.evaluate("d => d.open")

        page.locator('[data-action="new-todo"]').click()
        assert dialog.evaluate("d => d.open")

        assert dialog.locator('input[name="title"]').input_value() == ""
        assert dialog.locator('input[name="labels"]').input_value() == ""
        assert dialog.locator(".is-invalid").count() == 0
        assert dialog.locator(".alert").count() == 0
        browser.close()


@pytest.mark.ui
def test_drag_failure_shows_alert(board_server):
    _seed_store(_three_items())

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_viewport_size({"width": 1600, "height": 900})
        page.goto(board_server)
        page.evaluate("window.notReloaded = true")
        store = _three_items()
        store["todos"] = [t for t in store["todos"] if t["id"] != 2]
        _seed_store(store)

        page.locator('article[data-id="2"]').drag_to(page.locator('section[data-status="done"]'))
        alert = page.locator('div.alert.alert-danger[role="alert"]')
        alert.wait_for()
        assert alert.text_content() == "Unknown id: 2"
        assert page.evaluate("window.notReloaded") is True
        assert page.locator('section[data-status="todo"] article[data-id="2"]').count() == 1
        assert page.locator("main").evaluate("m => m.previousElementSibling.matches('.alert')")
        browser.close()


def _edit_store():
    return {
        "version": 3,
        "todos": [
            {
                "id": 1,
                "title": "Write report",
                "status": "in-progress",
                "priority": "high",
                "due": "2026-12-24",
                "labels": ["home", "urgent"],
                "assignee": "Anna",
            },
            {
                "id": 2,
                "title": "Second",
                "status": "todo",
                "priority": "low",
                "due": None,
                "labels": [],
            },
        ],
    }


@pytest.mark.ui
def test_edit_dialog_shows_current_values(board_server):
    _seed_store(_edit_store())

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)
        page.locator('article[data-id="1"] [data-action="edit-todo"]').click()

        dialog = page.locator("#edit-todo-dialog")
        assert dialog.evaluate("d => d.open")
        assert dialog.locator('[data-role="edit-heading"]').text_content() == "Edit #1"
        assert dialog.locator('input[name="id"]').input_value() == "1"
        assert dialog.locator('input[name="title"]').input_value() == "Write report"
        assert dialog.locator('select[name="status"]').input_value() == "in-progress"
        assert dialog.locator('select[name="priority"]').input_value() == "high"
        assert dialog.locator('input[name="due"]').input_value() == "2026-12-24"
        assert dialog.locator('input[name="labels"]').input_value() == "home,urgent"
        assert dialog.locator('input[name="assignee"]').input_value() == "Anna"
        browser.close()


@pytest.mark.ui
def test_edit_dialog_saves_changes(board_server):
    _seed_store(_edit_store())

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)
        page.locator('article[data-id="1"] [data-action="edit-todo"]').click()

        dialog = page.locator("#edit-todo-dialog")
        dialog.locator('input[name="title"]').fill("Final report")
        dialog.locator('select[name="status"]').select_option("done")
        dialog.locator('select[name="priority"]').select_option("low")
        dialog.locator('input[name="due"]').fill("2026-01-15")
        dialog.locator('input[name="labels"]').fill("work, review")
        dialog.locator('input[name="assignee"]').fill("Ben")
        with page.expect_navigation():
            dialog.locator('button[type="submit"]').click()

        done_item = page.locator('section[data-status="done"] article[data-id="1"]')
        assert done_item.count() == 1
        assert "Final report" in (done_item.text_content() or "")
        assert not page.locator("#edit-todo-dialog").evaluate("d => d.open")

        stored = json.loads(Path(os.environ["TODO_FILE"]).read_text())["todos"][0]
        assert stored == {
            "id": 1,
            "title": "Final report",
            "status": "done",
            "priority": "low",
            "due": "2026-01-15",
            "labels": ["review", "work"],
            "assignee": "Ben",
        }
        browser.close()


@pytest.mark.ui
def test_edit_dialog_invalid_label_keeps_dialog_open(board_server):
    _seed_store(_edit_store())
    path = Path(os.environ["TODO_FILE"])
    before = path.read_bytes()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        edit_requests = []
        page.on(
            "request", lambda req: edit_requests.append(req.url) if "/edit" in req.url else None
        )
        page.goto(board_server)
        page.locator('article[data-id="1"] [data-action="edit-todo"]').click()

        dialog = page.locator("#edit-todo-dialog")
        dialog.locator('input[name="labels"]').fill("kávé")
        dialog.locator('button[type="submit"]').click()
        page.wait_for_selector('#edit-todo-dialog input[name="labels"].is-invalid')

        assert dialog.evaluate("d => d.open")
        feedback = page.locator("#edit-todo-dialog .invalid-feedback")
        assert feedback.text_content() == "invalid label: kávé"
        assert not edit_requests
        assert path.read_bytes() == before
        browser.close()


@pytest.mark.ui
def test_edit_dialog_server_error_shown_in_dialog(board_server):
    _seed_store(_edit_store())
    path = Path(os.environ["TODO_FILE"])
    before = path.read_bytes()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route(
            "**/edit", lambda route: route.fulfill(status=400, body="invalid date: 2026-02-30")
        )
        page.goto(board_server)
        page.locator('article[data-id="1"] [data-action="edit-todo"]').click()

        dialog = page.locator("#edit-todo-dialog")
        dialog.locator('input[name="title"]').fill("Changed")
        dialog.locator('button[type="submit"]').click()

        alert = dialog.locator('.alert.alert-danger[role="alert"]')
        alert.wait_for()

        assert dialog.evaluate("d => d.open")
        assert alert.text_content() == "invalid date: 2026-02-30"
        assert dialog.locator('input[name="title"]').input_value() == "Changed"
        assert path.read_bytes() == before
        browser.close()


@pytest.mark.ui
def test_edit_dialog_cancel_changes_nothing(board_server):
    _seed_store(_edit_store())
    path = Path(os.environ["TODO_FILE"])
    before = path.read_bytes()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        posts = []
        page.on("request", lambda req: posts.append(req.url) if req.method == "POST" else None)
        page.goto(board_server)
        page.locator('article[data-id="1"] [data-action="edit-todo"]').click()

        dialog = page.locator("#edit-todo-dialog")
        dialog.locator('input[name="title"]').fill("Nope")
        dialog.locator('[data-action="cancel"]').click()

        assert not dialog.evaluate("d => d.open")
        assert not posts
        assert path.read_bytes() == before
        browser.close()


@pytest.mark.ui
def test_edit_dialog_reopen_shows_other_item(board_server):
    _seed_store(_edit_store())

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(board_server)

        dialog = page.locator("#edit-todo-dialog")
        page.locator('article[data-id="1"] [data-action="edit-todo"]').click()
        # leave marks behind: an invalid label on item 1
        dialog.locator('input[name="labels"]').fill("kávé")
        dialog.locator('button[type="submit"]').click()
        page.wait_for_selector('#edit-todo-dialog input[name="labels"].is-invalid')
        dialog.locator('[data-action="cancel"]').click()
        assert not dialog.evaluate("d => d.open")

        page.locator('article[data-id="2"] [data-action="edit-todo"]').click()
        assert dialog.evaluate("d => d.open")
        assert dialog.locator('[data-role="edit-heading"]').text_content() == "Edit #2"
        assert dialog.locator('input[name="title"]').input_value() == "Second"
        assert dialog.locator('select[name="status"]').input_value() == "todo"
        assert dialog.locator('select[name="priority"]').input_value() == "low"
        assert dialog.locator('input[name="labels"]').input_value() == ""
        assert dialog.locator('input[name="assignee"]').input_value() == ""
        assert dialog.locator(".is-invalid").count() == 0
        assert dialog.locator(".alert").count() == 0
        browser.close()
