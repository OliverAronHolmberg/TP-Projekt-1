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


def formatNumbers(input, maxAmount):
    if len(str(input)) == maxAmount:
        return str(input)
    else:
        amount = maxAmount-len(str(input))
        output = ""
        for _ in range(amount):
            output+="0"
        output += str(input)
        return output

def printSelectedMovie(movies, selectedRow, mainWindow):
    mainWindow.clear()
    h, w = mainWindow.getmaxyx()

    start_y = max(0, h // 2 - len(movies) // 2)

def selectMovie(movies, selectedRow, mainWindow):
    mainWindow.clear()
    h, w = mainWindow.getmaxyx()

    if not movies:
        mainWindow.addstr(0, 0, "No movies found")
        mainWindow.refresh()
        return
    
    

def printList(movies, selectedRow, mainWindow):
    mainWindow.clear()
    h, w = mainWindow.getmaxyx()

    if not movies:
        mainWindow.addstr(0, 0, "No movies found")
        mainWindow.refresh()
        return

    

    header = "My Favorite Marvel Movies"
    footer = "Up/Down - move, Enter - Select movie, "

    mainWindow.addstr(0, max(0, (w - len(header)) // 2), header)
    mainWindow.addstr(h - 1, max(0, (w - len(footer)) // 2), footer)

    list_start_y = 2
    list_end_y = h - 2

    for idx, movie in enumerate(movies):
        max_amount = len(str(len(movies)))
        movie_id = formatNumbers((int(movie['id']) + 1), max_amount)
        title = truncate(movie['title'], 35)
        company = truncate(movie['company'], 15)
        score = movie['score']
        status = movie['status']

        output_row = f"{movie_id:>3}. {title:<45} {company:<20} {score:<10} {status:<10}"

        if len(output_row) > w - 2:
            output_row = output_row[: max(0, w - 2)]

        x = max(0, w // 2 - len(output_row) // 2)
        y = list_start_y + idx

        if y >= list_end_y:
            break

        if x + len(output_row) > w:
            output_row = output_row[: max(0, w - x)]

        if idx == selectedRow:
            mainWindow.attron(curses.color_pair(1))
            mainWindow.addstr(y, x, output_row)
            mainWindow.attroff(curses.color_pair(1))
        else:
            mainWindow.addstr(y, x, output_row)

    mainWindow.refresh()