
import pygame


class MusicPlayer:

    def __init__(self):
        pygame.mixer.init()
        self.volume = 0.5
        self.paused = False
        self.current_song = None

        pygame.mixer.music.set_volume(self.volume)

    def play(self, filepath):
        try:
            pygame.mixer.music.load(str(filepath))
            pygame.mixer.music.play()

            self.current_song = filepath
            self.paused = False

            return True

        except pygame.error as error:
            print(f"Gagal memutar lagu: {error}")
            return False

    def pause_toggle(self):
        if self.paused:
            pygame.mixer.music.unpause()
            self.paused = False
        else:
            pygame.mixer.music.pause()
            self.paused = True

    def stop(self):
        pygame.mixer.music.stop()
        self.paused = False

    def set_volume(self, value):
        self.volume = max(0, min(1, value))
        pygame.mixer.music.set_volume(self.volume)

    def shutdown(self):
        pygame.mixer.music.stop()
        pygame.mixer.quit()
