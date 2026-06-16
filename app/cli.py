from __future__ import annotations

from datetime import datetime

from app.config import PostgresConfig
from app.repository import (
    add_problem_to_db,
    delete_problem_from_db,
    display_all_problems,
    fetch_problems_for_review,
    fetch_stats,
    mark_problem_reviewed,
)
from app.review_logic import choose_review_period, review_choice_to_days


def _read_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Please enter a valid integer.")


def _read_nonempty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Value cannot be empty.")


def menu() -> None:
    print("\n" + "=" * 44)
    print("DSA Tracker")
    print("=" * 44)
    print("What do you want to do?")
    print("  1) Add Problem")
    print("  2) Remove Problem")
    print("  3) Show Review Problems")
    print("  4) Show All Problems")
    print("  5) Mark Problem as Reviewed")
    print("  6) Show Stats")
    print("  0) Exit")
    print("-" * 44)


def _format_dt(dt: datetime | None) -> str:
    if dt is None:
        return "-"
    return dt.strftime("%Y-%m-%d %H:%M")


def _print_problem_list_header() -> None:
    print(
        "ID  | Name | Next due | Days | URL"
    )
    print("----+------+-----------+------+------------------------------")


def _print_problem_row(p: tuple) -> None:
    # (id, name, url, review_days, created_at, last_reviewed_at, next_review_at)
    due_str = _format_dt(p[6])
    id_str = str(p[0])
    name = p[1]
    days = str(p[3])
    url = p[2]

    # Keep it readable in a terminal: URL on its own line, indented.
    print(f"{id_str:>2} | {name[:20]:<20} | {due_str:<19} | {days:>4} | {url}")


def add_problem(pg: PostgresConfig) -> None:
    print("\n" + "*" * 18 + " ADD PROBLEM " + "*" * 18)
    problem_name = _read_nonempty("Problem name: ")
    problem_url = _read_nonempty("Problem URL: ")

    review_period = choose_review_period()
    review_days = review_choice_to_days(review_period)

    add_problem_to_db(pg, problem_name, problem_url, review_days)
    print(f"Added successfully. Review scheduled in {review_days} day(s).")


def show_review_problems(pg: PostgresConfig) -> None:
    print("\n" + "*" * 10 + " REVIEW DUE (NOW/OVERDUE) " + "*" * 10)
    problems = fetch_problems_for_review(pg)
    if not problems:
        print("No problems due right now.")
        print("Tip: Add a problem using option 1.")
        return

    _print_problem_list_header()
    for p in problems:
        _print_problem_row(p)


def show_all_problems(pg: PostgresConfig) -> None:
    print("\n" + "*" * 10 + " ALL PROBLEMS " + "*" * 10)
    problems = display_all_problems(pg)
    if not problems:
        print("No problems found.")
        print("Tip: Add a problem using option 1.")
        return

    _print_problem_list_header()
    for p in problems:
        _print_problem_row(p)


def remove_problem(pg: PostgresConfig) -> None:
    print("\n" + "*" * 12 + " REMOVE PROBLEM " + "*" * 12)
    id_ = _read_int("Problem ID to remove: ")
    ok = delete_problem_from_db(pg, id_)
    print("Removed." if ok else "No such id.")


def mark_reviewed(pg: PostgresConfig) -> None:
    print("\n" + "*" * 12 + " MARK REVIEWED " + "*" * 12)
    id_ = _read_int("Problem ID to mark reviewed: ")
    ok = mark_problem_reviewed(pg, id_)
    print("Updated." if ok else "No such id.")


def show_stats(pg: PostgresConfig) -> None:
    stats = fetch_stats(pg)
    print(
        "\n" + "*" * 12 + " STATS " + "*" * 12
        + f"\nTotal problems : {stats['total']}"
        + f"\nDue/Overdue    : {stats['due_or_overdue']}"
        + f"\nDue today      : {stats['due_today']}"
    )


def entry(pg: PostgresConfig) -> None:
    while True:
        menu()
        choice_raw = input("Enter choice: ").strip()
        try:
            choice = int(choice_raw)
        except ValueError:
            print("Please enter a valid integer choice.")
            continue

        match choice:
            case 1:
                add_problem(pg)
            case 2:
                remove_problem(pg)
            case 3:
                show_review_problems(pg)
            case 4:
                show_all_problems(pg)
            case 5:
                mark_reviewed(pg)
            case 6:
                show_stats(pg)
            case 0:
                print("Goodbye!")
                return
            case _:
                print("Invalid choice. Please choose 0-6.")

