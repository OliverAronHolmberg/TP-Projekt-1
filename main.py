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


def set_cursor_safe(visibility):
    try:
        curses.curs_set(visibility)
    except curses.error:
        pass


def main(stdscr):
    set_cursor_safe(0)

    curses.start_color()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)

    movies = database.loadData("Movies.csv")
    currentRow = 0
    ui.printList(movies, currentRow, stdscr)
    while True:
        key = stdscr.getch()

        if key == curses.KEY_UP:
            currentRow = max(0, currentRow - 1)
        elif key == curses.KEY_DOWN:
            currentRow = min(len(movies) - 1, currentRow + 1)
            if currentRow > len(movies):
                currentRow = len(movies)
        elif key == curses.KEY_ENTER:
            ui.selectMovie(movies, currentRow, stdscr)
        elif key in (ord('q'), ord('Q')):
            break

        ui.printList(movies, currentRow, stdscr)


if __name__ == "__main__":
    curses.wrapper(main)