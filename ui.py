
'''
ui.py: Handles functions related to the the UI

__author__  = "Oliver Holmberg"
__version__ = "1.0.0"
__email__   = "oliveraron.holmberg@elev.ga.dbgy.se"
'''

import csv
import curses
import subprocess
import os

def truncate(input="", length=15):
    if len(input) > length:
        return input[:length-3] + "..."
    else:
        return input


def printList(movies):
    subprocess.run('cls' if os.name == 'nt' else 'clear', shell=True)
    for movie in movies:

        id = movie['id']
        title = truncate(movie['title'], 35)
        company = truncate(movie['company'], 15)
        chron_year = truncate(movie['chron_year'], 4)
        release_year = truncate(movie['release_year'], 4)
        score = movie['score']
        status = movie['status']


        print(f"{id:>3}. {title:<45} {company:<25} {score:<10} {status:<10}")