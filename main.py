'''
main.py: Kort beskrivning

__author__  = "Oliver Holmberg"
__version__ = "1.0.0"
__email__   = "oliveraron.holmberg@elev.ga.dbgy.se"
'''

import csv
import curses
import subprocess
from msvcrt import getwch

import database
import ui

def mainLoop():
    movies = database.loadData("Movies.csv")
    while True:
        ui.printList(movies)


mainLoop()