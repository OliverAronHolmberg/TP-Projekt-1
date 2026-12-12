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


def setCursorSafe(visibility):
    try:
        curses.curs_set(visibility)
    except curses.error:
        pass


def main(stdscr):
    setCursorSafe(0)

    curses.start_color()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_RED, curses.COLOR_BLACK)

    movies = database.loadData("Movies.csv")
    currentRow = 0
    ui.printList(movies, currentRow, stdscr)
    while True:
        key = stdscr.getch()

        if key == curses.KEY_UP:
            if movies:
                currentRow = max(0, currentRow - 1)
        elif key == curses.KEY_DOWN:
            if movies:
                currentRow = min(len(movies) - 1, currentRow + 1)
        elif key in (curses.KEY_ENTER, 10, 13, ord('\n'), ord('\r')):
            if movies:
                ui.selectMovie(movies, currentRow, stdscr)
        elif key in (ord('q'), ord('Q')):
            break
        elif key in (ord('e'), ord('E')):
            if movies:
                ui.editMovie(movies, currentRow, stdscr)
        elif key in (ord('a'), ord('A')):
            if ui.addMovie(movies, stdscr):
                currentRow = len(movies) - 1
        elif key in (ord('r'), ord('R')):
            if movies and ui.removeMovie(movies, currentRow, stdscr):
                currentRow = min(currentRow, len(movies) - 1) if movies else 0

        ui.printList(movies, currentRow, stdscr)


if __name__ == "__main__":
    curses.wrapper(main)
