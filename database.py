'''
database.py: Handles functions related to the database

__author__  = "Oliver Holmberg"
__version__ = "1.0.0"
__email__   = "oliveraron.holmberg@elev.ga.dbgy.se"
'''

import csv
import curses
import subprocess
from msvcrt import getwch


def loadData(fileName):
    movies = []

    try:
        with open(fileName, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                id = int(row['id'])
                title = row['title']
                desc = row['desc']
                company = row['company']
                chron_year = row['chron_year']
                release_year = row['release_year']
                score = float(row['score'])
                status = "Not seen"

                if row['status'] == "True":
                    status = "Seen"
                

                movies.append({
                    "id" : id,
                    "title" : title,
                    "desc" : desc,
                    "company" : company,
                    "chron_year" : chron_year,
                    "release_year" : release_year,
                    "score" : score,
                    "status" : status
                })
    except:
        print(f"{fileName} failed to open")

    return movies

def saveData(fileName, movies):
    fieldNames = [
        "id",
        "title",
        "desc",
        "company",
        "chron_year",
        "release_year",
        "score",
        "status"
    ]

    with open(fileName, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fieldNames)
        writer.writeheader()

        for movie in movies:
            status = movie['status']
            if status in ("Seen", True, "True"):
                status = "True"
            else:
                status = "False"

            writer.writerow({
                "id": movie['id'],
                "title": movie['title'],
                "desc": movie['desc'],
                "company": movie['company'],
                "chron_year": movie['chron_year'],
                "release_year": movie['release_year'],
                "score": movie['score'],
                "status": status
            })

