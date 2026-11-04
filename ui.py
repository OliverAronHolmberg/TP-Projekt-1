
'''
ui.py: Handles functions related to the the UI

__author__  = "Oliver Holmberg"
__version__ = "1.0.0"
__email__   = "oliveraron.holmberg@elev.ga.dbgy.se"
'''

import csv
import curses
import subprocess

def printList(movies):
    for movie in movies:
        print(f"{movie['id']} {movie['title']} {movie['company']} {movie['chron_year']} {movie['release_year']} {movie['score']} {movie['status']}")