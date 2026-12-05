
import os
import random
import time

from colorama import Fore, Back, Style, init

from library import (
    load_library,
    add_song,
    get_song_path,
    export_music,
    import_music_archive
)

from player import MusicPlayer

init(autoreset=True)

GREEN = Fore.GREEN
WHITE = Fore.WHITE
CYAN = Fore.CYAN
GRAY = Fore.LIGHTBLACK_EX
YELLOW = Fore.YELLOW
RED = Fore.RED
BOLD = Style.BRIGHT


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def loading():
    print(f"\n{GREEN}Initializing SPOTYFO", end="")

    for _ in range(5):
        time.sleep(0.5)
        print(f"{GREEN}.", end="", flush=True)

    print("\n")


def banner():
    print(GREEN + BOLD + r"""
  ╒═════════╗ ╒══════════╗ ╒═════════╗ ╒══════════╗ ╒════╗╒════╗ ╒═════════╗ ╒═════════╗
│  ╓────┐ ║ └┐  ╓───┐  ║ │  ╓───┐  ║ │ ╓─┐  ╓─┐ ║ └┐  ╓╜└┐  ╓╜ └┐  ╓───┐ ║ │  ╓───┐  ║
│  ║    └─╜  │  ║   │  ║ │  ║   │  ║ └─╜ │  ║ └─╜  │  ║  │  ║   │  ║   └─╜ │  ║   │  ║
│  ╚══════╗  │  ╚═══╛  ║ │  ║   │  ║     │  ║      │  ╚══╛  ║   │  ╚══╗    │  ║   │  ║
└──────┐  ║  │  ╓──────╜ │  ║   │  ║     │  ║      └──┐  ╓──╜   │  ╓──╜    │  ║   │  ║
╒═╗    │  ║  │  ║        │  ║   │  ║     │  ║         │  ║      │  ║       │  ║   │  ║
│ ╚════╛  ║ ╒╛  ╚╗       │  ╚═══╛  ║    ╒╛  ╚╗       ╒╛  ╚╗    ╒╛  ╚╗      │  ╚═══╛  ║
└─────────╜ └────╜       └─────────╜    └────╜       └────╜    └────╜      └─────────╜
    """)

    print(CYAN + "               YOUR MUSIC. YOUR WORLD.")
    print(GRAY + "               Terminal Music Player v1.0")
    print(GREEN + "  " + "=" * 60)


def show_menu():
    print(f"\n{BOLD}{WHITE}  MAIN MENU")
    print(GRAY + "  " + "-" * 45)

    print(f"  {GREEN}[1] {WHITE}My Music Library")
    print(f"  {GREEN}[2] {WHITE}Add New Music")
    print(f"  {GREEN}[3] {WHITE}Play Music")
    print(f"  {GREEN}[4] {WHITE}Shuffle Music")
    print(f"  {GREEN}[5] {WHITE}Player Controls")
    print(f"  {GREEN}[6] {WHITE}Volume Settings")
    print(f"  {GREEN}[7] {WHITE}Export Music Library")
    print(f"  {GREEN}[8] {WHITE}Import Music Archive")
    print(f"  {RED}[0] Exit")

    print(GRAY + "  " + "-" * 45)


def show_library(songs):
    clear()
    banner()

    print(f"\n{BOLD}{WHITE}  YOUR MUSIC COLLECTION\n")

    if not songs:
        print(YELLOW + "  Your library is empty.")
        return

    print(f"{GRAY}  {'NO.':<6}{'TITLE':<40}")
    print(GRAY + "  " + "-" * 50)

    for i, song in enumerate(songs, 1):
        print(
            f"  {GREEN}{i:<6}"
            f"{WHITE}{song['title']:<40}"
        )

    print(GRAY + "  " + "-" * 50)


def choose_song(songs, player):
    if not songs:
        print(YELLOW + "\n  No music available.")
        return None

    show_library(songs)

    try:
        choice = int(input(f"\n{CYAN}  Select song number: "))

        if 1 <= choice <= len(songs):
            index = choice - 1

            if player.play(get_song_path(songs[index])):
                print(
                    GREEN + f"\n  Now Playing: {songs[index]['title']}"
                )
                return index

        else:
            print(RED + "  Invalid selection!")

    except ValueError:
        print(RED + "  Please enter a number!")

    return None


def add_music(songs):
    clear()
    banner()

    print(f"\n{BOLD}{WHITE}  ADD NEW MUSIC")
    print(GRAY + "  " + "-" * 45)

    print(WHITE + "  Enter the full path of your music file.")
    print(GRAY + r'  Example: C:\Users\User\Music\song.mp3')

    path = input(f"\n{CYAN}  File path: ")

    if add_song(path):
        songs[:] = load_library()


def player_controls(songs, player, current_index):
    if current_index is None:
        print(YELLOW + "\n  No song is currently selected.")
        return current_index

    while True:
        print(f"\n{BOLD}{GREEN}  SPOTYFO PLAYER")
        print(GRAY + "  " + "-" * 45)

        print(
            f"{WHITE}  Now Playing: "
            f"{GREEN}{songs[current_index]['title']}"
        )

        print(f"\n  {GREEN}[1] {WHITE}Pause / Resume")
        print(f"  {GREEN}[2] {WHITE}Next Song")
        print(f"  {GREEN}[3] {WHITE}Previous Song")
        print(f"  {GREEN}[4] {WHITE}Stop Music")
        print(f"  {GREEN}[0] {WHITE}Back to Main Menu")

        choice = input(f"\n{CYAN}  Select: ")

        if choice == "1":
            player.pause_toggle()

            status = "Paused" if player.paused else "Playing"
            print(YELLOW + f"  {status}")

        elif choice in ("2", "3"):
            if choice == "2":
                current_index = (current_index + 1) % len(songs)
            else:
                current_index = (current_index - 1) % len(songs)

            player.play(get_song_path(songs[current_index]))
            print(
                GREEN + f"  Now Playing: {songs[current_index]['title']}"
            )

        elif choice == "4":
            player.stop()
            current_index = None
            print(YELLOW + "  Music stopped.")
            return current_index

        elif choice == "0":
            return current_index

        else:
            print(RED + "  Invalid option!")


def volume_settings(player):
    print(f"\n{BOLD}{WHITE}  VOLUME SETTINGS")
    print(f"  Current Volume: {int(player.volume * 100)}%")

    try:
        value = int(input(f"\n{CYAN}  Set volume (0-100): "))

        if 0 <= value <= 100:
            player.set_volume(value / 100)
            print(GREEN + "  Volume updated!")
        else:
            print(RED + "  Volume must be between 0 and 100.")

    except ValueError:
        print(RED + "  Invalid input!")


def main():
    songs = load_library()
    player = MusicPlayer()
    current_index = None

    try:
        clear()
        loading()

        while True:
            clear()
            banner()

            if current_index is not None:
                status = "PAUSED" if player.paused else "PLAYING"

                print(
                    f"\n  {GREEN}♪ {WHITE}"
                    f"{songs[current_index]['title']}"
                    f" {GRAY}[{status}]"
                )

            show_menu()

            choice = input(f"\n{CYAN}  Spotyfo > ")

            if choice == "1":
                show_library(songs)
                input(f"\n{GRAY}  Press ENTER to continue...")

            elif choice == "2":
                add_music(songs)
                input(f"\n{GRAY}  Press ENTER to continue...")

            elif choice == "3":
                result = choose_song(songs, player)
                if result is not None:
                    current_index = result
                input(f"\n{GRAY}  Press ENTER to continue...")

            elif choice == "4":
                if songs:
                    current_index = random.randrange(len(songs))
                    player.play(get_song_path(songs[current_index]))
                    print(
                        GREEN + f"\n  Shuffle: "
                        f"{songs[current_index]['title']}"
                    )
                else:
                    print(YELLOW + "\n  Your library is empty.")

                input(f"\n{GRAY}  Press ENTER to continue...")

            elif choice == "5":
                current_index = player_controls(
                    songs, player, current_index
                )

            elif choice == "6":
                volume_settings(player)
                input(f"\n{GRAY}  Press ENTER to continue...")

            elif choice == "7":
                clear()
                banner()

                print(f"\n{BOLD}{WHITE}  EXPORT MUSIC LIBRARY")
                print(GRAY + "  " + "-" * 45)

                export_music()

                input(f"\n{GRAY}  Press ENTER to continue...")

            
            elif choice == "8":
                clear()
                banner()

                print(f"\n{BOLD}{WHITE}  IMPORT MUSIC ARCHIVE")
                print(GRAY + "  " + "-" * 45)

                print(WHITE + "  Select your ZIP music archive.")
                print(GRAY + "  Example: C:\\Users\\User\\Downloads\\music.zip")

                archive_path = input(f"\n{CYAN}  ZIP path: ")

                if import_music_archive(archive_path):
                    songs[:] = load_library()

                input(f"\n{GRAY}  Press ENTER to continue...")


            elif choice == "0":
                print(GREEN + "\n  Thank you for using SPOTYFO!")
                break

            else:
                print(RED + "\n  Invalid option!")
                time.sleep(1)

    except KeyboardInterrupt:
        print(YELLOW + "\n\n  Closing SPOTYFO...")

    finally:
        player.shutdown()


if __name__ == "__main__":
    main()
