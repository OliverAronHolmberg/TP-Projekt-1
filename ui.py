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


def drawFrame(window, title, subtitle=""):
    window.erase()
    h, w = window.getmaxyx()

    if h >= 3 and w >= 8:
        window.attron(curses.color_pair(2) | curses.A_BOLD)
        for y in range(h):
            safeAddstr(window, y, 0, " ", curses.A_REVERSE)
        window.attroff(curses.color_pair(2) | curses.A_BOLD)

        window.attron(curses.color_pair(2) | curses.A_BOLD)
        safeAddstr(window, 0, 2, f"  {title.upper()}  ", curses.color_pair(2) | curses.A_BOLD)
        window.attroff(curses.color_pair(2) | curses.A_BOLD)

        if subtitle:
            safeAddstr(window, 1, 2, subtitle, curses.color_pair(3))

        safeAddstr(window, h - 1, 2, "", curses.color_pair(4))


def drawCenteredCard(window, title, footer, contentRows):
    h, w = window.getmaxyx()
    cardWidth = min(max(44, w - 8), w - 4)
    cardHeight = min(len(contentRows) + 6, h - 4)
    cardTop = max(2, (h - cardHeight) // 2)
    cardLeft = max(2, (w - cardWidth) // 2)

    window.attron(curses.A_BOLD)
    safeAddstr(window, cardTop, cardLeft + 2, title[:cardWidth - 4], curses.A_BOLD)
    window.attroff(curses.A_BOLD)

    safeAddstr(window, cardTop + 1, cardLeft + 2, "-" * max(1, cardWidth - 4), curses.color_pair(2))

    for offset, row in enumerate(contentRows):
        y = cardTop + 3 + offset
        if y >= cardTop + cardHeight - 2:
            break
        if isinstance(row, tuple):
            label, value, labelAttribute = row
            labelText = f"{label}:"
            safeAddstr(window, y, cardLeft + 3, labelText, labelAttribute)
            safeAddstr(window, y, cardLeft + len(labelText) + 5, value, 0)
        else:
            safeAddstr(window, y, cardLeft + 3, row, 0)

    if h >= 2:
        safeAddstr(window, h - 2, max(2, (w - len(footer)) // 2), footer, curses.color_pair(3) | curses.A_BOLD)
    window.refresh()


def showStatus(window, message, success=True):
    h, w = window.getmaxyx()
    boxWidth = min(max(32, len(message) + 8), w - 4)
    boxHeight = 5
    top = max(1, (h - boxHeight) // 2)
    left = max(2, (w - boxWidth) // 2)

    window.erase()
    attribute = curses.color_pair(4) | curses.A_BOLD if success else curses.color_pair(5) | curses.A_BOLD
    safeAddstr(window, top, left + 2, "=" * max(1, boxWidth - 4), attribute)
    safeAddstr(window, top + 2, left + max(2, (boxWidth - len(message)) // 2), message, attribute)
    safeAddstr(window, top + 4, left + max(2, (boxWidth - 18) // 2), "Press any key", curses.color_pair(3))
    window.refresh()
    window.getch()


def editMovie(movies, selectedMovie, mainWindow):
    h, w = mainWindow.getmaxyx()
    movie = movies[selectedMovie]

    fields = [
        ("Title", "title"),
        ("Description", "desc"),
        ("Company", "company"),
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
        footer = "Enter: save field  Backspace: delete  Esc: cancel"

        safeAddstr(mainWindow, 0, 2, header, curses.A_BOLD)
        safeAddstr(mainWindow, 0, max(2, w - len(progress) - 2), progress)
        safeAddstr(mainWindow, 1, 2, "-" * max(1, w - 4), curses.color_pair(2))
        safeAddstr(mainWindow, h - 2, 2, footer[:max(0, w - 4)], curses.color_pair(3))

        currentValue = str(movie[fieldName])
        y = max(4, h // 2 - 1)
        prompt = f"{label}:"
        promptX = max(2, (w - len(prompt) - 2) // 2)

        safeAddstr(mainWindow, y - 2, max(2, (w - len("Current value") - 2) // 2), "Current value", curses.color_pair(3))
        safeAddstr(mainWindow, y - 1, max(2, (w - min(len(currentValue), w - 4)) // 2), truncate(currentValue, w - 4))
        safeAddstr(mainWindow, y, promptX, prompt, curses.A_BOLD)

        inputX = promptX + len(prompt) + 1
        inputWidth = max(1, w - inputX - 3)
        newValue = ""

        while True:
            mainWindow.move(y, inputX)
            mainWindow.clrtoeol()
            safeAddstr(mainWindow, y, inputX, "[" + newValue[:max(0, inputWidth - 2)].ljust(max(0, inputWidth - 2)) + "]")
            mainWindow.move(y, inputX + min(len(newValue), inputWidth - 1))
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
            elif fieldName == "status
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
    safeAddstr(mainWindow, h // 2, max(2, (w - 12) // 2), "Movie saved", curses.A_BOLD)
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

        header = str(movie['title'])
        footer = "E Edit   A Add   R Remove   Other key Back"
        safeAddstr(mainWindow, 0, 2, header, curses.A_BOLD)
        safeAddstr(mainWindow, 1, 2, "-" * max(1, w - 4), curses.color_pair(2))
        safeAddstr(mainWindow, h - 2, 2, footer[:max(0, w - 4)], curses.color_pair(3))

        detailRows = {
            "ID": str(int(movie['id']) + 1),
            "Title": str(movie['title']),
            "Description": str(movie['desc']),
            "Company": str(movie['company']),
            "Chronological Year": str(movie['chron_year']),
            "Release Year": str(movie['release_year']),
            "Score": str(movie['score']),
            "Status": str(movie['status'])
        }

        labelWidth = max(len(label) for label in detailRows)
        contentLeft = max(2, (w - min(w - 4, 78)) // 2)
        for i, (label, value) in enumerate(detailRows.items(), start=3):
            if i >= h - 2:
                break
            safeAddstr(mainWindow, i, contentLeft, f"{label:<{labelWidth}}", curses.color_pair(3))
            safeAddstr(mainWindow, i, contentLeft + labelWidth + 3, truncate(str(value), w - contentLeft - labelWidth - 5))

        mainWindow.refresh()
        key = mainWindow.getch()

        if key in (ord('e'), ord('E')):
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


def printList(movies, selectedRow, mainWindow):
    mainWindow.clear()
    h, w = mainWindow.getmaxyx()

    if not movies:
        safeAddstr(mainWindow, 0, 0, "My Favorite Marvel Movies")
        safeAddstr(mainWindow, h // 2, max(0, (w - 20) // 2), "No movies found")
        safeAddstr(mainWindow, h - 1, 0, "A - add movie | Q - quit")
        mainWindow.refresh()
        return

    header = "My Favorite Marvel Movies"
    footer = "Up/Down - move, Enter - select, E - edit, A - add, R - remove, q - quit"

    safeAddstr(mainWindow, 0, max(0, (w - len(header)) // 2), header)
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
    titleWidth = 35
    companyWidth = 15
    scoreWidth = 10
    statusWidth = 10

    for rowCounter, idx in enumerate(range(startIndex, min(len(movies), startIndex + visibleRows))):
        movie = movies[idx]
        movieId = formatNumbers(int(movie['id']) + 1, 2)
        title = truncate(str(movie['title']), titleWidth)
        company = truncate(str(movie['company']), companyWidth)
        score = str(movie['score'])
        status = str(movie['status'])

        outputRow = f"{movieId:>{idWidth}}  {title:<{titleWidth}}  {company:<{companyWidth}}  {score:>{scoreWidth}}  {status:<{statusWidth}}"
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
        ("Company", "company", ""),
        ("Chronological Year", "chron_year", ""),
        ("Release Year", "release_year", ""),
        ("Score", "score", "0"),
        ("Status", "status", "Not seen"),
    ]

    movie = {
        "id": max((int(item['id']) for item in movies), default=-1) + 1,
        "title": "",
        "desc": "",
        "company": "",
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
        progress = f"{index + 1}/{len(fields)}"
        footer = "Enter - continue | Backspace - delete | Esc - cancel"

        safeAddstr(mainWindow, 0, max(0, (w - len(header)) // 2), header)
        safeAddstr(mainWindow, h - 1, max(0, (w - len(footer)) // 2), footer[:max(0, w - 1)])
        safeAddstr(mainWindow, h - 2, max(0, w - len(progress) - 2), progress)

        prompt = f"{label}:"
        y = h // 2
        promptX = max(2, (w - len(prompt) - 2) // 2)
        inputX = promptX + len(prompt) + 1
        inputWidth = max(1, w - inputX - 2)
        newValue = defaultValue

        safeAddstr(mainWindow, y, promptX, prompt[:max(0, w - promptX - 2)])
        while True:
            mainWindow.move(y, inputX)
            mainWindow.clrtoeol()
            safeAddstr(mainWindow, y, inputX, newValue[:inputWidth])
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
    savedText = "Movie added"
    safeAddstr(mainWindow, h // 2, max(0, (w - len(savedText)) // 2), savedText)
    mainWindow.refresh()
    mainWindow.getch()
    return True


def removeMovie(movies, selectedMovie, mainWindow):
    if not movies:
        return False

    h, w = mainWindow.getmaxyx()
    movie = movies[selectedMovie]
    question = f'Remove "{truncate(str(movie["title"]), 30)}"? (y/n)'

    mainWindow.clear()
    safeAddstr(mainWindow, h // 2, max(0, (w - len(question)) // 2), question[:max(0, w - 1)])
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
    removedText = "Movie removed"
    safeAddstr(mainWindow, h // 2, max(0, (w - len(removedText)) // 2), removedText)
    mainWindow.refresh()
    mainWindow.getch()
    return True