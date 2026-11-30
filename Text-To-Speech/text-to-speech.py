"""A small Tkinter text-to-speech application."""

import os


def Text_to_speech(message, tts_factory, play_audio, remove_file=os.remove, output_file="Data.mp3"):
    """Synthesize, play, and remove speech for a non-empty text message.

    Input size is ``n = len(message)``. This wrapper performs four local stages
    (construct, save, play, remove), so its local orchestration is O(1) stages.
    Network synthesis, file I/O, and audio playback are external work and are
    deliberately excluded from a total runtime-complexity claim.
    """
    speech = tts_factory(text=message)
    speech.save(output_file)
    play_audio(output_file)
    remove_file(output_file)


def run_gui():
    """Launch the original GUI only when its optional dependencies are present."""
    from tkinter import Button, Entry, Label, StringVar, Tk
    from gtts import gTTS
    from playsound import playsound

    root = Tk()
    root.geometry("600x300")
    root.resizable(0, 0)
    root.config(bg="ghost white")
    root.title("TEXT TO SPEECH")

    Label(root, text="Convert your Text into Voice", font="arial 20 bold", bg="white smoke").pack()
    Label(root, text="Enter Text", font="arial 15 bold", bg="white smoke").place(x=20, y=60)

    message = StringVar()
    entry_field = Entry(root, textvariable=message, width="60")
    entry_field.place(x=20, y=100)

    def play_message():
        Text_to_speech(message.get(), gTTS, playsound)

    def reset():
        message.set("")

    Button(root, text="PLAY", font="arial 15 bold", command=play_message, width=4).place(x=25, y=140)
    Button(root, text="EXIT", font="arial 15 bold", command=root.destroy, bg="OrangeRed1").place(x=100, y=140)
    Button(root, text="RESET", font="arial 15 bold", command=reset).place(x=175, y=140)
    root.mainloop()


if __name__ == "__main__":
    run_gui()
