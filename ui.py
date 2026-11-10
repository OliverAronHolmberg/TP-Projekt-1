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

def truncate(input, length=15):
    if len(input) > length:
        return input[:length-3] + "..."
    else:
        return input


def printSelectedMovie(movies, selectedRow, mainWindow):
    mainWindow.clear()
    h, w = mainWindow.getmaxyx()

    start_y = max(0, h // 2 - len(movies) // 2)




def printList(movies, selectedRow, mainWindow):
    mainWindow.clear()
    h, w = mainWindow.getmaxyx()

    if not movies:
        mainWindow.addstr(0, 0, "No movies found")
        mainWindow.refresh()
        return

    start_y = max(0, h // 2 - len(movies) // 2)
    
    for idx, movie in enumerate(movies):
        movie_id = int(movie['id']) + 1
        title = truncate(movie['title'], 35)
        company = truncate(movie['company'], 15)
        score = movie['score']
        status = movie['status']

        output_row = f"{movie_id:>3}. {title:<45} {company:<20} {score:<10} {status:<10}"

        if len(output_row) > w - 2:
            output_row = output_row[: max(0, w - 2)]

        x = max(0, w // 2 - len(output_row) // 2)
        y = start_y + idx

        if y < 0 or y >= h:
            continue

        if x + len(output_row) > w:
            output_row = output_row[: max(0, w - x)]

        if idx == selectedRow:
            mainWindow.attron(curses.color_pair(1))
            mainWindow.addstr(y, x, output_row)
            mainWindow.attroff(curses.color_pair(1))
        else:
            mainWindow.addstr(y, x, output_row)

    mainWindow.refresh()