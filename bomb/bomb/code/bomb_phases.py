#################################
# CSC 102 Defuse the Bomb Project
# GUI and Phase class definitions
# Team: Raymond, Cara, and Connor
#################################

# import the configs
from bomb_configs import *
# other imports
import os
import sys
from tkinter import *
import tkinter
from threading import Thread
from time import sleep
import random as random
from random import randint
import board
from digitalio import DigitalInOut, Direction, Pull
from adafruit_matrixkeypad import Matrix_Keypad
# pygame for audio
import pygame

# add grinch song, and win and lose sound
pygame.mixer.init()
pygame.mixer.music.load("./grinch.mp3")
pygame.mixer.music.set_volume(0.8)
pygame.mixer.music.play(-1)

explosion_sound = pygame.mixer.Sound("./explosion.mp3")
explosion_sound.set_volume(0.8)

win_sound = pygame.mixer.Sound("./win.mp3")
win_sound.set_volume(0.8)

#########
# classes
#########
# the LCD display GUI
class Lcd(Frame):
    def __init__(self, window):
        super().__init__(window, bg="black")
        # make the GUI fullscreen
        window.attributes("-fullscreen", True)
        # we need to know about the timer (7-segment display) to be able to pause/unpause it
        self._timer = None
        # we need to know about the pushbutton to turn off its LED when the program exits
        self._button = None
        # setup the initial "boot" GUI
        self.setupBoot()

    # sets up the LCD "boot" GUI
    def setupBoot(self):
        # set column weights
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)
        self.columnconfigure(2, weight=1)
        # the scrolling informative "boot" text
        self._lscroll = Label(self, bg="black", fg="white", font=("Courier New", 14), text="", justify=LEFT)
        self._lscroll.grid(row=0, column=0, columnspan=3, sticky=W)
        self.pack(fill=BOTH, expand=True)

    # sets up the LCD GUI
    def setup(self):
        # the timer
        self._ltimer = Label(self, bg="black", fg="#00ff00", font=("Courier New", 18), text="Time left: ")
        self._ltimer.grid(row=1, column=0, columnspan=3, sticky=W)
        # the keypad passphrase
        self._lkeypad = Label(self, bg="black", fg="#00ff00", font=("Courier New", 18), text="Keypad phase: ")
        self._lkeypad.grid(row=2, column=0, columnspan=3, sticky=W)
        # the jumper wires status
        self._lwires = Label(self, bg="black", fg="#00ff00", font=("Courier New", 18), text="Wires phase: ")
        self._lwires.grid(row=3, column=0, columnspan=3, sticky=W)
        # the pushbutton status
        self._lbutton = Label(self, bg="black", fg="#00ff00", font=("Courier New", 18), text="Button phase: ")
        self._lbutton.grid(row=4, column=0, columnspan=3, sticky=W)
        # the toggle switches status
        self._ltoggles = Label(self, bg="black", fg="#00ff00", font=("Courier New", 18), text="Toggles phase: ")
        self._ltoggles.grid(row=5, column=0, columnspan=2, sticky=W)
        # the strikes left
        self._lstrikes = Label(self, bg="black", fg="#00ff00", font=("Courier New", 18), text="Strikes left: ")
        self._lstrikes.place(relx=0.7, rely=0.2)
        if (SHOW_BUTTONS):
            # the pause button (pauses the timer)
            self._bpause = tkinter.Button(self, bg="red", fg="white", font=("Courier New", 18), text="Pause", anchor=CENTER, command=self.pause)
            self._bpause.grid(row=6, column=0, pady=40)
            # the quit button
            self._bquit = tkinter.Button(self, bg="red", fg="white", font=("Courier New", 18), text="Quit", anchor=CENTER, command=self.quit)
            self._bquit.grid(row=6, column=2, pady=40)

        self.switch_image = PhotoImage(file="./cindy_lou_who.png")
        self.switch_image_label = Label(self, image=self.switch_image)
        self.switch_image_label.image = self.switch_image
        self.switch_image_label.place(relx=0.5,rely=0.5)

    # lets us pause/unpause the timer (7-segment display)
    def setTimer(self, timer):
        self._timer = timer

    # lets us turn off the pushbutton's RGB LED
    def setButton(self, button):
        self._button = button

    # pauses the timer
    def pause(self):
        if (RPi):
            self._timer.pause()

    # setup the conclusion GUI (explosion/defusion)
    def conclusion(self, success=False):
        pygame.mixer.music.stop()
        if success:
            win_sound.play()
        else:
            explosion_sound.play()
        # destroy/clear widgets that are no longer needed
        self._lscroll["text"] = ""
        self._ltimer.destroy()
        self._lkeypad.destroy()
        self._lwires.destroy()
        self._lbutton.destroy()
        self._ltoggles.destroy()
        self._lstrikes.destroy()
        if (SHOW_BUTTONS):
            self._bpause.destroy()
            self._bquit.destroy()

        self.switch_image_label.destroy()

        # If they failed show the presents exploding
        if not success : 
            self._presents_image = PhotoImage(file="./presents_go_bye_bye.png")
            self._presents_label = Label(self, image=self._presents_image)
            self._presents_label.image = self._presents_image
            self._presents_label.place(relx=0.3,rely=0.4)
        
            self.explanation_label = Label(self, bg=None, fg="White", font=("Courier New", 18), text="The Grinch blew up your presents!", anchor=CENTER)
            self.explanation_label.place(relx=0.2, rely=0.1)
        else : 
            self._success_image = PhotoImage(file='./grinch_heart_win.png')
            self._success_label = Label(self,image=self._success_image)
            self._success_label.image = self._success_image
            self._success_label.place(relx=0.3,rely=0.4)

            self.explanation_label = Label(self, bg=None, fg="White", font=("Courier New", 18), text="You saved christmas!", anchor=CENTER)
            self.explanation_label.place(relx=0.4, rely=0.1)

        # reconfigure the GUI
        
        # the retry button
        self._bretry = tkinter.Button(self, bg="red", fg="white", font=("Courier New", 18), text="Retry", anchor=CENTER, command=self.retry)
        self._bretry.place(relx=0.25, rely=0.4)
        # the quit button
        self._bquit = tkinter.Button(self, bg="red", fg="white", font=("Courier New", 18), text="Quit", anchor=CENTER, command=self.quit)
        self._bquit.place(relx=0.65, rely=0.4)

    # re-attempts the bomb (after an explosion or a successful defusion)
    def retry(self):
        # re-launch the program (and exit this one)
        os.execv(sys.executable, ["python3"] + [sys.argv[0]])
        exit(0)

    # quits the GUI, resetting some components
    def quit(self):
        if (RPi):
            # turn off the 7-segment display
            self._timer._running = False
            self._timer._component.blink_rate = 0
            self._timer._component.fill(0)
            # turn off the pushbutton's LED
            for pin in self._button._rgb:
                pin.value = True
        # exit the application
        exit(0)

# template (superclass) for various bomb components/phases
class PhaseThread(Thread):
    def __init__(self, name, component=None, target=None):
        super().__init__(name=name, daemon=True)
        # phases have an electronic component (which usually represents the GPIO pins)
        self._component = component
        # phases have a target value (e.g., a specific combination on the keypad, the proper jumper wires to "cut", etc)
        self._target = target
        # phases can be successfully defused
        self._defused = False
        # phases can be failed (which result in a strike)
        self._failed = False
        # phases have a value (e.g., a pushbutton can be True/Pressed or False/Released, several jumper wires can be "cut"/False, etc)
        self._value = None
        # phase threads are either running or not
        self._running = False

# the timer phase
class Timer(PhaseThread):
    def __init__(self, component, initial_value, name="Timer"):
        super().__init__(name, component)
        # the default value is the specified initial value
        self._value = initial_value
        # is the timer paused?
        self._paused = False
        # initialize the timer's minutes/seconds representation
        self._min = ""
        self._sec = ""
        # by default, each tick is 1 second 
        self._interval = 1

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            if (not self._paused):
                # update the timer and display its value on the 7-segment display
                self._update()
                self._component.print(str(self))
                # wait 1s (default) and continue
                sleep(self._interval)
                # the timer has expired -> phase failed (explode)
                if (self._value == 0):
                    self._running = False
                self._value -= 1
            else:
                sleep(0.1)

    # updates the timer (only internally called)
    def _update(self):
        self._min = f"{self._value // 60}".zfill(2)
        self._sec = f"{self._value % 60}".zfill(2)

    # pauses and unpauses the timer
    def pause(self):
        # toggle the paused state
        self._paused = not self._paused
        # blink the 7-segment display when paused
        self._component.blink_rate = (2 if self._paused else 0)

    # returns the timer as a string (mm:ss)
    def __str__(self):
        return f"{self._min}:{self._sec}"

# maps each letter to its phone-keypad digit
# used to turn the passphrase into the keys the player must press
KEYPAD_MAP = {
    "A": "2", "B": "2", "C": "2",
    "D": "3", "E": "3", "F": "3",
    "G": "4", "H": "4", "I": "4",
    "J": "5", "K": "5", "L": "5",
    "M": "6", "N": "6", "O": "6",
    "P": "7", "Q": "7", "R": "7", "S": "7",
    "T": "8", "U": "8", "V": "8",
    "W": "9", "X": "9", "Y": "9", "Z": "9"
}

# our themed lookup table: the screen shows an encrypted keyword
# and the player finds it passphrase here
KEYWORD_TO_PASSPHRASE = {
    "HATRED": "PULSE",
    "MAX": "DARTS",
    "CINDY": "GIFTS",
    "HEART": "STORM",
    "SLEIGH": "TRACK",
}

# Caser cipher: shifts every letter forward through the alphabet
# wraaping from Z to A with modulo percent operator
# players undo it by shifting back from the same amount
# uses the global "rot" from bomb_configs.py as the shift amount
def caesar_encrypt(plaintext: str, shift: int) -> str:
    result = []
    for char in plaintext.upper():
        if "A" <= char <= "Z":
            result.append(chr((ord(char) - ord("A") + rot) % 26 + ord("A")))
        else:
            result.append(char)

    return "".join(result)



# converts a passphrase to the digits the players must press
def passphrase_to_target(passphrase: str) -> str:
    return "".join(KEYPAD_MAP[c] for c in passphrase.upper() if c in KEYPAD_MAP)

# the keypad phase
class Keypad(PhaseThread):
    def __init__(self, component, target=None, shift=None, name="Keypad"):
        # pick a random keyword, encrypt it with the shift, and find its passphrase
        self.keyword = random.choice(list(KEYWORD_TO_PASSPHRASE.keys()))
        self.shift = shift if shift is not None else random.randint(1, 25)
        self.encrypted_keyword = caesar_encrypt(keyword, self.shift)
        self.passphrase = KEYWORD_TO_PASSPHRASE[keyword]

        computed_target = target if target is not None else passphrase_to_target(self.passphrase)
        super().__init__(name, component, computed_target)
        # the default value is an empty string
        self._value = ""

        # keypad
        keypad_cols = [DigitalInOut(i) for i in (board.D10, board.D9, board.D11)]
        keypad_rows = [DigitalInOut(i) for i in (board.D5, board.D6, board.D13, board.D19)]
        keypad_keys = ((1, 2, 3), (4, 5, 6), (7, 8, 9), ("*", 0, "#"))
        self._keypad = Matrix_Keypad(keypad_rows, keypad_cols, keypad_keys)

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            # process keys when keypad keys are pressed
            if self._keypad.pressed_keys:
                key = self._keypad.pressed_keys[0]

                # Wait for key release
                while self._keypad.pressed_keys:
                    sleep(0.05)

                # Debounce delay
                sleep(0.05)

                # log the key
                self._value += str(key)
                # the combination is correct, the phase is defused
                if self._value == self._target:
                    self._defused = True
                # the combination is incorrect, the phase failed, strike
                elif (self._value != self._target[0:len(self._value)]):
                    self._failed = True
                    #self._value = ""
            sleep(0.1)


    # returns the keypad combination as a string
    def __str__(self):
        if (self._defused):
            return "DEFUSED"
        else:
            return self._value
        
# wire cipher: (off digit, on digit)
WIRE_CIPHER = {
    "Black":  ("2", "7"),
    "White":  ("3", "9"),
    "Gray":   ("4", "1"),
    "Purple": ("8", "0"),
    "Blue":   ("6", "5"),
}
# the order of the wires on the pins (D14, D15, D18, D23, D24)
WIRE_COLORS = ["Black", "White", "Gray", "Purple", "Blue"]

# the jumper wires phase
class Wires(PhaseThread):
    def __init__(self, component, target=None, name="Wires"):
        # generate the random five digit number
        # one digit is picked from each wire's pair, so the number always decodes to exactly one instruction per wire
        self.code = ""
        computed_target = ""
        while True:
            self.code = "".join(random.choice(WIRE_CIPHER[color]) for color in WIRE_COLORS)
            # decode the number through the cipher: off digit -> "0" (pull), on digit -> "1" (keep in)
            computed_target = "".join("1" if digit == WIRE_CIPHER[color][1] else "0"
                                      for digit, color in zip(self.code, WIRE_COLORS))
            # re-roll if every wire is "on" (the phase would start already defused)
            if ("0" in computed_target):
                break

        # NOTE: wires_target from bomb_configs is ignored; the target comes from the code instead
        super().__init__(name, component, computed_target)

        # the current state of the wires (e.g., "11011")
        self._value = ""
        # the previous state (used to detect a wire being pulled)
        self._prev = None

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            # read the wires: 1 = connected (on), 0 = pulled (off)
            self._value = "".join([str(int(pin.value)) for pin in self._component])

            # a wire that was just pulled, but should have stayed connected -> strike
            # (bomb.py's check_phases() takes the strike and resets _failed)
            if (self._prev is not None):
                for i in range(len(self._value)):
                    if (self._prev[i] == "1" and self._value[i] == "0" and self._target[i] == "1"):
                        self._failed = True

            # the wires match the target, the phase is defused
            # (don't set _running = False here; check_phases() does that and counts the phase as done)
            if (self._value == self._target):
                self._defused = True

            self._prev = self._value
            sleep(0.1)

    # returns the jumper wires state as a string
    def __str__(self):
        if (self._defused):
            return "DEFUSED"
        else:
            # shows on the LCD as "Wires: Code 73185"
            return f"Code {self.code}"

# the pushbutton phase
class Button(PhaseThread):
    def __init__(self, component_state, component_rgb, target, color, timer, name="Button"):
        super().__init__(name, component_state, target)
        # the default value is False/Released
        self._value = False
        # has the pushbutton been pressed?
        self._pressed = False
        # we need the pushbutton's RGB pins to set its color
        self._rgb = component_rgb
        # the pushbutton's randomly selected LED color
        self._color = color
        # we need to know about the timer (7-segment display) to be able to determine correct pushbutton releases in some cases
        self._timer = timer
        # The value that the button must be released on 
        self._target = str(randint(0,9))

        # push button
        button_input = DigitalInOut(board.D4)
        button_RGB = [DigitalInOut(i) for i in (board.D17, board.D27, board.D22)]
        button_input.direction = Direction.INPUT
        button_input.pull = Pull.DOWN
        for pin in button_RGB:
            pin.direction = Direction.OUTPUT
            pin.value = True


    # runs the thread
    def run(self):
        self._running = True
        # set the RGB LED color
        self._rgb[0].value = False if self._color == "R" else True
        self._rgb[1].value = False if self._color == "G" else True
        self._rgb[2].value = False if self._color == "B" else True
        while (self._running):
            # get the pushbutton's state
            self._value = self._component.value
            # it is pressed
            if (self._value):
                # note it
                self._pressed = True
            # it is released
            else:
                # was it previously pressed?
                if (self._pressed):
                    # check the release parameters
                    # for R, nothing else is needed
                    # for G or B, a specific digit must be in the timer (sec) when released
                    if (not self._target or self._target in str(self._timer._sec)):
                        self._defused = True
                    else:
                        self._failed = True
                    # note that the pushbutton was released
                    self._pressed = False
            sleep(0.1)

    # returns the pushbutton's state as a string
    def __str__(self):
        if (self._defused):
            return "DEFUSED"
        else:
            return str("Pressed" if self._value else "Released")

class Toggles(PhaseThread):
    def __init__(self, component, target, name="Toggles"):
        super().__init__(name, component, target)

        self.check_frequency : float = 0.5
        self.toggle_photo_path : str | None = None 

        self.toggle_pins = [DigitalInOut(i) for i in (board.D12, board.D16, board.D20, board.D21)]

        for pin in self.toggle_pins : 
            pin.direction = Direction.INPUT
            pin.pull = Pull.DOWN

        self.photos : dict = {
            "Grinch" : "1010",
	        "Cindy"	 : "0110",
	        "Max"	 : "1111",
	        "Sleigh" : "0011"
        }

        self.combination : int | None = None 

        self.choice : int = randint(0, 3)

        match self.choice : 
            case 0 : 
                self.combination = self.photos["Grinch"]
                self.toggle_photo_path = "./the_grinch.png"
            case 1 : 
                self.combination = self.photos["Cindy"]
                self.toggle_photo_path = "./cindy_lou_who.png"
            case 2 : 
                self.combination = self.photos["Max"]
                self.toggle_photo_path = "./max.png"
            case 3 :
                self.combination = self.photos["Sleigh"]
                self.toggle_photo_path = "./sleigh.png" 

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            # get the toggle switch value
            self._value = "".join([str(int(pin.value)) for pin in self.toggle_pins])

            for index, chr in enumerate(str(self._value)) : 
                if self.combination[index] == '0' and chr == '1' : 
                    self._failed = True

            if self._value == self.combination : 
                self._defused = True 
                print("Toggles defused")

            sleep(self.check_frequency)


    # returns the toggle switches state as a string
    def __str__(self):
        if (self._defused):
            return "DEFUSED"
        else:
            return "".join([str(int(pin.value)) for pin in self.toggle_pins])
