#!/usr/bin/env python3
"""Fill translations/cleanfish-de.ts with the German texts below.

Run lupdate first (see AGENTS.md). Exit code 1 = a text has no translation.
"""

import pathlib
import sys
import xml.etree.ElementTree as ET

DE = {
    "Sweeping":
        "Saugt",
    "Mopping":
        "Wischt",
    "Sweeping and mopping":
        "Saugt und wischt",
    "Idle":
        "Bereit",
    "Paused":
        "Pausiert",
    "Error":
        "Fehler",
    "Returning to the station":
        "Fährt zur Station",
    "Charging":
        "Lädt",
    "Drying the mops":
        "Trocknet die Mopps",
    "Washing the mops":
        "Wäscht die Mopps",
    "Washing paused":
        "Waschen pausiert",
    "Returning to wash the mops":
        "Fährt zum Moppwaschen",
    "Mapping":
        "Erstellt eine Karte",
    "Fully charged":
        "Vollständig geladen",
    "Updating the firmware":
        "Aktualisiert die Firmware",
    "Returning to attach the mops":
        "Fährt zurück, um die Mopps anzubringen",
    "Returning to remove the mops":
        "Fährt zurück, um die Mopps abzulegen",
    "Checking the water":
        "Prüft das Wasser",
    "Filling up water":
        "Füllt Wasser nach",
    "Emptying the dust box":
        "Saugt den Staubbehälter ab",
    "Returning to empty the dust box":
        "Fährt zum Absaugen",
    "Remote control":
        "Fernsteuerung",
    "Smart charging":
        "Intelligentes Laden",
    "Second cleaning":
        "Zweite Reinigung",
    "Spot cleaning":
        "Punktreinigung",
    "Waiting for a task":
        "Wartet auf einen Auftrag",
    "Cleaning the station":
        "Stationsreinigung",
    "Returning to drain":
        "Fährt zum Abpumpen",
    "Draining":
        "Pumpt Wasser ab",
    "Draining water":
        "Pumpt Wasser automatisch ab",
    "Emptying":
        "Leert den Behälter",
    "Drying the dust bag":
        "Trocknet den Staubbeutel",
    "Drying the dust bag paused":
        "Trocknen des Staubbeutels pausiert",
    "Running a shortcut":
        "Führt eine Kurzwahl aus",
    "Changing the mops":
        "Wechselt die Mopps",
    "Attaching the mops":
        "Bringt die Mopps an",
    "Removing the mops":
        "Legt die Mopps ab",
    "Entering the station":
        "Fährt in die Station",
    "Leaving the station":
        "Verlässt die Station",
    "Not charging":
        "Lädt nicht",
    "Returning to charge":
        "Fährt zum Laden",
    "Returning to dry the mops":
        "Fährt zum Mopptrocknen",
    "Quiet":
        "Leise",
    "Standard":
        "Standard",
    "Strong":
        "Stark",
    "Turbo":
        "Turbo",
    "Maximum":
        "Maximum",
    "CleanGenius is on in the Dreamehome app. The robot then chooses mode, suction and mop humidity itself.":
        "In der Dreamehome-App ist CleanGenius aktiv. Der Roboter wählt Modus, Saugstufe und Wischfeuchte dann selbst.",
    "Settings per room are on in the Dreamehome app. The robot uses them instead of mode, suction and mop humidity.":
        "In der Dreamehome-App sind Einstellungen pro Raum aktiv. Der Roboter verwendet sie statt Modus, Saugstufe und Wischfeuchte.",
    "Main brush":
        "Hauptbürste",
    "Side brush":
        "Seitenbürste",
    "Filter":
        "Filter",
    "Sensors":
        "Sensoren",
    "Mop pads":
        "Mopp-Pads",
    "Wheels are in the air":
        "Räder hängen in der Luft",
    "Check the cliff sensors":
        "Absturzsensoren prüfen",
    "Bumper is stuck":
        "Stoßfänger klemmt",
    "Robot is tilted":
        "Roboter steht schräg",
    "Dust box is missing":
        "Staubbehälter fehlt",
    "Water tank is empty":
        "Wassertank ist leer",
    "Dust box is full":
        "Staubbehälter ist voll",
    "Main brush is blocked":
        "Hauptbürste ist blockiert",
    "Left wheel is blocked":
        "Linkes Rad ist blockiert",
    "Right wheel is blocked":
        "Rechtes Rad ist blockiert",
    "Station not found":
        "Station nicht gefunden",
    "Battery is low":
        "Akku ist schwach",
    "Battery is low, switching off":
        "Akku ist schwach, schaltet sich ab",
    "Charging error":
        "Ladefehler",
    "Battery error":
        "Akkufehler",
    "Path is blocked":
        "Weg ist versperrt",
    "Blocked by an obstacle":
        "Durch ein Hindernis blockiert",
    "Filter is blocked or wet":
        "Filter ist verstopft oder nass",
    "Laser sensor error":
        "Fehler am Lasersensor",
    "Laser sensor is blocked":
        "Lasersensor ist blockiert",
    "Robot is in a no-go zone":
        "Roboter steht in einer Sperrzone",
    "Target cannot be reached":
        "Ziel ist nicht erreichbar",
    "Remove the mops":
        "Mopps abnehmen",
    "A mop has come off":
        "Ein Mopp hat sich gelöst",
    "A mop does not turn":
        "Ein Mopp dreht sich nicht",
    "Mops could not be attached":
        "Mopps konnten nicht angebracht werden",
    "Check the mops":
        "Sitz der Mopps prüfen",
    "Mops are missing":
        "Mopps fehlen",
    "Mops not detected":
        "Mopps nicht erkannt",
    "Dirty water tank is missing":
        "Schmutzwassertank fehlt",
    "Dirty water tank is full":
        "Schmutzwassertank ist voll",
    "Check the dirty water tank":
        "Schmutzwassertank prüfen",
    "Dirty water tank is blocked":
        "Schmutzwassertank ist verstopft",
    "Dirty water pump error":
        "Fehler an der Schmutzwasserpumpe",
    "Check the clean water tank":
        "Frischwassertank prüfen",
    "Clean water tank is empty":
        "Frischwassertank ist leer",
    "Dust bag is full or the duct is blocked":
        "Staubbeutel ist voll oder der Luftkanal verstopft",
    "Lid of the station is open or the dust bag is missing":
        "Stationsdeckel ist offen oder der Staubbeutel fehlt",
    "Dust bag is full":
        "Staubbeutel ist voll",
    "Clean the washboard":
        "Waschplatte reinigen",
    "Fill up the clean water tank":
        "Frischwassertank auffüllen",
    "Water level in the station is too high":
        "Wasserstand in der Station ist zu hoch",
    "Water level in the washboard is too high":
        "Wasserstand in der Waschplatte ist zu hoch",
    "Washboard does not work":
        "Waschplatte funktioniert nicht",
    "Draining failed":
        "Abpumpen fehlgeschlagen",
    "Washing the mops failed":
        "Moppwäsche fehlgeschlagen",
    "No mops in the station":
        "Keine Mopps in der Station",
    "Station has no power":
        "Station hat keinen Strom",
    "Station error":
        "Fehler an der Station",
    "Could not return to the station":
        "Rückkehr zur Station fehlgeschlagen",
    "Robot is stuck":
        "Roboter hängt fest",
    "Stuck under furniture":
        "Hängt unter Möbeln fest",
    "Stuck in a narrow passage":
        "Hängt in einer engen Stelle fest",
    "Stuck on a threshold":
        "Hängt an einer Schwelle fest",
    "Stuck in a low area":
        "Hängt in einem niedrigen Bereich fest",
    "Stuck on a ramp":
        "Hängt an einer Rampe fest",
    "Stuck at an obstacle":
        "Hängt an einem Hindernis fest",
    "Stuck on a slippery surface":
        "Hängt auf rutschigem Boden fest",
    "Stuck on a carpet":
        "Hängt auf einem Teppich fest",
    "Stuck in a curtain":
        "Hängt an einem Vorhang fest",
    "Floor is slippery":
        "Boden ist rutschig",
    "Internal error of the robot":
        "Interner Fehler des Roboters",
    "Called for cleaning":
        "Zum Putzen gerufen",
    "Resetting the station":
        "Setzt die Station zurück",
    "Following a person":
        "Folgt einer Person",
    "On the way to the extra cleaning":
        "Fährt zur Zusatzreinigung",
    "Extra cleaning":
        "Zusatzreinigung",
    "Looking for the pet":
        "Sucht das Haustier",
    "Looking for the pet paused":
        "Haustiersuche pausiert",
    "Monitoring":
        "Überwachung",
    "Monitoring paused":
        "Überwachung pausiert",
    "First deep cleaning":
        "Erste Tiefenreinigung",
    "First deep cleaning paused":
        "Erste Tiefenreinigung pausiert",
    "Sanitizing":
        "Desinfiziert",
    "Sanitizing and drying":
        "Desinfiziert und trocknet",
    "Changing the mops paused":
        "Moppwechsel pausiert",
    "Floor care":
        "Bodenpflege",
    "Floor care paused":
        "Bodenpflege pausiert",
    "Remote pickup":
        "Fernabholung",
    "Tidying up":
        "Räumt Gegenstände auf",
    "Watching the pet":
        "Bewacht das Haustier",
    "Watching the pet paused":
        "Haustierbewachung pausiert",
    "Smart recharging":
        "Intelligentes Nachladen",
    "Assisted cleaning":
        "Unterstützte Reinigung",
    "On the way to the stair climber":
        "Fährt zum Treppensteiger",
    "Docking to the stair climber":
        "Dockt am Treppensteiger an",
    "Docked to the stair climber":
        "Am Treppensteiger angedockt",
    "Stair climber is driving":
        "Treppensteiger fährt",
    "Climbing stairs":
        "Steigt Treppen",
    "Stairs climbed":
        "Treppe geschafft",
    "Stair climber is at the station":
        "Treppensteiger ist an der Station",
    "Stair climber is leaving the station":
        "Treppensteiger verlässt die Station",
    "No error":
        "Kein Fehler",
    "Optical flow sensor error":
        "Fehler am optischen Flusssensor",
    "Check the water tank":
        "Wassertank prüfen",
    "Robot is stuck and cannot turn":
        "Roboter hängt fest und kann sich nicht drehen",
    "Robot is stuck and cannot move forward":
        "Roboter hängt fest und kann nicht vorwärts fahren",
    "Battery level error":
        "Fehler beim Akkustand",
    "Clean the camera":
        "Kamera reinigen",
    "Motion sensor error":
        "Fehler am Bewegungssensor",
    "Clean the optical sensor":
        "Optischen Sensor reinigen",
    "Infrared sensor is blocked":
        "Infrarotsensor ist verdeckt",
    "Fan speed error":
        "Fehler an der Lüfterdrehzahl",
    "Left wheel speed error":
        "Fehler an der Drehzahl des linken Rads",
    "Right wheel speed error":
        "Fehler an der Drehzahl des rechten Rads",
    "Acceleration sensor error":
        "Fehler am Beschleunigungssensor",
    "Gyroscope error":
        "Fehler am Lagesensor",
    "Left magnetic sensor error":
        "Fehler am linken Magnetsensor",
    "Right magnetic sensor error":
        "Fehler am rechten Magnetsensor",
    "Flow sensor error":
        "Fehler am Flusssensor",
    "Infrared sensor error":
        "Fehler am Infrarotsensor",
    "Camera error":
        "Kamerafehler",
    "Strong magnetic field":
        "Starkes Magnetfeld",
    "Water pump error":
        "Fehler an der Wasserpumpe",
    "Clock error":
        "Fehler der internen Uhr",
    "Edge sensor error":
        "Fehler am Kantensensor",
    "Start the robot away from the carpet":
        "Roboter außerhalb des Teppichs starten",
    "Ultrasonic sensor error":
        "Fehler am Ultraschallsensor",
    "Robot is in a hidden area of the map":
        "Roboter steht in einem ausgeblendeten Bereich",
    "Laser sensor cannot be raised":
        "Lasersensor lässt sich nicht anheben",
    "Retractable legs are stuck":
        "Einziehbare Beine klemmen",
    "People or pets are in the way":
        "Personen oder Haustiere sind im Weg",
    "Self-test of the water supply failed":
        "Selbsttest der Wasserversorgung fehlgeschlagen",
    "Check the mop holders in the station":
        "Mopphalter in der Station prüfen",
    "Edge mop does not turn":
        "Kantenmopp dreht sich nicht",
    "Edge mop has come off":
        "Kantenmopp hat sich gelöst",
    "Chassis lift error":
        "Fehler an der Fahrwerksanhebung",
    "Check the mop roller and its cover":
        "Mopprolle und Abdeckung prüfen",
    "Robotic arm has stopped":
        "Roboterarm hat angehalten",
    "Water tank of the robot is almost empty":
        "Frischwassertank des Roboters ist fast leer",
    "Dirty water tank of the robot is full":
        "Schmutzwassertank des Roboters ist voll",
    "Fluffing roller error":
        "Fehler an der Auflockerungsrolle",
    "Drain filter is blocked":
        "Abflussfilter ist verstopft",
    "Main wheels error":
        "Fehler an den Haupträdern",
    "Unknown error":
        "Unbekannter Fehler",
    "Unknown warning":
        "Unbekannte Warnung",
    "Sweep":
        "Saugen",
    "Mop":
        "Wischen",
    "Sweep and mop":
        "Saugen und wischen",
    "Mop after sweeping":
        "Wischen nach dem Saugen",
    "Login failed. Please check your credentials and the region. Do not try too often, the server might lock the account.":
        "Anmeldung fehlgeschlagen. Bitte prüfe Zugangsdaten und Region. Versuche es nicht zu oft, sonst sperrt der Server womöglich das Konto.",
    "The login has expired. Please log in again.":
        "Die Anmeldung ist abgelaufen. Bitte melde dich neu an.",
    "There is no robot vacuum in this account. Set it up in the Dreamehome app first and check the region.":
        "In diesem Konto gibt es keinen Saugroboter. Richte ihn zuerst in der Dreamehome-App ein und prüfe die Region.",
    "No connection to the server.":
        "Keine Verbindung zum Server.",
    "The Dreame server does not answer at the moment. Please try again later.":
        "Der Server von Dreame antwortet gerade nicht. Bitte versuche es später noch einmal.",
    "Too many requests. Please wait a while.":
        "Zu viele Anfragen. Bitte warte eine Weile.",
    "The robot does not answer. Is it switched on and online?":
        "Der Roboter antwortet nicht. Ist er eingeschaltet und online?",
    "This is not possible in the current state of the robot.":
        "Das ist im aktuellen Zustand des Roboters nicht möglich.",
    "The robot refused the command.":
        "Der Roboter hat den Befehl abgelehnt.",
    "It is unclear whether the robot received the command. Please check the robot before you try again.":
        "Es ist unklar, ob der Befehl beim Roboter angekommen ist. Bitte sieh nach, bevor du es noch einmal versuchst.",
    "The command did not reach the robot. Please try again.":
        "Der Befehl ist nicht angekommen. Bitte versuche es noch einmal.",
    "The server reported an error.":
        "Der Server hat einen Fehler gemeldet.",
    "Internal error. See the system log for details.":
        "Interner Fehler. Einzelheiten stehen im Systemprotokoll.",
    "Your login is stored encrypted. After a restart of the phone you have to release it once. Sailfish OS then asks for the device lock.":
        "Deine Anmeldung ist verschlüsselt gespeichert. Nach einem Neustart des Telefons musst du sie einmal freigeben. Sailfish OS fragt dann nach der Gerätesperre.",
    "The saved login was not released. Try again or log in with your password.":
        "Die gespeicherte Anmeldung wurde nicht freigegeben. Versuche es noch einmal oder melde dich mit deinem Passwort an.",
    "The login could not be saved. You have to log in again after closing the app.":
        "Die Anmeldung konnte nicht gespeichert werden. Nach dem Schließen der App musst du dich neu anmelden.",
    "The saved login could not be deleted. The app does not use it any more.":
        "Die gespeicherte Anmeldung konnte nicht gelöscht werden. Die App verwendet sie nicht mehr.",
    "Starting the cleaning":
        "Reinigung wird gestartet",
    "Use saved login":
        "Gespeicherte Anmeldung verwenden",
    "Logging in…":
        "Anmelden …",
    "Try with a demo robot":
        "Mit Demo-Roboter ausprobieren",
    "Log in":
        "Anmelden",
    "Log out":
        "Abmelden",
    "Use the account of the Dreamehome app. The robot has to be set up there first.":
        "Verwende das Konto der Dreamehome-App. Der Roboter muss dort zuerst eingerichtet sein.",
    "Unofficial app, not affiliated with Dreame. Use at your own risk.":
        "Inoffizielle App, nicht mit Dreame verbunden. Nutzung auf eigene Gefahr.",
    "Use at your own risk":
        "Nutzung auf eigene Gefahr",
    "The app controls a real device. Make sure that nobody and nothing can be harmed before you start it from afar. Dreame can change or block the interface at any time. There is no warranty.":
        "Die App steuert ein echtes Gerät. Achte darauf, dass niemand und nichts zu Schaden kommen kann, bevor du es aus der Ferne startest. Dreame kann die Schnittstelle jederzeit ändern oder sperren. Es gibt keine Gewährleistung.",
    "E-mail address or phone number":
        "E-Mail-Adresse oder Telefonnummer",
    "Region":
        "Region",
    "Europe":
        "Europa",
    "USA":
        "USA",
    "Singapore":
        "Singapur",
    "Russia":
        "Russland",
    "China":
        "China",
    "Stay logged in":
        "Angemeldet bleiben",
    "Stores the login encrypted in Sailfish Secrets, but never your password.":
        "Speichert die Anmeldung verschlüsselt in Sailfish Secrets, aber nie dein Passwort.",
    "About":
        "Info",
    "Settings":
        "Einstellungen",
    "Cleanfish is free software under the MIT license. The access to the cloud is based on the "
    "project dreame-vacuum by Tasshack, also under the MIT license.":
        "Cleanfish ist freie Software unter der MIT-Lizenz. Der Zugriff auf die Cloud beruht auf "
        "dem Projekt dreame-vacuum von Tasshack, ebenfalls unter der MIT-Lizenz.",
    "All licenses":
        "Alle Lizenzen",
    "Licenses":
        "Lizenzen",
    "Refresh":
        "Aktualisieren",
    "Choose robot":
        "Roboter wählen",
    "Unofficial app for robot vacuums of the Dreamehome cloud, not affiliated with Dreame.":
        "Inoffizielle App für Saugroboter der Dreamehome-Cloud, nicht mit Dreame verbunden.",
    "Robot":
        "Roboter",
    "Model":
        "Modell",
    "Firmware":
        "Firmware",
    "Software":
        "Software",
    "Open project website":
        "Projektseite öffnen",
    "License text not available.":
        "Lizenztext nicht verfügbar.",
    "Refresh automatically":
        "Automatisch aktualisieren",
    "Only while the app is visible":
        "Nur solange die App sichtbar ist",
    "every %1 seconds":
        "alle %1 Sekunden",
    "Time to cancel before starting":
        "Bedenkzeit vor dem Start",
    "A new cleaning of the whole home only starts after a few seconds. Continuing a paused one is not delayed.":
        "Eine neue Reinigung der ganzen Wohnung beginnt erst nach einigen Sekunden. Das Fortsetzen nach einer Pause wird nicht verzögert.",
    "Maintenance":
        "Wartung",
    "%1 of operation left":
        "noch %1 Betriebszeit",
    "Maintenance: %1 %2 %":
        "Wartung: %1 %2 %",
    "Offline":
        "Offline",
    "As of %1":
        "Stand %1",
    "Reading status…":
        "Status wird gelesen …",
    "Error %1: %2":
        "Fehler %1: %2",
    "Battery %1":
        "Akku %1",
    "Pause":
        "Pause",
    "Continue":
        "Weiter",
    "Start":
        "Start",
    "Stop":
        "Stopp",
    "To station":
        "Station",
    "Locate":
        "Orten",
    "Area":
        "Fläche",
    "Duration":
        "Dauer",
    "Mode":
        "Modus",
    "Suction":
        "Saugstufe",
    "Mop station":
        "Mopp-Station",
    "Troubleshooting":
        "Fehlersuche",
    "Record requests":
        "Anfragen protokollieren",
    "Writes duration and result of every request and the state of the robot to a file in the private folder of the app. It contains no login data and no names.":
        "Schreibt Dauer und Ergebnis jeder Anfrage und den Zustand des Roboters in eine Datei im privaten Ordner der App. Sie enthält keine Anmeldedaten und keine Namen.",
    "Show log":
        "Protokoll anzeigen",
    "Request log":
        "Protokoll",
    "The log is empty":
        "Das Protokoll ist leer",
    "Deleting the log":
        "Protokoll wird gelöscht",
    "Delete":
        "Löschen",
    "Update":
        "Aktualisieren",
    "Copy":
        "Kopieren",
    "Clean":
        "Reinigen",
    "The station washes the mops on the washboard. Dirt and dirty water remain there and begin to smell after a while.":
        "Auf der Waschplatte wäscht die Station die Mopps. Schmutz und Schmutzwasser bleiben dort zurück und riechen mit der Zeit.",
    "Robot: %1":
        "Roboter: %1",
    "1. Send the robot out":
        "1. Roboter herausfahren lassen",
    "Send out":
        "Herausfahren",
    "2. Clean":
        "2. Reinigen",
    "Wait until the robot stands still. Then clean the washboard and the area below it as described in the manual of your robot. Put everything back in place.":
        "Warte, bis der Roboter steht. Reinige dann die Waschplatte und den Bereich darunter, wie in der Anleitung deines Roboters beschrieben. Setze danach alles wieder richtig ein.",
    "3. Send the robot back":
        "3. Roboter zurückschicken",
    "Make sure that the way is free. The button on the robot works, too.":
        "Achte darauf, dass der Weg frei ist. Die Taste am Roboter geht auch.",
    "Possible as soon as the robot has finished driving out.":
        "Möglich, sobald der Roboter fertig herausgefahren ist.",
    "Mop humidity":
        "Wischfeuchte",
    "Slightly damp":
        "Leicht feucht",
    "Damp":
        "Feucht",
    "Wet":
        "Nass",
    "Note: %1":
        "Hinweis: %1",
    "Detergent is almost empty":
        "Reinigungsmittel ist fast leer",
    "Possible while the robot is in its station and has nothing to do.":
        "Möglich, wenn der Roboter in der Station steht und nichts zu tun hat.",
    "Done":
        "Erledigt",
    "The robot leaves its station, so that you can reach the washboard. Keep the space in front of the station free.":
        "Der Roboter fährt aus der Station, damit du an die Waschplatte kommst. Halte den Platz vor der Station frei.",
    "Map":
        "Karte",
    "Loading the map…":
        "Karte wird geladen…",
    "Reload the map":
        "Karte neu laden",
    "The robot sent no map. Please try again in a moment.":
        "Der Roboter hat keine Karte geschickt. Bitte versuche es gleich noch einmal.",
    "Room %1":
        "Raum %1",
    "Living room":
        "Wohnzimmer",
    "Bedroom":
        "Schlafzimmer",
    "Study":
        "Arbeitszimmer",
    "Kitchen":
        "Küche",
    "Dining room":
        "Esszimmer",
    "Bathroom":
        "Bad",
    "Balcony":
        "Balkon",
    "Hall":
        "Flur",
    "Utility room":
        "Hauswirtschaftsraum",
    "Closet":
        "Abstellraum",
    "Meeting room":
        "Besprechungsraum",
    "Office":
        "Büro",
    "Fitness room":
        "Fitnessraum",
    "Recreation room":
        "Freizeitraum",
    "Second bedroom":
        "Zweites Schlafzimmer",
    "Every %1 m²":
        "Alle %1 m²",
    "Every %1 minutes":
        "Alle %1 Minuten",
    "After every room":
        "Nach jedem Raum",
    "Automatically":
        "Automatisch",
    "Parts":
        "Teile",
    "Reset":
        "Zurücksetzen",
    "Station":
        "Station",
    "Mop station: %1":
        "Moppstation: %1",
    "Empty dust box":
        "Staub leeren",
    "Wash mops":
        "Mopps waschen",
    "Dry mops":
        "Mopps trocknen",
    "Stop drying":
        "Trocknen stoppen",
    "Possible while the robot is in its station and has nothing to do. Emptying the dust box is loud.":
        "Möglich, solange der Roboter in der Station steht und nichts zu tun hat. Das Leeren des Staubbehälters ist laut.",
    "Wash the mops during a cleaning":
        "Moppwäsche während der Reinigung",
    "Wash the mops":
        "Mopps waschen",
    "CleanGenius is on in the Dreamehome app. The robot then decides itself when it washes the mops.":
        "CleanGenius ist in der Dreamehome-App eingeschaltet. Der Roboter entscheidet dann selbst, wann er die Mopps wäscht.",
    "Cannot be changed during a cleaning. Wet mops have to be washed more often.":
        "Während einer Reinigung nicht änderbar. Nasse Mopps müssen öfter gewaschen werden.",
    "Have you cleaned the sensors? Then the counter can start again at 100 %.":
        "Hast du die Sensoren gereinigt? Dann kann der Zähler wieder bei 100 % beginnen.",
    "Have you replaced this part? Then the counter can start again at 100 %.":
        "Hast du dieses Teil ersetzt? Dann kann der Zähler wieder bei 100 % beginnen.",
    "This cannot be undone.":
        "Das lässt sich nicht rückgängig machen.",
    "The station does not report that it has begun. Please look at it before you try again.":
        "Die Station meldet nicht, dass sie begonnen hat. Bitte sieh nach, bevor du es noch einmal versuchst.",
    "For wet mops the robot has to wash them more often. Choose 20 or less on the page Maintenance.":
        "Für nasse Mopps muss der Roboter sie öfter waschen. Wähle auf der Seite Wartung 20 oder weniger.",
    "Tap rooms to clean only these.":
        "Tippe Räume an, um nur diese zu reinigen.",
    "Not reached: %1":
        "Nicht erreicht: %1",
    "1 room not reached":
        "1 Raum nicht erreicht",
    "%1 rooms not reached":
        "%1 Räume nicht erreicht",
    "virtual wall":
        "virtuelle Wand",
    "door closed":
        "Tür geschlossen",
    "threshold":
        "Schwelle",
    "obstacle":
        "Hindernis",
    "carpet":
        "Teppich",
    "passage too low":
        "Durchgang zu niedrig",
    "A cleaning is running":
        "Gerade läuft eine Reinigung",
    "The cleaning is paused":
        "Die Reinigung ist angehalten",
    "The whole home":
        "Die ganze Wohnung",
    "Clean rooms":
        "Räume reinigen",
    "Clean this room":
        "Diesen Raum reinigen",
    "Clean %1 rooms":
        "%1 Räume reinigen",
    "Complete cleaning":
        "Komplette Reinigung",
    "Room cleaning":
        "Raumreinigung",
    "Zone cleaning":
        "Zonenreinigung",
    "Partial cleaning":
        "Teilreinigung",
    "Shortcut":
        "Kurzbefehl",
    "Cleaning":
        "Reinigung",
    "Cleanings":
        "Reinigungen",
    "Completed":
        "Abgeschlossen",
    "Interrupted":
        "Abgebrochen",
    "Ended by hand":
        "Von Hand beendet",
    "Failed":
        "Fehlgeschlagen",
    "Task completed":
        "Aufgabe abgeschlossen",
    "Robot was lifted":
        "Roboter wurde angehoben",
    "Robot has fallen":
        "Roboter ist abgestürzt",
    "A mop was removed":
        "Ein Mopp wurde entfernt",
    "ddd, MMM d, hh:mm":
        "ddd, d. MMM, hh:mm",
    "Loading…":
        "Wird geladen…",
    "No cleanings recorded":
        "Keine Reinigungen aufgezeichnet",
    "with mops":
        "mit Mopps",
    "without mops":
        "ohne Mopps",
    "No map was recorded for this cleaning.":
        "Zu dieser Reinigung wurde keine Karte aufgezeichnet.",
    "The map of this cleaning is not available.":
        "Die Karte dieser Reinigung ist nicht verfügbar.",
}

path = pathlib.Path(__file__).resolve().parents[1] / "translations" / "cleanfish-de.ts"
tree = ET.parse(path)
sources = []
for message in tree.getroot().iter("message"):
    source, translation = message.find("source").text, message.find("translation")
    sources.append(source)
    if source in DE:
        translation.text = DE[source]
        translation.attrib.pop("type", None)
tree.write(path, encoding="utf-8", xml_declaration=True)
missing = [s for s in sources if s not in DE]
print("missing:", missing or "none")
print("unused:", sorted(set(DE) - set(sources)) or "none")
sys.exit(bool(missing))
