"""A small interactive Rock–Paper–Scissors game."""

import random


CHOICES = {1: "Rock", 2: "Paper", 3: "Scissors"}


def determine_winner(player_choice, computer_choice):
    """Return the winner for two distinct valid choices.

    Supported rounds use two distinct members of ``CHOICES`` because the game
    redraws the computer's matching choice. The invariant is that exactly one
    winner exists, and the player wins precisely when
    ``(player_choice - computer_choice) % 3 == 1``.
    """
    if ((player_choice == 1 and computer_choice == 2)
            or (player_choice == 2 and computer_choice == 3)
            or (player_choice == 3 and computer_choice == 1)):
        return "Computer"
    return "User"


def computer_turn(player_choice, randint=random.randint):
    """Choose a valid non-draw computer turn using the supplied random source."""
    computer_choice = randint(1, 3)
    while computer_choice == player_choice:
        computer_choice = randint(1, 3)
    return computer_choice


def play_game():
    """Run the original interactive game loop."""
    print("Winning rules of the game ROCK PAPER SCISSORS are :\n"
          "Rock vs Paper -> Paper wins \n"
          "Rock vs Scissors -> Rock wins \n"
          "Paper vs Scissors -> Scissor wins \n")

    while True:
        print("Enter your choice \n 1 - Rock \n 2 - Paper \n 3 - Scissors \n")
        choice = int(input("Enter your choice: "))
        while choice not in CHOICES:
            choice = int(input("Enter a valid choice please: "))

        choice_name = CHOICES[choice]
        print("User choice is:", choice_name)
        print("Now it's the Computer's Turn....")

        comp_choice = computer_turn(choice)
        comp_choice_name = CHOICES[comp_choice]
        print("Computer choice is:", comp_choice_name)
        print(choice_name, "Vs", comp_choice_name)

        result = determine_winner(choice, comp_choice)
        if result == "User":
            print("<== You win ==>")
        else:
            print("<== Computer wins ==>")

        print("Do you want to play again? (Y/N)")
        if input().lower() == "n":
            break

    print("Thanks for playing")


if __name__ == "__main__":
    play_game()
