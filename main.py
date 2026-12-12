'''
main.py: Kort beskrivning

__author__  = "Oliver Holmberg"
__version__ = "1.0.0"
__email__   = "oliveraron.holmberg@elev.ga.dbgy.se"
'''

import curses

import database
import ui


def setCursorSafe(visibility):
    try:
        curses.curs_set(visibility)
    except curses.error:
        pass


def yearNumber(value):
    text = str(value).strip()
    if len(text) >= 4 and text[:4].isdigit():
        return int(text[:4])
    return 9999


def comesAfter(first, second, sortMode):
    if sortMode == "p":
        return str(first['studio']).lower() > str(second['studio']).lower()
    if sortMode == "y":
        return yearNumber(first['release_year']) > yearNumber(second['release_year'])
    return yearNumber(first['chron_year']) > yearNumber(second['chron_year'])


def sortMovies(movies, sortMode):
    for index in range(len(movies)):
        for nextIndex in range(len(movies) - 1):
            if comesAfter(movies[nextIndex], movies[nextIndex + 1], sortMode):
                movies[nextIndex], movies[nextIndex + 1] = movies[nextIndex + 1], movies[nextIndex]


def main(stdscr):
    setCursorSafe(0)

    curses.start_color()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(6, curses.COLOR_WHITE, curses.COLOR_BLACK)

    movies = database.loadData("Movies.csv")
    sortMode = "c"
    sortMovies(movies, sortMode)
    currentRow = 0
    ui.printList(movies, currentRow, stdscr, sortMode)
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
                movie = movies[currentRow]
                if movie['status'] == "Seen":
                    movie['status'] = "Not seen"
                else:
                    movie['status'] = "Seen"
                database.saveData("Movies.csv", movies)
        elif key in (ord('v'), ord('V')):
            if movies:
                ui.selectMovie(movies, currentRow, stdscr)
        elif key in (ord('s'), ord('S')):
            database.saveData("Movies.csv", movies)
        elif key in (ord('q'), ord('Q')):
            choice = ui.askSave(stdscr)
            if choice == "save":
                database.saveData("Movies.csv", movies)
                break
            if choice == "quit":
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
        elif key in (ord('c'), ord('C')):
            sortMode = "c"
            sortMovies(movies, sortMode)
        elif key in (ord('p'), ord('P')):
            sortMode = "p"
            sortMovies(movies, sortMode)
        elif key in (ord('y'), ord('Y')):
            sortMode = "y"
            sortMovies(movies, sortMode)

        ui.printList(movies, currentRow, stdscr, sortMode)


if __name__ == "__main__":
    curses.wrapper(main)
