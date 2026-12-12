'''
ui.py: Handles functions related to the the UI

__author__  = "Oliver Holmberg"
__version__ = "2.0.0"
__email__   = "oliveraron.holmberg@elev.ga.dbgy.se"
'''

import curses


def truncate(inputText, length=15):
    if len(inputText) > length:
        return inputText[:max(0, length - 3)] + "..."
    return inputText


def formatNumbers(inputNumber, maxAmount):
    text = str(inputNumber)
    if len(text) == maxAmount:
        return text
    return "0" * max(0, maxAmount - len(text)) + text


def safeAddstr(window, y, x, text, attribute=0):
    h, w = window.getmaxyx()
    if y < 0 or y >= h or x >= w or x + len(text) <= 0:
        return
    x = max(0, x)
    available = w - x - 1
    if available <= 0:
        return
    try:
        window.addnstr(y, x, str(text), available, attribute)
    except curses.error:
        pass


def editMovie(movies, selectedMovie, mainWindow):
    h, w = mainWindow.getmaxyx()
    movie = movies[selectedMovie]

    fields = [
        ("Title", "title"),
        ("Description", "desc"),
        ("Studio", "studio"),
        ("Chronological Year", "chron_year"),
        ("Release Year", "release_year"),
        ("Score", "score"),
        ("Status", "status"),
    ]

    try:
        curses.curs_set(1)
    except curses.error:
        pass

    for index, (label, fieldName) in enumerate(fields):
        mainWindow.clear()
        header = "Edit Movie"
        progress = f"Field {index + 1} / {len(fields)}"
        footer = "Enter - save field | Backspace - delete | Esc - cancel"

        safeAddstr(mainWindow, 0, max(0, (w - len(header)) // 2), header, curses.A_BOLD)
        safeAddstr(mainWindow, 0, max(2, w - len(progress) - 2), progress, curses.color_pair(3))
        safeAddstr(mainWindow, 1, 2, "-" * max(1, w - 4), curses.color_pair(6))
        safeAddstr(mainWindow, h - 1, max(0, (w - len(footer)) // 2), footer[:max(0, w - 1)], curses.color_pair(6))

        currentValue = str(movie[fieldName])
        y = max(5, h // 2 - 2)
        inputX = 7
        inputWidth = max(10, w - inputX - 4)
        newValue = ""

        safeAddstr(mainWindow, y - 2, 2, label.upper(), curses.color_pair(3) | curses.A_BOLD)
        safeAddstr(mainWindow, y - 1, 1, "-" * max(1, w - 2), curses.color_pair(2))
        safeAddstr(mainWindow, y, 2, "now", curses.color_pair(3))
        safeAddstr(mainWindow, y, 7, truncate(currentValue, w - 10))
        safeAddstr(mainWindow, y + 2, 2, "new", curses.color_pair(3))
        safeAddstr(mainWindow, y + 3, inputX, "-" * inputWidth, curses.color_pair(2))
        safeAddstr(mainWindow, h - 3, 2, "Empty field and Enter keeps the current value"[:max(0, w - 4)], curses.color_pair(3))

        while True:
            mainWindow.move(y + 2, inputX)
            mainWindow.clrtoeol()
            safeAddstr(mainWindow, y + 2, inputX, newValue[:inputWidth], curses.A_BOLD)
            mainWindow.move(y + 2, inputX + min(len(newValue), inputWidth - 1))
            mainWindow.refresh()

            key = mainWindow.getch()
            if key == 27:
                try:
                    curses.curs_set(0)
                except curses.error:
                    pass
                return
            if key in (curses.KEY_ENTER, 10, 13, ord('\n'), ord('\r')):
                break
            if key in (curses.KEY_BACKSPACE, 127, 8):
                newValue = newValue[:-1]
            elif 32 <= key <= 126:
                if len(newValue) < inputWidth - 2:
                    newValue += chr(key)

        if newValue:
            if fieldName == "score":
                try:
                    movie[fieldName] = float(newValue)
                except ValueError:
                    continue
            elif fieldName == "status":
                movie[fieldName] = "Seen" if newValue.lower() in ("seen", "true", "1", "yes") else "Not seen"
            else:
                movie[fieldName] = newValue

    try:
        curses.curs_set(0)
    except curses.error:
        pass

    import database
    database.saveData("Movies.csv", movies)
    mainWindow.clear()
    safeAddstr(mainWindow, h // 2 - 1, max(2, (w - 11) // 2), "Movie saved", curses.A_BOLD)
    safeAddstr(mainWindow, h // 2 + 1, max(2, (w - 13) // 2), "press any key", curses.color_pair(3))
    mainWindow.refresh()
    mainWindow.getch()


def selectMovie(movies, selectedRow, mainWindow):
    if not movies:
        mainWindow.clear()
        safeAddstr(mainWindow, 0, 2, "No movie found")
        mainWindow.refresh()
        mainWindow.getch()
        return

    while True:
        mainWindow.clear()
        h, w = mainWindow.getmaxyx()
        movie = movies[selectedRow]

        header = truncate(str(movie['title']), w - 14)
        position = f"{selectedRow + 1} / {len(movies)}"
        footer = "Enter - seen | E - edit | A - add | R - remove | other key - back"
        safeAddstr(mainWindow, 0, max(0, (w - len(header)) // 2), header, curses.A_BOLD)
        safeAddstr(mainWindow, 0, max(2, w - len(position) - 2), position, curses.color_pair(4))
        safeAddstr(mainWindow, 1, 2, "-" * max(1, w - 4), curses.color_pair(6))
        safeAddstr(mainWindow, h - 1, max(0, (w - len(footer)) // 2), footer[:max(0, w - 1)], curses.color_pair(6))

        boxLeft = 2
        boxRight = max(10, w - 3)
        boxLine = "+" + "-" * (boxRight - boxLeft - 1) + "+"

        infoTop = 3
        infoBottom = 9
        safeAddstr(mainWindow, infoTop, boxLeft, boxLine, curses.color_pair(6))
        safeAddstr(mainWindow, infoBottom, boxLeft, boxLine, curses.color_pair(6))
        for boxRow in range(infoTop + 1, infoBottom):
            safeAddstr(mainWindow, boxRow, boxLeft, "|", curses.color_pair(6))
            safeAddstr(mainWindow, boxRow, boxRight, "|", curses.color_pair(6))
        safeAddstr(mainWindow, infoTop, boxLeft + 3, " INFO ", curses.color_pair(3) | curses.A_BOLD)

        rows = [
            ("Studio", str(movie['studio'])),
            ("Chronology", str(movie['chron_year'])),
            ("Released", str(movie['release_year'])),
            ("Score", str(movie['score'])),
            ("Status", str(movie['status']))
        ]

        rowY = infoTop + 1
        for label, value in rows:
            attribute = 0
            if label == "Status":
                if value == "Seen":
                    attribute = curses.color_pair(4)
                else:
                    attribute = curses.color_pair(5)
            safeAddstr(mainWindow, rowY, boxLeft + 2, label.ljust(12), curses.color_pair(3))
            safeAddstr(mainWindow, rowY, boxLeft + 16, truncate(value, boxRight - boxLeft - 18), attribute)
            rowY = rowY + 1

        descTop = infoBottom + 2
        descBottom = h - 3
        if descBottom > descTop + 2:
            safeAddstr(mainWindow, descTop, boxLeft, boxLine, curses.color_pair(6))
            safeAddstr(mainWindow, descBottom, boxLeft, boxLine, curses.color_pair(6))
            for boxRow in range(descTop + 1, descBottom):
                safeAddstr(mainWindow, boxRow, boxLeft, "|", curses.color_pair(6))
                safeAddstr(mainWindow, boxRow, boxRight, "|", curses.color_pair(6))
            safeAddstr(mainWindow, descTop, boxLeft + 3, " DESCRIPTION ", curses.color_pair(3) | curses.A_BOLD)

            line = ""
            rowY = descTop + 1
            for word in str(movie['desc']).split():
                if line == "":
                    line = word
                elif len(line) + 1 + len(word) <= boxRight - boxLeft - 4:
                    line = line + " " + word
                else:
                    if rowY < descBottom:
                        safeAddstr(mainWindow, rowY, boxLeft + 2, line)
                        rowY = rowY + 1
                    line = word
            if line != "" and rowY < descBottom:
                safeAddstr(mainWindow, rowY, boxLeft + 2, line)

        mainWindow.refresh()
        key = mainWindow.getch()

        if key in (curses.KEY_ENTER, 10, 13, ord('\n'), ord('\r')):
            if movie['status'] == "Seen":
                movie['status'] = "Not seen"
            else:
                movie['status'] = "Seen"
            import database
            database.saveData("Movies.csv", movies)
        elif key in (ord('e'), ord('E')):
            editMovie(movies, selectedRow, mainWindow)
            if movies:
                selectedRow = min(selectedRow, len(movies) - 1)
        elif key in (ord('a'), ord('A')):
            if addMovie(movies, mainWindow):
                selectedRow = len(movies) - 1
        elif key in (ord('r'), ord('R')):
            if removeMovie(movies, selectedRow, mainWindow):
                if not movies:
                    return
                selectedRow = min(selectedRow, len(movies) - 1)
        else:
            return


def printList(movies, selectedRow, mainWindow, sortMode):
    mainWindow.clear()
    h, w = mainWindow.getmaxyx()

    if not movies:
        safeAddstr(mainWindow, 0, 0, "My Favorite Marvel Movies")
        safeAddstr(mainWindow, h // 2, max(0, (w - 20) // 2), "No movies found")
        safeAddstr(mainWindow, h - 1, 0, "A - add movie | Q - quit")
        mainWindow.refresh()
        return

    header = "My Favorite Marvel Movies"
    footer = "Enter: seen|V: view|E: edit|A: add|R: remove|S: save|C/P/Y: sort|Q: quit"

    if sortMode == "p":
        sortText = "sorted by studio (C/P/Y)"
    elif sortMode == "y":
        sortText = "sorted by release year (C/P/Y)"
    else:
        sortText = "sorted by chronology (C/P/Y)"

    safeAddstr(mainWindow, 0, max(0, (w - len(header)) // 2), header)
    safeAddstr(mainWindow, 1, max(0, (w - len(sortText)) // 2), sortText, curses.color_pair(3))
    safeAddstr(mainWindow, h - 1, max(0, (w - len(footer)) // 2), footer[:max(0, w - 1)])

    visibleRows = max(1, h - 4)
    startIndex = 0
    if len(movies) > visibleRows:
        startIndex = selectedRow - visibleRows // 2
        if startIndex < 0:
            startIndex = 0
        if startIndex + visibleRows > len(movies):
            startIndex = len(movies) - visibleRows

    idWidth = max(3, len(str(len(movies))))
    studioWidth = 14
    chronWidth = 5
    scoreWidth = 6
    statusWidth = 9
    titleWidth = w - 2 - idWidth - studioWidth - chronWidth - scoreWidth - statusWidth - 10
    if titleWidth < 20:
        titleWidth = 20

    for rowCounter, idx in enumerate(range(startIndex, min(len(movies), startIndex + visibleRows))):
        movie = movies[idx]
        movieId = formatNumbers(idx + 1, 2)
        title = truncate(str(movie['title']), titleWidth)
        studio = truncate(str(movie['studio']), studioWidth)
        score = str(movie['score'])
        status = str(movie['status'])

        chron = str(movie['chron_year'])
        outputRow = f"{movieId:>{idWidth}}  {title:<{titleWidth}}  {studio:<{studioWidth}}  {chron:>{chronWidth}}  {score:>{scoreWidth}}  {status:<{statusWidth}}"
        outputRow = outputRow[:max(0, w - 2)]
        x = max(0, (w - len(outputRow)) // 2)
        y = 2 + rowCounter

        if idx == selectedRow:
            mainWindow.attron(curses.color_pair(1))
            safeAddstr(mainWindow, y, x, outputRow, curses.color_pair(1))
            mainWindow.attroff(curses.color_pair(1))
        else:
            safeAddstr(mainWindow, y, x, outputRow)

    mainWindow.refresh()


def addMovie(movies, mainWindow):
    h, w = mainWindow.getmaxyx()

    fields = [
        ("Title", "title", ""),
        ("Description", "desc", ""),
        ("Studio", "studio", ""),
        ("Chronological Year", "chron_year", ""),
        ("Release Year", "release_year", ""),
        ("Score", "score", "0"),
        ("Status", "status", "Not seen"),
    ]

    movie = {
        "id": max((int(item['id']) for item in movies), default=-1) + 1,
        "title": "",
        "desc": "",
        "studio": "",
        "chron_year": "",
        "release_year": "",
        "score": 0.0,
        "status": "Not seen",
    }

    try:
        curses.curs_set(1)
    except curses.error:
        pass

    for index, (label, fieldName, defaultValue) in enumerate(fields):
        mainWindow.clear()
        header = "Add Movie"
        progress = f"Field {index + 1} / {len(fields)}"
        footer = "Enter - save field | Backspace - delete | Esc - cancel"

        safeAddstr(mainWindow, 0, max(0, (w - len(header)) // 2), header, curses.A_BOLD)
        safeAddstr(mainWindow, 0, max(2, w - len(progress) - 2), progress, curses.color_pair(3))
        safeAddstr(mainWindow, 1, 2, "-" * max(1, w - 4), curses.color_pair(6))
        safeAddstr(mainWindow, h - 1, max(0, (w - len(footer)) // 2), footer[:max(0, w - 1)], curses.color_pair(6))

        y = max(5, h // 2 - 2)
        inputX = 7
        inputWidth = max(10, w - inputX - 4)
        newValue = defaultValue

        safeAddstr(mainWindow, y - 2, 2, label.upper(), curses.color_pair(3) | curses.A_BOLD)
        safeAddstr(mainWindow, y - 1, 1, "-" * max(1, w - 2), curses.color_pair(2))
        safeAddstr(mainWindow, y, 2, "new", curses.color_pair(3))
        safeAddstr(mainWindow, y + 1, inputX, "-" * inputWidth, curses.color_pair(2))
        safeAddstr(mainWindow, h - 3, 2, "Esc cancels the new movie", curses.color_pair(3))

        while True:
            mainWindow.move(y, inputX)
            mainWindow.clrtoeol()
            safeAddstr(mainWindow, y, inputX, newValue[:inputWidth], curses.A_BOLD)
            mainWindow.move(y, inputX + min(len(newValue), inputWidth - 1))
            mainWindow.refresh()

            key = mainWindow.getch()
            if key == 27:
                try:
                    curses.curs_set(0)
                except curses.error:
                    pass
                return False
            if key in (curses.KEY_ENTER, 10, 13, ord('\n'), ord('\r')):
                break
            if key in (curses.KEY_BACKSPACE, 127, 8):
                newValue = newValue[:-1]
            elif 32 <= key <= 126:
                if len(newValue) < inputWidth:
                    newValue += chr(key)

        if fieldName == "score":
            try:
                movie[fieldName] = float(newValue)
            except ValueError:
                movie[fieldName] = 0.0
        elif fieldName == "status":
            movie[fieldName] = "Seen" if newValue.lower() in ("seen", "true", "1", "yes") else "Not seen"
        else:
            movie[fieldName] = newValue

    try:
        curses.curs_set(0)
    except curses.error:
        pass

    movies.append(movie)
    import database
    database.saveData("Movies.csv", movies)

    mainWindow.clear()
    safeAddstr(mainWindow, h // 2 - 1, max(0, (w - 11) // 2), "Movie added", curses.A_BOLD)
    safeAddstr(mainWindow, h // 2 + 1, max(0, (w - 13) // 2), "press any key", curses.color_pair(3))
    mainWindow.refresh()
    mainWindow.getch()
    return True


def askSave(mainWindow):
    h, w = mainWindow.getmaxyx()

    header = "Quit"
    footer = "y - save and quit | n - quit | other key - cancel"
    question = "Save before you quit?"

    boxWidth = 46
    if boxWidth > w - 4:
        boxWidth = w - 4

    left = max(2, (w - boxWidth) // 2)
    top = max(3, h // 2 - 2)
    line = "+" + "-" * (boxWidth - 2) + "+"

    mainWindow.clear()
    safeAddstr(mainWindow, 0, max(0, (w - len(header)) // 2), header, curses.A_BOLD)
    safeAddstr(mainWindow, 1, 2, "-" * max(1, w - 4), curses.color_pair(6))
    safeAddstr(mainWindow, top, left, line, curses.color_pair(6))
    safeAddstr(mainWindow, top + 4, left, line, curses.color_pair(6))

    for boxRow in range(top + 1, top + 4):
        safeAddstr(mainWindow, boxRow, left, "|", curses.color_pair(6))
        safeAddstr(mainWindow, boxRow, left + boxWidth - 1, "|", curses.color_pair(6))

    safeAddstr(mainWindow, top + 1, left + 2, question)
    safeAddstr(mainWindow, top + 3, left + 2, "y - save    n - quit", curses.color_pair(3))
    safeAddstr(mainWindow, h - 1, max(0, (w - len(footer)) // 2), footer[:max(0, w - 1)], curses.color_pair(6))
    mainWindow.refresh()

    key = mainWindow.getch()

    if key in (ord('y'), ord('Y')):
        return "save"
    if key in (ord('n'), ord('N')):
        return "quit"
    return None


def removeMovie(movies, selectedMovie, mainWindow):
    if not movies:
        return False

    h, w = mainWindow.getmaxyx()
    movie = movies[selectedMovie]
    header = "Remove Movie"
    footer = "y - remove | n - keep | other key - cancel"
    question = f'Remove "{truncate(str(movie["title"]), 40)}"?'

    boxWidth = len(question) + 6
    if boxWidth < 46:
        boxWidth = 46
    if boxWidth > w - 4:
        boxWidth = w - 4

    left = max(2, (w - boxWidth) // 2)
    top = max(3, h // 2 - 2)
    line = "+" + "-" * (boxWidth - 2) + "+"

    mainWindow.clear()
    safeAddstr(mainWindow, 0, max(0, (w - len(header)) // 2), header, curses.A_BOLD)
    safeAddstr(mainWindow, 1, 2, "-" * max(1, w - 4), curses.color_pair(6))
    safeAddstr(mainWindow, top, left, line, curses.color_pair(6))
    safeAddstr(mainWindow, top + 4, left, line, curses.color_pair(6))

    for boxRow in range(top + 1, top + 4):
        safeAddstr(mainWindow, boxRow, left, "|", curses.color_pair(6))
        safeAddstr(mainWindow, boxRow, left + boxWidth - 1, "|", curses.color_pair(6))

    safeAddstr(mainWindow, top + 1, left + 2, question[:max(0, boxWidth - 4)])
    safeAddstr(mainWindow, top + 3, left + 2, "y - yes    n - no", curses.color_pair(3))
    safeAddstr(mainWindow, h - 1, max(0, (w - len(footer)) // 2), footer[:max(0, w - 1)], curses.color_pair(6))
    mainWindow.refresh()

    key = mainWindow.getch()
    if key not in (ord('y'), ord('Y')):
        return False

    movies.pop(selectedMovie)
    for index, item in enumerate(movies):
        item['id'] = index

    import database
    database.saveData("Movies.csv", movies)

    mainWindow.clear()
    safeAddstr(mainWindow, h // 2 - 1, max(0, (w - 13) // 2), "Movie removed", curses.A_BOLD)
    safeAddstr(mainWindow, h // 2 + 1, max(0, (w - 13) // 2), "press any key", curses.color_pair(3))
    mainWindow.refresh()
    mainWindow.getch()
    return True