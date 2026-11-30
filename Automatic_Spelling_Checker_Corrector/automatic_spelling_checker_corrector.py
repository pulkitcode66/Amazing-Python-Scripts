"""Check and correct spelling in a text file."""

spell = None
tokens = []


def readTextFile(textFilename, tokenizer=None):
    """Return alphabetic tokens from a readable text file, preserving order.

    The supported boundary is an empty readable file with a tokenizer that
    returns no tokens, which produces ``[]``. For ordinary inputs, the tokenizer
    must return string-like tokens supporting ``isalpha``; digits and punctuation
    are deliberately filtered by the protected ``word.isalpha()`` condition.
    """
    global tokens
    if tokenizer is None:
        from nltk import word_tokenize

        tokenizer = word_tokenize
    with open(textFilename, "r", encoding="utf-8") as input_file:
        tokens = tokenizer(input_file.read())
    return [word for word in tokens if word.isalpha()]


def get_spell_checker():
    """Create the optional spelling dependency only for interactive use."""
    global spell
    if spell is None:
        from spellchecker import SpellChecker

        spell = SpellChecker()
    return spell


def findErrors(textWords):
    """Detect misspelled words in the token list."""
    misspelledWords = []
    checker = get_spell_checker()
    for word in textWords:
        if checker.correction(word) != word:
            misspelledWords.append(word)
    return misspelledWords


def printErrors(errorList):
    """Print candidate corrections for each misspelled word."""
    checker = get_spell_checker()
    print("---------------------")
    print("Misspelled words are:")
    print("---------------------")
    for word in errorList:
        print(f"{word} : {checker.candidates(word)}")


def correctErrors(errorList):
    """Write the corrected global tokens to ``output.txt``."""
    checker = get_spell_checker()
    with open("output.txt", "w", encoding="utf-8") as outputFile:
        for word in tokens:
            if word in errorList:
                word = checker.correction(word)
        outputFile.write(" ".join(tokens))


def main():
    """Run the original interactive spelling-check workflow."""
    textFile = input("Enter text file: ")
    textList = readTextFile(textFile)
    errorList = findErrors(textList)

    if not errorList:
        print("No errors detected")
        return

    printErrors(errorList)
    user_answer = input("Do you want to auto correct the errors, Y/N ? ")
    if user_answer.lower() in {"y", "yes"}:
        correctErrors(errorList)
        print("-------------------------------------------------")
        print("Check the output.txt file for the corrected text.")
        print("-------------------------------------------------")
    else:
        print("--------------------------------------------")
        print("Thankyou for using spelling checker program.")
        print("--------------------------------------------")


if __name__ == "__main__":
    main()
