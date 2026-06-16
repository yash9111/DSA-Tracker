from __future__ import annotations

from typing import Dict


review_details: Dict[int, str] = {
    1: "Solo(<25 mins) -> Review in 14 days",
    2: "Solo(>25 mins) -> Review in 7 days",
    3: "With hint -> Review in 3 days",
    4: "With Solution -> Review in 1 day",
}


def choose_review_period() -> int:
    print("How did you solve?")
    for key, value in review_details.items():
        print(f"  {key}) {value}")

    while True:
        raw = input("Select option (1-4): ").strip()
        try:
            choice = int(raw)
        except ValueError:
            print("Invalid input. Enter a number between 1 and 4.")
            continue

        if choice in review_details:
            return choice
        print("Invalid option. Enter a number between 1 and 4.")



def review_choice_to_days(choice: int) -> int:
    match choice:
        case 1:
            return 14
        case 2:
            return 7
        case 3:
            return 3
        case 4:
            return 1
    raise ValueError("Invalid review choice")

