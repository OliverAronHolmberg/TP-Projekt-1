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
                status = row['status']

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

