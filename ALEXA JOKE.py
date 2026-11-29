from tkinter import *
from tkinter import messagebox
from PIL import ImageTk, Image
from datetime import *
import random
import os


def findFile(name):
    """Look for a file next to this .py file first, then in the folder VS Code runs from."""
    folder = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(folder, name), os.path.join(os.getcwd(), name)):
        if os.path.exists(path):
            return path
    return name


# ---------------- Create the output window ----------------
root = Tk()
root.title("Alexa tell me a Joke")
root.geometry("820x520")
root.resizable(0, 0)          # fixed window size
root['bg'] = '#000000'        # black background

# ---------------- Read the jokes from the text file ----------------
jokes = []                    # list that will hold every joke as [setup, punchline]
try:
    with open(findFile("JOKING.txt")) as file_handler:
        lines = file_handler.readlines()
    for line in lines:
        line = line.rstrip().lstrip("- ")          # rstrip() removes the new line character
        if "?" in line:
            data = line.split("?", 1)              # split() the setup and the punchline
            jokes.append([data[0] + "?", data[1]])
except FileNotFoundError:
    messagebox.showerror("Error", "JOKING.txt was not found in the same folder as this file")
    root.destroy()
    raise SystemExit

current_joke = []             # the joke that is on the screen right now
jokes_told = 0                # counts how many jokes Alexa has told


# ---------------- Event handler functions ----------------
def tellJoke():
    global current_joke, jokes_told
    new_joke = random.choice(jokes)
    while new_joke == current_joke and len(jokes) > 1:   # never repeat the same joke twice in a row
        new_joke = random.choice(jokes)
    current_joke = new_joke
    jokes_told += 1
    setupLabel.config(text=current_joke[0])              # show the setup
    punchLabel.config(text="...")                        # punchline is hidden for now
    counterLabel.config(text=f"JOKES TOLD:  {jokes_told}")


def showPunchline():
    if current_joke == []:
        messagebox.showwarning("Warning", "Click 'Alexa tell me a Joke' first!")
    else:
        punchLabel.config(text=current_joke[1])          # show the punchline below the setup


def quitApp():
    answer = messagebox.askyesno("Leaving already?", "Alexa will miss you!\nDo you really want to quit?")
    if answer:
        root.destroy()


# ---------------- Hover effect (event binding with .bind()) ----------------
original_colors = {}


def onEnter(event):
    button = event.widget
    original_colors[button] = (button['bg'], button['fg'])
    button.config(bg=button['fg'], fg=button['bg'])      # swap the colours


def onLeave(event):
    button = event.widget
    bg, fg = original_colors[button]
    button.config(bg=bg, fg=fg)


def makeButton(parent, text, command, bg, fg, y):
    button = Button(parent, text=text, command=command, bg=bg, fg=fg,
                    font=('Roboto', 13, 'bold'), width=22, height=2,
                    relief=FLAT, cursor="hand2", activebackground='#FFFFFF')
    button.place(x=40, y=y)
    button.bind("<Enter>", onEnter)
    button.bind("<Leave>", onLeave)
    return button


# ---------------- LEFT FRAME: title + buttons ----------------
leftFrame = Frame(root, bg='#000000')
leftFrame.place(x=0, y=0, width=400, height=520)

Label(leftFrame, text="ALEXA,", font=('Roboto', 30, 'bold'),
      bg='#000000', fg='#FFFFFF').place(x=40, y=25)
Label(leftFrame, text="TELL ME A JOKE", font=('Roboto', 22, 'bold'),
      bg='#000000', fg='#E10600').place(x=40, y=78)
Frame(leftFrame, bg='#E10600', width=320, height=4).place(x=40, y=130)

makeButton(leftFrame, "Alexa tell me a Joke", tellJoke, '#E10600', '#FFFFFF', 160)
makeButton(leftFrame, "Show Punchline", showPunchline, '#FFFFFF', '#000000', 225)
makeButton(leftFrame, "Next Joke", tellJoke, '#2D2D2D', '#FFFFFF', 290)
makeButton(leftFrame, "Quit", quitApp, '#000000', '#E10600', 355)

# greeting changes with the time of day, plus today's date
date = datetime.now()
if date.hour < 12:
    greeting = "Good morning"
elif date.hour < 18:
    greeting = "Good afternoon"
else:
    greeting = "Good evening"

counterLabel = Label(leftFrame, text="JOKES TOLD:  0", font=('Roboto', 11, 'bold'),
                     bg='#000000', fg='#E10600')
counterLabel.place(x=40, y=432)

Label(leftFrame, text=f"{greeting}!  {date:%A, %d %B %Y}", font=('Roboto', 9),
      bg='#000000', fg='#AAAAAA').place(x=40, y=462)

Label(leftFrame, text="Tip: SPACE = next joke   |   ENTER = punchline", font=('Roboto', 9),
      bg='#000000', fg='#777777').place(x=40, y=487)

# ---------------- RIGHT FRAME: picture + speech bubble ----------------
rightFrame = Frame(root, bg='#000000')
rightFrame.place(x=400, y=0, width=420, height=520)

# red border behind the picture
Frame(rightFrame, bg='#E10600', width=308, height=248).place(x=56, y=16)

PICTURE_NAME = "akumamatata.gif"                      # <-- your own picture file name
try:
    pic = Image.open(findFile(PICTURE_NAME))
    pic = pic.resize((300, 240))                      # resize() the image
    img = ImageTk.PhotoImage(pic)
    Label(rightFrame, image=img, bg='#000000').place(x=60, y=20)
except Exception as error:
    # show WHY the picture could not load, and which images are in the folder
    folder = os.path.dirname(os.path.abspath(__file__))
    found = [f for f in os.listdir(folder) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]
    message = f"Could not load: {PICTURE_NAME}\n\n{error}\n\nImages in this folder:\n" + (", ".join(found[:4]) or "none")
    Label(rightFrame, text=message, bg='#2D2D2D', fg='#FFFFFF', font=('Roboto', 9),
          wraplength=280).place(x=60, y=20, width=300, height=240)

# little arrow so the joke looks like the picture is talking
Label(rightFrame, text="\u25B2", font=('Roboto', 16), bg='#000000',
      fg='#E10600').place(x=192, y=262)

# speech bubble: red border -> white card -> red punchline strip
Frame(rightFrame, bg='#E10600', width=380, height=206).place(x=20, y=292)
Frame(rightFrame, bg='#FFFFFF', width=372, height=198).place(x=24, y=296)

setupLabel = Label(rightFrame, text="Press the red button and\nI'll tell you a joke...",
                   font=('Roboto', 14, 'bold'), bg='#FFFFFF', fg='#000000',
                   wraplength=340)
setupLabel.place(x=210, y=345, anchor=CENTER)

Frame(rightFrame, bg='#E10600', width=372, height=84).place(x=24, y=410)
punchLabel = Label(rightFrame, text="", font=('Roboto', 14, 'bold'),
                   bg='#E10600', fg='#FFFFFF', wraplength=340)
punchLabel.place(x=210, y=452, anchor=CENTER)

# ---------------- Keyboard events (like the key pressed exercise) ----------------
root.bind("<space>", lambda event: tellJoke())
root.bind("<Return>", lambda event: showPunchline())

root.mainloop()